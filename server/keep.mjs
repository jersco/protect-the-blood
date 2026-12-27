// The one world, kept on one computer: serves the finished web build and the world that is played in it, so that the
// same realm goes on from any phone or computer that opens it, one at a time.
//
//   node server/keep.mjs --root build/web/realm --data FOLDER [--port 8401]
//
// `GET /world?by=ID` hands the world out and makes ID the one who plays; `PUT /world?by=ID` writes it, and is refused
// (409) once somebody else has taken it over. Every hour, and whenever it is taken over, a copy goes to `copies/`.
import { createServer } from 'node:http'
import { createReadStream, existsSync, mkdirSync, readFileSync, readdirSync, renameSync, statSync, unlinkSync, writeFileSync, copyFileSync } from 'node:fs'
import { extname, join, resolve, sep } from 'node:path'
import { gunzipSync, gzipSync } from 'node:zlib'
import { fileURLToPath } from 'node:url'

const said = (name, or) => { const i = process.argv.indexOf(`--${name}`); return i > 0 ? process.argv[i + 1] : or }
const root = resolve(said('root', 'build/web/realm')), data = resolve(said('data', 'world')), port = +said('port', 8401)
const here = fileURLToPath(new URL('.', import.meta.url))
const COPIES = 400, HOUR = 3600_000, MOST = 40_000_000

mkdirSync(join(data, 'copies'), { recursive: true })
const world = join(data, 'world.gz'), about = join(data, 'about.json')
let now = { rev: 0, by: '', copied: 0 }
try { now = { ...now, ...JSON.parse(readFileSync(about, 'utf8')) } } catch { /* None yet. */ }

/** In one step: whoever pulls the plug in the middle leaves the one before. */
const put = (file, body) => { writeFileSync(`${file}.new`, body); renameSync(`${file}.new`, file) }
const remember = () => put(about, JSON.stringify(now))
const copy = () => {
    if (!existsSync(world)) return
    copyFileSync(world, join(data, 'copies', `${new Date().toISOString().replace(/[:.]/g, '-')}.gz`))
    now.copied = Date.now()
    const all = readdirSync(join(data, 'copies')).filter((f) => f.endsWith('.gz')).sort()
    for (const old of all.slice(0, Math.max(all.length - COPIES, 0))) unlinkSync(join(data, 'copies', old))
}

const TYPES = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.wasm': 'application/wasm', '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml', '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.txt': 'text/plain; charset=utf-8', '.css': 'text/css', '.ttf': 'font/ttf', '.woff2': 'font/woff2' }
const packed = new Map()

const send = (q, a, code, body, head = {}) => {
    a.writeHead(code, { 'Cache-Control': 'no-store', 'Content-Length': Buffer.byteLength(body ?? ''), ...head })
    a.end(q.method === 'HEAD' ? undefined : body)
}

/** The page as it was built, but the world is fetched before the game starts. */
const page = () => readFileSync(join(root, 'index.html'), 'utf8')
    .replace(/<script type="module" src="([^"]+)"><\/script>/, (_, main) => `<script>globalThis.game = new URL(${JSON.stringify(main)}, document.baseURI).href</script>\n<script type="module" src="./keep-page.js"></script>`)

const theWorld = (q, a, url) => {
    const by = url.searchParams.get('by') ?? ''
    if (!/^[\w-]{4,60}\.[\w-]{4,60}$/.test(by)) return send(q, a, 400, 'Who is it?')
    if (q.method === 'GET') {
        const before = now.by
        if (before !== by) { copy(); now.by = by; remember() }
        if (!existsSync(world)) return send(q, a, 204, '', { 'x-rev': now.rev, 'x-before': before })
        return send(q, a, 200, readFileSync(world), { 'Content-Type': 'application/json', 'Content-Encoding': 'gzip', 'x-rev': now.rev, 'x-before': before })
    }
    if (q.method !== 'PUT') return send(q, a, 405, '')
    // No other page may write here in somebody's name.
    if (q.headers['x-keep'] !== '1') return send(q, a, 403, '')
    const parts = []
    let long = 0
    q.on('data', (d) => { long += d.length; if (long > MOST) q.destroy(); else parts.push(d) })
    q.on('end', () => {
        if (now.by !== by) return send(q, a, 409, 'Somebody else plays now.')
        let body = Buffer.concat(parts)
        try {
            const plain = q.headers['x-packed'] === '1' ? gunzipSync(body) : body
            // Never anything but a world over a world.
            if (!JSON.parse(plain.toString('utf8')).world?.towns?.length) throw new Error('no world')
            if (q.headers['x-packed'] !== '1') body = gzipSync(plain)
        } catch { return send(q, a, 422, 'That is no world.') }
        if (Date.now() - now.copied > HOUR) copy()
        put(world, body)
        now.rev++
        remember()
        send(q, a, 200, String(now.rev))
    })
}

createServer((q, a) => {
    const url = new URL(q.url, 'http://here')
    let path = decodeURIComponent(url.pathname)
    if (path === '/world') return theWorld(q, a, url)
    if (q.method !== 'GET' && q.method !== 'HEAD') return send(q, a, 405, '')
    if (path === '/' || path === '/index.html') return send(q, a, 200, page(), { 'Content-Type': TYPES['.html'] })
    if (path === '/keep-page.js') return send(q, a, 200, readFileSync(join(here, 'page.js')), { 'Content-Type': TYPES['.js'] })
    // The world is only played with this computer at hand, so no page is kept for later either.
    if (path === '/sw.js') return send(q, a, 200, "self.addEventListener('install', () => self.skipWaiting())\nself.addEventListener('activate', (e) => e.waitUntil(self.registration.unregister()))\n", { 'Content-Type': TYPES['.js'] })
    if (path.endsWith('/')) path += 'index.html'
    const file = resolve(join(root, path))
    if (!file.startsWith(root + sep) || !existsSync(file) || !statSync(file).isFile()) return send(q, a, 404, '')
    const kind = extname(file), { size, mtimeMs } = statSync(file)
    const head = {
        'Content-Type': TYPES[kind] ?? 'application/octet-stream'
        , 'Cache-Control': path.startsWith('/code-') || url.searchParams.has('blood') ? 'public, max-age=31536000, immutable' : 'no-cache'
    }
    if (!['.webp', '.png', '.woff2'].includes(kind) && /gzip/.test(q.headers['accept-encoding'] ?? '')) {
        const key = `${file} ${mtimeMs}`
        if (!packed.has(key)) packed.set(key, gzipSync(readFileSync(file), { level: 6 }))
        return send(q, a, 200, packed.get(key), { ...head, 'Content-Encoding': 'gzip' })
    }
    a.writeHead(200, { ...head, 'Content-Length': size })
    if (q.method === 'HEAD') return a.end()
    createReadStream(file).pipe(a)
}).listen(port, '127.0.0.1', () => console.log(`The world is at http://127.0.0.1:${port}/, kept in ${data}`))
