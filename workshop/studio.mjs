// The studio of the engine: the running game beside its numbers, its shaders and its frame times.
//
//   vein dev web --no-wait          the game, built again at each save
//   node workshop/studio.mjs          http://127.0.0.1:8410/studio
//                                     http://127.0.0.1:8410/studio/forge, where buildings and outfits are adapted
//   node workshop/ask.mjs 'CODE'      runs CODE in that page and prints what it gives (page.js has the words)
//
// It stands in front of `vein dev`, hands everything on, and adds three things. A file of scene/shader that is saved is translated
// and on the screen in a third of a second, without the compiler. Numbers marked in the source are sliders, and move the
// running game at once: a `const NAME: f32 = 0.62; // 0..2 what it is` of a shader, and any `const NAME: [...] = [` of
// numbers in Blood with `Studio:` in the comment over it. And what a slider was set to is written back into the source.
import { execFile } from 'node:child_process'
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs'
import { createServer, request } from 'node:http'
import { basename, dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { forge, page, sources } from './forge/serve.mjs'

const here = dirname(fileURLToPath(import.meta.url)), realm = join(here, '..'), scene = join(realm, 'scene'), shading = join(scene, 'shader')
// The Vein whose folder lies beside this one, or else the one that is installed.
const vein = [join(realm, '../vein/vein')].find(existsSync) ?? 'vein'
const option = (name, or) => { const i = process.argv.indexOf(name); return i < 0 ? or : process.argv[i + 1] }
const port = +option('--port', 8410), game = new URL(option('--game', 'http://127.0.0.1:8403')), pictures = join(realm, '.vein', 'studio')
mkdirSync(pictures, { recursive: true })

// ---- What the source says.

const number = /-?\d+\.\d+/g
/** The marked numbers of a shader: name, value, from, to, what it is, and where it stands. */
function ofShader(file) {
    const found = []
    readFileSync(join(shading, file), 'utf8').split('\n').forEach((line, at, all) => {
        const m = line.match(/^const (\w+): f32 = (-?[\d.]+)$/), r = m && (all[at - 1] ?? '').match(/^\/\/\/ (-?[\d.]+)\.\.(-?[\d.]+):? (.*)$/)
        if (r) found.push({ kind: 'shader', name: m[1], value: +m[2], low: +r[1], high: +r[2], says: r[3], file: `scene/shader/${file}`, line: at, nth: 0 })
    })
    return found
}
/** The marked tables of a Blood file: all their numbers in order, each with the line it stands on and its name. */
function ofBlood(file) {
    const lines = readFileSync(join(realm, file), 'utf8').split('\n'), tables = []
    for (let i = 0; i < lines.length; i++) {
        const m = lines[i].match(/^(?:pub |priv )?const (\w+): \[.*\] = \[$/)
        if (!m) continue
        let k = i - 1, about = ''
        while (k >= 0 && lines[k].startsWith('///')) about = `${lines[k--].slice(4)} ${about}`
        if (!about.includes('Studio:')) continue
        const table = { name: m[1], file, about: about.split('Studio:')[1].trim(), numbers: [] }
        for (i++; !lines[i].startsWith(']'); i++) {
            const [said, note = ''] = lines[i].split(/\/\/ ?/), range = note.match(/^(-?[\d.]+)\.\.(-?[\d.]+) (.*)$/)
            let nth = 0
            for (const n of said.matchAll(number)) {
                const before = said.slice(0, n.index), field = [...before.matchAll(/(\w+):/g)].pop()?.[1] ?? '', part = (before.slice(before.lastIndexOf('[')).match(/,/g) ?? []).length
                table.numbers.push({ value: +n[0], line: i, nth: nth++, field, part: before.lastIndexOf('[') > before.lastIndexOf(']') ? part : -1, low: range ? +range[1] : null, high: range ? +range[2] : null, says: range?.[3] ?? '' })
            }
        }
        tables.push(table)
    }
    return tables
}
const shaderFiles = () => readdirSync(shading).filter((f) => f.endsWith('.blood')).sort()
function knobs() {
    return {
        shaders: shaderFiles().flatMap(ofShader),
        tables: ['app', 'show'].flatMap((d) => readdirSync(join(realm, d), { recursive: true }).map((f) => join(d, f))).filter((f) => f.endsWith('.blood')).flatMap(ofBlood),
    }
}
/** Writes numbers into the source: `{ file, line, nth, was, value }` each. One that is no longer as it was is refused. */
function write(changes) {
    for (const { file, line, nth, was, value } of changes) {
        if (!/^(scene|app|show)\/[\w\/]+\.blood$/.test(file)) throw new Error(`Not a file of the game: ${file}`)
        const at = join(realm, file), lines = readFileSync(at, 'utf8').split('\n')
        const from = file.startsWith('scene/shader/') ? lines[line].indexOf('=') : 0
        let n = -1, done = false
        lines[line] = lines[line].slice(0, from) + lines[line].slice(from).replace(number, (x) => { if (++n !== nth || +x !== was) return x; done = true; return told(value) })
        if (!done) throw new Error(`${file}:${line + 1} is not as it was: read it again.`)
        writeFileSync(at, lines.join('\n'))
    }
}
const told = (x) => { const s = String(+x.toPrecision(4)); return s.includes('.') ? s : `${s}.0` }

/** The shaders as they are now, by their names. */
function codes() {
    const all = {}
    for (const [, name, code] of readFileSync(join(scene, 'shaders.gen.blood'), 'utf8').matchAll(/pub fn (\w+)_shader\(\)[^"]*?code: "((?:[^"\\]|\\.)*)"/g)) all[name] = JSON.parse(`"${code.replace(/\\\$/g, '$')}"`)
    return all
}

// ---- Who listens: the studio's pages, over a stream each.

const pages = new Set(), asked = new Map()
let count = 0
const born = Date.now()
const tell = (kind, what) => { for (const p of pages) p.write(`data: ${JSON.stringify([kind, what])}\n\n`) }
const run = (what, ...args) => new Promise((done) => execFile(what, args, { cwd: realm }, (e, out, err) => done(e ? err || out || e.message : '')))
let last = null, busy = Promise.resolve()
async function shaders(began) {
    const wrong = await run(vein, 'shaders', realm)
    if (wrong) { console.error(wrong); last = wrong; return tell('wrong', wrong) }
    last = null
    tell('shaders', { codes: codes(), knobs: knobs(), ms: Date.now() - began })
}
// Asking the disk ten times a second costs nothing, and misses nothing that editors do to a file.
const times = new Map()
const newer = (files) => {
    let any = false
    for (const f of files) { let t; try { t = statSync(f).mtimeMs } catch { continue } if (times.has(f) && times.get(f) !== t) any = true; times.set(f, t) }
    return any
}
setInterval(() => {
    if (newer(shaderFiles().map((f) => join(shading, f)))) { const began = Date.now(); busy = busy.then(async () => { await shaders(began); newer(shaderFiles().map((f) => join(shading, f))) }) }
    if (newer(readdirSync(here).filter((f) => /^page\.(js|html)$/.test(f)).map((f) => join(here, f)))) tell('page', null)
    if (newer(sources())) tell('art', null)
    if (newer(page())) tell('forge', null)
}, 100)

// ---- The server.

const body = (q) => new Promise((done) => { const all = []; q.on('data', (d) => all.push(d)); q.on('end', () => done(Buffer.concat(all))) })
const give = (a, what, type = 'application/json', status = 200) => { a.writeHead(status, { 'content-type': type, 'cache-control': 'no-store' }); a.end(what) }
const names = [`127.0.0.1:${port}`, `localhost:${port}`]
createServer(async (q, a) => {
    const url = new URL(q.url, 'http://studio')
    // Only this Mac's own pages, and nothing another site's page could send.
    if (!names.includes(q.headers.host)) return give(a, 'no', 'text/plain', 403)
    if (!url.pathname.startsWith('/studio')) {
        const on = request({ host: game.hostname, port: game.port, method: q.method, path: q.url, headers: { ...q.headers, host: game.host } }, (r) => { a.writeHead(r.statusCode, { ...r.headers, 'document-policy': 'js-profiling' }); r.pipe(a) })
        on.on('error', () => { if (!a.headersSent) give(a, 'The game does not answer: vein dev web --no-wait', 'text/plain', 502); else a.end() })
        a.on('close', () => on.destroy())
        return q.pipe(on)
    }
    if (q.method === 'POST' && q.headers['x-studio'] !== '1') return give(a, 'no', 'text/plain', 403)
    try {
        if (url.pathname.startsWith('/studio/forge')) { const said = await forge(url.pathname.slice(13), url, () => body(q), codes); return said ? give(a, ...said) : give(a, 'nothing here', 'text/plain', 404) }
        switch (url.pathname) {
            case '/studio': return give(a, readFileSync(join(here, 'page.html')), 'text/html; charset=utf-8')
            case '/studio/page.js': return give(a, readFileSync(join(here, 'page.js')), 'text/javascript')
            case '/studio/knobs': return give(a, JSON.stringify({ ...knobs(), codes: codes(), wrong: last }))
            case '/studio/events': a.writeHead(200, { 'content-type': 'text/event-stream', 'cache-control': 'no-store' }); a.write(`data: ${JSON.stringify(['run', born])}\n\n`); pages.add(a); return a.on('close', () => pages.delete(a))
            case '/studio/write': write(JSON.parse(await body(q))); return give(a, JSON.stringify(knobs()))
            case '/studio/picture': writeFileSync(join(pictures, basename(url.searchParams.get('name'))), await body(q)); return give(a, '{}')
            case '/studio/ask': {
                if (!pages.size) return give(a, `No studio is open: http://127.0.0.1:${port}/studio`, 'text/plain', 409)
                const id = ++count, page = [...pages].pop()
                asked.set(id, a)
                return page.write(`data: ${JSON.stringify(['ask', { id, code: String(await body(q)) }])}\n\n`)
            }
            case '/studio/answer': { const to = asked.get(+url.searchParams.get('id')); asked.delete(+url.searchParams.get('id')); if (to) give(to, await body(q), 'text/plain; charset=utf-8', url.searchParams.has('wrong') ? 500 : 200); return give(a, '{}') }
        }
        give(a, 'nothing here', 'text/plain', 404)
    } catch (e) { give(a, String(e.message), 'text/plain', 400) }
}).listen(port, '127.0.0.1', () => console.log(`The studio: http://127.0.0.1:${port}/studio  (the game: ${game.href})  pictures: ${pictures}`))
