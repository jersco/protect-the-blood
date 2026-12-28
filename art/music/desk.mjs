// The composer's desk: a small way to write notes down, chords that lead their voices by themselves, and the players.
// `songs.mjs` and `cues.mjs` write with it, `score.mjs` has bloodshot play what they wrote.
//
// Notes are written as in "d4:3 f4 | e4:2 a3:2 | . d3+a3": a name and octave, `:` and how many units it is held (one
// unless said), `.` for a rest, `+` for notes together, `-` to hold on what was. Bars are only for the eye.

const NAMES = { c: 0, d: 2, e: 4, f: 5, g: 7, a: 9, b: 11 }
/** The number of a note, 60 for middle c. */
export function key(name) {
  const m = /^([a-g])([#b]?)(-?\d)$/.exec(name)
  if (!m) throw new Error(`no note: ${name}`)
  return NAMES[m[1]] + (m[2] === '#' ? 1 : m[2] === 'b' ? -1 : 0) + (Number(m[3]) + 1) * 12
}
export const hz = (k) => 440 * 2 ** ((k - 69) / 12)

/** What is written, as [when, how long, keys], in units. */
export function read(text) {
  const out = []
  let at = 0
  for (const word of text.split(/\s+/)) {
    if (!word || word === '|') continue
    const [what, long] = word.split(':')
    const units = long ? Number(long) : 1
    if (!(units > 0)) throw new Error(`how long is ${word}?`)
    if (what === '-') out.at(-1)[1] += units
    else if (what !== '.') out.push([at, units, what.split('+').map(key)])
    at += units
  }
  return Object.assign(out, { units: at })
}

const CHORDS = { '': [0, 4, 7], m: [0, 3, 7], 5: [0, 7], sus: [0, 5, 7], dim: [0, 3, 6], 7: [0, 4, 7, 10], m7: [0, 3, 7, 10], maj7: [0, 4, 7, 11], add9: [0, 4, 7, 14], m9: [0, 3, 7, 14], m6: [0, 3, 7, 9] }
/** A chord by its name, "Dm" or "Bb/F": its lowest note's number within an octave, and those of all its notes. */
export function chord(name) {
  const [top, low] = name.split('/')
  const m = /^([A-G][#b]?)(.*)$/.exec(top)
  if (!m || !CHORDS[m[2]]) throw new Error(`no chord: ${name}`)
  const root = key(m[1].toLowerCase() + '4') % 12
  return { low: low ? key(low.toLowerCase() + '4') % 12 : root, all: CHORDS[m[2]].map((i) => (root + i) % 12) }
}
/** "Dm:4 Gm:2 A:2" as [when, how long, chord], in beats. */
export function changes(text) {
  const out = []
  let at = 0
  for (const word of text.split(/\s+/)) {
    if (!word || word === '|') continue
    const [name, long] = word.split(':')
    out.push([at, Number(long ?? 4), chord(name)])
    at += Number(long ?? 4)
  }
  return Object.assign(out, { beats: at })
}
/** The note of the kinds `all` that is nearest to `to`, not one of `not`. */
function nearest(all, to, not = []) {
  let best = null
  for (let k = to - 12; k <= to + 12; k++) if (all.includes(((k % 12) + 12) % 12) && !not.includes(k) && (best === null || Math.abs(k - to) < Math.abs(best - to))) best = k
  return best
}

function dice(seed) { let s = seed >>> 0 || 1; return () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296 } }

export class Song {
  /** `bpm` the pace, `hall` how long the hall rings and how loud, `loud` in LUFS. */
  constructor(name, { bpm = 72, hall = [4.2, -9], loud = -18, seed = 1, tail = 0 } = {}) {
    Object.assign(this, { name, beat: 60 / bpm, hall, loud, tail, notes: [], roll: dice(seed * 7919 + name.length * 104729) })
  }
  near(much) { return (this.roll() - 0.5) * 2 * much }
  /** One sound at a beat, held for so many beats. */
  put(who, at, long, k, { db = -12, pan = 0, a = 0, b = 0, rise = 0.3, over = 0.25, loose = 0.008, sway = 1.2 } = {}) {
    const start = Math.max(0, at * this.beat + this.near(loose))
    const held = long * this.beat
    const end = start + held + Math.min(held * over, 1.4)
    const crest = Math.min(start + Math.max(0.012, Math.min(held * rise, 1.6)), end - 0.01)
    this.notes.push([who, start, crest, end, typeof k === 'number' && k < 200 && !['drum', 'wood', 'skin', 'iron', 'wind', 'gong'].includes(who) ? hz(k) : k, db + this.near(sway), pan + this.near(0.04), a, b])
  }
  /** A line of notes from beat `at` on, `unit` beats to a unit. `by` shifts it in half tones, `lean` is what the first of a bar gets more. */
  line(who, at, text, how = {}) {
    const { unit = 1, by = 0, bar = 4, lean = 1.5, roll = 0 } = how
    const all = read(text)
    for (const [when, long, keys] of all) keys.forEach((k, i) => this.put(who, at + when * unit + (i * roll) / this.beat, long * unit, k + by, { ...how, db: (how.db ?? -12) + ((when * unit) % bar === 0 ? lean : 0) }))
    return at + all.units * unit
  }
  /** Chords held by so many voices about a middle note, each going to the nearest note of the next. */
  pad(who, at, text, how = {}) {
    const { voices = 3, about = 60, spread = 5, wide = 0.6 } = how
    let was = Array.from({ length: voices }, (_, i) => Math.round(about + (i - (voices - 1) / 2) * spread))
    const all = changes(text)
    for (const [when, long, c] of all) {
      const now = []
      for (const k of was) now.push(nearest(c.all, k, now) ?? k)
      // Every note of the chord is to be heard when there are voices for it.
      for (const need of c.all.slice(0, 3)) if (voices >= 3 && !now.some((k) => k % 12 === need)) { const twice = now.findIndex((k, i) => now.some((o, j) => j !== i && o % 12 === k % 12)); if (twice >= 0) now[twice] = nearest([need], now[twice]) }
      now.sort((x, y) => x - y)
      now.forEach((k, i) => this.put(who, at + when, long, k, { rise: 0.35, over: 0.35, ...how, pan: (how.pan ?? 0) + (voices > 1 ? (i / (voices - 1) - 0.5) * wide : 0) }))
      was = now
    }
    return at + all.beats
  }
  /** The lowest notes of chords, held. */
  bass(who, at, text, how = {}) {
    const { floor = 36 } = how
    const all = changes(text)
    for (const [when, long, c] of all) { let k = floor + ((c.low - floor) % 12 + 12) % 12; this.put(who, at + when, long, k, { rise: 0.25, over: 0.3, ...how }) }
    return at + all.beats
  }
  /** Chords broken into plucked notes: `way` says which of the chord's notes, low to high, on each `unit`; `.` is a rest. */
  broken(who, at, text, way, how = {}) {
    const { unit = 0.5, floor = 50 } = how
    const all = changes(text), steps = way.split(/\s+/).filter(Boolean)
    for (const [when, long, c] of all) {
      const ladder = []
      const low = floor + ((c.low - floor) % 12 + 12) % 12
      ladder.push(low)
      for (let k = low + 1; ladder.length < 10; k++) if (c.all.includes(k % 12)) ladder.push(k)
      for (let i = 0; i * unit < long - 1e-6; i++) { const s = steps[i % steps.length]; if (s !== '.') this.put(who, at + when + i * unit, unit, ladder[Number(s)], { ...how, db: (how.db ?? -14) + (i % steps.length === 0 ? 2 : 0) }) }
    }
    return at + all.beats
  }
  /** Blows by a pattern of `X` hard, `x`, `o` soft and `.`, one a `unit`, again and again up to `beats`. */
  beatOut(at, beats, pattern, hits, { unit = 0.5 } = {}) {
    const p = pattern.replace(/[\s|]/g, '')
    for (let i = 0; i * unit < beats - 1e-6; i++) { const c = p[i % p.length]; if (c !== '.') hits(at + i * unit, c === 'X' ? 3 : c === 'x' ? 0 : -6) }
    return at + beats
  }
  text() {
    const end = Math.max(...this.notes.map((n) => n[3] + (n[0] === 'pluck' ? 1.5 : 0))) + this.tail
    const f = (x) => (typeof x === 'number' ? Number(x.toFixed(4)) : x)
    return [`${f(end)} ${this.hall[0]} ${this.hall[1]} ${this.loud} -1.5`, ...this.notes.sort((x, y) => x[1] - y[1]).map((n) => n.map(f).join(' '))].join('\n') + '\n'
  }
}

/** The players, each with its own seat and way: `lute(song, at, "d3 a3", {…})`. */
const seat = (who, given) => (song, at, text, how = {}) => song.line(who, at, text, { ...given, ...how })
export const lute = seat('pluck', { db: -13, pan: -0.25, a: 0.42, b: 0.52, loose: 0.012 })
export const harp = seat('pluck', { db: -14, pan: 0.3, a: 0.12, b: 0.34, loose: 0.01 })
export const bassLute = seat('pluck', { db: -12, pan: 0.05, a: 0.3, b: 0.28 })
export const viol = seat('bow', { db: -15, pan: -0.2, rise: 0.22, over: 0.22 })
export const cello = seat('bow', { db: -13, pan: 0.25, rise: 0.22, over: 0.22 })
export const flute = seat('pipe', { db: -19, pan: 0.15, b: 1, over: 0.04, loose: 0.015 })
export const horn = seat('horn', { db: -15, pan: 0.2, a: 0, b: 0.15, rise: 0.12, over: 0.1 })
export const voice = seat('sing', { db: -15, pan: 0, a: 0, b: 3, rise: 0.25, over: 0.2 })
export const monks = seat('sing', { db: -15, pan: -0.1, a: 3, b: 4, rise: 0.2, over: 0.2 })
export const bells = seat('bell', { db: -22, pan: 0.2, a: 4, b: 0.5 })
/** Short bows on one note after another, as heavy strings saw at the gallop. */
export const saw = seat('bow', { db: -15, pan: -0.1, rise: 0.06, over: 0.02, loose: 0.005 })

/** One heavy church bell. */
export function toll(song, at, k = 38, db = -17, secs = 9) {
  song.put('bell', at, 1, k + 12, { db, a: secs, b: 0.55, sway: 0 })
  song.put('bell', at, 1, k + 0.09, { db: db - 5, a: secs * 1.2, b: 0.2, pan: 0.1, sway: 0 })
}
/** War drums, a frame drum, sticks, an anvil. */
export const war = (song, db = -8, root = 52) => (at, more) => {
  // The deep of it is felt, its skin and the sticks on its rim are what a phone can play.
  const side = (at * 2) % 2 ? 0.25 : -0.25
  song.put('drum', at, 1, root * 1.2, { db: db + more - 3, a: 0.8, pan: 0 })
  song.put('skin', at, 1, root * 3.4, { db: db + more - 3, a: 0.32, b: 0.8, pan: side })
  song.put('wood', at, 1, root * 9, { db: db + more - 12, a: 0.06, b: 0.6, pan: side })
  if (more > 0) song.put('drum', at + 0.02, 1, root * 1.9, { db: db + more - 5, a: 0.45 })
}
export const frame = (song, db = -16) => (at, more) => { song.put('skin', at, 1, more > 0 ? 88 : 132, { db: db + more, a: 0.28, b: 0.5, pan: 0.2 }); if (more > 0) song.put('drum', at, 1, 84, { db: db + more - 4, a: 0.3 }) }
export const sticks = (song, db = -26, hz_ = 900) => (at, more) => song.put('wood', at, 1, hz_, { db: db + more, a: 0.07, b: 0.9, pan: -0.3 })
export const anvil = (song, at, db = -22, k = 1240) => { song.put('iron', at, 1, k, { db, a: 1.3, b: 1.0, pan: 0.25 }); song.put('iron', at, 1, k * 1.51, { db: db - 6, a: 0.8, b: 1.1, pan: 0.2 }) }
