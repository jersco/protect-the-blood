// The music of the game, one piece for each place it is played at. Every piece is written on a few tunes that come again:
// BLOOD, the tune of the realm; KING, low horns that climb; KNIFE, the assassin's, that creeps by half steps; and the
// "Dies irae" (13th century, nobody's), for the dead. All in or about D, so that one can follow any other.
import { Song, lute, harp, bassLute, viol, cello, flute, horn, voice, monks, bells, saw, toll, war, frame, sticks, anvil } from './desk.mjs'

const BLOOD_A = 'd4:3 f4 | e4:2 a3:2 | d4:2 f4 g4 | a4:4'
const BLOOD_B = 'bb4:3 a4 | g4:2 f4:2 | e4:2 f4 e4 | d4:4'
const BLOOD_AT = 'Dm:4 | Am:4 | Dm:2 Bb:2 | F:4 | Gm:4 | Gm:2 Bb:2 | A:4 | Dm:4'
const KING = 'd3:1.5 a3:0.5 a3 d4 | c4:1.5 bb3:0.5 a3:2 | bb3:1.5 g3:0.5 d4 bb3 | a3:4'
const KING_AT = 'Dm:4 | F:4 | Gm:4 | A:4'
const KNIFE = 'd4:1.5 eb4:0.5 d4 . | a3:1.5 bb3:0.5 ab3 . | g3 ab3 g3 eb3 | d3:4'
const DIES = 'f4 e4 f4 d4 | e4 c4 d4:2 | f4 f4 g4 e4 | f4 d4 c4 d4 | e4:2 d4:2'

const all = []
const piece = (name, how, write) => all.push({ name, how, write })

// ---- The realm: when the game opens, and now and then by day. Bells and low voices, the tune, all of them, gone. ----
piece('realm', { bpm: 66, hall: [5.5, -8], loud: -17 }, (s) => {
  toll(s, 0); toll(s, 4, 38, -21); toll(s, 8, 38, -18)
  s.bass('bow', 0, 'Dm:8 Dm:8', { floor: 26, db: -17 })
  s.pad('sing', 4, 'Dm:4 Bb:4 A:4', { voices: 3, about: 52, db: -22, a: 4, b: 3 })
  // One voice alone has it first.
  voice(s, 16, `${BLOOD_A} | ${BLOOD_B}`, { db: -14, a: 0, b: 3 })
  harp(s, 16, 'd3 a3 d4 . | a2 e3 a3 . | d3 a3 bb2 f3 | f2 c3 f3 a3 | g2 d3 g3 bb3 | g2 d3 bb2 f3 | a2 e3 a3 c#4 | d3 a3 d4 f4')
  s.pad('bow', 24, 'Dm:2 Bb:2 F:4 Gm:4 Gm:2 Bb:2 A:4 Dm:4', { voices: 3, about: 55, db: -24 })
  // Then the strings, the horns under them.
  let at = 48
  viol(s, at, `${BLOOD_A} | ${BLOOD_B}`, { db: -13, by: 12 })
  cello(s, at, `${BLOOD_A} | ${BLOOD_B}`, { db: -17 })
  s.pad('sing', at, BLOOD_AT, { voices: 4, about: 58, db: -20, a: 0, b: 0 })
  s.bass('horn', at, BLOOD_AT, { floor: 33, db: -19, b: 0.1 })
  s.bass('bow', at, BLOOD_AT, { floor: 28, db: -15 })
  const w = war(s, -12)
  s.beatOut(at, 32, 'X......o x.....oo', w, { unit: 0.5 })
  toll(s, at, 38, -16); toll(s, at + 16, 38, -17)
  // What is left of it: the voice, a last bell.
  at = 80
  voice(s, at, 'a4:3 f4 | e4:4 | d4:8', { db: -17, a: 3, b: 4 })
  s.pad('bow', at, 'F:4 A:4 Dm:8', { voices: 3, about: 53, db: -22 })
  s.bass('bow', at, 'F:4 A:4 Dm:8', { floor: 28, db: -18 })
  toll(s, at + 8, 38, -17)
})

