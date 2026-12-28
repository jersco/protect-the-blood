// Turns the shapes of buildings into the packed corners and triangles the shader takes.
// It runs unchanged in node and in a browser worker: no imports, typed arrays only.

const ROUND = 32
const FINE = 72
const SKY_ROUND = 44
const GOLDEN = (1 + Math.sqrt(5)) / 2
const SUN = [-0.28, 0.96]
const STEPS = [0.06, 0.15, 0.25, 0.36, 0.5, 0.65, 0.85, 1.1, 1.4, 1.8, 2.3]
const DRAFT_STEPS = [0.06, 0.25, 0.5, 1.1, 2.3]
const METAL = new Set(['blood', 'glass', 'gilt', 'steel', 'iron', 'gold', 'lead'])
const CROP = { wheat: 32, wheat_green: 64, sprouts: 128 }
const SHARP_FIRE = new Set(['fire', 'flame', 'lit', 'hexglass', 'hexfire', 'hexcore'])
const SPECK = 9
const BUILT = 0.0045
const D = 12
const QB = 78
const QC = 90
const QW = 91
const QS = 92

const clock = () => (typeof performance !== 'undefined' ? performance.now() : Date.now())

// Rounds halves to even numbers, as the Python side does.
function rnd(x) {
  const f = Math.floor(x)
  const d = x - f
  if (d > 0.5) return f + 1
  if (d < 0.5) return f
  return f % 2 === 0 ? f : f + 1
}

const clip = (x, lo, hi) => (x < lo ? lo : x > hi ? hi : x)

/** The raw file of one shape: a heading, then corners, stuffs, marks and triangles. */
export function readRaw(buffer) {
  const bytes = buffer instanceof Uint8Array ? buffer : new Uint8Array(buffer)
  const dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength)
  const headLen = dv.getUint32(0, true)
  const head = JSON.parse(new TextDecoder().decode(bytes.subarray(4, 4 + headLen)))
  const corners = head.corners,
    triangles = head.triangles
  let at = 4 + headLen
  const f32 = (count) => {
    const a = new Float32Array(count)
    for (let i = 0; i < count; i++) a[i] = dv.getFloat32(at + i * 4, true)
    at += count * 4
    return a
  }
  const pos = f32(corners * 3),
    nrm = f32(corners * 3),
    uv = f32(corners * 2)
  const stuff = bytes.slice(at, at + corners)
  at += (corners + 3) & ~3
  const tag = bytes.slice(at, at + corners)
  at += (corners + 3) & ~3
  const tri = new Uint32Array(triangles * 3)
  for (let i = 0; i < tri.length; i++) tri[i] = dv.getUint32(at + i * 4, true)
  return { name: head.name, stuffs: head.stuffs, corners, triangles, pos, nrm, uv, stuff, tag, tri }
}

// ---- The rasteriser.

const scratch = {
  raw: new Float64Array(0),
  screen: new Float32Array(0),
  deep: new Float32Array(0),
  who: new Int32Array(0),
}

function needRaw(n) {
  if (scratch.raw.length < n * 3) scratch.raw = new Float64Array(n * 3)
  if (scratch.screen.length < n * 3) scratch.screen = new Float32Array(n * 3)
}
function needTiles(pixels) {
  if (scratch.deep.length < pixels) scratch.deep = new Float32Array(pixels)
  if (scratch.who.length < pixels) scratch.who = new Int32Array(pixels)
}

// The way an eye looks at the picture: right, up and forward.
function basis(toward) {
  const l = Math.hypot(toward[0], toward[1], toward[2])
  const fx = toward[0] / l,
    fy = toward[1] / l,
    fz = toward[2] / l
  let rx = fz,
    rz = -fx
  const rl = Math.hypot(rx, rz)
  if (rl < 1e-6) {
    rx = 1
    rz = 0
  } else {
    rx /= rl
    rz /= rl
  }
  const ux = fy * rz,
    uy = fz * rx - fx * rz,
    uz = -fy * rx
  return { rx, ry: 0, rz, ux, uy, uz, fx, fy, fz }
}

// Which triangle shows in each pixel: edge functions step along each row.
// When who is null only the depth is kept.
function draw(p, tri, nTri, w, h, deep, who) {
  const hasWho = who !== null
  for (let k = 0; k < nTri; k++) {
    const i0 = tri[3 * k] * 3,
      i1 = tri[3 * k + 1] * 3,
      i2 = tri[3 * k + 2] * 3
    const ax = p[i0],
      ay = p[i0 + 1],
      az = p[i0 + 2]
    let bx = p[i1],
      by = p[i1 + 1],
      bz = p[i1 + 2]
    let cx = p[i2],
      cy = p[i2 + 1],
      cz = p[i2 + 2]
    let area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)
    if (area < 0) {
      let t = bx
      bx = cx
      cx = t
      t = by
      by = cy
      cy = t
      t = bz
      bz = cz
      cz = t
      area = -area
    }
    if (area < 1e-9) continue
    let x0 = Math.ceil(Math.min(ax, bx, cx) - 0.5),
      x1 = Math.floor(Math.max(ax, bx, cx) - 0.5)
    let y0 = Math.ceil(Math.min(ay, by, cy) - 0.5),
      y1 = Math.floor(Math.max(ay, by, cy) - 0.5)
    if (x0 < 0) x0 = 0
    if (y0 < 0) y0 = 0
    if (x1 >= w) x1 = w - 1
    if (y1 >= h) y1 = h - 1
    if (x0 > x1 || y0 > y1) continue
    const dax = by - cy,
      day = cx - bx,
      dbx = cy - ay,
      dby = ax - cx
    const ca = bx * cy - by * cx,
      cb = cx * ay - cy * ax
    const kza = (az - cz) / area,
      kzb = (bz - cz) / area
    const dz = dax * kza + dbx * kzb
    const qx0 = x0 + 0.5
    const baseA = ca + qx0 * dax,
      baseB = cb + qx0 * dbx
    for (let y = y0; y <= y1; y++) {
      const qy = y + 0.5
      let ea = baseA + qy * day,
        eb = baseB + qy * dby
      let d = cz + ea * kza + eb * kzb
      let idx = y * w + x0
      if (hasWho) {
        for (let x = x0; x <= x1; x++, idx++) {
          if (ea >= 0 && eb >= 0 && ea + eb <= area && d < deep[idx]) {
            deep[idx] = d
            who[idx] = k
          }
          ea += dax
          eb += dbx
          d += dz
        }
      } else {
        for (let x = x0; x <= x1; x++, idx++) {
          if (ea >= 0 && eb >= 0 && ea + eb <= area && d < deep[idx]) deep[idx] = d
          ea += dax
          eb += dbx
          d += dz
        }
      }
    }
  }
}

