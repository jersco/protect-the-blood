// Adaptions of buildings: a recipe says how one differs from the model it is made of, and `adapt` makes it. `roll` throws a
// recipe with dice, `near` one that is like another. The same recipe always gives the same building.
//
//   { of: 'house.2.0', seed: 7, wide: 1, deep: 1, tall: 1, roof: 1, sag: 0, lean: 0, way: 0, twist: 0, taper: 0, wear: 0,
//     turn: 0, mirror: false, stuffs: { plaster: 'daub' }, parts: [{ what: 'spire', at: [0.3, 0.2], size: 1, turn: 0 }] }

/** What of a building may be made of something else: each is changed only for another of its row. */
export const CLASSES = {
    walls: ['plaster', 'plaster_ochre', 'plaster_rose', 'plaster_white', 'daub', 'fieldstone', 'fieldstone_dark', 'ashlar', 'limestone', 'planks_dark'],
    stone: ['fieldstone', 'fieldstone_dark', 'ashlar', 'limestone', 'rock_pale', 'rock_brown', 'rock'],
    roof: ['tiles', 'tiles_dark', 'slate', 'shingles', 'thatch', 'thatch_old', 'lead'],
    wood: ['timber', 'timber_dark', 'timber_pale', 'planks', 'planks_dark', 'planks_pale'],
}
const PLASTER = new Set(CLASSES.walls.slice(0, 5)), ROOF = new Set(CLASSES.roof), WOOD = new Set(CLASSES.wood)
/** The row a stuff is in, or null for what stays what it is: glass, fire, iron, the town's cloth. */
export const classOf = (stuff) => (PLASTER.has(stuff) ? 'walls' : ROOF.has(stuff) && stuff !== 'lead' ? 'roof' : WOOD.has(stuff) ? 'wood' : CLASSES.stone.includes(stuff) ? 'stone' : null)

/** The sliders: from, to, what each does nothing at, and what it is. */
export const SLIDERS = {
    wide: [0.8, 1.2, 1, 'Width'], deep: [0.8, 1.2, 1, 'Depth'], tall: [0.7, 1.8, 1, 'Height of the walls'], roof: [0.6, 2, 1, 'Steepness of the roof'],
    sag: [0, 0.3, 0, 'How far the ridge sags'], lean: [0, 0.5, 0, 'How far it leans'], way: [0, 360, 0, 'Which way it leans'], twist: [-25, 25, 0, 'Twist'],
    taper: [-0.2, 0.4, 0, 'Narrower toward the top'], wear: [0, 1, 0, 'How worn it is'],
}

