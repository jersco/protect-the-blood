// One piece of a chest in another shape: a taller helmet, heavier shoulders, a longer coat. Whoever wears it has it so.
// The corners are those of art/folk.py (`Corner` in scene/shader/person.blood), 24 bytes each, as art/bodies has them unchanged.
import { PIECES } from './people.mjs'

/** From, to, what changes nothing, and what it is; lengths are shares of how tall a man is. */
export const REACH = { grow: [-0.012, 0.03, 0, 'Thickness'], long: [0.6, 1.8, 1, 'Length'], wide: [0.7, 1.6, 1, 'Width'], lift: [-0.06, 0.08, 0, 'Higher'], tone: [0.4, 1.6, 1, 'Brightness'] }
export const STUFFS = ['Flesh', 'Cloth', 'Leather', 'Metal', 'Mail', 'Wood', 'Strands', 'Straw', 'Quilt', 'Fur']
const ONE = 16384, LONG = 24, short = (x) => Math.min(Math.max(Math.round(x), -32768), 32767)

/** The corners `v` with every piece of `changed`, `{ GREAT: { long: 1.2, stuff: 3 } }`, in its new shape. `like` is the nearest
 *  level of the same chest, whose middle all levels are changed about. */
export function reshaped(v, chest, changed, like = v) {
    const out = new Uint8Array(v), to = new DataView(out.buffer), from = new DataView(like.buffer, like.byteOffset, like.byteLength)
    for (const [name, r] of Object.entries(changed ?? {})) {
        const piece = PIECES[chest].indexOf(name), low = [1e9, 1e9, 1e9], high = [-1e9, -1e9, -1e9]
        // The first four corners are the shadow.
        for (let i = 4 * LONG; i < like.byteLength; i += LONG) if (like[i + 19] === piece) for (let k = 0; k < 3; k++) { const x = from.getInt16(i + 2 * k, true); low[k] = Math.min(low[k], x); high[k] = Math.max(high[k], x) }
        const middle = low.map((x, k) => (x + high[k]) / 2), by = [r.wide ?? 1, r.long ?? 1, r.wide ?? 1]
        for (let i = 4 * LONG; i < out.length; i += LONG) {
            if (out[i + 19] !== piece) continue
            for (let k = 0; k < 3; k++) to.setInt16(i + 2 * k, short(middle[k] + (to.getInt16(i + 2 * k, true) - middle[k]) * by[k] + to.getInt8(i + 8 + k) / 127 * (r.grow ?? 0) * ONE + (k === 1 ? (r.lift ?? 0) * ONE : 0)), true)
            if (r.tone) for (let k = 0; k < 3; k++) out[i + 12 + k] = Math.min(Math.round(out[i + 12 + k] * r.tone), 255)
            if (r.stuff !== undefined) out[i + 21] = r.stuff
        }
    }
    return out
}
