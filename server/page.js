// In the page, before the game: fetches the one world from `keep.mjs`, puts it where the game looks for what it saved
// (IndexedDB, as Blood's web host keeps it), starts the game, and from then on sends what it saves back.
const EVERY = 4000
const bundle = JSON.parse(document.getElementById('config').textContent).bundle
const name = `blood:${bundle}:state`, old = `blood:${bundle}`, word = `blood:${bundle}:last`, mark = 'keep:mark'

const some = () => crypto.randomUUID?.() ?? Array.from(crypto.getRandomValues(new Uint8Array(12)), (b) => b.toString(16).padStart(2, '0')).join('')
const read = (key) => { try { return localStorage.getItem(key) } catch { return null } }
const write = (key, value) => { try { value === null ? localStorage.removeItem(key) : localStorage.setItem(key, value) } catch { /* Refused. */ } }
let device = read('keep:device')
if (!device) { device = some(); write('keep:device', device) }
const me = `${device}.${some()}`

const open = () => new Promise((done, fail) => {
    const r = indexedDB.open(name, 1)
    r.onupgradeneeded = () => r.result.createObjectStore('state')
    r.onsuccess = () => { r.result.onversionchange = () => r.result.close(); done(r.result) }
    r.onerror = r.onblocked = () => fail(r.error)
})
const get = async (key) => {
    const db = await open()
    try { return await new Promise((done, fail) => { const r = db.transaction('state').objectStore('state').get(key); r.onsuccess = () => done(r.result); r.onerror = () => fail(r.error) }) } finally { db.close() }
}
const put = async (data, at) => {
    const db = await open()
    try {
        await new Promise((done, fail) => {
            const t = db.transaction('state', 'readwrite'), s = t.objectStore('state')
            s.put(data, 'data'); s.put(at, 'at')
            t.oncomplete = done; t.onabort = () => fail(t.error)
        })
    } finally { db.close() }
}
const pack = async (data) => typeof CompressionStream === 'undefined' ? null : new Uint8Array(await new Response(new Blob([data]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer())

/** A plain notice in place of the game. */
const say = (title, line, key) => {
    document.body.innerHTML = '<div style="position:fixed;inset:0;display:grid;place-content:center;gap:14px;padding:24px;text-align:center;background:#0e0b0e;color:#e9e2d2;font:18px Grenze,serif"><b style="font:30px \'Grenze Gotisch\',serif;color:#d9b365"></b><span></span><button style="justify-self:center;min-height:48px;padding:0 26px;border:1px solid #8a6a32;border-radius:4px;background:#6d1518;color:#f3ead6;font:20px Grenze,serif"></button></div>'
    document.querySelector('b').textContent = title
    document.querySelector('span').textContent = line
    const b = document.querySelector('button')
    b.textContent = key
    b.onclick = () => location.reload()
}

let sent = 0, rev = 0, busy = false, over = false
/** What the game has saved since, up to the server. */
const push = async (last) => {
    if (busy || over) return
    busy = true
    try {
        const at = await get('at') ?? 0
        if (at <= sent) return
        const data = await get('data')
        const small = await pack(data)
        const body = small ?? data
        const answer = await fetch(`./world?by=${me}`, { method: 'PUT', body, keepalive: last && body.length < 60_000, headers: { 'x-keep': '1', 'x-packed': small ? '1' : '0' } })
        if (answer.status === 409) {
            // Whoever took over has the world: what is here is let go of, and the game stops.
            over = true
            sessionStorage.setItem('keep:away', '1')
            location.reload()
        } else if (answer.ok) { sent = at; rev = +await answer.text(); write(mark, JSON.stringify({ rev, at })) }
    } catch { /* The server is away: the game goes on, and it is sent when it is back. */ } finally { busy = false }
}

const begin = async () => {
    if (sessionStorage.getItem('keep:away')) {
        sessionStorage.removeItem('keep:away')
        say('Your realm goes on elsewhere', 'It was opened on another device.', 'Go on here')
        return
    }
    let answer
    try { answer = await fetch(`./world?by=${me}`) } catch { answer = null }
    if (!answer || answer.status >= 400) {
        // Nothing is played on a world that cannot be kept.
        say('The realm cannot be reached', 'The computer that keeps it is asleep or away.', 'Try again')
        return
    }
    rev = +answer.headers.get('x-rev')
    const mine = (answer.headers.get('x-before') ?? '').split('.')[0] === device
    const was = JSON.parse(read(mark) ?? '{"rev":-1,"at":0}')
    const at = Math.max(await get('at').catch(() => 0) ?? 0, parseInt(read(word), 10) || 0)
    // This device played last, and what it saved at the very end did not get there any more: that is the newest.
    const newer = answer.status === 200 && mine && was.rev === rev && at > was.at
    if (answer.status === 200 && !newer) {
        const data = new Uint8Array(await answer.arrayBuffer()), then = Date.now()
        write(old, null); write(word, null)
        await put(data, then)
        sent = then
        write(mark, JSON.stringify({ rev, at: then }))
    }
    await import(globalThis.game)
    setInterval(() => push(false), EVERY)
    addEventListener('visibilitychange', () => { if (document.hidden) setTimeout(() => push(true), 60) })
    addEventListener('pagehide', () => push(true))
}
begin()