// ---- By day over your town: work, bread and ash. A lute, a viol that answers, a drum with a skin. ----
piece('day-1', { bpm: 84, hall: [2.6, -13], loud: -19 }, (s) => {
  const round = 'Dm:4 C:4 Bb:4 A:4', turn = 'F:4 C:4 Gm:4 A:4'
  const way = '0 2 3 2 4 2 3 2'
  s.broken('pluck', 0, `${round} ${round} ${turn} ${round} ${turn} ${round} Dm:4`, way, { floor: 48, db: -16, pan: -0.25, a: 0.42, b: 0.5, loose: 0.012 })
  s.bass('pluck', 0, `${round} ${round} ${turn} ${round} ${turn} ${round} Dm:4`, { floor: 36, db: -12, a: 0.25, b: 0.25 })
  s.beatOut(16, 80, 'X..o..x. X..o.ox.', frame(s, -19))
  flute(s, 16, 'a4:1.5 g4:0.5 f4 e4 | g4:2 e4 c4 | d4:1.5 e4:0.5 f4 d4 | e4:3 .', { db: -19 })
  viol(s, 32, 'c5:2 a4 f4 | g4:2 e4:2 | bb4 a4 g4 d4 | e4:2 c#4:2', { db: -18 })
  flute(s, 48, 'a4:1.5 g4:0.5 f4 e4 | g4:2 e4 g4 | f4:1.5 e4:0.5 d4 f4 | e4:2 a4:2', { db: -18 })
  cello(s, 48, 'd3:4 | c3:4 | bb2:4 | a2:4', { db: -18 })
  viol(s, 64, 'c5:2 a4 f4 | g4:2 c5:2 | bb4 a4 g4 bb4 | a4:4', { db: -17 })
  s.pad('bow', 64, turn, { voices: 3, about: 53, db: -24 })
  flute(s, 80, 'd5:1.5 c5:0.5 a4 f4 | e4:2 g4:2 | f4 e4 d4 bb3 | c#4:3 e4 | d4:4', { db: -18 })
  cello(s, 80, 'd3:4 | c3:4 | bb2:4 | a2:4 | d3:4', { db: -17 })
})

// ---- Another day: a round dance at the well, in three, a little lame. ----
piece('day-2', { bpm: 132, hall: [2.4, -13], loud: -19 }, (s) => {
  const a = 'Dm:3 Dm:3 C:3 Dm:3 F:3 C:3 Am:3 Dm:3', b = 'F:3 F:3 C:3 G:3 Bb:3 F:3 A:3 Dm:3'
  const form = [a, a, b, a, b, a]
  let at = 0
  form.forEach((part, i) => {
    s.broken('pluck', at, part, '0 3 2', { unit: 1, floor: 45, db: -16, pan: -0.2, a: 0.5, b: 0.55 })
    s.bass('pluck', at, part, { floor: 36, db: -13, a: 0.35, b: 0.25 })
    if (i > 0) s.beatOut(at, 24, 'X.xx.o X.xxoo', frame(s, -20), { unit: 1 })
    at += 24
  })
  const tune = 'd4:2 e4 | f4:2 g4 | e4:2 c4 | d4:3 | a4:2 g4 | e4:2 g4 | e4 d4 c4 | d4:3'
  const high = 'a4:2 c5 | a4:2 f4 | g4:2 e4 | d4:2 b3 | d4:2 f4 | a4:2 g4 | e4 c#4 e4 | d4:3'
  flute(s, 24, tune, { bar: 3, db: -18, by: 12 })
  viol(s, 48, high, { bar: 3, db: -17 })
  viol(s, 72, tune, { bar: 3, db: -16 })
  flute(s, 72, tune, { bar: 3, db: -20, by: 12 })
  flute(s, 96, high, { bar: 3, db: -18, by: 12 })
  cello(s, 96, 'f3:6 | c3:3 g2:3 | bb2:3 f3:3 | a2:3 d3:3', { bar: 3, db: -17 })
  viol(s, 120, tune, { bar: 3, db: -16 })
  lute(s, 120, tune, { bar: 3, db: -15, by: 12 })
  cello(s, 120, 'd3:6 | c3:3 d3:3 | f3:3 c3:3 | a2:3 d3:3', { bar: 3, db: -17 })
})

// ---- Winter by day: glass, high strings that hardly move, somebody who sings to keep warm. ----
piece('winter', { bpm: 58, hall: [6, -8], loud: -20 }, (s) => {
  const c = 'Dm:4 Bbmaj7:4 F:4 C:4 Dm:4 Gm:4 Bb:4 A:4 Dm:4 Bbmaj7:4 F:4 C:4 Gm:4 Bb:4 Asus:2 A:2 Dm:6'
  s.pad('bow', 0, c, { voices: 3, about: 72, db: -25, spread: 6 })
  s.bass('bow', 16, 'Dm:4 Gm:4 Bb:4 A:4 Dm:4 Bb:4 F:4 C:4 Gm:4 Bb:4 A:4 Dm:6', { floor: 28, db: -20 })
  s.broken('glass', 0, c, '6 . 8 . 7 . . 9', { unit: 0.5, floor: 62, db: -31, a: 1.6, b: 0.35, pan: 0.3 })
  voice(s, 16, 'd4:3 e4 | f4:2 d4:2 | f4 g4 f4:2 | e4:4', { db: -17, by: 12, a: 4, b: 3 })
  harp(s, 32, 'd3 a3 f4 . | bb2 f3 d4 . | f3 c4 a4 . | c3 g3 e4 .')
  voice(s, 40, 'a4:3 g4 | e4:4', { db: -18, by: 0, a: 4, b: 3 })
  voice(s, 48, 'd4:2 bb4:2 | a4 g4 f4:2 | e4:4 | d4:6', { db: -16, by: 12, a: 0, b: 4 })
  harp(s, 48, 'g2 d3 bb3 . | bb2 f3 d4 . | a2 e3 c#4 . | d3 a3 d4:3')
  bells(s, 0, 'd5:16 | a4:16 | d5:16 | a4:14', { db: -30, a: 6, b: 0.3 })
})