/** The picture of a shape by an eye that way: depth, triangle, and the corners in it. */
export function seen(pos, tri, toward, fine, frame) {
  const b = basis(toward)
  const nVerts = pos.length / 3
  const raw = new Float64Array(nVerts * 3)
  let minx = Infinity,
    miny = Infinity,
    maxx = -Infinity,
    maxy = -Infinity
  for (let i = 0; i < nVerts; i++) {
    const x = pos[3 * i],
      y = pos[3 * i + 1],
      z = pos[3 * i + 2]
    const ax = x * b.rx + y * b.ry + z * b.rz
    const ay = -(x * b.ux + y * b.uy + z * b.uz)
    const az = -(x * b.fx + y * b.fy + z * b.fz)
    raw[3 * i] = ax
    raw[3 * i + 1] = ay
    raw[3 * i + 2] = az
    if (ax < minx) minx = ax
    if (ax > maxx) maxx = ax
    if (ay < miny) miny = ay
    if (ay > maxy) maxy = ay
  }
  const lx = frame ? frame.lx : minx,
    ly = frame ? frame.ly : miny
  const w = frame ? frame.w : Math.ceil((maxx - lx) * fine + 2) + 4
  const h = frame ? frame.h : Math.ceil((maxy - ly) * fine + 2) + 4
  const p = new Float32Array(nVerts * 3)
  for (let i = 0; i < nVerts; i++) {
    p[3 * i] = (raw[3 * i] - lx) * fine + 2
    p[3 * i + 1] = (raw[3 * i + 1] - ly) * fine + 2
    p[3 * i + 2] = raw[3 * i + 2]
  }
  const deep = new Float32Array(w * h)
  deep.fill(1e30)
  const who = new Int32Array(w * h)
  who.fill(-1)
  draw(p, tri, tri.length / 3, w, h, deep, who)
  return { deep, who, w, h, lx, ly }
}

// The most pixels each triangle fills from any side.
function shownCounts(pos, tri, nTri, views) {
  const nVerts = pos.length / 3
  const most = new Int32Array(nTri),
    counts = new Int32Array(nTri)
  needRaw(nVerts)
  for (let k = 0; k < views; k++) {
    const a = (2 * Math.PI * (k + 0.37)) / views
    const b = basis([Math.cos(a) * 0.8660254, 0.5, Math.sin(a) * 0.8660254])
    const raw = scratch.raw
    let minx = Infinity,
      miny = Infinity,
      maxx = -Infinity,
      maxy = -Infinity
    for (let i = 0; i < nVerts; i++) {
      const x = pos[3 * i],
        y = pos[3 * i + 1],
        z = pos[3 * i + 2]
      const ax = x * b.rx + y * b.ry + z * b.rz
      const ay = -(x * b.ux + y * b.uy + z * b.uz)
      raw[3 * i] = ax
      raw[3 * i + 1] = ay
      raw[3 * i + 2] = -(x * b.fx + y * b.fy + z * b.fz)
      if (ax < minx) minx = ax
      if (ax > maxx) maxx = ax
      if (ay < miny) miny = ay
      if (ay > maxy) maxy = ay
    }
    const w = Math.ceil((maxx - minx) * FINE + 2) + 4
    const h = Math.ceil((maxy - miny) * FINE + 2) + 4
    const s = scratch.screen
    for (let i = 0; i < nVerts; i++) {
      s[3 * i] = (raw[3 * i] - minx) * FINE + 2
      s[3 * i + 1] = (raw[3 * i + 1] - miny) * FINE + 2
      s[3 * i + 2] = raw[3 * i + 2]
    }
    needTiles(w * h)
    const deep = scratch.deep,
      who = scratch.who
    deep.fill(1e30, 0, w * h)
    who.fill(-1, 0, w * h)
    draw(s, tri, nTri, w, h, deep, who)
    counts.fill(0)
    for (let p = 0, n = w * h; p < n; p++) {
      const v = who[p]
      if (v >= 0) {
        const c = ++counts[v]
        if (c > most[v]) most[v] = c
      }
    }
  }
  return most
}

// ---- The light.

// A depth map of the whole shape as one eye sees it, with room about it for moved corners.
function buildMap(pos, tri, nTri, toward, fine) {
  const b = basis(toward)
  const nVerts = pos.length / 3
  needRaw(nVerts)
  const raw = scratch.raw
  let minx = Infinity,
    miny = Infinity,
    maxx = -Infinity,
    maxy = -Infinity
  for (let i = 0; i < nVerts; i++) {
    const x = pos[3 * i],
      y = pos[3 * i + 1],
      z = pos[3 * i + 2]
    const ax = x * b.rx + y * b.ry + z * b.rz
    const ay = -(x * b.ux + y * b.uy + z * b.uz)
    raw[3 * i] = ax
    raw[3 * i + 1] = ay
    raw[3 * i + 2] = -(x * b.fx + y * b.fy + z * b.fz)
    if (ax < minx) minx = ax
    if (ax > maxx) maxx = ax
    if (ay < miny) miny = ay
    if (ay > maxy) maxy = ay
  }
  const margin = 0
  const lx = minx - margin,
    ly = miny - margin
  const w = Math.ceil((maxx + margin - lx) * fine + 2) + 4
  const h = Math.ceil((maxy + margin - ly) * fine + 2) + 4
  const s = scratch.screen
  for (let i = 0; i < nVerts; i++) {
    s[3 * i] = (raw[3 * i] - lx) * fine + 2
    s[3 * i + 1] = (raw[3 * i + 1] - ly) * fine + 2
    s[3 * i + 2] = raw[3 * i + 2]
  }
  const deep = new Float32Array(w * h)
  deep.fill(1e30)
  draw(s, tri, nTri, w, h, deep, null)
  return {
    deep,
    w,
    h,
    lx,
    ly,
    fine,
    dir: [toward[0], toward[1], toward[2]],
    rx: b.rx,
    ry: b.ry,
    rz: b.rz,
    ux: b.ux,
    uy: b.uy,
    uz: b.uz,
    fx: b.fx,
    fy: b.fy,
    fz: b.fz,
  }
}

// All the ways the light looks at the whole shape, made once and asked many times.
function makeMaps(pos, tri, nTri, draft) {
  const skyN = draft ? 20 : SKY_ROUND
  const steps = draft ? DRAFT_STEPS : STEPS
  const sky = [],
    sun = []
  for (let k = 0; k < skyN; k++) {
    const y = (k + 0.5) / skyN
    const a = (2 * Math.PI * k) / GOLDEN
    const r = Math.sqrt(1 - y * y)
    sky.push(buildMap(pos, tri, nTri, [Math.cos(a) * r, y, Math.sin(a) * r], 30))
  }
  for (const s of steps) {
    const map = buildMap(pos, tri, nTri, [SUN[0], s, SUN[1]], 54)
    map.step = s
    sun.push(map)
  }
  return { sky, sun }
}

