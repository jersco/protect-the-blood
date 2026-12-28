// The forge's page: a wall of adaptions of one building, or of one kind of person, all shown as the game draws them.
// Click one to choose it, move a slider or change a piece and it is made anew at once, roll for others, keep the good ones.
import { CLASSES, SLIDERS, classOf, dice, near, roll, place } from './adapt.mjs'
import { readRaw } from './bake.mjs'
import { lightAt, readHours } from './light.mjs'
import { DYES, DYE_COLOURS, PIECES, ROLES, bitsOf, chest, dress, dressLike, said, toggle } from './people.mjs'
import { REACH, STUFFS, reshaped } from './pieces.mjs'
import { Wall, personRecord, solidRecord } from './view.mjs'

const $ = (id) => document.getElementById(id)
const make = (kind, more = {}, ...inside) => { const e = Object.assign(document.createElement(kind), more); e.append(...inside); return e }
const button = (says, act, on = false, title = '') => make('button', { textContent: says, onclick: act, className: on ? 'on' : '', title })
const facts = await (await fetch('/studio/forge/facts')).json(), hours = readHours(facts.light), wall = new Wall($('wall')), sheet = facts.sheet
const asset = async (name) => new Uint8Array(await (await fetch(`/studio/forge/asset?name=${name}`)).arrayBuffer())
wall.shader('solids', facts.codes.solids); wall.shader('folk', facts.codes.folk)
await Promise.all([wall.stuffs('solids', '/studio/forge/asset?name=solids.webp', sheet.across, sheet.down), wall.ground('/studio/forge/asset?name=ground.webp')])

const HANDS = Math.min(6, Math.max(2, (navigator.hardwareConcurrency ?? 8) >> 1)), SIZES = { 6: [3, 2], 12: [4, 3], 24: [6, 4] }
const now = { tab: 'buildings', of: 'house.2.0', role: 'knight', size: 12, chosen: 0, town: 1, wild: 0.55, minute: 720, snow: 0, going: false, piece: '' }
/** What is on the wall: `{ what: a recipe or an outfit, shape, made }` each. */
let dirty = true, cells = [], kept = facts.kept, seed = Math.floor(Math.random() * 1e6)

// ---- Making shapes, beside the page.

const hands = Array.from({ length: HANDS }, () => { const w = new Worker('/studio/forge/worker.mjs', { type: 'module' }); w.postMessage({ facts: { dense: facts.dense, names: sheet.names, budgets: facts.things } }); w.busy = false; w.onmessage = ({ data }) => came(w, data); return w })
let waiting = [], count = 0, idle = [], began = 0
const doing = new Map()
function came(hand, { id, made, wrong }) {
    const { cell, draft, version } = doing.get(id)
    doing.delete(id); hand.busy = false
    if (wrong) $('wrong').textContent = wrong
    else if (cell.version === version) {
        wall.drop(cell.shape)
        cell.shape = wall.shape(made.near.v, made.near.i); cell.made = made; dirty = true
        if (draft) ask(cell, false)
    }
    next()
}
/** Asks for the shape of a cell; what was asked for it before and is not begun is forgotten. */
function ask(cell, draft = true) {
    waiting = waiting.filter((j) => j.cell !== cell)
    waiting.push({ cell, draft, version: (cell.version = draft ? (cell.version ?? 0) + 1 : cell.version) })
    next()
}
function next() {
    // Drafts of all come before the finished shape of any.
    for (const hand of hands) {
        if (hand.busy || !waiting.length) continue
        const at = Math.max(waiting.findIndex((j) => j.draft), 0), [job] = waiting.splice(at, 1), id = ++count
        hand.busy = true; doing.set(id, job)
        hand.postMessage({ id, recipe: job.cell.what, draft: job.draft, kit: facts.kit })
    }
    if (!waiting.length && !doing.size) { $('says').textContent = began ? `${cells.length} in ${((performance.now() - began) / 1000).toFixed(1)} s` : ''; began = 0; for (const f of idle.splice(0)) f() }
}
/** When all shapes on the wall are finished. */
const done = () => new Promise((r) => { idle.push(r); next() })

