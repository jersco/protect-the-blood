// What was kept: recipes in `art/adaptions.json`, and what the game needs of them, which is made from those and never by
// hand: `assets/solids/kept.*`, `show/pieces/kept.gen.blood`, `scene/outfits.gen.blood`
// and the corners in `assets/folk`, which are those of `art/bodies` with the pieces that were given another shape.
//
//   node workshop/forge/store.mjs            makes all of it again, after a model or a stuff was changed in art/
//   node workshop/forge/store.mjs --check    says whether the recipes and the generated Blood belong together
import { execFile } from 'node:child_process'
import { existsSync, mkdirSync, readFileSync, readdirSync, renameSync, statSync, unlinkSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { adapt } from './adapt.mjs'
import { bake, readRaw } from './bake.mjs'
import { PIECES, ROLES, bitsOf } from './people.mjs'
import { REACH, reshaped } from './pieces.mjs'

const realm = join(dirname(fileURLToPath(import.meta.url)), '../..'), art = join(realm, 'art'), raws = join(realm, '.vein/forge')
const recipes = join(art, 'adaptions.json'), shapes = join(realm, 'assets/solids')
/** The kinds of the rules, by the names their models have. */
const KINDS = { hall: 'Hall', house: 'House', barracks: 'Barracks', stable: 'Stable', camp: 'LumberCamp', quarry: 'Quarry', store: 'Storehouse', tower: 'Tower', smelter: 'Smelter', smithy: 'Smithy', orchard: 'Orchard', piggery: 'Piggery', bakery: 'Bakery', granary: 'Granary', market: 'Market', armoury: 'Armoury', sanctum: 'Sanctum' }
mkdirSync(raws, { recursive: true })

const write = (file, what) => { writeFileSync(`${file}.new`, what); renameSync(`${file}.new`, file) }
const newest = () => Math.max(...readdirSync(art).filter((f) => f.endsWith('.py')).map((f) => statSync(join(art, f)).mtimeMs))
const python = (...args) => new Promise((done, no) => execFile('python3', ['-B', 'raw.py', raws, ...args], { cwd: art }, (e, _, err) => (e ? no(new Error(err || e.message)) : done())))
let line = Promise.resolve()
/** The files of these models, made again when anything in art/ is newer than they are. */
export const models = (names) => (line = line.catch(() => {}).then(() => fresh(names)))
async function fresh(names) {
    const now = newest(), old = names.filter((n) => { const f = join(raws, n === 'list' ? 'list.json' : `${n}.raw`); return !existsSync(f) || statSync(f).mtimeMs < now })
    if (old.includes('list')) await python()
    const things = old.filter((n) => n !== 'list')
    // Many at once are shared out among four.
    if (things.length) await Promise.all(Array.from({ length: Math.min(4, things.length) }, (_, i) => python(...things.filter((_, k) => k % 4 === i))))
    return names.map((n) => readFileSync(join(raws, n === 'list' ? 'list.json' : `${n}.raw`)))
}
export const facts = async () => JSON.parse((await models(['list']))[0])
/** The stuffs of the sheet in their order, as `solid.py` wrote them down. */
export const sheet = () => JSON.parse(readFileSync(join(art, 'sheet.json'), 'utf8'))

export const kept = () => ({ buildings: [], outfits: [], pieces: {}, ...(existsSync(recipes) ? JSON.parse(readFileSync(recipes, 'utf8')) : {}) })
const say = (all) => write(recipes, `{\n  "buildings": [\n${all.buildings.map((r) => `    ${JSON.stringify(r)}`).join(',\n')}\n  ],\n  "outfits": [\n${all.outfits.map((r) => `    ${JSON.stringify(r)}`).join(',\n')}\n  ],\n  "pieces": ${JSON.stringify(all.pieces)}\n}\n`)
const view = (b) => new Uint8Array(b.buffer ?? b, b.byteOffset ?? 0, b.byteLength)

async function shape(recipe) {
    const list = await facts(), parts = [...new Set((recipe.parts ?? []).map((p) => p.what).filter((w) => w in list.kit))], [raw, ...pieces] = (await models([recipe.of, ...parts.map((p) => `kit.${p}`)])).map((b) => readRaw(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)))
    const kit = Object.fromEntries(parts.map((p, i) => [p, { where: list.kit[p][0], raw: pieces[i] }])), [near, far] = list.things[recipe.of]
    const made = bake(adapt(raw, recipe, kit, list.dense), { names: sheet().names, near, far })
    for (const [level, s] of [made.near, made.far].entries()) { write(join(shapes, `kept.${recipe.id}.${level}.v`), view(s.v)); write(join(shapes, `kept.${recipe.id}.${level}.i`), view(s.i)) }
    let high = 0
    for (let i = 1; i < raw.pos.length; i += 3) high = Math.max(high, raw.pos[i])
    // How much taller it stands than what it was made of, in points: its cut is that much higher.
    return { ...recipe, taller: Math.max(0, Math.round((made.high - high) * 29.394)) }
}

/** What `assets/folk` is to be of a chest: each file and its corners. */
function bodies(all, chest) {
    const files = [0, 1, 2].map((l) => `${chest}.${l}.v`), made = files.map((f) => readFileSync(join(art, 'bodies', f)))
    return files.map((f, i) => [join(realm, 'assets/folk', f), reshaped(made[i], chest, all.pieces[chest], made[0])])
}
/** Gives a piece of a chest another shape for all who wear it, or, without one, its own again. */
export function reshape(chest, piece, shape) {
    if (!PIECES[chest]?.includes(piece)) throw new Error(`No piece ${piece} in ${chest}`)
    const all = kept(), own = { ...all.pieces[chest] }, said = Object.fromEntries(Object.entries(shape ?? {}).filter(([k, x]) => (k in REACH ? x !== REACH[k][2] : k === 'stuff') && Number.isFinite(x)))
    delete own[piece]
    if (Object.keys(said).length) own[piece] = said
    all.pieces[chest] = own
    if (!Object.keys(own).length) delete all.pieces[chest]
    say(all)
    for (const [f, v] of bodies(all, chest)) write(f, v)
    return all
}