// How open the sky is over each corner, and as how steep a tangent the sun must stand to reach it.
function light(maps, pos, nrm, n) {
  const sky = new Float64Array(n),
    got = new Float64Array(n),
    all = new Float64Array(n)
  const off = new Float64Array(n * 3)
  for (let i = 0; i < n; i++) {
    off[3 * i] = pos[3 * i] + nrm[3 * i] * 0.02
    off[3 * i + 1] = pos[3 * i + 1] + nrm[3 * i + 1] * 0.02
    off[3 * i + 2] = pos[3 * i + 2] + nrm[3 * i + 2] * 0.02
  }
  for (const map of maps.sky) {
    const { deep, w, h, lx, ly, fine, rx, ry, rz, ux, uy, uz, fx, fy, fz } = map
    const d0 = map.dir[0],
      d1 = map.dir[1],
      d2 = map.dir[2]
    for (let i = 0; i < n; i++) {
      const x = off[3 * i],
        y = off[3 * i + 1],
        z = off[3 * i + 2]
      const ax = (x * rx + y * ry + z * rz - lx) * fine + 2
      const ay = (-(x * ux + y * uy + z * uz) - ly) * fine + 2
      const az = -(x * fx + y * fy + z * fz)
      let ix = Math.trunc(ax),
        iy = Math.trunc(ay)
      if (ix < 0) ix = 0
      else if (ix >= w) ix = w - 1
      if (iy < 0) iy = 0
      else if (iy >= h) iy = h - 1
      const face = Math.max(nrm[3 * i] * d0 + nrm[3 * i + 1] * d1 + nrm[3 * i + 2] * d2, 0) + 0.12
      all[i] += face
      if (deep[iy * w + ix] > az - 0.05) got[i] += face
    }
  }
  for (let i = 0; i < n; i++) sky[i] = got[i] / all[i]
  const sun = new Float64Array(n)
  sun.fill(2.5)
  const shut = new Uint8Array(n)
  for (let m = maps.sun.length - 1; m >= 0; m--) {
    const map = maps.sun[m],
      s = map.step
    const { deep, w, h, lx, ly, fine, rx, ry, rz, ux, uy, uz, fx, fy, fz } = map
    for (let i = 0; i < n; i++) {
      const x = off[3 * i],
        y = off[3 * i + 1],
        z = off[3 * i + 2]
      const ax = (x * rx + y * ry + z * rz - lx) * fine + 2
      const ay = (-(x * ux + y * uy + z * uz) - ly) * fine + 2
      const az = -(x * fx + y * fy + z * fz)
      const ix = Math.trunc(ax),
        iy = Math.trunc(ay)
      const x0 = ix < 0 ? 0 : ix >= w ? w - 1 : ix
      const y0 = iy < 0 ? 0 : iy >= h ? h - 1 : iy
      const xp = ix + 1 >= w ? w - 1 : ix + 1,
        xm = ix - 1 < 0 ? 0 : ix - 1
      const yp = iy + 1 >= h ? h - 1 : iy + 1,
        ym = iy - 1 < 0 ? 0 : iy - 1
      const cut = az - 0.04
      let free = 0
      if (deep[y0 * w + x0] > cut) free++
      if (deep[y0 * w + xp] > cut) free++
      if (deep[y0 * w + xm] > cut) free++
      if (deep[yp * w + x0] > cut) free++
      if (deep[ym * w + x0] > cut) free++
      if (free < 3) shut[i] = 1
      if (!shut[i]) sun[i] = s
    }
  }
  for (let i = 0; i < n; i++) if (sun[i] <= STEPS[0]) sun[i] = 0
  return { sky, sun }
}

// ---- Pieces and corners.

// Which piece of the whole each triangle belongs to: those that touch are one.
function together(pos, tri) {
  const nVerts = pos.length / 3,
    nTri = tri.length / 3
  const ix = new Int32Array(nVerts),
    iy = new Int32Array(nVerts),
    iz = new Int32Array(nVerts)
  let slots = 16
  while (slots < nVerts * 2) slots <<= 1
  const mask = slots - 1
  const slot = new Int32Array(slots).fill(-1)
  const ux = new Int32Array(nVerts),
    uy = new Int32Array(nVerts),
    uz = new Int32Array(nVerts)
  const owner = new Int32Array(nVerts)
  let count = 0
  for (let i = 0; i < nVerts; i++) {
    const x = rnd(pos[3 * i] * 2000) | 0
    const y = rnd(pos[3 * i + 1] * 2000) | 0
    const z = rnd(pos[3 * i + 2] * 2000) | 0
    ix[i] = x
    iy[i] = y
    iz[i] = z
    let h = (Math.imul(x, 73856093) ^ Math.imul(y, 19349663) ^ Math.imul(z, 83492791)) & mask
    let id = -1
    while (slot[h] >= 0) {
      const u = slot[h]
      if (ux[u] === x && uy[u] === y && uz[u] === z) {
        id = u
        break
      }
      h = (h + 1) & mask
    }
    if (id < 0) {
      id = count
      ux[id] = x
      uy[id] = y
      uz[id] = z
      slot[h] = id
      count++
    }
    owner[i] = id
  }
  const order = new Int32Array(count)
  for (let i = 0; i < count; i++) order[i] = i
  order.sort((a, b) => ux[a] - ux[b] || uy[a] - uy[b] || uz[a] - uz[b])
  const place = new Int32Array(count)
  for (let i = 0; i < count; i++) place[order[i]] = i
  const vert = new Int32Array(nVerts)
  for (let i = 0; i < nVerts; i++) vert[i] = place[owner[i]]
  const parent = new Int32Array(count)
  for (let i = 0; i < count; i++) parent[i] = i
  const find = (a) => {
    while (parent[a] !== a) {
      parent[a] = parent[parent[a]]
      a = parent[a]
    }
    return a
  }
  for (let k = 0; k < nTri; k++) {
    const a = find(vert[tri[3 * k]]),
      b = find(vert[tri[3 * k + 1]]),
      c = find(vert[tri[3 * k + 2]])
    parent[b] = a
    parent[find(c)] = a
  }
  const roots = new Int32Array(nTri)
  const mark = new Int32Array(count).fill(0)
  const list = []
  for (let k = 0; k < nTri; k++) {
    const r = find(vert[tri[3 * k]])
    roots[k] = r
    if (!mark[r]) {
      mark[r] = 1
      list.push(r)
    }
  }
  list.sort((a, b) => a - b)
  const rank = new Int32Array(count)
  for (let i = 0; i < list.length; i++) rank[list[i]] = i
  const piece = new Int32Array(nTri)
  for (let k = 0; k < nTri; k++) piece[k] = rank[roots[k]]
  return { piece, count: list.length }
}

