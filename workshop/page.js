// The studio's page. The game runs in a frame of its own; everything here reaches into it from outside, so the game
// has nothing of the studio in it. What `ask.mjs` may use stands at the end.
const $ = (id) => document.getElementById(id), frame = $('game')
const make = (kind, more = {}, ...inside) => { const e = Object.assign(document.createElement(kind), more); e.append(...inside); return e }
const post = (path, body) => fetch(`/studio/${path}`, { method: 'POST', headers: { 'x-studio': '1' }, body })
/** Waits, and keeps the game going meanwhile: a page nobody looks at gets no refreshes, and its timers are slowed down. */
let beaten = 0 // when the screen last asked for a frame
const turn = () => new Promise((r) => { const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); r() }; c.port2.postMessage(0) })
async function z(ms) {
    const until = performance.now() + ms
    let last = 0
    while (performance.now() < until) { await turn(); const now = performance.now(); if (now - beaten > 200 && now - last > 16) { last = now; view?.tock() } }
}
const KINDS = { clouds: 'clouds', surface: 'land', sprites: 'sprites', solids: 'solids', folk: 'folk', life: 'life', figures: 'figures' }
const kind_of = (name) => KINDS[name?.split('_')[0]] ?? 'other'

let known = await (await fetch('/studio/knobs')).json(), codes = known.codes
/** What sliders were moved to and is not in the source yet: by the knob's name. */
const moved = new Map()
let win = null, view = null, seen = null

// ---- Reaching into the game.

/** A name for each number of a table: `HOURS.720.sun.2`, `ROCK.3`. */
function named(table) {
    let row = ''
    return table.numbers.map((n, i) => {
        if (n.field === table.numbers[0].field && n.part < 0) row = n.value
        const key = n.field ? `${table.name}.${row}.${n.field}${n.part < 0 ? '' : `.${n.part}`}` : `${table.name}.${i}`
        return { ...n, kind: 'table', name: key, table: table.name, file: table.file, at: i, row }
    })
}
const all = () => [...known.shaders, ...known.tables.flatMap(named)]

/** Where each number of a table lies within it: the compiler puts a struct's largest fields first. */
function order(table) {
    const ns = table.numbers, rows = [], out = []
    if (!ns[0].field) return ns.map((_, i) => i)
    ns.forEach((n, i) => { if (n.field === ns[0].field && n.part <= 0) rows.push([]); const f = rows.at(-1); (f.at(-1)?.field === n.field ? f.at(-1) : f[f.push({ field: n.field, all: [] }) - 1]).all.push(i) })
    for (const r of rows) for (const f of r.sort((a, b) => b.all.length - a.all.length)) out.push(...f.all)
    return out
}
/** Where a table lies in the memory of the running game: in each piece of code that was ever loaded. */
const places = new Map()
function find(table) {
    const laid = order(table), words = new Uint32Array(new Float32Array(laid.map((i) => table.numbers[i].value)).buffer), memory = new Uint32Array(view.memory.buffer), found = []
    table.where = []
    laid.forEach((i, at) => (table.where[i] = at))
    // A word that is rare comes first: a nought is everywhere.
    let lead = 0
    for (let i = 0; i < words.length; i++) if ((words[i] & 0xffff) !== 0) { lead = i; break }
    for (let at = memory.indexOf(words[lead], lead); at >= 0; at = memory.indexOf(words[lead], at + 1)) {
        let i = 0
        while (i < words.length && memory[at - lead + i] === words[i]) i++
        if (i === words.length) found.push(at - lead)
    }
    return found
}
function reach() {
    places.clear()
    for (const t of known.tables) places.set(t.name, find(t))
    for (const [name, value] of moved) apply(name, value)
}
let again = 0
function apply(name, value) {
    const k = all().find((x) => x.name === name)
    if (!k || !view) return
    if (k.kind === 'shader') {
        const doors = view.renderer.doors
        for (const [id, p] of doors?.programs ?? []) {
            const at = p && doors.dials?.get(id)?.get(name)
            if (at) { view.renderer.gl.useProgram(p.program); view.renderer.gl.uniform1f(at, value) }
        }
    } else {
        const memory = new Float32Array(view.memory.buffer)
        for (const at of places.get(k.table) ?? []) memory[at + known.tables.find((t) => t.name === k.table).where[k.at]] = value
        // The land is worked out once, so it has to be told.
        if (k.file === 'show/land/relief.blood') { clearTimeout(again); again = setTimeout(() => go('again'), 120) }
    }
}
/** A shader whose marked numbers can be moved while it runs: each `const` becomes a uniform. */
const dialled = (code) => known.shaders.reduce((c, k) => c.replace(new RegExp(`const float ${k.name} = [^;]+;`, 'g'), `uniform float ${k.name};`), code)