// ---- Evening: the bell for vespers, monks over it. ----
piece('dusk', { bpm: 60, hall: [6.5, -7], loud: -19 }, (s) => {
  for (const [at, db] of [[0, -16], [6, -17], [12, -18], [44, -17], [62, -17]]) toll(s, at, 38, db)
  // Plain song: one line, no bars, and later a fourth under it.
  const chant = 'd3 f3 g3 a3:2 g3 a3 c4 bb3 a3:3 . | a3 c4 d4 c4 a3 g3 a3 f3 e3 d3:3 .'
  monks(s, 4, chant, { bar: 99 })
  monks(s, 28, chant, { bar: 99, db: -14 }); monks(s, 28, chant, { bar: 99, db: -17, by: -5, pan: 0.3 })
  s.bass('sing', 28, 'Dm:12 Dm:12', { floor: 38, db: -20, a: 3, b: 3 })
  s.pad('bow', 28, 'Dm:6 F:3 Am:3 C:4 Gm:4 Dm:5', { voices: 3, about: 57, db: -26 })
  voice(s, 52, 'a4:3 g4 f4:2 e4:2 d4:5', { db: -17, a: 0, b: 3, bar: 99 })
  s.pad('sing', 52, 'F:4 A:4 Dm:6', { voices: 3, about: 52, db: -20, a: 3, b: 4 })
  s.bass('bow', 28, 'Dm:12 C:6 Gm:6 F:4 A:4 Dm:6', { floor: 28, db: -21 })
})

// ---- Night: nobody is about. A low string, wind, a harp that remembers the tune. ----
piece('night-1', { bpm: 54, hall: [7, -7], loud: -22 }, (s) => {
  s.bass('bow', 0, 'Dm:16 Bb:8 A:8 Dm:16 Gm:8 A:8 Dm:10', { floor: 26, db: -17, rise: 0.4 })
  for (const [at, h, pan] of [[2, 380, -0.6], [17, 520, 0.6], [34, 420, -0.4], [52, 560, 0.5]]) s.put('wind', at, 9, h, { db: -33, pan, a: 1.5, rise: 0.5, over: 0 })
  harp(s, 6, 'd4:3 f4 | e4:2 a3:4 .:2 | d4:2 f4 g4 | a4:4', { db: -17 })
  s.pad('sing', 16, 'Bb:8 A:8', { voices: 3, about: 50, db: -26, a: 4, b: 4 })
  cello(s, 32, 'd3:4 c3:4 | bb2:4 a2:4', { db: -18 })
  harp(s, 34, 'a4:2 . f4 | d4 . e4 . | c4:2 . a3 | bb3 . a3 .', { db: -18 })
  harp(s, 48, 'bb4:3 a4 | g4:2 f4:2 | e4:2 f4 e4 | d4:6', { db: -16 })
  s.pad('bow', 48, 'Gm:8 A:8 Dm:10', { voices: 3, about: 62, db: -28 })
  bells(s, 30, 'd4', { db: -32, a: 8, b: 0.2 }); bells(s, 64, 'd4', { db: -31, a: 8, b: 0.2 })
})
piece('night-2', { bpm: 50, hall: [7, -7], loud: -22 }, (s) => {
  // The dead are told over: the old chant, far off, and something bowed that is made of bronze.
  s.put('bronze', 0, 14, 38, { db: -27, rise: 0.5 }); s.put('bronze', 24, 14, 45, { db: -28, rise: 0.5, pan: 0.4 }); s.put('bronze', 48, 12, 38, { db: -27, rise: 0.5, pan: -0.4 })
  s.bass('bow', 0, 'Dm:12 Eb:4 Dm:12 Bb:8 A:8 Dm:14', { floor: 26, db: -19 })
  monks(s, 8, DIES, { by: -12, db: -20 })
  s.pad('bow', 28, 'Bb:8 A:8 Dm:8', { voices: 3, about: 65, db: -28, spread: 7 })
  viol(s, 30, 'd4:3 eb4 | d4:4 | c#4:2 d4 e4 | a3:4', { db: -21, by: 12, pan: -0.5 })
  monks(s, 44, 'f4:2 e4:2 | f4:2 d4:2 | e4 c4 d4:4', { by: -12, db: -19, a: 4, b: 4 })
  toll(s, 28, 38, -27, 12); toll(s, 52, 38, -26, 12)
})