// A triangle's corners go round anticlockwise before whoever sees its face.
function turnedRight(pos, nrm, tri) {
  for (let k = 0; k < tri.length; k += 3) {
    const a = tri[k] * 3,
      b = tri[k + 1] * 3,
      c = tri[k + 2] * 3
    const ux = pos[b] - pos[a],
      uy = pos[b + 1] - pos[a + 1],
      uz = pos[b + 2] - pos[a + 2]
    const vx = pos[c] - pos[a],
      vy = pos[c + 1] - pos[a + 1],
      vz = pos[c + 2] - pos[a + 2]
    const fx = uy * vz - uz * vy,
      fy = uz * vx - ux * vz,
      fz = ux * vy - uy * vx
    const nx = nrm[a] + nrm[b] + nrm[c],
      ny = nrm[a + 1] + nrm[b + 1] + nrm[c + 1],
      nz = nrm[a + 2] + nrm[b + 2] + nrm[c + 2]
    if (fx * nx + fy * ny + fz * nz < 0) {
      const t = tri[k + 1]
      tri[k + 1] = tri[k + 2]
      tri[k + 2] = t
    }
  }
}

function partOf(pos, nVerts, tri, piece, pieceCount) {
  const part = new Int32Array(nVerts)
  let top = 0.1
  for (let i = 1; i < nVerts * 3; i += 3) if (pos[i] > top) top = pos[i]
  const low = new Float64Array(pieceCount)
  low.fill(Infinity)
  for (let k = 0; k < tri.length / 3; k++) {
    const p = piece[k],
      y = Math.min(pos[tri[3 * k] * 3 + 1], pos[tri[3 * k + 1] * 3 + 1], pos[tri[3 * k + 2] * 3 + 1])
    if (y < low[p]) low[p] = y
  }
  const value = new Int32Array(pieceCount)
  for (let k = 0; k < pieceCount; k++) value[k] = Math.trunc(clip(low[k] / top, 0, 1) * 255) * 128 + ((k * 53 + 11) % 128)
  for (let k = 0; k < tri.length / 3; k++) {
    const v = value[piece[k]]
    part[tri[3 * k]] = v
    part[tri[3 * k + 1]] = v
    part[tri[3 * k + 2]] = v
  }
  return part
}

// Cuts large faces in two where light changes along them more than their corners tell.
function split(g, maps, room, rounds) {
  for (let round = 0; round < rounds; round++) {
    const m = g.m,
      n = g.n
    const lit0 = light(maps, g.pos, g.nrm, n)
    const side = new Int32Array(m),
      e0 = new Int32Array(m),
      e1 = new Int32Array(m)
    const length = new Float64Array(m),
      mid = new Float64Array(m * 3),
      mn = new Float64Array(m * 3)
    const pos = g.pos,
      nrm = g.nrm,
      tri = g.tri
    for (let t = 0; t < m; t++) {
      const a = tri[3 * t],
        b = tri[3 * t + 1],
        c = tri[3 * t + 2]
      const le = (x, y) => Math.hypot(pos[3 * x] - pos[3 * y], pos[3 * x + 1] - pos[3 * y + 1], pos[3 * x + 2] - pos[3 * y + 2])
      const l0 = le(a, b),
        l1 = le(b, c),
        l2 = le(c, a)
      let s = 0,
        len = l0,
        x = a,
        y = b
      if (l1 > len) {
        s = 1
        len = l1
        x = b
        y = c
      }
      if (l2 > len) {
        s = 2
        len = l2
        x = c
        y = a
      }
      side[t] = s
      e0[t] = x
      e1[t] = y
      length[t] = len
      for (let i = 0; i < 3; i++) mid[3 * t + i] = (pos[3 * x + i] + pos[3 * y + i]) * 0.5
      const mx = nrm[3 * x] + nrm[3 * y],
        my = nrm[3 * x + 1] + nrm[3 * y + 1],
        mz = nrm[3 * x + 2] + nrm[3 * y + 2]
      const l = Math.max(Math.hypot(mx, my, mz), 1e-9)
      mn[3 * t] = mx / l
      mn[3 * t + 1] = my / l
      mn[3 * t + 2] = mz / l
    }
    const lit1 = light(maps, mid, mn, m)
    const want = new Float64Array(m)
    let any = 0
    for (let t = 0; t < m; t++) {
      const x = e0[t],
        y = e1[t],
        len = length[t]
      const off =
        Math.abs(lit1.sky[t] - (lit0.sky[x] + lit0.sky[y]) * 0.5) +
        0.35 * Math.min(Math.abs(lit1.sun[t] - (lit0.sun[x] + lit0.sun[y]) * 0.5), 1.0)
      if (len > 0.22 && off * len > 0.055) {
        want[t] = off * len
        any++
      }
    }
    const spare = room - m
    if (spare <= 0 || any === 0) break
    const cand = new Int32Array(any)
    let at = 0
    for (let t = 0; t < m; t++) if (want[t] > 0) cand[at++] = t
    cand.sort((a, b) => want[b] - want[a])
    const take = Math.min(spare, any)
    for (let q = 0; q < take; q++) {
      const t = cand[q],
        id = g.n++
      for (let i = 0; i < 3; i++) {
        g.pos[3 * id + i] = mid[3 * t + i]
        g.nrm[3 * id + i] = mn[3 * t + i]
      }
      const x = e0[t],
        y = e1[t],
        s = side[t]
      g.uv[2 * id] = (g.uv[2 * x] + g.uv[2 * y]) * 0.5
      g.uv[2 * id + 1] = (g.uv[2 * x + 1] + g.uv[2 * y + 1]) * 0.5
      g.mat[id] = g.mat[x]
      g.part[id] = g.part[x]
      g.tag[id] = g.tag[x]
      const other = tri[3 * t + ((s + 2) % 3)]
      tri[3 * t] = x
      tri[3 * t + 1] = id
      tri[3 * t + 2] = other
      const nt = g.m++
      tri[3 * nt] = id
      tri[3 * nt + 1] = y
      tri[3 * nt + 2] = other
    }
  }
}

// ---- Packing.

function stuffFlag(name) {
  let f = name === 'window' ? 1 : name === 'own' ? 2 : SHARP_FIRE.has(name) ? 4 : METAL.has(name) ? 8 : 0
  f |= CROP[name] ?? 0
  return f
}