const off = new Set()
function attach() {
    win = frame.contentWindow
    const doors = win?.blood?.renderer?.doors
    if (!doors || !win.blood.handle) return setTimeout(attach, 50)
    if (view === win.blood) return
    view = win.blood
    const gl = view.renderer.gl
    doors.dials = new Map()
    // Here a shader is ready as soon as it is asked for: its dials are looked up at once.
    for (const [id, run] of [...doors.pending ?? []]) { doors.pending.delete(id); doors.finish(id, run) }
    doors.parallel = null
    doors.poll?.()
    const compile = doors.compile.bind(doors), one = doors.one.bind(doors), wrongs = []
    doors.compile = (id, code) => {
        const name = doors.names.get(id) ?? Object.keys(codes).find((n) => codes[n] === code), said = win.console.error
        wrongs.length = 0
        win.console.error = (...w) => { wrongs.push(w.join(' ')); said(...w) }
        try { compile(id, dialled(codes[name] ?? code)) } finally { win.console.error = said }
        $('wrong').textContent = wrongs.join('\n').slice(0, 2000)
        const p = doors.programs.get(id), dials = new Map()
        if (p) for (const k of known.shaders) { const at = gl.getUniformLocation(p.program, k.name); if (at) { dials.set(k.name, at); gl.uniform1f(at, moved.get(k.name) ?? k.value) } }
        doors.dials.set(id, dials)
        doors.names.set(id, name)
    }
    doors.names = new Map()
    // Which shader each is that was there before: the one whose words the chip was given.
    for (const [id, p] of [...doors.programs]) if (p) {
        const words = gl.getAttachedShaders(p.program).map((x) => gl.getShaderSource(x).trim())
        const name = Object.keys(codes).find((n) => words.every((w) => codes[n].includes(w)))
        if (name) { doors.names.set(id, name); doors.compile(id, codes[name]) }
    }
    const timer = gl.getExtension('EXT_disjoint_timer_query_webgl2')
    const waiting = []
    doors.one = (draw, state) => {
        const kind = kind_of(doors.names.get(draw.shader))
        if (off.has(kind)) return
        one(draw, state)
    }
    // One clock over the whole frame: a chip that works in tiles cannot tell its draws apart (`cost` can).
    const renderer = view.renderer, present = renderer.present.bind(renderer)
    renderer.present = (...all) => {
        if (!timer || waiting.length > 8 || gauge.quiet) return present(...all)
        const q = gl.createQuery()
        gl.beginQuery(timer.TIME_ELAPSED_EXT, q)
        const done = present(...all)
        gl.endQuery(timer.TIME_ELAPSED_EXT)
        waiting.push([q, 'whole', gauge.frames++])
        return done
    }
    gauge.gpu = !!timer
    gauge.collect = () => {
        while (waiting.length && gl.getQueryParameter(waiting[0][0], gl.QUERY_RESULT_AVAILABLE)) {
            const [q, kind, n] = waiting.shift(), ms = gl.getQueryParameter(q, gl.QUERY_RESULT) / 1e6
            gl.deleteQuery(q)
            if (gauge.now !== n) { gauge.now = n; gauge.each += 1 }
            gauge.parts[kind] = (gauge.parts[kind] ?? 0) + ms
        }
    }
    // What is moved here is not in the frame's own bytes.
    const redo = view.redraw.bind(view)
    view.redraw = (...all) => { doors.fresh = true; return redo(...all) }
    view.timed = (ms, drawing, kind) => { if (performance.now() - beaten > 200) gauge.add(16, ms); gauge.spent += ms; if (ms > gauge.long) hitch(ms, `${{ 1: 'a frame', 2: 'the whole view again', 264: 'a finger', 265: 'a wheel', 280: 'vein do' }[kind] ?? `event ${kind}`}, ${Math.round(drawing)} of it drawing`) }
    seen = view.code
    reach()
    let last = 0
    const beat = (t) => {
        if (win !== frame.contentWindow || view !== win.blood) return
        gauge.add(last ? t - last : 16, gauge.spent)
        gauge.spent = 0
        last = t
        beaten = performance.now()
        gauge.collect()
        win.requestAnimationFrame(beat)
    }
    win.requestAnimationFrame(beat)
    view.redraw()
    console.log('attached')
}
frame.addEventListener('load', () => { view = null; attach() })
/** New code has its numbers somewhere else, and may have others. */
async function fresh() {
    if (!view || view.code === seen) return
    seen = view.code
    known = await (await fetch('/studio/knobs')).json(); codes = known.codes
    reach(); draw()
}
setInterval(fresh, 200)
frame.src = `/${location.search}`