const raws = new Map()
const raw = async (name) => { if (!raws.has(name)) raws.set(name, readRaw(await (await fetch(`/studio/forge/raw?name=${name}`)).arrayBuffer())); return raws.get(name) }
const kit = Object.fromEntries(Object.entries(facts.kit).map(([k, [where]]) => [k, { where }]))
/** The chests: as they were made, and as they are seen with the pieces that have another shape now. */
const folk = {}, bodies = {}, shaped = structuredClone(facts.kept.pieces)
const body = async (name) => new Uint8Array(await (await fetch(`/studio/forge/body?name=${name}`)).arrayBuffer())
const wear = (f) => { wall.drop(folk[f]); folk[f] = wall.shape(reshaped(bodies[f].v, f, shaped[f]), bodies[f].i); dirty = true }
const chests = Promise.all(['worker', 'fighter', 'heavy', 'mage', 'horse'].map(async (f) => { const [v, i] = await Promise.all([body(`${f}.0.v`), asset(`folk/${f}.0.i`)]); bodies[f] = { v, i: i.subarray(12) }; wear(f) }))

// ---- What is on the wall.

function put(list) {
    for (const c of cells) if (c.shape && now.tab === 'buildings') wall.drop(c.shape)
    cells = list.map((what) => ({ what })); now.chosen = 0; began = performance.now(); waiting = []
    if (now.tab === 'buildings') cells.forEach((c) => ask(c)); else next()
    dirty = true; panel(); marks()
}
/** The game's own first, then as many others as there is room for. */
async function again() {
    const many = now.size
    if (now.tab === 'buildings') { const r = await raw(now.of); put([{ of: now.of, parts: [], stuffs: {} }, ...Array.from({ length: many - 1 }, () => roll(r, kit, ++seed, now.wild))]) }
    else put(Array.from({ length: many }, () => dress(dice(++seed), now.role)))
}
/** The chosen one, and others like it. */
async function like() {
    const own = cells[now.chosen].what, { id, name, ...from } = own
    if (now.tab === 'buildings') { const r = await raw(now.of); put([own, ...Array.from({ length: now.size - 1 }, () => near(r, kit, from, ++seed, now.wild))]) }
    else put([own, ...Array.from({ length: now.size - 1 }, () => dressLike(dice(++seed), from))])
}
/** Changes the chosen one. */
function change(what, quiet = false) {
    const cell = cells[now.chosen]
    cell.what = { ...cell.what, ...what }; dirty = true
    if (now.tab === 'buildings') ask(cell)
    if (!quiet) panel()
}
async function send(path, what) {
    const r = await fetch(`/studio/forge/${path}`, { method: 'POST', headers: { 'x-studio': '1' }, body: JSON.stringify(what) }), said = await r.text()
    $('wrong').textContent = r.ok ? '' : said
    if (r.ok) { kept = JSON.parse(said); list() }
    return r.ok
}
async function keep() {
    const began = performance.now(), cell = cells[now.chosen], before = new Set(kept[now.tab].map((x) => x.id))
    if (await send('keep', { kind: now.tab, what: cell.what })) { cell.what.id ??= kept[now.tab].find((x) => !before.has(x.id))?.id; $('says').textContent = `Kept in ${((performance.now() - began) / 1000).toFixed(1)} s: the game has it as soon as it is built`; marks(); return true }
}

// ---- The page about the wall.