// Corners and triangles as the shader takes them.
function packed(g, stuffName, stuffFlagOf) {
  const n = g.n,
    m = g.m
  const tmp = new Uint8Array(n * 20)
  const dv = new DataView(tmp.buffer)
  for (let i = 0; i < n; i++) {
    const o = i * 20
    dv.setInt16(o, clip(rnd(g.pos[3 * i] * 4096), -32767, 32767), true)
    dv.setInt16(o + 2, clip(rnd(g.pos[3 * i + 1] * 4096), -32767, 32767), true)
    dv.setInt16(o + 4, clip(rnd(g.pos[3 * i + 2] * 4096), -32767, 32767), true)
    dv.setInt16(o + 6, g.part[i], true)
    const nx = g.nrm[3 * i],
      ny = g.nrm[3 * i + 1],
      nz = g.nrm[3 * i + 2]
    const l = Math.max(Math.hypot(nx, ny, nz), 1e-9)
    dv.setInt8(o + 8, rnd((nx / l) * 127))
    dv.setInt8(o + 9, rnd((ny / l) * 127))
    dv.setInt8(o + 10, rnd((nz / l) * 127))
    dv.setInt8(o + 11, rnd(clip(g.sky[i], 0, 1) * 127))
    dv.setInt16(o + 12, clip(rnd(g.uv[2 * i] * 2048), -32767, 32767), true)
    dv.setInt16(o + 14, clip(rnd(g.uv[2 * i + 1] * 2048), -32767, 32767), true)
    tmp[o + 16] = stuffName[g.mat[i]]
    tmp[o + 17] = rnd(clip(g.sun[i] / 2.5, 0, 1) * 255)
    tmp[o + 18] = stuffFlagOf[g.mat[i]] | (g.tag[i] > 0 ? 16 : 0)
    tmp[o + 19] = g.tag[i]
  }
  let slots = 16
  while (slots < n * 2) slots <<= 1
  const mask = slots - 1
  const slot = new Int32Array(slots).fill(-1)
  const uid = new Int32Array(n),
    first = new Int32Array(n)
  const hashAt = (o) => {
    let h = 2166136261
    for (let k = 0; k < 20; k++) h = Math.imul(h ^ tmp[o + k], 16777619)
    return h >>> 0
  }
  let count = 0
  for (let i = 0; i < n; i++) {
    const o = i * 20
    let h = hashAt(o) & mask
    let id = -1
    while (slot[h] >= 0) {
      const u = slot[h],
        f = first[u] * 20
      let same = true
      for (let k = 0; k < 20; k++)
        if (tmp[o + k] !== tmp[f + k]) {
          same = false
          break
        }
      if (same) {
        id = u
        break
      }
      h = (h + 1) & mask
    }
    if (id < 0) {
      id = count
      first[count] = i
      slot[h] = count
      count++
    }
    uid[i] = id
  }
  const triU = new Int32Array(m * 3)
  let kept = 0
  for (let k = 0; k < m; k++) {
    const a = uid[g.tri[3 * k]],
      b = uid[g.tri[3 * k + 1]],
      c = uid[g.tri[3 * k + 2]]
    if (a !== b && b !== c && c !== a) {
      triU[3 * kept] = a
      triU[3 * kept + 1] = b
      triU[3 * kept + 2] = c
      kept++
    }
  }
  const order = new Int32Array(count).fill(-1)
  const list = new Int32Array(count)
  let used = 0
  for (let j = 0; j < kept * 3; j++) {
    const u = triU[j]
    if (order[u] < 0) {
      order[u] = used
      list[used] = u
      used++
    }
  }
  if (used > 65535) throw new Error(`Too many corners: ${used} (the most is 65535)`)
  const v = new Uint8Array(used * 20)
  for (let i = 0; i < used; i++) {
    const u = list[i],
      from = first[u] * 20
    v.set(tmp.subarray(from, from + 20), i * 20)
  }
  const ti = new Uint8Array(kept * 6)
  const idv = new DataView(ti.buffer)
  for (let j = 0; j < kept * 3; j++) idv.setUint16(j * 2, order[triU[j]], true)
  return { v, i: ti, corners: used, triangles: kept }
}

// ---- Taking out corners nobody would miss.

function addQ(dst, d, src, s) {
  for (let k = 0; k < QS; k++) dst[d + k] += src[s + k]
}

function offQ(q, qo, v, vo) {
  let e = q[qo + QC]
  let k = qo
  for (let i = 0; i < D; i++) {
    const vi = v[vo + i]
    let s = 0
    for (let j = 0; j < i; j++) s += q[k++] * v[vo + j]
    e += vi * (2 * s + q[k++] * vi + 2 * q[qo + QB + i])
  }
  return e > 0 ? e : 0
}

// A plane's quadric over the twelve numbers that tell what a corner is.
function planeQ(one, v, p0, e1, e2, w) {
  let p1 = 0,
    p2 = 0,
    pp = 0
  for (let i = 0; i < D; i++) {
    const x = v[p0 + i]
    p1 += x * e1[i]
    p2 += x * e2[i]
    pp += x * x
  }
  let k = 0
  for (let i = 0; i < D; i++) {
    for (let j = 0; j <= i; j++) one[k++] += w * ((i === j ? 1 : 0) - e1[i] * e1[j] - e2[i] * e2[j])
    one[QB + i] += w * (p1 * e1[i] + p2 * e2[i] - v[p0 + i])
  }
  one[QC] += w * (pp - p1 * p1 - p2 * p2)
  one[QW] += w
}

// The rim quadric: only the place counts, so only the first three numbers do.
function rimQ(one, v, p0, e, w) {
  let p1 = 0,
    pp = 0
  const x0 = v[p0],
    x1 = v[p0 + 1],
    x2 = v[p0 + 2]
  p1 = x0 * e[0] + x1 * e[1] + x2 * e[2]
  pp = x0 * x0 + x1 * x1 + x2 * x2
  let k = 0
  for (let i = 0; i < 3; i++) {
    for (let j = 0; j <= i; j++) one[k++] += w * ((i === j ? 1 : 0) - e[i] * e[j])
    one[QB + i] += w * (p1 * e[i] - v[p0 + i])
  }
  one[QC] += w * (pp - p1 * p1)
  one[QW] += w
}