// ---- Frame times.

const gauge = {
    times: [], spent: 0, frames: 0, parts: {}, each: 0, now: -1, gpu: false, quiet: false, long: 24, collect() {},
    add(gap, cpu) { this.times.push([gap, cpu]); if (this.times.length > 316) this.times.shift() },
    read() {
        const t = this.times.slice(-120), gaps = t.map((x) => x[0]).sort((a, b) => a - b), n = Math.max(this.each, 1)
        const parts = Object.fromEntries(Object.entries(this.parts).map(([k, v]) => [k, +(v / n).toFixed(2)]))
        return { fps: Math.round(1000 / (gaps.reduce((a, b) => a + b, 0) / Math.max(gaps.length, 1))), typical: +gaps[gaps.length >> 1]?.toFixed(1), worst: +gaps.at(-1)?.toFixed(1), cpu: +(t.reduce((a, b) => a + b[1], 0) / Math.max(t.length, 1)).toFixed(2), gpu: this.gpu ? parts : 'not told by this browser' }
    },
    clear() { this.times.length = 0; this.parts = {}; this.each = 0 },
}
const hitches = []
function hitch(ms, what) {
    hitches.unshift({ at: new Date().toLocaleTimeString(), ms: Math.round(ms), what })
    hitches.length = Math.min(hitches.length, 40)
    $('hitches').replaceChildren(...hitches.slice(0, 8).map((h) => make('div', { textContent: `${h.ms} ms  ${h.what}` })))
}
setInterval(() => {
    const c = $('times').getContext('2d'), { width: w, height: h } = c.canvas
    c.clearRect(0, 0, w, h)
    c.fillStyle = '#2b2a2e'; for (const ms of [8.3, 16.7]) c.fillRect(0, h - ms * 4.4, w, 1)
    gauge.times.forEach(([gap, cpu], i) => {
        c.fillStyle = gap > 25 ? '#d8604c' : '#5b6d7c'; c.fillRect(i * 2, h - Math.min(gap * 4.4, h), 2, h)
        c.fillStyle = '#d9a94e'; c.fillRect(i * 2, h - Math.min(cpu * 4.4, h), 2, h)
    })
    const r = gauge.read()
    if (gauge.each > 90) { gauge.parts = {}; gauge.each = 0 }
    const rows = [['frames a second', r.fps], ['longest between two', `${r.worst} ms`], ['the game’s own code', `${r.cpu} ms`]]
    if (r.gpu && typeof r.gpu === 'object') for (const [k, v] of Object.entries(r.gpu)) rows.push(['the graphics chip', `${v} ms`])
    $('costs').replaceChildren(...rows.map(([a, b]) => make('tr', {}, make('td', { className: 'd', textContent: a }), make('td', { textContent: b }))))
}, 500)