const nice = (of) => { const [name, age, n] = of.split('.'); return `${said(name)} ${'I'.repeat(+age)}${n ? ` ${'abcd'[n]}` : ''}` }
function list() {
    $('tabs').replaceChildren(...[['buildings', 'Buildings'], ['outfits', 'People']].map(([k, says]) => button(says, () => { now.tab = k; cells = []; list(); again() }, now.tab === k)))
    $('sizes').replaceChildren(...Object.keys(SIZES).map((n) => button(n, () => { now.size = +n; list(); again() }, now.size === +n)))
    $('towns').replaceChildren(...facts.towns.map((c, i) => { const b = button('', () => { now.town = i; dirty = true; list() }, now.town === i); b.className += ' swatch'; b.style.background = `rgb(${c.map((x) => x * 255)})`; return b }))
    $('list').replaceChildren(...(now.tab === 'buildings'
        ? Object.keys(facts.things).filter((n) => /^(hall|house|barracks|stable|camp|quarry|store|tower|smelter|smithy|orchard|piggery|bakery|granary|market|armoury|sanctum)\./.test(n)).sort().map((n) => button(nice(n), () => { now.of = n; list(); again() }, now.of === n))
        : Object.entries(ROLES).map(([k, r]) => button(r.name, () => { now.role = k; list(); again() }, now.role === k))))
    $('kept').replaceChildren(...kept[now.tab].map((x) => make('div', { className: 'row' }, button(`${x.of ? nice(x.of) : ROLES[x.role].name} · ${x.id}`, () => { if (x.of) now.of = x.of; else now.role = x.role; list(); put([x]); }), button('Take out', () => send('forget', { kind: now.tab, id: x.id })))))
    if (!kept[now.tab].length) $('kept').append(make('div', { className: 'dim', textContent: 'Nothing yet.' }))
}
function marks() {
    const [across, down] = cells.length < 2 ? [1, 1] : SIZES[now.size]
    wall.across = across; wall.down = down
    $('marks').style.gridTemplate = `repeat(${down}, 1fr) / repeat(${across}, 1fr)`
    $('marks').replaceChildren(...cells.map((c, i) => make('div', { className: i === now.chosen ? 'on' : '', textContent: c.what.id ? `kept · ${c.what.id}` : now.tab === 'buildings' && i === 0 && !c.what.seed ? 'as it is' : i + 1 })))
}
/** Whether it reaches farther than what it is made of, by more than a step. */
const tooWide = (cell) => cell.made && cells[0].made && cells[0].what.parts?.length === 0 && cell.made.wide > cells[0].made.wide + 0.12
function knob([low, high, none, says], value, act, step = (high - low) / 100) {
    const shown = make('output', { value: +value.toFixed(2) }), e = make('label', { className: `knob${value === none ? '' : ' moved'}` }, make('span', { textContent: says }), shown)
    const bar = make('input', { type: 'range', min: low, max: high, step }); bar.value = value
    bar.oninput = () => { shown.value = +(+bar.value).toFixed(2); e.classList.toggle('moved', +bar.value !== none); act(+bar.value) }
    bar.ondblclick = () => { bar.value = none; bar.oninput() }
    e.append(bar)
    return e
}
const swatch = (stuff, on, act) => { const i = sheet.names.indexOf(stuff), b = button('', act, on, said(stuff)); b.className += ' swatch'; b.style.backgroundImage = 'url(/studio/forge/asset?name=solids.webp)'; b.style.backgroundPosition = `${(i % sheet.across) / (sheet.across - 1) * 100}% ${Math.floor(i / sheet.across) / (sheet.down - 1) * 100}%`; return b }
async function panel() {
    const cell = cells[now.chosen]
    if (!cell) return $('panel').replaceChildren()
    const what = cell.what, out = [], title = (says) => out.push(make('h2', { textContent: says }))
    if (now.tab === 'buildings') {
        const model = await raw(what.of), parts = what.parts ?? []
        title('Shape')
        for (const [key, slider] of Object.entries(SLIDERS)) out.push(knob(slider, what[key] ?? slider[2], (x) => change({ [key]: x }, true)))
        out.push(make('div', { className: 'row' }, button('Mirrored', () => change({ mirror: !what.mirror }), what.mirror), button('Turned', () => change({ turn: ((what.turn ?? 0) + 1) % 4 }), !!what.turn), button('Nothing changed', () => change({ ...Object.fromEntries(Object.keys(SLIDERS).map((k) => [k, undefined])), mirror: false, turn: 0, stuffs: {}, parts: [] }))))
        title('Made of')
        for (const stuff of model.stuffs.filter(classOf)) out.push(make('div', { className: 'dim', textContent: said(stuff) }), make('div', { className: 'row' }, ...CLASSES[classOf(stuff)].map((to) => swatch(to, (what.stuffs?.[stuff] ?? stuff) === to, () => change({ stuffs: { ...what.stuffs, [stuff]: to === stuff ? undefined : to } })))))
        title('Pieces')
        parts.forEach((p, i) => {
            const set = (more) => change({ parts: cells[now.chosen].what.parts.map((q, k) => (k === i ? { ...q, ...more } : q)) }, true), box = make('div', { className: 'part' }, make('div', { className: 'row' }, make('span', { className: 'grow', textContent: facts.kit[p.what]?.[1] ?? 'Wing' }), button('Remove', () => change({ parts: parts.filter((_, k) => k !== i) }))))
            if (p.at) box.append(knob([-1.4, 1.4, 0, 'Across'], p.at[0], (x) => { p.at = [x, p.at[1]]; set({ at: p.at }) }), knob([-1.4, 1.4, 0, 'Deep'], p.at[1], (x) => { p.at = [p.at[0], x]; set({ at: p.at }) }))
            else box.append(make('div', { className: 'row' }, ...['Front', 'Right', 'Back', 'Left'].map((s, k) => button(s, () => { set({ side: k }); panel() }, p.side === k))))
            if ('u' in p) box.append(knob([-1.2, 1.2, 0, 'Along the wall'], p.u, (x) => set({ u: x })))
            if ('y' in p) box.append(knob([0.1, 2, 0.5, 'Height'], p.y, (x) => set({ y: x })))
            box.append(knob([0.4, 2, 1, 'Size'], p.size ?? 1, (x) => set({ size: x })), knob([-180, 180, 0, 'Turned'], p.turn ?? 0, (x) => set({ turn: x }), 1))
            out.push(box)
        })
        out.push(make('div', { className: 'row' }, ...Object.entries({ wing: ['wing', 'Wing'], ...facts.kit }).map(([k, [, says]]) => button(`+ ${says}`, () => change({ parts: [...parts, place(dice(++seed), model, kit, k)] })))))
        if (cell.made) out.push(make('div', { className: 'dim', textContent: `${cell.made.near.triangles} triangles in ${Math.round(cell.made.ms)} ms.${tooWide(cell) ? ' It stands over the edge of its lot.' : ''}` }))
    } else {
        const { always, of } = ROLES[what.role]
        const again = (more) => change(typeof more === 'function' ? more(what) : more)
        for (const [name, pieces] of chest(what.role)) { title(name); out.push(make('div', { className: 'row' }, ...pieces.filter((p) => !always.includes(p)).map((p) => button(said(p), () => again((o) => toggle(o, p)), what.wears.includes(p))))) }
        for (const [key, says] of [['main', 'Cloth'], ['other', 'Second cloth']]) { title(says); out.push(make('div', { className: 'row' }, ...DYES.map((d, i) => { const b = button('', () => again({ [key]: i }), what[key] === i, d); b.className += ' swatch'; b.style.background = i ? DYE_COLOURS[i] : `rgb(${facts.towns[now.town].map((x) => x * 255)})`; return b }))) }
        title('Build')
        out.push(knob([0, 99, 50, 'How broad'], what.broad, (x) => change({ broad: Math.round(x) }, true), 1), knob([0, 100, 25, 'How many in a hundred wear it'], what.often, (x) => change({ often: Math.round(x) }, true), 1))
        out.push(make('div', { className: 'row' }, button('Going', () => { now.going = !now.going; dirty = true; panel() }, now.going)))
        title('Shape of one piece')
        if (!what.wears.includes(now.piece)) now.piece = what.wears.find((p) => !always.includes(p)) ?? what.wears[0]
        const own = (shaped[of] ??= {})[now.piece] ?? {}, saved = facts.kept.pieces[of]?.[now.piece] ?? {}
        const set = (more) => { shaped[of][now.piece] = { ...shaped[of][now.piece], ...more }; wear(of) }
        out.push(make('div', { className: 'row' }, ...what.wears.map((p) => button(said(p), () => { now.piece = p; panel() }, now.piece === p))))
        for (const [key, reach] of Object.entries(REACH)) out.push(knob(reach, own[key] ?? reach[2], (x) => set({ [key]: x }), (reach[1] - reach[0]) / 200))
        out.push(make('div', { className: 'row' }, ...STUFFS.map((s, i) => button(s, () => { set({ stuff: own.stuff === i ? undefined : i }); panel() }, own.stuff === i))))
        const store = async (shape) => { if (await send('reshape', { chest: of, piece: now.piece, shape })) { facts.kept = kept; shaped[of] = structuredClone(kept.pieces[of] ?? {}); wear(of); panel() } }
        out.push(make('div', { className: 'row' }, button('Keep this shape for all who wear it', () => store(shaped[of][now.piece])), button('As it was', () => (Object.keys(saved).length ? store(null) : (delete shaped[of][now.piece], wear(of), panel())))))
    }
    $('panel').replaceChildren(...out)
}

