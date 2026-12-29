// The practice ground seen from above, and judged. `node workshop/arena.mjs PROGRAM OUT SCENE[,SCENE..]|all [SECONDS]` plays each scene of
// arena/main.blood, writes OUT/SCENE.png (a picture a second) and says what is wrong with how they move:
//   pressed   share of the time somebody wants to go on and does not get on (running against a wall)
//   jerky     turns of more than 100 degrees within three tenths of a second, for each of them in a minute
//   spins     how far they turn in all, in degrees a second
//   idle      share of the time that hands which have nobody in reach stand still after the first ten seconds' charge
//   near      share of the time somebody is closer than a body's width to somebody else
//   jump      the greatest jump in one frame, as a share of the running pace over that frame (never above 1.6)
//   slot      mean distance in tiles from their place in the ranks, or from their post up on a wall
//   bows      share of the time those who shoot are on their way after the first ten seconds
// and whether that is within what COMBAT.md wants of the scene (TARGETS): `ok`, or what missed it.
import { execFile, spawnSync } from 'node:child_process'
import { promisify } from 'node:util'
import { mkdirSync, readFileSync, readdirSync } from 'node:fs'
const [program, out, scenes = 'line', secs = '90'] = process.argv.slice(2)
mkdirSync(out, { recursive: true })
const SIDE = 330, COLS = 5
// At most so much of each; `fell1`, `fell2`: at least so many of that side; `within`: over in so many seconds.
const TARGETS = {
  line: { near: 2, jump: 1.6, idle: 30 }, flank: { near: 8, jump: 1.6, idle: 20 }, set: { near: 2, jump: 1.6 },
  charge: { pressed: 4, jump: 1.6 }, riders: { pressed: 4, jump: 1.6 }, high: { jump: 1.6, bows: 15 },
  storm: { near: 8, jump: 1.6, bows: 15, fell1: 3, fell2: 3 }, raid: { bows: 15, within: 30 }, big: { idle: 35, ms: 1, near: 8 },
}
// With a folder in place of a program: the trials the whole game has played through and written there (app/tests/trials_slow_tests.blood).
const folder = program.endsWith('/')
const names = scenes !== 'all' ? scenes.split(',') : folder ? readdirSync(program).filter(f => f.endsWith('.txt')).map(f => f.slice(0, -4)) : Object.keys(TARGETS)
const played = await Promise.all(names.map(async scene => [scene, folder ? readFileSync(program + scene + '.txt', 'utf8') : (await promisify(execFile)(program, [scene, secs], { maxBuffer: 1 << 30 })).stdout]))
for (const [scene, told] of played) {
  const lines = told.split('\n')
  let measured = ''
  const walls = [], posts = [], frames = [], coords = []
  const under = new Map(), leaps = [], blinks = [], turns = [], held = [0, 0, 0]
  for (const l of lines) {
    const [k, ...n] = l.split(' '), v = n.map(Number)
    if (k === 'U') { under.set(n[1], (under.get(n[1]) ?? 0) + 1); continue }
    if (k === 'M') { measured = l; continue }
    if (k === 'B') { walls.push(v); coords.push(v[0] + 1, v[1] + 1) }
    else if (k === 'P') { posts.push(v); coords.push(v[0] + 1, v[1] + 1) }
    else if (k === 'F') frames.push({ all: [], down: [], arrows: [], ways: [] })
    else if (k === 'A') { frames.at(-1).all.push({ key: v[0], side: v[1], x: v[2], y: v[3], way: v[4], pace: v[5], wish: v[6], off: v[7], busy: v[8], kind: v[9], drill: v[10] ?? 99, place: v[11] ?? 0, lift: v[12] ?? 0 }); coords.push(v[2] + 1, v[3] + 1) }
    else if (k === 'L') frames.at(-1).ways.push(v)
    else if (k === 'S') { frames.at(-1).arrows.push(v) }
    else if (k === 'J') { leaps.push(v); held[v[3] === v[4] ? (v[3] ? 1 : 0) : 2]++ }
    else if (k === 'G') blinks.push(v)
    else if (k === 'T') turns.push(v)
    else if (k === 'D') frames.at(-1).down.push(v)
  }
  // All of the ground from its corner on; of the whole game's land only that part where they are.
  coords.sort((a, b) => a - b)
  let left = -0.5, top = -0.5, maxv = Math.max(19, coords[Math.floor(coords.length * 0.98)] ?? 19)
  if (folder) {
    const some = frames.flatMap(f => f.all.filter(a => a.side < 3 && a.drill !== 99 || a.kind === 2)), part = (k, q) => some.map(a => a[k]).sort((a, b) => a - b)[Math.floor(some.length * q)] ?? 0
    const [x0, x1, y0, y1] = [part('x', 0.02), part('x', 0.98), part('y', 0.02), part('y', 0.98)]
    maxv = Math.max(10, x1 - x0 + 3, y1 - y0 + 3); left = (x0 + x1 - maxv) / 2; top = (y0 + y1 - maxv) / 2
  }
  const SCALE = (SIDE - 14) / maxv
  let n = 0, pressed = 0, spins = 0, idle = 0, hands = 0, near = 0, jerks = 0, slot_sum = 0, slot_n = 0, jump = 0, bows = 0, walks = 0
  let jumped = ''
  const nears = { ground: 0, ladder: 0, up: 0 }
  const was = new Map()
  frames.forEach((f, t) => {
    for (const a of f.all) {
      n++
      slot_sum += a.place; slot_n++
      const b = was.get(a.key) ?? []
      if (a.wish > 0.5 && a.pace < 0.2) pressed++
      if (b.length) {
        let d = a.way - b.at(-1).way; d -= Math.round(d / 6.2831853) * 6.2831853; spins += Math.abs(d) * 57.3 * 10
        const step = Math.hypot(a.x - b.at(-1).x, a.y - b.at(-1).y)
        const pace = Math.max(a.pace, b.at(-1).pace)
        if (pace > 0.3 && t > 0) { const j = step / (pace * 0.1); if (j > jump) { jump = j; jumped = `${a.key} at ${(t / 10).toFixed(1)} s` } }
        if (t > 100 && a.kind === 3) { bows++; if (step > 0.04) walks++ }
      }
      if (b.length > 3) { const o = b.at(-1), p = b.at(-4); const d1 = [a.x - o.x, a.y - o.y], d0 = [b.at(-3).x - p.x, b.at(-3).y - p.y], l = Math.hypot(...d1) * Math.hypot(...d0); if (l > 0.0016 && (d1[0] * d0[0] + d1[1] * d0[1]) / l < -0.2 && a.kind !== 1) jerks++ }
      if (t > 60 && a.kind === 0 && a.off < 50) { hands++; if (a.off > 1.35 && a.pace < 0.15 && a.busy === 0) idle++ }
      if (f.all.some(o => o !== a && Math.abs(o.lift - a.lift) < 5 && Math.hypot(o.x - a.x, o.y - a.y) < 0.30)) { near++; nears[a.lift > 30 ? 'up' : a.lift > 1 ? 'ladder' : 'ground']++ }
      b.push(a); if (b.length > 8) b.shift(); was.set(a.key, b)
    }
  })
  const pc = (a, b) => (100 * a / Math.max(b, 1)).toFixed(1) + '%'
  const num = k => +(new RegExp(`${k}=([\\d.]+)`).exec(measured)?.[1] ?? 0)
  const is = { pressed: 100 * pressed / n, near: 100 * near / n, idle: 100 * idle / Math.max(hands, 1), jump, bows: 100 * walks / Math.max(bows, 1), ms: num('ms_per_step'), within: num('secs'), fell1: num('lost1'), fell2: num('lost2') }
  const missed = Object.entries(TARGETS[scene] ?? {}).filter(([k, v]) => k.startsWith('fell') ? is[k] < v : is[k] > v).map(([k, v]) => `${k} ${+is[k].toFixed(1)}, wanted ${v}${k === 'jump' ? ' (' + jumped + ')' : ''}`)
  console.log(measured + '\n  ' + (missed.length ? 'MISSED ' + missed.join('; ') : 'ok'))
  console.log('  '.padEnd(2), 'pressed', pc(pressed, n), ' jerky', (jerks / (n / 600)).toFixed(1), ' spins', (spins / n).toFixed(0), ' idle', pc(idle, hands), ' near', pc(near, n), lines.some(l => l[0] === 'L') ? `(${Object.entries(nears).map(([k, v]) => k + ' ' + pc(v, n)).join(', ')})` : '', ' jump', jump.toFixed(2) + 'x', ' slot', (slot_sum / Math.max(slot_n, 1)).toFixed(2), ' bows', pc(walks, bows), ' left', [1, 2].map(s => frames.at(-1).all.filter(a => a.side === s).length).join(':'))
  if (folder) {
    const some = (all, tell) => { const who = new Set(all.map(v => v[0])); return all.length + (all.length ? ` by ${who.size}: ` + all.slice(0, 5).map(tell).join(', ') : '') }
    console.log('   under blows', [...under.values()].reduce((a, b) => a + b, 0) / 60, 's:', [...under].sort((a, b) => b[1] - a[1]).slice(0, 4).map(([w, c]) => w + ' ' + (c / 60).toFixed(1)).join(', '))
    console.log('   leaps', some(leaps, v => `${v[0]} ${v[2].toFixed(1)} at ${(v[1] / 60).toFixed(1)}`), `(on the map ${held[0]}, in the fight ${held[1]}, between ${held[2]})`)
    console.log('   gone and back', some(blinks, v => `${v[0]} for ${(v[2] / 60).toFixed(1)} s, ${v[3].toFixed(1)} off, at ${(v[1] / 60).toFixed(1)}`), ' snapped round', some(turns, v => `${v[0]} ${v[2].toFixed(0)}° at ${(v[1] / 60).toFixed(1)}`))
  }
  // The pictures.
  const shots = frames.filter((_, t) => t % (folder ? 25 : 10) === 0), rows = Math.ceil(shots.length / COLS), W = COLS * SIDE, H = rows * SIDE
  const px = Buffer.alloc(W * H * 3, 38)
  const dot = (ox, oy, x, y, r, c) => { for (let j = Math.floor(y - r); j <= y + r; j++) for (let i = Math.floor(x - r); i <= x + r; i++) if (i >= 0 && j >= 0 && i < SIDE - 2 && j < SIDE - 2 && (i - x) ** 2 + (j - y) ** 2 <= r * r) { const k = ((oy + j) * W + ox + i) * 3; px[k] = c[0]; px[k + 1] = c[1]; px[k + 2] = c[2] } }
  shots.forEach((f, s) => {
    const ox = (s % COLS) * SIDE, oy = Math.floor(s / COLS) * SIDE, atx = v => (v - left) * SCALE, aty = v => (v - top) * SCALE
    for (let j = 0; j < SIDE - 2; j++) for (let i = 0; i < SIDE - 2; i++) { const k = ((oy + j) * W + ox + i) * 3; px[k] = 58; px[k + 1] = 62; px[k + 2] = 50 }
    for (const [x, y] of walls) for (let j = -SCALE / 2; j < SCALE / 2; j++) for (let i = -SCALE / 2; i < SCALE / 2; i++) dot(ox, oy, atx(x) + i, aty(y) + j, 0.6, [120, 116, 110])
    for (const [x, y, r] of posts) dot(ox, oy, atx(x), aty(y), r * SCALE + 1, [40, 110, 50])
    for (const [x, y, u, v, stands] of f.ways) for (let k = 0; k <= 14; k++) dot(ox, oy, atx(x + (u - x) * k / 14), aty(y + (v - y) * k / 14), 1.2, stands ? [225, 185, 90] : [130, 100, 50])
    for (const [side, x, y] of f.down) dot(ox, oy, atx(x), aty(y), 2.4, side === 1 ? [110, 30, 30] : [30, 50, 110])
    for (const [x, y] of f.arrows) dot(ox, oy, atx(x), aty(y), 1.1, [255, 230, 150])
    for (const a of f.all) {
      const c = a.side === 1 ? [235, 80, 60] : [90, 150, 250], r = a.kind === 1 ? 4.6 : 3.2
      dot(ox, oy, atx(a.x), aty(a.y), r, a.kind === 3 ? c.map(v => v * 0.7) : c)
      if (a.drill <= 5) dot(ox, oy, atx(a.x), aty(a.y), 0.8, [[180,180,180],[255,255,255],[160,255,160],[255,170,60],[255,80,80],[120,200,255],[255,60,255]][a.drill])
      for (let k = 2; k < (a.busy === 1 ? 10 : 6); k++) dot(ox, oy, atx(a.x) + Math.cos(a.way) * k, aty(a.y) + Math.sin(a.way) * k, 0.7, a.busy === 1 ? [255, 255, 160] : a.busy === 2 ? [255, 60, 255] : [240, 240, 240])
    }
  })
  spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', `${W}x${H}`, '-i', '-', `${out}/${scene}.png`], { input: px })
}