/** Dice that always fall the same for the same seed. */
export function dice(seed) {
    let a = (seed * 2654435761) >>> 0
    const next = () => { a = (a + 0x6d2b79f5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296 }
    next()
    return { next, from: (low, high) => low + (high - low) * next(), chance: (p) => next() < p, one: (list) => list[Math.floor(next() * list.length)] }
}

// ---- What a model is like: read once, for the dice and for what is put to it.

const facts = new WeakMap()
/** How far it reaches, where its walls end and its roof begins, and the box of its walls. */
export function about(raw) {
    if (facts.has(raw)) return facts.get(raw)
    const { pos, stuff, stuffs } = raw, n = pos.length / 3, low = [1e9, 1e9, 1e9], high = [-1e9, -1e9, -1e9], heights = []
    for (let i = 0; i < n; i++) {
        for (let k = 0; k < 3; k++) { low[k] = Math.min(low[k], pos[3 * i + k]); high[k] = Math.max(high[k], pos[3 * i + k]) }
        if (classOf(stuffs[stuff[i]]) === 'roof' && pos[3 * i + 1] > 0.25) heights.push(pos[3 * i + 1])
    }
    heights.sort((a, b) => a - b)
    const eave = heights.length ? heights[Math.floor(heights.length * 0.06)] : high[1] * 0.6
    // The walls: what is of stone or plaster above the fences and under the eaves, or whatever is there.
    const from = Math.min(0.45, eave * 0.6), walls = [], some = []
    for (let i = 0; i < n; i++) {
        const y = pos[3 * i + 1]
        if (y < from || y > eave * 0.95) continue
        some.push(i)
        if (['walls', 'stone'].includes(classOf(stuffs[stuff[i]]))) walls.push(i)
    }
    const of = walls.length > 40 ? walls : some, most = (x, z) => of.reduce((m, i) => { const far = pos[3 * i] * x + pos[3 * i + 2] * z; return far > m[0] ? [far, pos[3 * i], pos[3 * i + 2]] : m }, [0.2, 0.2 * x, 0.2 * z])
    const box = OUT.map(([x, z]) => most(x, z)[0]), corners = [[1, 1], [1, -1], [-1, -1], [-1, 1]].map(([x, z]) => most(x, z).slice(1))
    const said = { low, high, eave, box, corners }
    facts.set(raw, said)
    return said
}
// The four sides a building has, as ways out of it, and the way along each.
const OUT = [[0, 1], [1, 0], [0, -1], [-1, 0]], ALONG = [[1, 0], [0, -1], [-1, 0], [0, 1]], YAW = [0, Math.PI / 2, Math.PI, -Math.PI / 2]

/** The first triangle a line meets, how far on, and which way it faces; or null. */
function met({ pos, tri }, from, way) {
    let near = 1e9, which = -1
    const [ox, oy, oz] = from, [dx, dy, dz] = way
    for (let t = 0; t < tri.length; t += 3) {
        const a = 3 * tri[t], b = 3 * tri[t + 1], c = 3 * tri[t + 2]
        const ax = pos[b] - pos[a], ay = pos[b + 1] - pos[a + 1], az = pos[b + 2] - pos[a + 2], bx = pos[c] - pos[a], by = pos[c + 1] - pos[a + 1], bz = pos[c + 2] - pos[a + 2]
        const px = dy * bz - dz * by, py = dz * bx - dx * bz, pz = dx * by - dy * bx, det = ax * px + ay * py + az * pz
        if (Math.abs(det) < 1e-9) continue
        const sx = ox - pos[a], sy = oy - pos[a + 1], sz = oz - pos[a + 2], u = (sx * px + sy * py + sz * pz) / det
        if (u < 0 || u > 1) continue
        const qx = sy * az - sz * ay, qy = sz * ax - sx * az, qz = sx * ay - sy * ax, v = (dx * qx + dy * qy + dz * qz) / det
        if (v < 0 || u + v > 1) continue
        const far = (bx * qx + by * qy + bz * qz) / det
        if (far > 0 && far < near) { near = far; which = t }
    }
    if (which < 0) return null
    const [a, b, c] = [tri[which], tri[which + 1], tri[which + 2]].map((i) => 3 * i)
    const ax = pos[b] - pos[a], ay = pos[b + 1] - pos[a + 1], az = pos[b + 2] - pos[a + 2], bx = pos[c] - pos[a], by = pos[c + 1] - pos[a + 1], bz = pos[c + 2] - pos[a + 2]
    const n = [ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx], long = Math.hypot(...n) || 1
    return { near, n: n.map((x) => x / long), at: [ox + dx * near, oy + dy * near, oz + dz * near] }
}
/** What stands highest at a place. */
const over = (raw, x, z) => met(raw, [x, 20, z], [0, -1, 0])
/** The wall met from `side`, `u` along it from the middle and `y` up; `far` is how far out it stands. */
function against(raw, side, u, y) {
    const [ox, oz] = OUT[side], [ax, az] = ALONG[side], hit = met(raw, [ax * u + ox * 5, y, az * u + oz * 5], [-ox, 0, -oz])
    return hit && { ...hit, far: 5 - hit.near }
}

// ---- Making it.

const smooth = (a, b, x) => { const t = Math.min(Math.max((x - a) / (b - a), 0), 1); return t * t * (3 - 2 * t) }
const hash = (x, y, z) => { const s = Math.sin(x * 127.1 + y * 311.7 + z * 74.7) * 43758.5453; return s - Math.floor(s) - 0.5 }

/** Where the corners go, and the way they look after it, which is found again from the triangles where a face turned. */
function bend(raw, r) {
    const { eave, high, low } = about(raw), n = raw.pos.length / 3, pos = new Float32Array(raw.pos.length), top = Math.max(high[1], 0.1)
    const middle = [(low[0] + high[0]) / 2, (low[2] + high[2]) / 2], half = Math.max(high[0] - low[0], high[2] - low[2]) / 2
    const way = (r.way ?? 0) * Math.PI / 180, lean = r.lean ?? 0, turn = (r.turn ?? 0) * Math.PI / 2
    const up = (y) => (y <= 0.02 ? y : y < eave ? 0.02 + (y - 0.02) * (r.tall ?? 1) : 0.02 + (eave - 0.02) * (r.tall ?? 1) + (y - eave) * (r.roof ?? 1))
    const all = up(top)
    for (let i = 0; i < n; i++) {
        let x = raw.pos[3 * i] * (r.wide ?? 1) * (r.mirror ? -1 : 1), y = up(raw.pos[3 * i + 1]), z = raw.pos[3 * i + 2] * (r.deep ?? 1)
        const share = Math.min(Math.max(y / all, 0), 1), about_ = [x - middle[0], z - middle[1]]
        // Its middle has sunk where nothing holds it.
        if (r.sag && y > eave * 0.6) y -= r.sag * smooth(eave * 0.6, all, y) * Math.max(1 - (Math.hypot(...about_) / half) ** 2, 0)
        const small = 1 - (r.taper ?? 0) * share, a = (r.twist ?? 0) * Math.PI / 180 * share, c = Math.cos(a) * small, s = Math.sin(a) * small
        x = middle[0] + about_[0] * c - about_[1] * s + lean * share ** 1.8 * Math.cos(way)
        z = middle[1] + about_[0] * s + about_[1] * c + lean * share ** 1.8 * Math.sin(way)
        if (r.wear) { const q = [0, 1, 2].map((k) => Math.round(raw.pos[3 * i + k] * 400) / 400), much = 0.035 * r.wear * smooth(0.02, 0.2, y); x += hash(q[0], q[1], q[2]) * much; y += hash(q[1] + 3, q[2], q[0]) * much; z += hash(q[2] + 7, q[0], q[1]) * much }
        const ct = Math.cos(turn), st = Math.sin(turn)
        pos[3 * i] = x * ct + z * st; pos[3 * i + 1] = y; pos[3 * i + 2] = z * ct - x * st
    }
    const tri = raw.tri.slice()
    if (r.mirror) for (let t = 0; t < tri.length; t += 3) { const k = tri[t]; tri[t] = tri[t + 1]; tri[t + 1] = k }
    return { ...raw, pos, tri, nrm: ways(raw, pos, tri, r) }
}
/** Each corner's way turned as the faces about it turned. */
function ways(raw, pos, tri, r) {
    const n = pos.length / 3, was = new Float32Array(3 * n), now = new Float32Array(3 * n), out = new Float32Array(3 * n)
    const add = (into, p, a, b, c, sign) => {
        const ax = p[b] - p[a], ay = p[b + 1] - p[a + 1], az = p[b + 2] - p[a + 2], bx = p[c] - p[a], by = p[c + 1] - p[a + 1], bz = p[c + 2] - p[a + 2]
        const x = (ay * bz - az * by) * sign, y = (az * bx - ax * bz) * sign, z = (ax * by - ay * bx) * sign
        for (const i of [a, b, c]) { into[i] += x; into[i + 1] += y; into[i + 2] += z }
    }
    for (let t = 0; t < tri.length; t += 3) { const a = 3 * tri[t], b = 3 * tri[t + 1], c = 3 * tri[t + 2]; add(was, raw.pos, a, b, c, r.mirror ? -1 : 1); add(now, pos, a, b, c, 1) }
    const one = (p, i) => { const l = Math.hypot(p[i], p[i + 1], p[i + 2]); return l > 1e-12 ? [p[i] / l, p[i + 1] / l, p[i + 2] / l] : null }
    for (let i = 0; i < 3 * n; i += 3) {
        const a = one(was, i), b = one(now, i), v = [raw.nrm[i], raw.nrm[i + 1], raw.nrm[i + 2]]
        if (!a || !b) { out.set(v, i); continue }
        // The shortest turn that brings the one onto the other.
        const x = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], c = a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
        if (c < -0.99) { out.set(b, i); continue }
        const d = (x[0] * v[0] + x[1] * v[1] + x[2] * v[2]) / (1 + c)
        out[i] = v[0] * c + x[1] * v[2] - x[2] * v[1] + x[0] * d
        out[i + 1] = v[1] * c + x[2] * v[0] - x[0] * v[2] + x[1] * d
        out[i + 2] = v[2] * c + x[0] * v[1] - x[1] * v[0] + x[2] * d
    }
    return out
}