// ---- Painting it.

let turned = 0
const white = [1, 1, 1]
function draws(cell) {
    const town = facts.towns[now.town]
    if (now.tab === 'buildings') return cell.shape ? { draws: [{ shader: 'solids', records: solidRecord(town), shape: cell.shape, texture: 'solids' }], high: cell.made.high, wide: cell.made.wide, foot: cell.made.wide } : { draws: [], high: 1, wide: 1, foot: 0 }
    const { of, kinds, horse } = ROLES[cell.what.role], kind = kinds[now.going ? 1 : 0], tall = 19 * 1.4, facing = 0.13 + turned / (2 * Math.PI)
    const base = { kind, facing, beat: now.going ? performance.now() / 1000 * (horse ? 1.1 : 0.85) : of === 'worker' ? 0.62 : 0.2, seed: 7, tint: town, tall }
    const own = { shader: 'folk', records: personRecord({ ...base, dress: { ...cell.what, wears: bitsOf(of, cell.what.wears) } }), shape: folk[of] }, under = { shader: 'folk', records: personRecord({ ...base, dress: { wears: cell.what.role === 'knight' ? 7 : 10, main: 0, other: 0, broad: 50 } }), shape: folk.horse }
    return { draws: (horse ? [under, own] : [own]).filter((d) => d.shape), high: horse ? 1.35 : 1, wide: horse ? 0.5 : 0.3, foot: horse ? 0.5 : 0.26, pad: 5 }
}
function paint() {
    if (dirty || now.tab === 'outfits' && now.going || wall.canvas.width !== Math.round(wall.canvas.clientWidth * Math.min(devicePixelRatio, 2))) {
        dirty = false
        wall.cells = cells.map((c, i) => ({ ...draws(c), chosen: i === now.chosen && cells.length > 1 }))
        wall.turn = now.tab === 'buildings' ? turned : 0; wall.time = performance.now() / 1000
        wall.paint(lightAt(hours, now.minute, { snow: now.snow, stuffs: sheet.names.length - 3 }), { layer: 0 })
    }
}
const beat = () => { paint(); requestAnimationFrame(beat) }