// ---- The panel.

const HOURS = [['dawn', 'hour:dawn'], ['noon', 'hour:noon'], ['dusk', 'hour:dusk'], ['night', 'hour:night']]
const YEAR = [['spring', 'year:spring'], ['summer', 'year:summer'], ['autumn', 'year:autumn'], ['winter', 'year:winter']]
const button = (say, act) => make('button', { textContent: say, onclick: act })
$('views').append(...[...HOURS, ...YEAR].map(([say, step]) => button(say, () => go(step))), button('whole land', () => go('all')), button('home', () => go('camp:0:120')), button('phone', () => size(390, 844)), button('fill', () => size()))
$('kinds').append(...Object.values(KINDS).map((k) => { const b = button(k, () => { b.classList.toggle('on', !off.has(k)); off.has(k) ? off.delete(k) : off.add(k); b.classList.toggle('on', !off.has(k)); view?.redraw() }); b.className = 'on'; b.title = 'Draw it or leave it out'; return b }))

function slider(k) {
    const low = k.low ?? 0, high = k.high ?? Math.max(1, Math.abs(k.value) * 2), value = moved.get(k.name) ?? k.value, step = (high - low) / 400
    const word = make('input', { type: 'number', value: +value.toPrecision(4), step }), bar = make('input', { type: 'range', min: low, max: high, step, value })
    const line = make('label', { className: `knob${moved.has(k.name) ? ' moved' : ''}` }, make('span', { textContent: k.says || k.label || k.name, title: `${k.name}, ${k.file}:${k.line + 1}` }), word, bar)
    const to = (v) => { set(k.name, v, false); word.value = +v.toPrecision(4); bar.value = v; line.classList.add('moved') }
    bar.oninput = () => to(+bar.value); word.onchange = () => to(+word.value)
    return line
}
/** Three amounts of light as a colour and how strong it is. */
function light(three, say) {
    const now = three.map((k) => moved.get(k.name) ?? k.value), top = Math.max(...now, 0.001)
    const hex = `#${now.map((v) => Math.round(255 * (v / top) ** (1 / 2.2)).toString(16).padStart(2, '0')).join('')}`
    const colour = make('input', { type: 'color', value: hex }), bar = make('input', { type: 'range', min: 0, max: 2.5, step: 0.005, value: top })
    const to = () => { const c = [1, 3, 5].map((i) => (parseInt(colour.value.slice(i, i + 2), 16) / 255) ** 2.2), m = Math.max(...c, 0.001); three.forEach((k, i) => set(k.name, c[i] / m * +bar.value, false)); line.classList.add('moved') }
    colour.oninput = bar.oninput = to
    const line = make('label', { className: 'knob' }, make('span', { textContent: say }), make('i'), colour, bar)
    colour.style.gridColumn = '1 / 3'
    return line
}
let open = 720
const clock = (m) => `${String(Math.floor(m / 60)).padStart(2, '0')}:${String(Math.round(m % 60)).padStart(2, '0')}`
function draw() {
    const out = [], groups = new Map()
    if (known.wrong) $('wrong').textContent = known.wrong
    for (const t of known.tables) {
        const ks = named(t)
        out.push(make('h2', { textContent: t.about }))
        if (!ks[0].field) { out.push(...ks.map(slider)); continue }
        const rows = [...new Set(ks.map((k) => k.row))]
        if (!rows.includes(open)) open = rows[0]
        out.push(make('div', { className: 'row' }, ...rows.map((r) => { const b = button(clock(r), () => { open = r; go(`hour:${r}`); draw() }); if (r === open) b.className = 'on'; return b })))
        const here = ks.filter((k) => k.row === open && k.field !== ks[0].field)
        for (const field of new Set(here.map((k) => k.field))) {
            const of = here.filter((k) => k.field === field)
            if (of.length >= 3) out.push(light(of.slice(0, 3), field))
            for (const k of of.length >= 3 ? of.slice(3) : of) out.push(slider({ ...k, label: { 'sun.3': 'how high it stands', 'haze.3': 'how much of it' }[`${field}.${k.part}`] ?? field }))
        }
    }
    for (const k of known.shaders) { const f = k.file.replace(/^scene\/|\.part\.wgsl$|\.wgsl$/g, ''); if (!groups.has(f)) groups.set(f, []); groups.get(f).push(k) }
    for (const [f, ks] of groups) out.push(make('h2', { textContent: { sky: 'The eye', surface: 'Land and water', sprites: 'Trees and houses', clouds: 'Clouds', figures: 'People' }[f] ?? f }), ...ks.map(slider))
    $('knobs').replaceChildren(...out)
    const n = moved.size
    $('save').replaceChildren(...(n ? [button(`Write ${n} number${n > 1 ? 's' : ''} into the source`, keep), button('Forget them', forget)] : []))
}