/** Keeps a building or an outfit. One that has an id already takes the place of the old. */
export async function keep(kind, what) {
    const all = kept(), list = all[kind]
    if (!list) throw new Error(`Nothing is kept as ${kind}`)
    const id = what.id ?? Math.max(0, ...list.map((r) => r.id)) + 1, own = { id, ...what, id }
    if (kind === 'buildings') { if (!KINDS[own.of?.split('.')[0]]) throw new Error(`The game has no place for another ${own.of}`) } else bitsOf(ROLES[own.role].of, own.wears)
    const made = kind === 'buildings' ? await shape(own) : own, at = list.findIndex((r) => r.id === id)
    if (at < 0) list.push(made); else list[at] = made
    say(all); generate(all)
    return all
}
export function forget(kind, id) {
    const all = kept()
    all[kind] = all[kind].filter((r) => r.id !== id)
    if (kind === 'buildings') for (const f of readdirSync(shapes)) if (f.startsWith(`kept.${id}.`)) unlinkSync(join(shapes, f))
    say(all); generate(all)
    return all
}

const HEAD = '/// Made by `workshop/forge/store.mjs` from `art/adaptions.json`: change it in the forge, not here.\n'
function blood({ buildings, outfits }) {
    // Those of a kind and an age lie side by side.
    const ages = (r) => +r.of.split('.')[1], name = (r) => KINDS[r.of.split('.')[0]], order = [...buildings].sort((a, b) => name(a).localeCompare(name(b)) || ages(a) - ages(b) || a.id - b.id)
    const arms = [...new Set(order.map(name))].map((k) => { const of = [1, 2, 3].map((age) => { const all = order.filter((r) => name(r) === k && ages(r) === age); return `(${all.length ? order.indexOf(all[0]) : 0}u64, ${all.length}u64)` }); return `        .${k} => match age { 0u64 => ${of[0]}, 1u64 => ${of[1]}, _ => ${of[2]} }\n` })
    const looks = `${HEAD}namespace realm.show

/// The shapes that were kept, and how many points taller each is than the one it was made of.
priv const KEPT: [(str, u16); ${order.length || 1}] = [${order.map((r) => `("kept.${r.id}", ${r.taller}u16)`).join(', ') || '("", 0u16)'}]
/// Which of them a kind of building has beside its own look at an age (0 to 2): the first, and how many.
fn kept_of(k: realm.rules.Kind, age: u64) -> (u64, u64) {
    ${arms.length ? `match k {\n${arms.join('')}        _ => (0u64, 0u64)\n    }` : '(0u64, 0u64)'}
}
priv const KEPT_MANY: u64 = ${order.length}u64
`
    const roles = Object.keys(ROLES), by = roles.map((role) => outfits.filter((o) => o.role === role)).map((l) => { let below = 0; return l.map((o) => `k < ${(below += o.often)}u64 { .Some(Dress { wears: 0x${bitsOf(ROLES[o.role].of, o.wears).toString(16)}u32, main: ${o.main}u64, other: ${o.other}u64, broad: ${o.broad}u64 }) }`).join(' else if ') })
    const clothes = `${HEAD}namespace realm.scene

${roles.map((r, i) => `priv const ${r.toUpperCase()}: u64 = ${i}u64`).join('\n')}
/// What somebody of a role has on whose dice fell on k, 0 to 99; nothing for most.
priv fn kept_dress(role: u64, k: u64) -> Option<Dress> {
    match role {
${by.map((l, i) => (l ? `        ${i}u64 => if ${l} else { .None }\n` : '')).join('')}        _ => .None
    }
}
`
    return [[join(realm, 'show/pieces/kept.gen.blood'), looks], [join(realm, 'scene/outfits.gen.blood'), clothes]]
}
export function generate(all = kept()) { for (const [file, code] of blood(all)) if (!existsSync(file) || readFileSync(file, 'utf8') !== code) write(file, code) }

if (process.argv[1] === fileURLToPath(import.meta.url)) {
    const all = kept()
    if (process.argv.includes('--check')) {
        const wrong = blood(all).filter(([f, code]) => !existsSync(f) || readFileSync(f, 'utf8') !== code).map(([f]) => f).concat(all.buildings.flatMap((r) => [0, 1].map((l) => join(shapes, `kept.${r.id}.${l}.v`))).filter((f) => !existsSync(f)))
        for (const chest of Object.keys(PIECES)) for (const [f, v] of bodies(all, chest)) if (!readFileSync(f).equals(v)) wrong.push(f)
        if (wrong.length) { console.error(`Not as art/adaptions.json says: ${wrong.join(', ')}. Run node workshop/forge/store.mjs`); process.exit(1) }
        console.log(`${all.buildings.length} buildings and ${all.outfits.length} outfits are as they were kept`)
    } else {
        const began = performance.now()
        for (const [i, r] of all.buildings.entries()) all.buildings[i] = await shape(r)
        for (const chest of Object.keys(PIECES)) for (const [f, v] of bodies(all, chest)) write(f, v)
        say(all); generate(all)
        console.log(`${all.buildings.length} buildings and ${all.outfits.length} outfits in ${((performance.now() - began) / 1000).toFixed(1)} s`)
    }
}
