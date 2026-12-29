// What a finger takes for a shape, made from the shapes themselves: how tall each of `assets/solids` is, square by square over
// the ground it covers. Life asks it (`life.Outline`). Run it after a shape was made again.
//
//   node workshop/forge/outline.mjs            writes show/pieces/outlines.gen.blood
//   node workshop/forge/outline.mjs --check    says whether that file belongs to the shapes
import { readFileSync, readdirSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const realm = join(dirname(fileURLToPath(import.meta.url)), '../..'), shapes = join(realm, 'assets/solids'), out = join(realm, 'show/pieces/outlines.gen.blood')
/** Squares each way. */
const ACROSS = 12
/** Each is turned another way where it stands, and its crown stands on a thin trunk. */
const GROWN = /^(tree|dead|bush|berry|berry_picked)\./
const names = readdirSync(shapes).filter((f) => f.endsWith('.0.v')).map((f) => f.slice(0, -4)).sort()

function outline(name) {
    const v = readFileSync(join(shapes, `${name}.0.v`)), t = readFileSync(join(shapes, `${name}.0.i`))
    const at = (i) => [0, 2, 4].map((o) => v.readInt16LE(i * 20 + o) / 4096), grown = GROWN.test(name)
    const all = Array.from({ length: v.length / 20 }, (_, i) => at(i))
    // Its feet in the ground are no part of what is seen.
    const seen = all.filter((p) => p[1] > 0.02)
    let lo = [0, 2].map((k) => Math.min(...seen.map((p) => p[k]))), hi = [0, 2].map((k) => Math.max(...seen.map((p) => p[k])))
    if (grown) { const far = Math.max(...seen.map((p) => Math.hypot(p[0], p[2]))); lo = [-far, -far]; hi = [far, far] }
    const size = [0, 1].map((k) => Math.max(hi[k] - lo[k], 0.05)), low = new Float64Array(ACROSS * ACROSS).fill(99), high = new Float64Array(ACROSS * ACROSS)
    const mark = (x, y, z) => {
        if (y <= 0.02) return
        const i = Math.min(ACROSS - 1, Math.max(0, Math.floor((x - lo[0]) / size[0] * ACROSS))), j = Math.min(ACROSS - 1, Math.max(0, Math.floor((z - lo[1]) / size[1] * ACROSS))), k = j * ACROSS + i
        low[k] = Math.min(low[k], y); high[k] = Math.max(high[k], y)
    }
    const fine = Math.min(...size) / ACROSS / 2
    for (let f = 0; f < t.length; f += 6) {
        const [a, b, c] = [0, 2, 4].map((o) => all[t.readUInt16LE(f + o)])
        const long = Math.max(...[[a, b], [b, c], [c, a]].map(([p, q]) => Math.hypot(p[0] - q[0], p[1] - q[1], p[2] - q[2]))), n = Math.max(1, Math.ceil(long / fine))
        for (let i = 0; i <= n; i++) for (let j = 0; j <= n - i; j++) {
            const [p, q] = [i / n, j / n], [x, y, z] = [0, 1, 2].map((k) => a[k] + (b[k] - a[k]) * p + (c[k] - a[k]) * q)
            if (!grown) mark(x, y, z)
            // The same whichever way it is turned.
            else { const far = Math.hypot(x, z), many = Math.max(6, Math.ceil(far / size[0] * ACROSS * 7)); for (let w = 0; w < many; w++) mark(far * Math.cos(w / many * 6.2832), y, far * Math.sin(w / many * 6.2832)) }
        }
    }
    // What is built stands on the ground, but for a crown.
    const byte = (h, up) => Math.min(255, Math.max(0, up ? Math.ceil(h * 32) : Math.floor(h * 32)))
    const squares = Array.from(high, (h, k) => h > 0 ? [grown ? byte(low[k], false) : 0, byte(h, true)] : [0, 0]).flat()
    return { name, box: [lo[0], lo[1], size[0], size[1]], squares }
}

const f = (x) => { const s = x.toFixed(3); return s.startsWith('-') ? `0.0 - ${s.slice(1)}` : s }
const all = names.map(outline)
const text = `/// Made by \`workshop/forge/outline.mjs\` from \`assets/solids\`: change it there, not here.
namespace realm.show

/// How tall each shape is, square by square, ${ACROSS} each way, two bytes to a square.
priv const SQUARES: [[u8; ${ACROSS * ACROSS * 2}]; ${all.length}] = [
${all.map((o) => `    [${o.squares.join(', ')}],`).join('\n')}
]
/// Which shape each is, and the ground it covers: from where, and how far each way.
priv const COVERS: [(str, f32, f32, f32, f32); ${all.length}] = [
${all.map((o) => `    ("solids/${o.name}", ${o.box.map(f).join(', ')}),`).join('\n')}
]
/// Tells the painter's fingers of them.
fn outlines(mut s: life.Shapes) {
    for i in 0..COVERS.len() {
        let (file, x, z, wide, deep) = COVERS[i]
        s.outline(file, life.Outline { x, z, wide, deep, across: ${ACROSS}u32, squares: SQUARES[i].to_vec() })
    }
}
`
if (process.argv.includes('--check')) { if (readFileSync(out, 'utf8') !== text) { console.error('show/pieces/outlines.gen.blood does not belong to assets/solids: node workshop/forge/outline.mjs'); process.exit(1) } } else writeFileSync(out, text)