let run = null
const events = new EventSource('/studio/events')
events.onmessage = async ({ data }) => {
    const [kind, what] = JSON.parse(data)
    if (kind === 'run') { if ((run ??= what) !== what) location.reload() }
    if (kind === 'page') location.reload()
    if (kind === 'wrong') $('wrong').textContent = what
    if (kind === 'shaders') {
        codes = what.codes; known.shaders = what.knobs.shaders
        const doors = view?.renderer.doors
        if (doors) for (const [id, name] of [...doors.names]) if (codes[name]) doors.compile(id, codes[name])
        view?.redraw()
        draw()
    }
    if (kind === 'ask') {
        await fresh()
        try { const said = await new (Object.getPrototypeOf(async () => {}).constructor)(...Object.keys(words), /\breturn\b|;/.test(what.code) ? what.code : `return (${what.code})`)(...Object.values(words)); await post(`answer?id=${what.id}`, typeof said === 'string' ? said : JSON.stringify(said) ?? 'done') } catch (e) { await post(`answer?wrong&id=${what.id}`, `${e.message}`) }
    }
}

// ---- The words of `ask.mjs`.

/** Steps for the game, as in its address: `go('hour:dusk')`. */
function go(steps) { if (!win?.blood) return; win.history.pushState(null, '', `?do=${steps}`); win.dispatchEvent(new win.PopStateEvent('popstate')) }
/** The game's size in points, `k` pixels to each: none fills the page. */
function size(w, h, k) {
    frame.style.cssText = w ? `width:${w}px;height:${h}px;flex:none` : ''
    if (k) win.Object.defineProperty(win, 'devicePixelRatio', { get: () => k, configurable: true })
    view.measure()
}
/** Moves a number of the source in the running game. */
function set(name, value, redraw = true) { if (!all().some((k) => k.name === name)) throw new Error(`No number is called ${name}`); moved.set(name, value); apply(name, value); view?.redraw(); if (redraw) draw(); else if (!$('save').children.length) draw() }
function forget() { for (const name of [...moved.keys()]) apply(name, all().find((k) => k.name === name).value); moved.clear(); view?.redraw(); draw() }
/** Writes what was moved into the source. */
async function keep() {
    const by = all(), changes = [...moved].map(([name, value]) => { const k = by.find((x) => x.name === name); return { file: k.file, line: k.line, nth: k.nth, was: k.value, value } })
    const r = await post('write', JSON.stringify(changes))
    if (!r.ok) { $('wrong').textContent = await r.text(); return $('wrong').textContent }
    Object.assign(known, await r.json()); moved.clear(); draw()
    return `${changes.length} written`
}
async function picture() { view.redraw(); return createImageBitmap(view.canvas) }
async function send(canvas, name) { const b = await new Promise((r) => canvas.toBlob(r, 'image/jpeg', 0.92)); await post(`picture?name=${name}.jpg`, b); return `${name}.jpg` }
/** What is on the screen, or a part of it in points, `k` times as large. */
async function shot(name = 'now', x = 0, y = 0, w = view.width, h = view.height, k = 1) {
    const i = await picture(), s = i.width / view.width, c = make('canvas', { width: w * k, height: h * k })
    c.getContext('2d').drawImage(i, x * s, y * s, w * s, h * s, 0, 0, c.width, c.height)
    return send(c, name)
}
/** Several views in one picture: `[[what it is, steps], …]`, `cols` beside one another, each `wide` across. */
async function sheet(name, views, cols = 2, wide = 900, wait = 1500) {
    const high = Math.round(wide * view.height / view.width), c = make('canvas', { width: cols * wide, height: Math.ceil(views.length / cols) * high }), p = c.getContext('2d')
    p.font = '600 20px system-ui'
    for (const [n, [say, ...steps]] of views.entries()) {
        for (const s of steps) { go(s); await z(steps.length > 1 ? 250 : 0) }
        await z(wait)
        const x = n % cols * wide, y = Math.floor(n / cols) * high
        p.drawImage(await picture(), x, y, wide, high)
        p.fillStyle = '#000a'; p.fillRect(x, y, p.measureText(say).width + 20, 30); p.fillStyle = '#fff'; p.fillText(say, x + 10, y + 22)
    }
    return send(c, name)
}
/** Waits until the file that was just saved is on the screen, and says in how many milliseconds. */
async function built(most = 20000) { const began = performance.now(), was = view?.code; while (performance.now() - began < most) { await z(20); if (view && view.code && view.code !== was) { await fresh(); return Math.round(performance.now() - began) } } return 'nothing new came' }
/** What the game's own code takes for each of `steps`, in ms: the quickest of `n` times, and the middle one. */
async function took(n, ...steps) {
    const out = {}, was = view.timed
    for (const s of steps) {
        const all = []
        for (let i = 0; i < n; i++) {
            let worst = 0
            view.timed = (ms, drawing) => { worst = Math.max(worst, ms - drawing) }
            go(typeof s === 'function' ? s(i) : s); view.tock(); view.tock()
            all.push(worst)
            await turn()
        }
        all.sort((a, b) => a - b)
        out[typeof s === 'function' ? s(0) : s] = [+all[0].toFixed(1), +all[n >> 1].toFixed(1)]
    }
    view.timed = was
    return out
}
/** Frame times over `ms`, from nothing. */
async function speed(ms = 2000) { gauge.clear(); await z(ms); return gauge.read() }
/**
 * What each kind of drawing costs, by leaving it out, in ms of a frame that is waited for. Each way is drawn `n` times in
 * turn with the others and its quickest counts: whatever else the computer does only ever makes one slower.
 */