/** Other stuffs in the place of some: a repeat of each keeps its own size. */
function restuffed(raw, swaps, dense) {
    const to = raw.stuffs.map((s) => swaps?.[s] ?? s)
    if (to.every((s, i) => s === raw.stuffs[i])) return raw
    const by = raw.stuffs.map((s, i) => (dense[to[i]] ?? 1) / (dense[s] ?? 1)), uv = raw.uv.slice()
    for (let i = 0; i < raw.stuff.length; i++) { uv[2 * i] *= by[raw.stuff[i]]; uv[2 * i + 1] *= by[raw.stuff[i]] }
    return { ...raw, uv, stuffs: to }
}

/** Where a piece goes on the building as it is now: its place, which way it looks and how large it is; null for nowhere. */
function seat(body, box, part, where) {
    const size = part.size ?? 1, turn = (part.turn ?? 0) * Math.PI / 180
    if (where === 'top') { const hit = over(body, ...part.at); return hit && hit.at[1] > 0.3 ? { at: hit.at, yaw: turn, size } : null }
    if (where === 'yard') return { at: [part.at[0], 0, part.at[1]], yaw: turn, size }
    if (where === 'corner') { const [x, z] = about(body).corners[part.side & 3]; return { at: [x * 0.97, 0, z * 0.97], yaw: turn, size } }
    if (where === 'wing') { const s = part.side & 3, out = box[s] + 0.1 * size, u = part.u ?? 0; return { at: [OUT[s][0] * out + ALONG[s][0] * u, 0, OUT[s][1] * out + ALONG[s][1] * u], yaw: YAW[s] + turn, size } }
    const side = part.side & 3, foot = where === 'foot', hit = against(body, side, part.u ?? 0, foot ? 0.14 : part.y ?? 0.5)
    // Only on what faces that way and is a wall, no fence far out before it.
    if (!hit || Math.abs(hit.n[0] * OUT[side][0] + hit.n[2] * OUT[side][1]) < 0.7 || hit.far > box[side] + 0.25) return null
    return { at: [hit.at[0], foot ? 0 : hit.at[1], hit.at[2]], yaw: YAW[side] + turn, size }
}

