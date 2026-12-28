// Bakes the forge test shapes and checks them against the Python truth.
//
//   node workshop/forge/bake_check.mjs FOLDER
import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { join } from 'node:path'
import { readRaw, bake, seen } from './bake.mjs'

const BUDGETS = { house: [3000, 260], smithy: [3000, 240], hall: [12000, 1100], market: [4500, 360] }

const num = (x, d = 2) => x.toFixed(d)
const pct = (a, b) => (b === 0 ? (a === 0 ? 0 : Infinity) : (Math.abs(a - b) / Math.abs(b)) * 100)
const signed = (x, d = 1) => `${x < 0 ? '' : '+'}${x.toFixed(d)}%`

function decode(v, i) {
  const n = v.length / 20,
    m = i.length / 6
  const dv = new DataView(v.buffer, v.byteOffset, v.byteLength)
  const pos = new Float64Array(n * 3),
    sky = new Float64Array(n),
    sun = new Float64Array(n)
  for (let k = 0; k < n; k++) {
    const o = k * 20
    pos[3 * k] = dv.getInt16(o, true) / 4096
    pos[3 * k + 1] = dv.getInt16(o + 2, true) / 4096
    pos[3 * k + 2] = dv.getInt16(o + 4, true) / 4096
    sky[k] = dv.getInt8(o + 11)
    sun[k] = v[o + 17]
  }
  const tri = new Int32Array(m * 3)
  for (let k = 0; k < m * 3; k++) tri[k] = i[2 * k] | (i[2 * k + 1] << 8)
  return { n, m, pos, sky, sun, tri }
}

function boxOf(s) {
  const lo = [Infinity, Infinity, Infinity],
    hi = [-Infinity, -Infinity, -Infinity]
  for (let k = 0; k < s.n; k++) {
    for (let c = 0; c < 3; c++) {
      const x = s.pos[3 * k + c]
      if (x < lo[c]) lo[c] = x
      if (x > hi[c]) hi[c] = x
    }
  }
  return [...lo, ...hi]
}

function boxDiff(a, b) {
  let d = 0
  for (let k = 0; k < 6; k++) d = Math.max(d, Math.abs(a[k] - b[k]))
  return d
}

// Mean sky and sun bytes over the triangles, each weighted by its area.
function areaMeans(s) {
  let weight = 0,
    sky = 0,
    sun = 0
  for (let k = 0; k < s.m; k++) {
    const a = s.tri[3 * k] * 3,
      b = s.tri[3 * k + 1] * 3,
      c = s.tri[3 * k + 2] * 3
    const ux = s.pos[b] - s.pos[a],
      uy = s.pos[b + 1] - s.pos[a + 1],
      uz = s.pos[b + 2] - s.pos[a + 2]
    const vx = s.pos[c] - s.pos[a],
      vy = s.pos[c + 1] - s.pos[a + 1],
      vz = s.pos[c + 2] - s.pos[a + 2]
    const area = 0.5 * Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx)
    weight += area
    sky += (area * (s.sky[s.tri[3 * k]] + s.sky[s.tri[3 * k + 1]] + s.sky[s.tri[3 * k + 2]])) / 3
    sun += (area * (s.sun[s.tri[3 * k]] + s.sun[s.tri[3 * k + 1]] + s.sun[s.tri[3 * k + 2]])) / 3
  }
  return { sky: weight ? sky / weight : 0, sun: weight ? sun / weight : 0 }
}

// Silhouettes and depths of both shapes from eight directions.
function coverage(ours, truth) {
  const union = new Float64Array((ours.n + truth.n) * 3)
  union.set(ours.pos, 0)
  union.set(truth.pos, ours.n * 3)
  const empty = new Int32Array(0)
  let cover = 0,
    differ = 0,
    both = 0,
    depth = 0
  const pitch = Math.PI / 3
  for (let k = 0; k < 8; k++) {
    const a = (2 * Math.PI * k) / 8 + 0.37
    const toward = [Math.cos(a) * Math.cos(pitch), Math.sin(pitch), Math.sin(a) * Math.cos(pitch)]
    const f = seen(union, empty, toward, 72)
    const box = { lx: f.lx, ly: f.ly, w: f.w, h: f.h }
    const A = seen(ours.pos, ours.tri, toward, 72, box)
    const B = seen(truth.pos, truth.tri, toward, 72, box)
    for (let p = 0, n = box.w * box.h; p < n; p++) {
      const ha = A.deep[p] < 1e29,
        hb = B.deep[p] < 1e29
      if (ha || hb) {
        cover++
        if (ha !== hb) differ++
        else {
          both++
          depth += Math.abs(A.deep[p] - B.deep[p])
        }
      }
    }
  }
  return { silhouette: cover ? differ / cover : 0, depth: both ? depth / both : 0 }
}

