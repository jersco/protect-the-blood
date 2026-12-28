// The short calls of the game: one for each thing that happens, `on-…`.
// They are in D as the music is, and made of its tunes, so that they sit in it whatever is played.
import { Song, lute, harp, bassLute, viol, cello, flute, horn, voice, monks, bells, toll, war, frame, anvil } from './desk.mjs'

const all = []
const call = (name, how, write) => all.push({ name, how, write })
const big = { bpm: 72, hall: [3.6, -9], loud: -17 }, small = { bpm: 96, hall: [2.0, -13], loud: -21 }, tap = { bpm: 120, hall: [1.1, -15], loud: -25 }
const hit = (s, at, db = -10, k = 50, a = 1.1) => s.put('drum', at, 1, k, { db, a, sway: 0 })
const knock = (s, at, h, db = -18, a = 0.09, pan = 0) => s.put('wood', at, 1, h, { db, a, b: 0.7, pan })
const clink = (s, at, h, db = -24, a = 0.5, pan = 0) => s.put('iron', at, 1, h, { db, a, b: 1.0, pan })

// ---- What happens ----
call('on-great', big, (s) => { toll(s, 0, 38, -13, 6); hit(s, 0); s.pad('sing', 0, 'Bb:1 C:1 D:3', { voices: 4, about: 60, db: -15, rise: 0.2 }); horn(s, 0, 'bb2+f3 c3+g3 d3+a3:3', { db: -14, b: 0.2 }); viol(s, 0, 'd4 e4 f#4:3', { by: 12, db: -17 }); s.bass('bow', 0, 'Bb:1 C:1 D:3', { floor: 26, db: -14 }) })
call('on-people', small, (s) => { const f = frame(s, -17); f(0, 3); f(0.5, 0); f(1, 3); flute(s, 0, 'a4:0.5 c5:0.5 d5 a4 d5:2', { db: -16 }); lute(s, 0, 'd3+a3:1.5 f4:0.5 c3+g3 d3+a3+d4:2', { db: -15 }) })
call('on-dawn', big, (s) => { harp(s, 0, 'd3 a3 d4 f4 a4 d5 e5 a5:4', { unit: 0.33, db: -15 }); s.pad('bow', 0.5, 'Dm:2 F:2 C:3', { voices: 3, about: 64, db: -22 }); horn(s, 2, 'd3 f3 a3:3', { db: -18, b: 0.05 }); flute(s, 3, 'a4:0.5 c5:0.5 g4:3', { db: -20 }) })
call('on-sighted', big, (s) => { horn(s, 0, 'd3:0.75 ab3:3 .:0.5 d3:0.75 ab3:3', { db: -13, b: 0.35, bar: 99 }); s.put('wind', 0, 5, 420, { db: -24, a: 2.2, rise: 0.6, over: 0 }); hit(s, 0.75, -12, 46, 1.6); hit(s, 5, -12, 46, 1.6); s.bass('bow', 0, 'Dm:8', { floor: 26, db: -18 }) })
call('on-attack', big, (s) => { s.put('wind', 0, 1, 500, { db: -18, a: 6, rise: 0.95, over: 0 }); hit(s, 1, -5, 44, 1.8); hit(s, 1, -9, 72, 0.9); s.put('horn', 1, 3, 38, { db: -11, a: 1, b: 0.7, rise: 0.05 }); s.pad('sing', 1, 'Ddim:3', { voices: 4, about: 62, db: -15, rise: 0.06 }); hit(s, 2.5, -9, 46); hit(s, 3, -9, 46) })
call('on-won', big, (s) => { hit(s, 0, -9); horn(s, 0, 'd3:0.75 a3:0.25 d4 f#4:3', { db: -12, b: 0.25 }); horn(s, 0, 'a2:0.75 d3:0.25 a3 a3+d4:3', { db: -15, b: 0.2, pan: -0.3 }); s.pad('sing', 2, 'D:3', { voices: 4, about: 62, db: -14 }); hit(s, 2, -8, 46, 1.6); bells(s, 2, 'd5', { db: -18, a: 4 }); s.bass('bow', 2, 'D:3', { floor: 26, db: -13 }) })
call('on-lost', big, (s) => { cello(s, 0, 'd4 c4 bb3 a3:4', { db: -12 }); s.pad('sing', 0, 'Dm Am:1 Gm:1 A:4'.replace('Dm ', 'Dm:1 '), { voices: 3, about: 55, db: -17, a: 0, b: 4 }); s.bass('bow', 0, 'Dm:1 Am:1 Gm:1 A:4', { floor: 28, db: -15 }); toll(s, 3, 38, -14, 7); hit(s, 3, -13, 46, 1.6) })
call('on-burnt', big, (s) => { hit(s, 0, -7, 44, 1.6); knock(s, 0.1, 210, -14, 0.2); knock(s, 0.35, 160, -14, 0.25); knock(s, 0.5, 260, -18, 0.1); s.put('wind', 0, 3, 900, { db: -18, a: 0.25, rise: 0.08, over: 0 }); viol(s, 0.3, 'eb5+d5:1 db5+c5:2.5', { db: -17 }); cello(s, 0.3, 'd3 ab2:3', { db: -13 }) })
call('on-ambush', big, (s) => { hit(s, 0, -6, 48); viol(s, 0, 'd5+eb5+ab5:1.5', { db: -14, rise: 0.03 }); s.put('bow', 0, 2, 26, { db: -12, rise: 0.03 }); hit(s, 1, -9, 60, 0.5); hit(s, 1.25, -9, 60, 0.5); hit(s, 1.75, -7, 48); s.put('wind', 0, 1.6, 1500, { db: -20, a: 0.3, rise: 0.05, over: 0 }) })
call('on-wounded', big, (s) => { s.pad('sing', 0, 'Ddim:4', { voices: 4, about: 63, db: -15, rise: 0.5, a: 4, b: 0 }); viol(s, 0, 'd5+eb5:4', { db: -19, rise: 0.6 }); for (const at of [0, 0.35, 1.6, 1.95, 3.4, 3.75]) hit(s, at, at % 1 > 0.3 && at % 1 < 0.4 ? -14 : -9, 44, 0.7); s.bass('bow', 0, 'Dm:4', { floor: 26, db: -15 }) })
call('on-fallen', big, (s) => { toll(s, 0, 38, -11, 10); s.put('gong', 0, 1, 1, { db: -15 }); monks(s, 1, 'd3 eb3 d3:4', { db: -13, a: 3, b: 4 }); s.pad('bow', 1, 'Dm:1 Eb:1 Dm:4', { voices: 3, about: 50, db: -20 }) })
call('on-rage', { ...big, loud: -15 }, (s) => { s.put('wind', 0, 1, 300, { db: -16, a: 9, rise: 0.96, over: 0 }); horn(s, 0, 'd3:0.5 eb3:0.5 a3:2.5', { db: -10, b: 0.8 }); hit(s, 1, -4, 42, 1.8); hit(s, 1, -8, 66, 0.9); s.put('gong', 1, 1, 1, { db: -14 }); for (let i = 0; i < 6; i++) hit(s, 1.75 + i * 0.25, -14 + i, 58, 0.4) })
call('on-shadow', big, (s) => { s.put('wind', 0, 1.6, 2400, { db: -20, a: 0.25, rise: 0.85, over: 0 }); s.put('bow', 0, 1.5, 86, { db: -20, rise: 0.8 }); viol(s, 1.2, 'd5:0.5 eb5:0.5 ab4:2', { db: -14 }); hit(s, 1.2, -9, 48, 1.4); s.put('bronze', 1, 3, 61, { db: -22 }); voice(s, 1.2, 'ab4+d5:3', { db: -20, a: 4, b: 2 }) })
call('on-made', small, (s) => { anvil(s, 0, -17); anvil(s, 0.5, -21); anvil(s, 0.75, -18, 1480); anvil(s, 1.5, -14); horn(s, 1.5, 'd3+a3:2', { db: -17, b: 0.15 }); s.put('wind', 1.6, 2, 3200, { db: -27, a: 0.5, rise: 0.05, over: 0 }) })
call('on-goods', small, (s) => { for (const [at, h] of [[0, 2900], [0.12, 3500], [0.3, 3100], [0.42, 4100], [0.7, 3700]]) clink(s, at, h, -26, 0.25, at - 0.3); lute(s, 0.3, 'a4:0.5 d5:0.5 c5:0.5 a4:0.5 d4+a4:2', { db: -14 }); knock(s, 0.9, 240, -17) })
call('on-ring', { ...big, loud: -20 }, (s) => { 'd5 e5 ab5 bb5 e6 d6 ab5 bb5'.split(' ').forEach((n, i) => s.put('glass', i * 0.3, 1, 440 * 2 ** (({ d5: 74, e5: 76, ab5: 80, bb5: 82, e6: 88, d6: 86 })[n] / 12 - 69 / 12), { db: -18, a: 2.2, b: 0.4, pan: (i % 3) - 1 })); voice(s, 0.5, 'd5+ab5:4', { db: -21, a: 4, b: 2, rise: 0.5 }); s.put('bronze', 0, 5, 62, { db: -26 }) })
call('on-found', small, (s) => { harp(s, 0, 'a3 d4 e4 a4:3', { unit: 0.33, db: -13 }); flute(s, 0.9, 'd5:0.5 e5:2', { db: -18 }) })
call('on-truce', big, (s) => { s.pad('sing', 0, 'Gm:2 D:4', { voices: 4, about: 58, db: -15, a: 0, b: 1 }); s.bass('pipe', 0, 'Gm:2 D:4', { floor: 38, db: -24, a: 3, over: 0.02 }); bells(s, 2, 'd5', { db: -22, a: 4 }) })
call('on-refused', { ...tap, loud: -23 }, (s) => { bassLute(s, 0, 'd3:0.4 c#3:1', { db: -10, a: 0.75 }); knock(s, 0, 150, -16, 0.12) })

export function cues() { return all.map(({ name, how, write }, i) => { const s = new Song(name, { seed: 100 + i, ...how }); write(s); return s }) }