// Garland and Heckbert's quadrics, taking corners out until each would be missed.
function fewerCore(v, place, kind, n, places, t, m) {
  const q = new Float64Array(n * QS),
    rim = new Float64Array(places * QS)
  const one = new Float64Array(QS),
    e1 = new Float64Array(D),
    e2 = new Float64Array(D),
    e = new Float64Array(3)
  for (let k = 0; k < m; k++) {
    const i0 = t[3 * k],
      i1 = t[3 * k + 1],
      i2 = t[3 * k + 2]
    const p0 = i0 * D,
      p1 = i1 * D,
      p2 = i2 * D
    const ux = v[p1] - v[p0],
      uy = v[p1 + 1] - v[p0 + 1],
      uz = v[p1 + 2] - v[p0 + 2]
    const vx = v[p2] - v[p0],
      vy = v[p2 + 1] - v[p0 + 1],
      vz = v[p2 + 2] - v[p0 + 2]
    const nx = uy * vz - uz * vy,
      ny = uz * vx - ux * vz,
      nz = ux * vy - uy * vx
    const area = 0.5 * Math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12
    let l = 0
    for (let i = 0; i < D; i++) {
      const d = v[p1 + i] - v[p0 + i]
      e1[i] = d
      l += d * d
    }
    l = Math.sqrt(l) + 1e-15
    for (let i = 0; i < D; i++) e1[i] /= l
    let d = 0
    for (let i = 0; i < D; i++) {
      const x = v[p2 + i] - v[p0 + i]
      e2[i] = x
      d += x * e1[i]
    }
    l = 0
    for (let i = 0; i < D; i++) {
      e2[i] -= d * e1[i]
      l += e2[i] * e2[i]
    }
    l = Math.sqrt(l) + 1e-15
    for (let i = 0; i < D; i++) e2[i] /= l
    one.fill(0)
    planeQ(one, v, p0, e1, e2, area)
    addQ(q, i0 * QS, one, 0)
    addQ(q, i1 * QS, one, 0)
    addQ(q, i2 * QS, one, 0)
  }
  const first = new Int32Array(places + 1),
    list = new Int32Array(m * 3)
  const busy = new Int32Array(places),
    goes = new Int32Array(n)
  const stepCost = new Float64Array(places),
    stepFrom = new Int32Array(places),
    stepTo = new Int32Array(places)
  const stepOrder = new Int32Array(places)
  for (let round = 0; round < 60 && m > 0; round++) {
    first.fill(0, 0, places + 1)
    for (let i = 0; i < 3 * m; i++) first[place[t[i]] + 1]++
    for (let i = 0; i < places; i++) first[i + 1] += first[i]
    for (let i = 0; i < places; i++) busy[i] = first[i]
    for (let i = 0; i < 3 * m; i++) list[busy[place[t[i]]]++] = (i / 3) | 0
    if (round === 0) {
      for (let k = 0; k < m; k++) {
        for (let i = 0; i < 3; i++) {
          const a = t[3 * k + i],
            b = t[3 * k + ((i + 1) % 3)]
          const pa = place[a],
            pb = place[b]
          let c = 0
          for (let s = first[pa]; s < first[pa + 1]; s++) {
            const base = list[s] * 3
            if (place[t[base]] === pb) c++
            if (place[t[base + 1]] === pb) c++
            if (place[t[base + 2]] === pb) c++
          }
          if (c > 1) continue
          const q0 = a * D,
            q1 = b * D
          e[0] = v[q1] - v[q0]
          e[1] = v[q1 + 1] - v[q0 + 1]
          e[2] = v[q1 + 2] - v[q0 + 2]
          const len = e[0] * e[0] + e[1] * e[1] + e[2] * e[2]
          if (len < 1e-14) continue
          const r = Math.sqrt(len)
          e[0] /= r
          e[1] /= r
          e[2] /= r
          one.fill(0)
          rimQ(one, v, q0, e, len * 0.5)
          addQ(rim, pa * QS, one, 0)
          addQ(rim, pb * QS, one, 0)
        }
      }
    }
    let some = 0
    for (let p = 0; p < places; p++) {
      const start = first[p],
        end = first[p + 1]
      if (start === end) continue
      let bestCost = 1e30,
        bestFrom = -1,
        bestTo = -1
      for (let s = start; s < end; s++) {
        const base = list[s] * 3
        for (let j = 0; j < 3; j++) {
          const cornerJ = t[base + j],
            to = place[cornerJ]
          if (to === p) continue
          let cost = offQ(rim, p * QS, v, cornerJ * D),
            weight = rim[p * QS + QW],
            fits = 1
          for (let a = start; a < end && fits; a++) {
            const uBase = list[a] * 3
            const u0 = t[uBase],
              u1 = t[uBase + 1],
              u2 = t[uBase + 2]
            let me = -1
            if (place[u0] === p) me = u0
            if (place[u1] === p) me = u1
            if (place[u2] === p) me = u2
            let seen = 0
            for (let b = start; b < a && !seen; b++) {
              const oBase = list[b] * 3
              if (t[oBase] === me || t[oBase + 1] === me || t[oBase + 2] === me) seen = 1
            }
            if (!seen) {
              let on = -1
              for (let b = start; b < end && on < 0; b++) {
                const oBase = list[b] * 3
                const o0 = t[oBase],
                  o1 = t[oBase + 1],
                  o2 = t[oBase + 2]
                if (o0 !== me && o1 !== me && o2 !== me) continue
                if (place[o0] === to) on = o0
                if (place[o1] === to) on = o1
                if (place[o2] === to) on = o2
              }
              if (on < 0 || kind[on] !== kind[me]) {
                fits = 0
                break
              }
              cost += offQ(q, me * QS, v, on * D)
              weight += q[me * QS + QW]
            }
            if (place[u0] === to || place[u1] === to || place[u2] === to) continue
            const cu0 = u0 === me ? cornerJ : u0,
              cu1 = u1 === me ? cornerJ : u1,
              cu2 = u2 === me ? cornerJ : u2
            const w0 = u0 * D,
              w1 = u1 * D,
              w2 = u2 * D
            const n0x = (v[w1 + 1] - v[w0 + 1]) * (v[w2 + 2] - v[w0 + 2]) - (v[w1 + 2] - v[w0 + 2]) * (v[w2 + 1] - v[w0 + 1])
            const n0y = (v[w1 + 2] - v[w0 + 2]) * (v[w2] - v[w0]) - (v[w1] - v[w0]) * (v[w2 + 2] - v[w0 + 2])
            const n0z = (v[w1] - v[w0]) * (v[w2 + 1] - v[w0 + 1]) - (v[w1 + 1] - v[w0 + 1]) * (v[w2] - v[w0])
            const z0 = cu0 * D,
              z1 = cu1 * D,
              z2 = cu2 * D
            const n1x = (v[z1 + 1] - v[z0 + 1]) * (v[z2 + 2] - v[z0 + 2]) - (v[z1 + 2] - v[z0 + 2]) * (v[z2 + 1] - v[z0 + 1])
            const n1y = (v[z1 + 2] - v[z0 + 2]) * (v[z2] - v[z0]) - (v[z1] - v[z0]) * (v[z2 + 2] - v[z0 + 2])
            const n1z = (v[z1] - v[z0]) * (v[z2 + 1] - v[z0 + 1]) - (v[z1 + 1] - v[z0 + 1]) * (v[z2] - v[z0])
            const dot = n0x * n1x + n0y * n1y + n0z * n1z
            const l0 = n0x * n0x + n0y * n0y + n0z * n0z,
              l1 = n1x * n1x + n1y * n1y + n1z * n1z
            if (dot < 0.35 * Math.sqrt(l0 * l1) || l1 < 1e-18) fits = 0
          }
          if (!fits) continue
          cost = Math.sqrt(cost / (weight + 1e-15))
          if (cost < bestCost) {
            bestCost = cost
            bestFrom = p
            bestTo = to
          }
        }
      }
      if (bestFrom >= 0 && bestCost <= BUILT) {
        stepCost[some] = bestCost
        stepFrom[some] = bestFrom
        stepTo[some] = bestTo
        stepOrder[some] = some
        some++
      }
    }
    if (some === 0) break
    stepOrder.subarray(0, some).sort((a, b) => stepCost[a] - stepCost[b])
    busy.fill(0, 0, places)
    for (let i = 0; i < n; i++) goes[i] = i
    let done = 0
    for (let si = 0; si < some && m - 2 * done > 0; si++) {
      const s = stepOrder[si],
        p = stepFrom[s],
        to = stepTo[s]
      let free = 1
      for (let a = first[p]; a < first[p + 1] && free; a++) {
        const base = list[a] * 3
        if (busy[place[t[base]]] || busy[place[t[base + 1]]] || busy[place[t[base + 2]]]) free = 0
      }
      if (!free) continue
      for (let a = first[p]; a < first[p + 1]; a++) {
        const base = list[a] * 3,
          u0 = t[base],
          u1 = t[base + 1],
          u2 = t[base + 2]
        let me = -1,
          on = -1
        if (place[u0] === p) me = u0
        if (place[u1] === p) me = u1
        if (place[u2] === p) me = u2
        if (place[u0] === to) on = u0
        if (place[u1] === to) on = u1
        if (place[u2] === to) on = u2
        busy[place[u0]] = 1
        busy[place[u1]] = 1
        busy[place[u2]] = 1
        if (on >= 0 && goes[me] === me) {
          goes[me] = on
          addQ(q, on * QS, q, me * QS)
        }
      }
      addQ(rim, to * QS, rim, p * QS)
      done++
    }
    if (done === 0) break
    let left = 0
    for (let k = 0; k < m; k++) {
      const a = goes[t[3 * k]],
        b = goes[t[3 * k + 1]],
        c = goes[t[3 * k + 2]]
      if (place[a] === place[b] || place[b] === place[c] || place[c] === place[a]) continue
      t[3 * left] = a
      t[3 * left + 1] = b
      t[3 * left + 2] = c
      left++
    }
    m = left
  }
  return m
}