async function cost(n = 14) {
    const gl = view.renderer.gl, one = new Uint8Array(4), was = new Set(off), best = {}
    const wait = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, one)
    gauge.quiet = true
    for (let i = 0; i < n; i++) {
        for (const without of ['', ...Object.values(KINDS), 'all']) {
            off.clear()
            for (const k of Object.values(KINDS)) if (without === k || without === 'all') off.add(k)
            wait(); const a = performance.now(); view.redraw(); wait()
            best[without] = Math.min(best[without] ?? 1e9, performance.now() - a)
        }
        await turn()
    }
    off.clear(); for (const k of was) off.add(k)
    gauge.quiet = false
    const out = { whole: +best[''].toFixed(1), rest: +best.all.toFixed(1), pixels: `${view.canvas.width}x${view.canvas.height}` }
    for (const k of Object.values(KINDS)) out[k] = +(best[''] - best[k]).toFixed(1)
    return out
}
/** Where the time goes while `act` runs: each function's own milliseconds and those of what it called, the most first. */
async function profile(act, top = 25) {
    const p = new win.Profiler({ sampleInterval: 1, maxBufferSize: 200000 })
    await act()
    const { frames, stacks, samples } = await p.stop(), own = new Map(), all = new Map(), name = (i) => (frames[i].name || '(no name)').replace(/^blood\$/, '').replace(/\$[0-9a-f]{32}$/, '').replace(/^[\w.]+?_(?=[a-z]+\.)/, '').replace(/_[0-9a-f]{20,}$/, '')
    samples.forEach((s, i) => {
        if (s.stackId === undefined) return
        const ms = Math.min((samples[i + 1]?.timestamp ?? s.timestamp) - s.timestamp, 50), seen = new Set()
        let at = stacks[s.stackId]
        own.set(name(at.frameId), (own.get(name(at.frameId)) ?? 0) + ms)
        for (; at; at = stacks[at.parentId]) { const n = name(at.frameId); if (!seen.has(n)) { seen.add(n); all.set(n, (all.get(n) ?? 0) + ms) } }
    })
    const list = (m) => [...m].sort((a, b) => b[1] - a[1]).slice(0, top).map(([n, ms]) => `${Math.round(ms)} ${n}`)
    return { own: list(own), all: list(all) }
}
/** Goes `n` frames on with the game's clock moved by hand, a sixtieth of a second each, however long they take here. */
let hand = 0
function step(n = 1) { for (let i = 0; i < n; i++) { hand = Math.max(hand + 1000 / 60, performance.now() - 200); view.shows = hand; view.tock() } view.shows = 0 }
/**
 * The longest frames of ways the eye takes, in ms of the game's own code with their numbers after the start: `ways` are
 * gone through `n` times by hand, and of each frame its quickest round counts, since a busy computer (or one that holds
 * back a page nobody looks at, for a third of a second at a time) only ever makes one slower.
 */