// ---- Out in the wilds: a road through dead woods, and nobody's land on both sides. ----
piece('wild', { bpm: 63, hall: [5, -9], loud: -20 }, (s) => {
  const c = 'Dm:8 C:4 G:4 Dm:8 F:4 G:4 Bb:4 C:4 Dm:8 F:4 C:4 Bb:4 A:4 Dm:8'
  s.bass('bow', 0, c, { floor: 26, db: -17 })
  s.pad('bow', 8, 'C:4 G:4 Dm:8 F:4 G:4 Bb:4 C:4 Dm:8 F:4 C:4 Bb:4 A:4 Dm:8', { voices: 3, about: 57, db: -24 })
  flute(s, 4, 'a4:3 g4:0.5 a4:0.5 | c5:2 b4 g4 | d4:4', { db: -19, bar: 99 })
  flute(s, 18, 'd5:2 a4 b4 | c5 b4 g4:2 | a4 f4 g4 b4 | a4:4', { db: -19 })
  horn(s, 32, 'd3:2 f3 g3 | a3:4', { db: -20, b: 0.05 })
  viol(s, 40, 'a4:2 d5 c5 | a4:4 | c5:2 a4 f4 | g4:2 e4:2 | f4 e4 d4 bb3 | c#4:4 | d4:6', { db: -17 })
  harp(s, 40, 'd3 a3 d4 f4 | d3 a3 e4 f4 | f3 c4 f4 a4 | c3 g3 c4 e4 | bb2 f3 bb3 d4 | a2 e3 a3 c#4 | d3 a3 d4:4', { db: -17 })
  for (const [at, h] of [[0, 460], [24, 380], [50, 520]]) s.put('wind', at, 10, h, { db: -34, pan: at % 3 ? 0.5 : -0.5, a: 1.4, rise: 0.5, over: 0 })
})

// ---- Under another king's walls: their banners, not yours. ----
piece('foreign', { bpm: 76, hall: [4, -10], loud: -20 }, (s) => {
  const c = 'Dm:4 Eb:4 Dm:4 Cm:4 Dm:4 Eb:4 Gm:4 A:4'
  for (const at of [0, 32]) {
    s.bass('bow', at, c, { floor: 26, db: -16 })
    s.pad('sing', at, c, { voices: 3, about: 48, db: -23, a: 4, b: 3 })
    s.broken('pluck', at, c, '0 . 0 1 . 0 2 .', { floor: 38, db: -15, a: 0.7, b: 0.4 })
    s.beatOut(at, 32, 'x..o..o. x..o.oo.', war(s, -21, 60))
  }
  viol(s, 8, 'd4 eb4 f#4 g4 | a4:2 g4 f#4 | eb4:2 d4:2', { db: -18, pan: -0.4 })
  horn(s, 24, 'd3 g3 bb3:2 | a3:4', { db: -19 })
  viol(s, 34, 'a4:1.5 bb4:0.5 a4:2 | g4 f#4 eb4 f#4 | d4:4 | c4 d4 eb4 g4 | f#4 g4 a4 bb4 | g4:4 | bb4 a4 g4 d4 | c#4:4', { db: -17 })
  s.put('bow', 64, 6, 26, { db: -17 }); toll(s, 64, 38, -22)
})

// ---- They are coming: a heart, short bows, one chord that will not go home. ----
piece('threat', { bpm: 96, hall: [3.4, -11], loud: -18 }, (s) => {
  const beats = 96
  s.beatOut(0, beats, 'X.o..... X.o.....', war(s, -13, 46))
  const run = 'd2 d2 eb2 d2 d2 d2 f2 eb2'
  for (let at = 8; at < beats; at += 4) saw(s, at, at % 16 >= 8 ? 'c2 c2 db2 c2 d2 d2 f2 e2' : run, { unit: 0.5, db: -19 + Math.min(5, at / 14) })
  s.pad('bow', 16, 'Dm:8 Eb:8 Dm:8 Bb:8 Gm:8 A:8 Dm:8 Eb:8 A:8 A7:8', { voices: 3, about: 67, db: -26, spread: 6 })
  horn(s, 24, 'd3:1.5 eb3:0.5 d3:6 | f3:1.5 e3:0.5 d3:6', { db: -18 })
  monks(s, 40, DIES, { by: -12, db: -17, a: 3, b: 3 })
  s.beatOut(48, beats - 48, '..x...o. ..x..oxo', sticks(s, -27))
  horn(s, 64, 'd3:1.5 a3:0.5 a3:2 | ab3:4 | g3:1.5 f3:0.5 eb3:2 | e3:4', { db: -16, b: 0.3 })
  viol(s, 64, 'd5:4 eb5:4 | d5:4 bb4:4 | c#5:8 | e5:8', { db: -20, bar: 99 })
  for (const at of [28, 60, 92]) s.put('wind', at, 4, 600, { db: -27, a: 5, rise: 0.92, over: 0 })
  s.put('drum', 96, 1, 46, { db: -8, a: 1.6 }); s.put('bow', 96, 5, 26, { db: -14 }); s.put('horn', 96, 4, 38, { db: -15, b: 0.4 })
})