function timed(raw, names, near, far, draft) {
  let best = Infinity
  for (let k = 0; k < 3; k++) {
    const at = performance.now()
    bake(raw, { names, near, far, draft })
    best = Math.min(best, performance.now() - at)
  }
  return best
}

const folder = process.argv[2]
if (!folder) {
  console.error('Use: node bake_check.mjs FOLDER')
  process.exit(2)
}
const names = JSON.parse(readFileSync(join(folder, 'names.json'), 'utf8')).names
let allOk = true

for (const file of readdirSync(join(folder, 'raw'))
  .filter((f) => f.endsWith('.raw'))
  .sort()) {
  const raw = readRaw(readFileSync(join(folder, 'raw', file)))
  const base = file.slice(0, -4),
    kind = raw.name.split('.')[0]
  const budget = BUDGETS[kind]
  if (!budget) {
    console.error(`No budget for ${kind}`)
    process.exit(2)
  }
  const [near, far] = budget
  const full = bake(raw, { names, near, far })
  const draft = bake(raw, { names, near, far, draft: true })
  const fullMs = timed(raw, names, near, far, false)
  const draftMs = timed(raw, names, near, far, true)
  const truth0 = join(folder, 'truth', `${base}.0.v`),
    truth1 = join(folder, 'truth', `${base}.1.v`)
  const limit = kind === 'hall' ? [2000, 200] : [400, 60]
  const speedOk = fullMs < limit[0] && draftMs < limit[1]
  const speed = `full ${num(fullMs)}ms draft ${num(draftMs)}ms`
  if (!existsSync(truth0)) {
    const ok = speedOk && full.near.corners <= 65535 && full.near.triangles <= near && full.far.triangles <= far && draft.far === null
    allOk &&= ok
    console.log(
      `${raw.name}  no truth  tri near ${full.near.triangles} far ${full.far.triangles}  corners near ${full.near.corners} far ${full.far.corners}  ${speed}  ${ok ? 'ok' : 'FAIL'}`,
    )
    continue
  }
  const ours0 = decode(full.near.v, full.near.i),
    ours1 = decode(full.far.v, full.far.i)
  const truth0s = decode(readFileSync(truth0), readFileSync(join(folder, 'truth', `${base}.0.i`)))
  const truth1s = decode(readFileSync(truth1), readFileSync(join(folder, 'truth', `${base}.1.i`)))
  const t0 = pct(ours0.m, truth0s.m),
    t1 = pct(ours1.m, truth1s.m)
  const c0 = pct(ours0.n, truth0s.n),
    c1 = pct(ours1.n, truth1s.n)
  const b0 = boxDiff(boxOf(ours0), boxOf(truth0s)),
    b1 = boxDiff(boxOf(ours1), boxOf(truth1s))
  const m0 = areaMeans(ours0),
    mt0 = areaMeans(truth0s)
  const m1 = areaMeans(ours1),
    mt1 = areaMeans(truth1s)
  const sky0 = pct(m0.sky, mt0.sky),
    sky1 = pct(m1.sky, mt1.sky)
  const sun0 = pct(m0.sun, mt0.sun),
    sun1 = pct(m1.sun, mt1.sun)
  const cov = coverage(ours0, truth0s)
  const ok =
    t0 <= 5 &&
    t1 <= 5 &&
    c0 <= 5 &&
    c1 <= 5 &&
    b0 < 0.02 &&
    b1 < 0.02 &&
    sky0 <= 3 &&
    sky1 <= 3 &&
    sun0 <= 3 &&
    sun1 <= 3 &&
    cov.silhouette < 0.005 &&
    speedOk &&
    draft.far === null
  allOk &&= ok
  console.log(
    `${raw.name}  tri ${ours0.m}/${truth0s.m}(+${num(t0)}%) ${ours1.m}/${truth1s.m}(+${num(t1)}%)` +
      `  corners ${ours0.n}/${truth0s.n}(+${num(c0)}%) ${ours1.n}/${truth1s.n}(+${num(c1)}%)` +
      `  bbox ${num(b0, 4)} ${num(b1, 4)}` +
      `  sky ${signed(sky0)}/${signed(sky1)}  sun ${signed(sun0)}/${signed(sun1)}` +
      `  silhouette ${num(cov.silhouette * 100, 3)}%  depth ${num(cov.depth, 4)}` +
      `  ${speed}  ${ok ? 'ok' : 'FAIL'}`,
  )
}
console.log(allOk ? 'PASS' : 'FAIL')
process.exit(allOk ? 0 : 1)