async function ride(n, ways, frames = 70) {
    const was = view.timed, best = {}
    for (let i = 0; i < n; i++) for (const w of ways) {
        const all = best[w] ??= []
        let ms = 0
        view.timed = (t, drawing) => { ms += t - drawing }
        go(w)
        for (let k = 0; k < frames; k++) { step(); all[k] = Math.min(all[k] ?? 1e9, ms); ms = 0; if (k % 10 === 9) await turn() }
    }
    view.timed = was
    return Object.fromEntries(Object.entries(best).map(([w, all]) => [w, all.map((ms, k) => [+ms.toFixed(1), k]).sort((a, b) => b[0] - a[0]).slice(0, 5).map(([ms, k]) => `${ms}@${k}`).join(' ') + `  all ${Math.round(all.reduce((a, b) => a + b, 0))}`]))
}
/** One view with numbers set in several ways, side by side: `tries` are `{ NAME: value }`, and all go back afterwards. */
async function tries(name, ways, cols = 2, wide = 900, wait = 1200) {
    const high = Math.round(wide * view.height / view.width), c = make('canvas', { width: cols * wide, height: Math.ceil(ways.length / cols) * high }), p = c.getContext('2d')
    p.font = '600 18px system-ui'
    for (const [n, way] of ways.entries()) {
        for (const [k, v] of Object.entries(way)) set(k, v, false)
        await z(wait)
        const x = n % cols * wide, y = Math.floor(n / cols) * high, say = `${n}  ${Object.entries(way).map(([k, v]) => `${k}=${v}`).join('  ')}`
        p.drawImage(await picture(), x, y, wide, high)
        p.fillStyle = '#000a'; p.fillRect(x, y, p.measureText(say).width + 20, 28); p.fillStyle = '#fff'; p.fillText(say, x + 10, y + 20)
        for (const k of Object.keys(way)) { apply(k, all().find((q) => q.name === k).value); moved.delete(k) }
    }
    view.redraw(); draw()
    return send(c, name)
}
const words = { tries, profile, ride, step, took, go, size, set, forget, keep, shot, sheet, built, speed, cost, z, HOURS, YEAR, hitches, gauge, moved, places, reach, off, state: () => ({ known, view, win }), reload: () => { frame.contentWindow.location.reload() } }
Object.assign(globalThis, words)
draw()