/** A model without what stands about it: its walls and what is over them. */
function core(raw) {
    const { box } = about(raw), out = (i) => { const x = raw.pos[3 * i], z = raw.pos[3 * i + 2]; return x > box[1] + 0.13 || -x > box[3] + 0.13 || z > box[0] + 0.13 || -z > box[2] + 0.13 }, tri = []
    for (let t = 0; t < raw.tri.length; t += 3) if (!out(raw.tri[t]) && !out(raw.tri[t + 1]) && !out(raw.tri[t + 2])) tri.push(raw.tri[t], raw.tri[t + 1], raw.tri[t + 2])
    return { ...raw, tri: Uint32Array.from(tri), triangles: tri.length / 3 }
}

/** Both in one: `list` of models with where they go. */
function together(list) {
    const stuffs = [...new Set(list.flatMap((x) => x.raw.stuffs))], corners = list.reduce((a, x) => a + x.raw.stuff.length, 0), triangles = list.reduce((a, x) => a + x.raw.tri.length, 0)
    const out = { name: list[0].raw.name, stuffs, pos: new Float32Array(3 * corners), nrm: new Float32Array(3 * corners), uv: new Float32Array(2 * corners), stuff: new Uint8Array(corners), tag: new Uint8Array(corners), tri: new Uint32Array(triangles), corners, triangles: triangles / 3 }
    let n = 0, m = 0
    for (const { raw, at = [0, 0, 0], yaw = 0, size = 1 } of list) {
        const c = Math.cos(yaw), s = Math.sin(yaw), of = raw.stuffs.map((x) => stuffs.indexOf(x)), many = raw.stuff.length
        for (let i = 0; i < many; i++) {
            const a = 3 * i, b = 3 * (n + i), x = raw.pos[a] * size, z = raw.pos[a + 2] * size
            out.pos[b] = x * c + z * s + at[0]; out.pos[b + 1] = raw.pos[a + 1] * size + at[1]; out.pos[b + 2] = z * c - x * s + at[2]
            out.nrm[b] = raw.nrm[a] * c + raw.nrm[a + 2] * s; out.nrm[b + 1] = raw.nrm[a + 1]; out.nrm[b + 2] = raw.nrm[a + 2] * c - raw.nrm[a] * s
            out.uv[2 * (n + i)] = raw.uv[2 * i] * size; out.uv[2 * (n + i) + 1] = raw.uv[2 * i + 1] * size
            out.stuff[n + i] = of[raw.stuff[i]]; out.tag[n + i] = raw.tag[i]
        }
        for (let t = 0; t < raw.tri.length; t++) out.tri[m + t] = raw.tri[t] + n
        n += many; m += raw.tri.length
    }
    return out
}