// ---- Fights. ----
const gallop = 'X.oxX.ox X.oxXoxx'
/** Blood for the wall: soldiers against whatever climbs it. */
piece('battle-1', { bpm: 138, hall: [2.8, -12], loud: -16 }, (s) => {
  const a = 'Dm:8 Bb:4 C:4 Dm:8 Gm:4 A:4', b = 'F:4 C:4 Gm:4 Dm:4 Bb:4 F:4 A:8'
  const saws = { Dm: 'd2 d2 a2 d2 f2 d2 a2 d2', Bb: 'bb1 bb1 f2 bb1 d2 bb1 f2 bb1', C: 'c2 c2 g2 c2 e2 c2 g2 c2', Gm: 'g1 g1 d2 g1 bb1 g1 d2 g1', A: 'a1 a1 e2 a1 c#2 a1 e2 a1', F: 'f1 f1 c2 f1 a1 f1 c2 f1' }
  const run = (at, text, db) => { let t = at; for (const w of text.split(' ')) { const [n, l] = w.split(':'); for (let i = 0; i < Number(l); i += 4) saw(s, t + i, saws[n], { unit: 0.5, db, by: 12 }); t += Number(l) } }
  s.beatOut(0, 160, gallop, war(s, -12))
  s.beatOut(32, 128, '..x...x...x..xx.', sticks(s, -26))
  ;[a, a, b, a, b].forEach((part, i) => { run(i * 32, part, -17); s.bass('bow', i * 32, part, { floor: 26, db: -17 }) })
  horn(s, 32, 'd3:3 a3 | a3:2 d4:2 | bb3:3 a3 | g3:2 e3:2 | f3:3 d3 | a3:4 | bb3:2 g3:2 | a3:4', { db: -14, b: 0.3 })
  s.pad('sing', 64, b, { voices: 4, about: 60, db: -17, a: 0, b: 0, rise: 0.12 })
  viol(s, 64, 'a4:3 c5 | g4:4 | bb4:3 a4 | f4:4 | d5:3 bb4 | a4:2 c5:2 | c#5:4 | e5:4', { db: -15 })
  horn(s, 96, 'd3:3 a3 | a3:2 d4:2 | bb3:3 a3 | g3:2 e3:2 | f3:3 d3 | a3:4 | bb3:2 g3:2 | a3:4', { db: -14, b: 0.35 })
  viol(s, 96, 'a4:4 d5:4 | f5:2 d5:2 e5:4 | a4:4 f5:4 | d5:4 c#5:4', { db: -16, bar: 99 })
  s.pad('sing', 128, b, { voices: 4, about: 62, db: -15, a: 0, b: 1, rise: 0.1 })
  viol(s, 128, 'a4:3 c5 | g4:4 | bb4:3 a4 | f4:4 | d5:3 bb4 | a4:2 c5:2 | c#5:4 | e5:4', { db: -14, by: 0 })
  horn(s, 128, 'f3:4 c3:4 | g3:4 d3:4 | bb3:4 f3:4 | a3:8', { db: -15, bar: 99, b: 0.3 })
  s.put('drum', 160, 1, 46, { db: -7, a: 1.8 }); s.put('drum', 160, 1, 78, { db: -10, a: 0.9 }); s.pad('sing', 160, 'Dm:4', { voices: 4, about: 60, db: -15 }); s.put('horn', 160, 4, 38, { db: -13, b: 0.4 }); s.put('bow', 160, 4, 26, { db: -13 })
})
/** Two armies: slower and heavier, the king's horns over marching drums. */
piece('battle-2', { bpm: 104, hall: [3.4, -11], loud: -16 }, (s) => {
  const a = `${KING_AT} | ${KING_AT}`, b = 'Bb:4 | F:4 | Gm:4 | Dm:4 | Bb:4 | C:4 | A:8'
  s.beatOut(0, 128, 'X..xo.x. X..xo.xx', war(s, -11, 50))
  s.beatOut(0, 128, '....X.......X.oo', frame(s, -16))
  const low = (at, text) => { let t = at; for (const [w, l, c] of (function* () { for (const x of text.split(/\s+/).filter((y) => y !== '|')) { const [n, l] = x.split(':'); yield [n, Number(l), n] } })()) { const root = { Dm: 'd', F: 'f', Gm: 'g', A: 'a', Bb: 'bb', C: 'c' }[c]; const o = 'gab'.includes(root[0]) ? 2 : 3; for (let i = 0; i < l; i += 2) saw(s, t + i, `${root}${o}:1 ${root}${o}:0.5 ${root}${o}:0.5`, { db: -16, by: -0 }); t += l } }
  low(0, a); low(32, a); low(64, b); low(96, a)
  s.bass('bow', 0, `${a} ${a} ${b} ${a} Dm:4`, { floor: 26, db: -17 })
  horn(s, 16, KING, { db: -14, b: 0.25 })
  horn(s, 32, `${KING} | ${KING}`, { db: -13, b: 0.3 }); s.pad('sing', 32, a, { voices: 3, about: 57, db: -20, a: 3, b: 0 })
  viol(s, 48, 'f4:2 a4:2 | c5:2 a4:2 | d5:2 bb4:2 | c#5:4', { db: -15 })
  viol(s, 64, 'd5:3 c5 | a4:4 | bb4:2 d5 bb4 | a4:2 f4:2 | bb4:2 d5:2 | e5:2 c5:2 | c#5:4 | e5:4', { db: -14 })
  s.pad('sing', 64, b, { voices: 4, about: 60, db: -16, a: 0, b: 0, rise: 0.15 })
  horn(s, 96, `${KING} | ${KING}`, { db: -12, b: 0.4 }); s.pad('sing', 96, a, { voices: 4, about: 62, db: -16, a: 0, b: 1, rise: 0.12 })
  viol(s, 96, 'a4:4 | c5:4 | d5:4 | c#5:4 | f5:4 | c5:4 | bb4:2 d5:2 | c#5:4', { db: -15 })
  toll(s, 32, 38, -18); toll(s, 96, 38, -17)
  s.put('drum', 128, 1, 46, { db: -7, a: 1.8 }); s.pad('sing', 128, 'Dm:5', { voices: 4, about: 62, db: -15 }); horn(s, 128, 'd3+a3:5', { db: -13, b: 0.4 })
})
/** Your own town is stormed: an organ, and all who can still sing sing the day of wrath. */
piece('siege', { bpm: 120, hall: [5, -9], loud: -16 }, (s) => {
  const c = 'Dm:4 Am:4 Bb:4 F:2 C:2 A:4'
  const heavy = war(s, -11, 48)
  for (let i = 0; i < 6; i++) {
    const at = i * 20
    s.beatOut(at, 20, 'X...x.xx X...x.oo', heavy)
    s.bass('pipe', at, c, { floor: 26, db: -20, a: 4, over: 0.02 }); s.bass('bow', at, c, { floor: 26, db: -17 })
    if (i > 0) s.pad('pipe', at, c, { voices: 3, about: 62, db: -29, a: 4, over: 0.02, rise: 0.1 })
    if (i > 1) for (let j = 0; j < 20; j += 4) saw(s, at + j, 'd3 d3 f3 e3 d3 d3 c3 e3', { unit: 0.5, db: -20 })
  }
  monks(s, 20, DIES, { by: -12, db: -14, a: 3, b: 0 })
  monks(s, 40, DIES, { by: -12, db: -14, a: 0, b: 0 }); horn(s, 40, DIES, { by: -12, db: -18 })
  viol(s, 60, 'a4:2 d5:2 | c5:2 e5:2 | d5:2 f5:2 | c5:2 e5:2 | c#5:4', { db: -16 }); s.pad('sing', 60, c, { voices: 4, about: 60, db: -17, a: 0, b: 0 })
  monks(s, 80, DIES, { by: -12, db: -13, a: 0, b: 0 }); voice(s, 80, DIES, { db: -15, by: 0, a: 0, b: 0 }); horn(s, 80, DIES, { by: -12, db: -16, b: 0.35 })
  monks(s, 100, DIES, { by: -12, db: -13, a: 0, b: 1 }); voice(s, 100, DIES, { db: -14, by: 12, a: 0, b: 0 }); horn(s, 100, DIES, { by: -12, db: -15, b: 0.4 })
  toll(s, 0, 38, -15); toll(s, 60, 38, -16); toll(s, 120, 38, -14)
  s.pad('pipe', 120, 'Dm:6', { voices: 4, about: 60, db: -25, a: 5, over: 0.05 }); s.put('bow', 120, 6, 26, { db: -13 }); s.pad('sing', 120, 'Dm:6', { voices: 4, about: 60, db: -15 })
})