function median(a) {
  a.sort((x, y) => x - y)
  const n = a.length
  return n % 2 ? a[(n - 1) >> 1] : (a[n / 2 - 1] + a[n / 2]) * 0.5
}

// What is built, with every corner nobody would miss taken out.
function fewerBuilt(v, i) {
  const n = v.length / 20,
    m0 = i.length / 6
  const dv = new DataView(v.buffer, v.byteOffset, v.byteLength)
  const px = new Int16Array(n),
    py = new Int16Array(n),
    pz = new Int16Array(n)
  const part = new Int32Array(n),
    nx = new Int8Array(n),
    ny = new Int8Array(n),
    nz = new Int8Array(n)
  const sky = new Int8Array(n),
    uu = new Int16Array(n),
    vv = new Int16Array(n)
  const stuff = new Uint8Array(n),
    sun = new Uint8Array(n),
    flag = new Uint8Array(n),
    tag = new Uint8Array(n)
  const pos = new Float64Array(n * 3)
  for (let k = 0; k < n; k++) {
    const o = k * 20
    px[k] = dv.getInt16(o, true)
    py[k] = dv.getInt16(o + 2, true)
    pz[k] = dv.getInt16(o + 4, true)
    part[k] = dv.getInt16(o + 6, true)
    nx[k] = dv.getInt8(o + 8)
    ny[k] = dv.getInt8(o + 9)
    nz[k] = dv.getInt8(o + 10)
    sky[k] = dv.getInt8(o + 11)
    uu[k] = dv.getInt16(o + 12, true)
    vv[k] = dv.getInt16(o + 14, true)
    stuff[k] = v[o + 16]
    sun[k] = v[o + 17]
    flag[k] = v[o + 18]
    tag[k] = v[o + 19]
    pos[3 * k] = px[k] / 4096
    pos[3 * k + 1] = py[k] / 4096
    pos[3 * k + 2] = pz[k] / 4096
  }
  const tri0 = new Int32Array(m0 * 3)
  for (let k = 0; k < m0 * 3; k++) tri0[k] = i[2 * k] | (i[2 * k + 1] << 8)
  const whole = together(pos, tri0)
  const most = shownCounts(pos, tri0, m0, ROUND)
  const sum = new Float64Array(whole.count)
  for (let k = 0; k < m0; k++) sum[whole.piece[k]] += most[k]
  let m = 0
  const t = new Int32Array(m0 * 3)
  for (let k = 0; k < m0; k++) {
    if (sum[whole.piece[k]] < SPECK) continue
    t[3 * m] = tri0[3 * k]
    t[3 * m + 1] = tri0[3 * k + 1]
    t[3 * m + 2] = tri0[3 * k + 2]
    m++
  }
  const long = new Float64Array(256).fill(1)
  const present = new Uint8Array(256)
  const ratios = Array.from({ length: 256 }, () => [])
  for (let k = 0; k < m; k++) {
    const a = t[3 * k],
      b = t[3 * k + 1],
      ms = stuff[a]
    present[ms] = 1
    const d = Math.hypot(pos[3 * a] - pos[3 * b], pos[3 * a + 1] - pos[3 * b + 1], pos[3 * a + 2] - pos[3 * b + 2])
    const w = Math.hypot((uu[a] - uu[b]) / 2048, (vv[a] - vv[b]) / 2048)
    if (w > 1e-4 && d > 1e-4) ratios[ms].push(d / w)
  }
  for (let k = 0; k < 256; k++) if (present[k]) long[k] = ratios[k].length ? median(ratios[k]) : 0.5
  const what = new Float64Array(n * D)
  for (let k = 0; k < n; k++) {
    const w = k * D,
      ls = long[stuff[k]] * 0.5
    what[w] = pos[3 * k]
    what[w + 1] = pos[3 * k + 1]
    what[w + 2] = pos[3 * k + 2]
    what[w + 3] = (nx[k] / 127) * 0.03
    what[w + 4] = (ny[k] / 127) * 0.03
    what[w + 5] = (nz[k] / 127) * 0.03
    what[w + 6] = (uu[k] / 2048) * ls
    what[w + 7] = (vv[k] / 2048) * ls
    what[w + 8] = (sky[k] / 127) * 0.06
    what[w + 9] = (sun[k] / 255) * 0.05
  }
  const kinds = new Map(),
    kind = new Int32Array(n)
  let kc = 0
  for (let k = 0; k < n; k++) {
    const key = (((part[k] & 0xffff) * 256 + stuff[k]) * 256 + flag[k]) * 256 + tag[k]
    let id = kinds.get(key)
    if (id === undefined) {
      id = kc++
      kinds.set(key, id)
    }
    kind[k] = id
  }
  const place = new Int32Array(n)
  let places = 0
  {
    let slots = 16
    while (slots < n * 2) slots <<= 1
    const mask = slots - 1,
      slot = new Int32Array(slots).fill(-1)
    const keys = new Int32Array(n * 3)
    for (let k = 0; k < n; k++) {
      const x = px[k],
        y = py[k],
        z = pz[k]
      let h = (Math.imul(x, 73856093) ^ Math.imul(y, 19349663) ^ Math.imul(z, 83492791)) & mask
      let id = -1
      while (slot[h] >= 0) {
        const u = slot[h]
        if (keys[3 * u] === x && keys[3 * u + 1] === y && keys[3 * u + 2] === z) {
          id = u
          break
        }
        h = (h + 1) & mask
      }
      if (id < 0) {
        id = places
        keys[3 * id] = x
        keys[3 * id + 1] = y
        keys[3 * id + 2] = z
        slot[h] = id
        places++
      }
      place[k] = id
    }
  }
  const t2 = new Int32Array(m * 3)
  let m2 = 0
  for (let k = 0; k < m; k++) {
    const a = t[3 * k],
      b = t[3 * k + 1],
      c = t[3 * k + 2]
    const pa = place[a],
      pb = place[b],
      pc = place[c]
    if (pa === pb || pb === pc || pc === pa) continue
    t2[3 * m2] = a
    t2[3 * m2 + 1] = b
    t2[3 * m2 + 2] = c
    m2++
  }
  const left = fewerCore(what, place, kind, n, places, t2, m2)
  const newId = new Int32Array(n).fill(-1),
    order = new Int32Array(n)
  let used = 0
  const outI = new Uint8Array(left * 6)
  for (let k = 0; k < left * 3; k++) {
    const c = t2[k]
    let id = newId[c]
    if (id < 0) {
      id = used
      newId[c] = id
      order[used] = c
      used++
    }
    const o = k * 2
    outI[o] = id & 255
    outI[o + 1] = id >> 8
  }
  const outV = new Uint8Array(used * 20)
  for (let k = 0; k < used; k++) {
    const from = order[k] * 20
    outV.set(v.subarray(from, from + 20), k * 20)
  }
  return { v: outV, i: outI, corners: used, triangles: left }
}