/** The building a recipe describes. `kit` has the pieces: { spire: { where: 'top', raw } }; `dense` how close each stuff repeats. */
export function adapt(raw, recipe, kit, dense) {
    const body = bend(restuffed(raw, recipe.stuffs, dense), recipe), list = [{ raw: body }], box = recipe.parts?.length ? about(body).box : null
    for (const part of recipe.parts ?? []) {
        const piece = part.what === 'wing' ? { where: 'wing', raw: core(raw) } : kit[part.what], at = piece && seat(body, box, part, piece.where)
        if (at) list.push({ raw: restuffed(piece.raw, { ...recipe.stuffs, ...part.stuffs }, dense), ...at })
    }
    return list.length > 1 ? together(list) : body
}

// ---- The dice.

const round = (x, by = 100) => Math.round(x * by) / by
/** How likely each piece is to be thrown, by where it goes. */
const LIKELY = { wing: 5, spire: 3, pinnacle: 2, chimney: 3, flag: 1, cross: 2, dormer: 0, gargoyle: 3, banner: 2, shield: 1, rag: 1, lantern: 3, chains: 1, skull: 1, lancet: 2, rose: 1, buttress: 3, shed: 2, barrels: 2, wood: 2, turret: 2, hung: 1, graves: 2, brazier: 1, cage: 1, post: 2, cart: 1, well: 1, tree: 2 }
const piece = (d, raw, kit) => place(d, raw, kit, d.one(['wing', ...Object.keys(kit)].flatMap((k) => Array(LIKELY[k] ?? 1).fill(k))))
/** A piece somewhere where one of its kind may be. */
export function place(d, raw, kit, what) {
    const where = what === 'wing' ? 'wing' : kit[what].where, { box, eave, low, high } = about(raw)
    if (where === 'corner') return { what, side: Math.floor(d.from(0, 4)), size: round(d.from(0.85, 1.25)), turn: 0 }
    if (where === 'top') return { what, at: [round(d.from(-box[3], box[1]) * 0.8), round(d.from(-box[2], box[0]) * 0.8)], size: round(d.from(0.8, 1.3)), turn: what === 'dormer' ? d.one([0, 90]) : 0 }
    if (where === 'yard') {
        // In the yard that is left between the walls and the edge of its lot.
        const side = Math.floor(d.from(0, 4)), room = [high[2], high[0], -low[2], -low[0]][side], out = Math.min(box[side] + 0.2, room), u = d.from(-0.7, 0.7)
        return { what, at: [round(OUT[side][0] * out + ALONG[side][0] * u), round(OUT[side][1] * out + ALONG[side][1] * u)], size: round(d.from(0.8, 1.1)), turn: Math.round(d.from(-40, 40)) }
    }
    if (where === 'wing') { const side = Math.floor(d.from(1, 4)); return { what, side, u: round(d.from(-0.4, 0.4) * box[(side + 1) % 4]), size: round(d.from(0.42, 0.68)), turn: d.one([0, 90]) } }
    // Two of the four sides are seen first.
    const side = d.chance(0.75) ? Math.floor(d.from(0, 2)) : Math.floor(d.from(2, 4)), wide = box[(side + 1) % 4]
    return { what, side, u: round(d.from(-wide, wide) * 0.8), y: round(eave * d.from(0.45, 0.9)), size: round(d.from(0.85, 1.25)), turn: 0 }
}
/** A recipe thrown anew. `wild` from 0, hardly another, to 1. It is never mirrored or turned: people know where the door is. */
export function roll(raw, kit, seed, wild = 0.5) {
    // No two buildings fall the same way for the same seed.
    const d = dice(seed + [...raw.name].reduce((a, c) => a * 31 + c.charCodeAt(0) | 0, 7)), r = { of: raw.name, seed }, some = (p) => d.chance(p * (0.5 + wild))
    const about_ = (key) => { const [low, high, none] = SLIDERS[key]; return round(none + (d.chance(0.5) ? high - none : low - none) * d.next() * (0.25 + 0.75 * wild)) }
    for (const key of ['wide', 'deep']) if (some(0.6)) r[key] = about_(key)
    if (some(0.8)) r.tall = round(1 + (d.from(-0.3, 0.8)) * (0.3 + 0.7 * wild))
    if (some(0.8)) r.roof = round(1 + (d.from(-0.25, 0.9)) * (0.3 + 0.7 * wild))
    if (some(0.5)) r.sag = round(0.22 * d.next() * wild)
    if (some(0.5)) { r.lean = round(0.34 * d.next() * wild); r.way = Math.round(d.from(0, 360)) }
    if (some(0.35)) r.twist = Math.round(d.from(-16, 16) * wild)
    if (some(0.35)) r.taper = round(d.from(-0.1, 0.25) * wild)
    if (some(0.4)) r.wear = round(d.next() * wild)
    r.stuffs = {}
    for (const stuff of raw.stuffs) { const row = classOf(stuff); if (row && some(row === 'wood' ? 0.25 : 0.5)) { const to = d.one(CLASSES[row]); if (to !== stuff) r.stuffs[stuff] = to } }
    r.parts = Array.from({ length: Math.round(d.from(0, 1 + 5 * wild)) }, () => piece(d, raw, kit))
    return r
}
/** One like `recipe`: everything a little otherwise, a piece more or less, seldom another stuff. */
export function near(raw, kit, recipe, seed, wild = 0.3) {
    const d = dice(seed), r = structuredClone({ ...recipe, seed })
    for (const [key, [low, high, none]] of Object.entries(SLIDERS)) if (key in r || d.chance(0.12)) r[key] = round(Math.min(Math.max((r[key] ?? none) + (high - low) * d.from(-0.22, 0.22) * wild * 2, low), high))
    r.stuffs ??= {}; r.parts ??= []
    for (const stuff of raw.stuffs) { const row = classOf(stuff); if (row && d.chance(0.12 + 0.2 * wild)) r.stuffs[stuff] = d.one(CLASSES[row]) }
    for (const p of r.parts) { if (p.at) p.at = p.at.map((x) => round(x + d.from(-0.12, 0.12) * wild * 2)); if ('u' in p) p.u = round(p.u + d.from(-0.12, 0.12) * wild * 2); p.size = round(Math.min(Math.max(p.size + d.from(-0.2, 0.2) * wild, 0.5), 1.8)) }
    if (r.parts.length && d.chance(0.25)) r.parts.splice(Math.floor(d.next() * r.parts.length), 1)
    if (d.chance(0.5)) r.parts.push(piece(d, raw, kit))
    return r
}