// ---- Inside a house: a fire, a lute, nobody in a hurry. ----
piece('hall', { bpm: 66, hall: [1.8, -14], loud: -20 }, (s) => {
  lute(s, 0, `d3+a3+d4 . f4 a4 | c3+g3+e4 . c4 e4 | bb2+f3+d4 . f4 d4 | a2+e3+c#4 . e4 .`, { roll: 0.03 })
  lute(s, 16, `d3+d4:3 f4 | a2+e4:2 a3:2 | d3+d4:2 bb2+f4 g4 | f2+a4 c4 f4 c4 | g2+bb4:3 a4 | g3+g4:2 bb2+f4:2 | a2+e4:2 f4 e4 | d3+a3+d4:4`, { roll: 0.025, db: -12 })
  lute(s, 16, '. a3 d4 a3 | . e3 c4 e3 | . a3 . d4 | . . . . | . d4 g3 d4 | . d4 . f3 | . e3 a3 c#4 | . . . .', { db: -20 })
  cello(s, 16, 'd3:4 | a2:4 | d3:2 bb2:2 | f2:4 | g2:4 | g2:2 bb2:2 | a2:4 | d3:4', { db: -21, by: 12, pan: 0.4 })
  harp(s, 48, 'f3+a4:2 c4 a4 | g3+g4:2 e4 c4 | d3+f4 g4 a4 f4 | a2+e4:2 c#4 . | bb2+d4 f4 bb4 a4 | g2+g4 d4 bb3 d4 | a2+c#4:2 e4 c#4 | d3+a3+d4:4', { roll: 0.03, db: -13 })
  viol(s, 48, 'c4:4 | c4:4 | d4:4 | c#4:4 | d4:4 | d4:4 | e4:4 | d4:4', { db: -25, pan: -0.5 })
})