// ---- The whole of a building.

/** Bakes one raw shape to its near and far packed shapes, with the light on them. */
export function bake(raw, { names, near, far, draft = false }) {
  const began = clock()
  const nVerts = raw.corners,
    nTri = raw.triangles
  const pos = Float64Array.from(raw.pos)
  const nrm = Float64Array.from(raw.nrm)
  const uv = Float64Array.from(raw.uv)
  const tri = Int32Array.from(raw.tri)
  const mat = Uint8Array.from(raw.stuff)
  const tag = Uint8Array.from(raw.tag)
  const stuffName = raw.stuffs.map((s) => {
    const at = names.indexOf(s)
    if (at < 0) throw new Error(`Unknown stuff: ${s}`)
    return at
  })
  const stuffFlagOf = raw.stuffs.map(stuffFlag)
  let lo0 = Infinity,
    hi0 = -Infinity,
    lo2 = Infinity,
    hi2 = -Infinity,
    hi1 = -Infinity
  for (let i = 0; i < nVerts; i++) {
    const x = pos[3 * i],
      y = pos[3 * i + 1],
      z = pos[3 * i + 2]
    if (x < lo0) lo0 = x
    if (x > hi0) hi0 = x
    if (y > hi1) hi1 = y
    if (z < lo2) lo2 = z
    if (z > hi2) hi2 = z
  }
  const high = hi1,
    wide = Math.max(Math.abs(lo0), hi0, Math.abs(lo2), hi2)
  turnedRight(pos, nrm, tri)
  const piece = together(pos, tri)
  const part = partOf(pos, nVerts, tri, piece.piece, piece.count)
  const most = shownCounts(pos, tri, nTri, draft ? 12 : ROUND)
  const maps = makeMaps(pos, tri, nTri, draft)

  const level = (room, factor, least, cut) => {
    let pick = []
    for (let t = 0; t < nTri; t++) if (most[t] >= least) pick.push(t)
    pick.sort((a, b) => most[b] - most[a])
    pick = pick.slice(0, Math.trunc(room * factor))
    pick.sort((a, b) => a - b)
    const flag = new Uint8Array(nVerts)
    for (const t of pick) {
      flag[tri[3 * t]] = 1
      flag[tri[3 * t + 1]] = 1
      flag[tri[3 * t + 2]] = 1
    }
    const remap = new Int32Array(nVerts)
    let used = 0
    for (let i = 0; i < nVerts; i++) if (flag[i]) remap[i] = used++
    const cap = used + (cut ? room : 0)
    const g = {
      n: used,
      m: pick.length,
      pos: new Float64Array(cap * 3),
      nrm: new Float64Array(cap * 3),
      uv: new Float64Array(cap * 2),
      mat: new Uint8Array(cap),
      part: new Int32Array(cap),
      tag: new Uint8Array(cap),
      tri: new Int32Array(Math.max(1, pick.length, room) * 3),
    }
    for (let i = 0; i < nVerts; i++) {
      if (!flag[i]) continue
      const j = remap[i]
      for (let c = 0; c < 3; c++) {
        g.pos[3 * j + c] = pos[3 * i + c]
        g.nrm[3 * j + c] = nrm[3 * i + c]
      }
      g.uv[2 * j] = uv[2 * i]
      g.uv[2 * j + 1] = uv[2 * i + 1]
      g.mat[j] = mat[i]
      g.part[j] = part[i]
      g.tag[j] = tag[i]
    }
    for (let k = 0; k < pick.length; k++) {
      const t = pick[k]
      g.tri[3 * k] = remap[tri[3 * t]]
      g.tri[3 * k + 1] = remap[tri[3 * t + 1]]
      g.tri[3 * k + 2] = remap[tri[3 * t + 2]]
    }
    if (cut) split(g, maps, room, draft ? 1 : 5)
    const lit = light(maps, g.pos, g.nrm, g.n)
    g.sky = lit.sky
    g.sun = lit.sun
    for (let i = 0; i < g.n; i++) if (g.pos[3 * i + 1] < 0.012) g.pos[3 * i + 1] = -0.3
    const minU = new Float64Array(32768),
      minV = new Float64Array(32768),
      on = new Uint8Array(32768)
    const seenParts = []
    for (let i = 0; i < g.n; i++) {
      const k = g.part[i]
      if (!on[k]) {
        on[k] = 1
        seenParts.push(k)
        minU[k] = Infinity
        minV[k] = Infinity
      }
      if (g.uv[2 * i] < minU[k]) minU[k] = g.uv[2 * i]
      if (g.uv[2 * i + 1] < minV[k]) minV[k] = g.uv[2 * i + 1]
    }
    for (const k of seenParts) {
      minU[k] = Math.floor(minU[k])
      minV[k] = Math.floor(minV[k])
    }
    for (let i = 0; i < g.n; i++) {
      const k = g.part[i]
      g.uv[2 * i] -= minU[k]
      g.uv[2 * i + 1] -= minV[k]
    }
    const made = packed(g, stuffName, stuffFlagOf)
    return cut && !draft ? fewerBuilt(made.v, made.i) : made
  }

  const nearOut = level(near, 0.86, 3, true)
  const farOut = draft ? null : level(far, 1.0, 14, false)
  return { near: nearOut, far: farOut, high, wide, ms: clock() - began }
}