// ---- Hands on it.

let held = null
wall.canvas.onpointerdown = (e) => { held = { x: e.clientX, turned, moved: false }; wall.canvas.setPointerCapture(e.pointerId) }
wall.canvas.onpointermove = (e) => { if (!held) return; const d = e.clientX - held.x; if (Math.abs(d) > 4) held.moved = true; if (held.moved) { turned = held.turned + d * 0.008 * (now.tab === 'buildings' ? 1 : -1); dirty = true } }
wall.canvas.onpointerup = (e) => { if (held && !held.moved) { const k = wall.at(e.offsetX, e.offsetY); if (cells[k]) choose(k) } held = null }
const choose = (k) => { now.chosen = k; dirty = true; marks(); panel() }
$('roll').onclick = again; $('like').onclick = like; $('keep').onclick = keep
for (const [id, key] of [['wild', 'wild'], ['hour', 'minute'], ['snow', 'snow']]) $(id).oninput = () => { now[key] = +$(id).value; dirty = true }
onkeydown = (e) => { if (e.metaKey || e.ctrlKey) return; if (e.key === 'r') again(); else if (e.key === 'm') like(); else if (e.key === 'k') keep(); else if (cells[+e.key - 1]) choose(+e.key - 1) }

// What is saved elsewhere is seen here.
new EventSource('/studio/events').onmessage = ({ data }) => {
    const [kind, what] = JSON.parse(data)
    if (kind === 'forge') location.reload()
    if (kind === 'wrong') $('wrong').textContent = what
    if (kind === 'shaders') { wall.shader('solids', what.codes.solids); wall.shader('folk', what.codes.folk); $('wrong').textContent = ''; dirty = true }
    if (kind === 'art' && now.tab === 'buildings') { raws.clear(); for (const h of hands) h.postMessage({ forget: true }); began = performance.now(); for (const c of cells) ask(c) }
}
await chests
list(); await again(); beat()

/** For scripts: `forge.show('smithy.2')`, `await forge.done()`, `forge.picture()`, `forge.choose(3)`, `await forge.keep()`. */
window.forge = {
    now, done, seed: (n) => (seed = n), again, like, change, choose, keep, put, cells: () => cells.map((c) => c.what),
    show: async (what) => { now.tab = what in ROLES ? 'outfits' : 'buildings'; if (now.tab === 'outfits') now.role = what; else now.of = what; list(); await again(); await done() },
    piece: (name) => { now.piece = name; panel() }, shape: (chest, piece, how) => { (shaped[chest] ??= {})[piece] = how; wear(chest); panel() },
    turn: (degrees) => { turned = degrees * Math.PI / 180; dirty = true },
    picture: () => { dirty = true; paint(); return wall.canvas.toDataURL('image/png') },
}