// ---- The assassin is out: nothing but breath, plucked low strings and the knife's tune. ----
piece('stalk', { bpm: 80, hall: [3.8, -11], loud: -21 }, (s) => {
  const step = 'd2 . . d2 . eb2 . .'
  for (let at = 0; at < 96; at += 4) if (at < 24 || at >= 28) bassLute(s, at, at % 16 === 12 ? 'c2 . . c2 . db2 . a1' : step, { unit: 0.5, db: -13, by: 12, a: 0.6, b: 0.2 })
  s.beatOut(16, 80, '..o...x...o..xo.', sticks(s, -31, 1400))
  s.pad('bow', 8, 'Dm:8 Ddim:8 Eb:8 Dm:8 Bb:8 A7:8 Dm:8 Eb:8 Ddim:8 Dm:8', { voices: 3, about: 69, db: -30, spread: 6 })
  lute(s, 16, KNIFE, { db: -15, a: 0.55, b: 0.4 })
  viol(s, 34, KNIFE, { db: -19, pan: -0.4 })
  s.put('bronze', 28, 8, 61, { db: -30, rise: 0.6, pan: 0.5 }); s.put('bronze', 68, 8, 58, { db: -30, rise: 0.6, pan: -0.5 })
  voice(s, 52, 'd5:3 eb5 | d5:4 | c#5:2 d5:2 | a4:4', { db: -25, a: 4, b: 4 })
  lute(s, 70, KNIFE, { db: -14, a: 0.55, b: 0.4 }); viol(s, 70, KNIFE, { db: -21, by: 12, pan: -0.4 })
  for (const at of [12, 46, 88]) s.put('wind', at, 5, 900, { db: -36, a: 0.5, rise: 0.4, over: 0, pan: at % 4 ? 0.6 : -0.6 })
})
// ---- Hand to hand: steel, in seven, so that nobody finds the ground under them. ----
piece('duel', { bpm: 152, hall: [2.4, -13], loud: -16 }, (s) => {
  const bars = 24, bar = 7
  const line = ['d2 d2 a2 d2 eb2 d2 c2', 'd2 d2 f2 d2 ab2 g2 f2', 'bb1 bb1 f2 bb1 c2 c2 e2', 'a1 a1 e2 a1 bb1 a1 c#2']
  for (let i = 0; i < bars; i++) { saw(s, i * bar, line[i % 4], { bar: 7, db: -15, by: 12 }); if (i >= 8) saw(s, i * bar, line[i % 4], { bar: 7, db: -19, by: 24, pan: 0.4 }) }
  s.beatOut(0, bars * bar, 'X..x.x. X..x.xo', war(s, -11), { unit: 1 })
  s.beatOut(28, bars * bar - 28, '..x.o.x ..x.oox', sticks(s, -24), { unit: 1 })
  for (let i = 4; i < bars; i += 2) anvil(s, i * bar + 3, -27, i % 4 ? 1240 : 1480)
  horn(s, 28, 'd3:4 eb3:3 | f3:4 ab3:3 | bb3:4 c4:3 | a3:7', { bar: 7, db: -14, b: 0.35 })
  viol(s, 56, 'd5:3 a4:4 | f5:3 d5:4 | d5:3 c5:4 | c#5:7 | d5:3 eb5:4 | f5:3 ab5:4 | g5:3 e5:4 | a4:7', { bar: 7, db: -15 })
  s.pad('sing', 84, 'Dm:14 Bb:4 C:3 A:7', { voices: 4, about: 60, db: -16, rise: 0.1 })
  horn(s, 112, 'd3:4 eb3:3 | f3:4 ab3:3 | bb3:4 c4:3 | a3:7 | d3:4 eb3:3 | f3:4 ab3:3 | bb3:4 c4:3 | a3:7', { bar: 7, db: -13, b: 0.4 })
  s.pad('sing', 140, 'Dm:14 Bb:4 C:3 A:7', { voices: 4, about: 63, db: -15, a: 0, b: 1, rise: 0.08 })
  viol(s, 140, 'd5:3 a4:4 | f5:3 d5:4 | d5:3 c5:4 | c#5:7', { bar: 7, db: -14 })
  s.put('drum', 168, 1, 46, { db: -7, a: 1.5 }); horn(s, 168, 'd3+a3:4', { db: -13, b: 0.4 }); s.put('bow', 168, 4, 26, { db: -13 })
})

// ---- Your king is dead. ----
piece('requiem', { bpm: 48, hall: [8, -6], loud: -19 }, (s) => {
  for (const at of [0, 8, 16, 24, 32, 40, 52]) toll(s, at, 38, -18 - (at > 40 ? 3 : 0), 12)
  monks(s, 4, DIES, { by: -12, db: -17, a: 3, b: 4 })
  s.bass('bow', 8, 'Dm:8 Bb:4 A:4 Dm:8 Gm:4 A:4 Dm:4 Bb:4 A:4 Dm:8', { floor: 26, db: -18 })
  voice(s, 24, `${BLOOD_A}`, { db: -16, by: 12, a: 0, b: 4 })
  s.pad('bow', 24, 'Dm:4 Am:4 Dm:2 Bb:2 F:4 Gm:4 Gm:2 Bb:2 A:4 Dm:8', { voices: 4, about: 58, db: -22 })
  voice(s, 40, `${BLOOD_B}`, { db: -15, a: 0, b: 4 }); cello(s, 40, `${BLOOD_B}`, { db: -17, by: -12 })
  s.pad('sing', 40, 'Gm:4 Gm:2 Bb:2 A:4 Dm:8', { voices: 3, about: 53, db: -21, a: 4, b: 4 })
})
// ---- The last king alive: the tune at last in the light, D major. ----
piece('crown', { bpm: 76, hall: [5.5, -8], loud: -16 }, (s) => {
  const c = 'D:4 | A:4 | D:3 G:1 | A:4 | G:4 | Em:2 D:2 | A:4 | D:4'
  const tune = 'd4:3 f#4 | e4:2 a3:2 | d4:2 f#4 g4 | a4:4 | b4:3 a4 | g4:2 f#4:2 | e4:2 f#4 e4 | d4:4'
  horn(s, 0, 'd3:1.5 a3:0.5 a3 d4 | a3:4', { db: -14, b: 0.2 }); s.put('drum', 0, 1, 50, { db: -11, a: 1.2 }); s.put('drum', 4, 1, 50, { db: -13, a: 1.2 })
  for (const at of [8, 40]) {
    s.pad('sing', at, c, { voices: 4, about: at > 8 ? 63 : 58, db: at > 8 ? -15 : -20 }); s.bass('bow', at, c, { floor: 26, db: -15 }); s.pad('bow', at, c, { voices: 3, about: 57, db: -22 })
    viol(s, at, tune, { by: 12, db: -13 }); horn(s, at, tune, { by: -12, db: at > 8 ? -14 : -18, b: 0.2 })
    s.beatOut(at, 32, 'X...x.oo X...x.xx', war(s, at > 8 ? -11 : -15))
    s.broken('pluck', at, c, '0 2 3 4 5 4 3 2', { floor: 50, db: -18, pan: 0.3, a: 0.15, b: 0.45 })
    for (let i = 0; i < 32; i += 4) bells(s, at + i, i % 8 ? 'a4' : 'd5', { db: -25, a: 5 })
  }
  s.pad('sing', 72, 'G:2 A:2 D:8', { voices: 4, about: 64, db: -14 }); s.bass('bow', 72, 'G:2 A:2 D:8', { floor: 26, db: -14 }); horn(s, 72, 'g3+d4:2 a3+e4:2 | d3+a3+f#4:8', { db: -14 })
  toll(s, 76, 38, -14); s.put('drum', 76, 1, 46, { db: -9, a: 1.8 }); s.put('gong', 76, 1, 1, { db: -16 })
})

export function songs() { return all.map(({ name, how, write }) => { const s = new Song(name, { seed: all.findIndex((p) => p.name === name) + 1, ...how }); write(s); return s }) }
