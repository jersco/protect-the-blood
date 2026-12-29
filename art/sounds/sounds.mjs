#!/usr/bin/env node
// The noise of the game's world out of its packs:  node sounds.mjs PACK[,PACK…] [NAME …]
// PACK is a folder with a pack's `manifest.json` and its sounds: Sinew's, that of bodies/, and the cut sounds of life. The last
// pack that has a name gives it. Each line of `list.txt` is trimmed, made mono, brought to one loudness (or, made level and
// faded already, only brought up by the pack's one gain) and written as AAC into ../../assets/sounds; what was made and how long it is goes into
// ../../app/sound/noises.gen.blood, so that the game never asks for a file that is not there. Needs ffmpeg.
import { spawn } from 'node:child_process'
import { existsSync, mkdirSync, readFileSync, writeFileSync, readdirSync, rmSync, statSync } from 'node:fs'
import { join, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'

const here = dirname(fileURLToPath(import.meta.url)), out = join(here, '../../assets/sounds'), table = join(here, '../../app/sound/noises.gen.blood')
const [given, ...names] = process.argv.slice(2), packs = (given ?? '').split(',')
if (!packs.every((p) => existsSync(join(p, 'manifest.json')))) { console.error('node sounds.mjs PACK[,PACK…] [NAME …]   PACK holds manifest.json'); process.exit(2) }
const RATE = 44100
/** How loud the loudest tenth of a second is, how loud a bed is all through, how high a peak may go before it is coded
 *  and after: in dB. `KEEP` is the one gain added to the sounds that come cut and levelled by their own maker. */
const LOUD = -14, BED = -24, PEAK = -1.5, TOP = -0.5, KEEP = 11
/** Seconds over which the next piece begins before the last one ends. `BED_OVER` and `FLOW_OVER` in noises.blood are the same. */
const OVER = { flow: 0.4, bed: 2.0 }
const db = (x) => 20 * Math.log10(Math.max(x, 1e-9)), amp = (x) => 10 ** (x / 20)

const run = (args, input) => new Promise((done, fail) => {
  const p = spawn('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...args]), all = []
  let said = ''
  p.stdout.on('data', (d) => all.push(d)); p.stderr.on('data', (d) => (said += d)); p.on('error', fail); p.stdin.on('error', () => {})
  p.on('close', (c) => (c ? fail(new Error(said)) : done(Buffer.concat(all))))
  p.stdin.end(input)
})
const read = async (file) => { const b = await run(['-i', file, '-ac', '1', '-ar', `${RATE}`, '-f', 'f32le', '-']); return new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + (b.length & ~3))) }

/** One second-order filter over all of `x`. */
function filter(x, [b0, b1, b2, a1, a2]) { const y = new Float32Array(x.length); let p = 0, q = 0; for (let i = 0; i < x.length; i++) { const v = x[i], w = b0 * v + p; p = b1 * v - a1 * w + q; q = b2 * v - a2 * w; y[i] = w } return y }
function highpass(hz) { const w = 2 * Math.PI * hz / RATE, c = Math.cos(w), a = Math.sin(w) / Math.SQRT2, n = 1 + a; return [(1 + c) / 2 / n, -(1 + c) / n, (1 + c) / 2 / n, (-2 * c) / n, (1 - a) / n] }
function lowpass(hz) { const w = 2 * Math.PI * hz / RATE, c = Math.cos(w), a = Math.sin(w) / Math.SQRT2, n = 1 + a; return [(1 - c) / 2 / n, (1 - c) / n, (1 - c) / 2 / n, (-2 * c) / n, (1 - a) / n] }
/** As ears weigh it: the low end counts little, what is over 1.5 kHz a little more (after BS.1770). */
const weighed = (x) => { const low = filter(filter(x, highpass(60)), highpass(150)), high = filter(low, highpass(1500)); return low.map((v, i) => v + 0.45 * high[i]) }
const top = (x) => db(x.reduce((m, v) => Math.max(m, Math.abs(v)), 0))
const strength = (x, from, to) => { let s = 0; for (let i = from; i < to; i++) s += x[i] * x[i]; return Math.sqrt(s / Math.max(to - from, 1)) }
/** The loudest `secs` of it; all of it when it is shorter. */
function loudest(x, secs) { const n = Math.min(Math.round(secs * RATE), x.length); let best = 0; for (let i = 0; i + n <= x.length; i += Math.max(1, n >> 3)) best = Math.max(best, strength(x, i, i + n)); return best }

/** Cut to where it begins to be heard, `quiet` dB under its loudest, and where it no longer is. */
function trimmed(x, secs, quiet = -32) {
  const step = Math.round(0.004 * RATE), many = Math.floor(x.length / step), e = Array.from({ length: many }, (_, k) => strength(x, k * step, (k + 1) * step)), top = Math.max(...e)
  const first = Math.max(0, e.findIndex((v) => v > top * amp(quiet)) - 1)
  let last = many - 1
  while (last > first && e[last] < top * amp(-42)) last--
  const from = first * step, to = Math.min((last + 1) * step, from + Math.round(secs * RATE))
  const y = x.slice(from, to), fade = Math.min(Math.round((to < (last + 1) * step ? 0.35 : 0.1) * y.length), Math.round(0.6 * RATE)), rise = 40
  for (let i = 0; i < rise; i++) y[i] *= i / rise
  for (let i = 0; i < fade; i++) y[y.length - 1 - i] *= Math.sin((Math.PI / 2) * (i / fade)) ** 2
  return y
}
/** The most even `secs` of something that goes on, faded so that the next one over its end is as loud as its middle. */
function piece(x, secs, over) {
  const n = Math.min(Math.round(secs * RATE), x.length), f = Math.round(over * RATE), half = RATE >> 1
  let best = 0, least = Infinity
  for (let from = 0; from + n <= x.length; from += half) {
    const e = []; for (let i = from; i + half <= from + n; i += half) e.push(db(strength(x, i, i + half)))
    const mean = e.reduce((a, b) => a + b, 0) / e.length, rough = e.reduce((a, b) => a + (b - mean) ** 2, 0) / e.length
    if (rough < least) { least = rough; best = from }
  }
  const y = x.slice(best, best + n)
  for (let i = 0; i < f; i++) { const u = Math.sin((Math.PI / 2) * (i / f)); y[i] *= u; y[n - 1 - i] *= u }
  return y
}
/** Louder by `gain`; what would go over the `ceiling` (dB) is bent, not cut. */
function louder(x, gain, ceiling) { const top = amp(ceiling), knee = top * 0.6; return x.map((v) => { const a = Math.abs(v * gain); return a <= knee ? v * gain : Math.sign(v) * (knee + (top - knee) * Math.tanh((a - knee) / (top - knee))) }) }

const lines = readFileSync(join(here, 'list.txt'), 'utf8').split('\n').filter((l) => l.trim() && !l.startsWith('#')).map((l) => { const [name, way, from, many, secs, loud, kbps, dull] = l.trim().split(/\s+/); return { name, way, from: from.split('|'), many: +many, secs: +secs, loud: +loud, kbps: +kbps, dull: +(dull ?? 0) } })
const has = new Map(packs.toReversed().flatMap((p) => JSON.parse(readFileSync(join(p, 'manifest.json'), 'utf8')).sounds.map((s) => [s.name, s.files.map((f) => join(p, f))])))
const wav = (f) => { const w = f.replace(/\.ogg$/, '.wav'); return existsSync(w) ? w : f }
mkdirSync(out, { recursive: true })

// What was made before and is not asked for now stays as it was told.
const told = new Map()
if (names.length && existsSync(table)) for (const m of readFileSync(table, 'utf8').matchAll(/"(\w+)" => \((\d+)u64, ([\d.]+)\)/g)) told.set(m[1], [+m[2], +m[3]])
let bytes = 0
async function make(l) {
  const from = l.from.find((n) => has.has(n))
  for (const f of readdirSync(out)) if (f.startsWith(`${l.name}-`)) rmSync(join(out, f))
  told.delete(l.name)
  if (!from) { console.log(`${l.name.padEnd(13)} the pack has no ${l.from.join(' or ')} yet`); return }
  // The first file is the sound itself, those after it its variations.
  const files = has.get(from).slice(0, l.many)
  let long = 0, size = 0
  const peaks = [], louds = []
  for (const [k, file] of files.entries()) {
    const full = filter(await read(wav(file)), highpass(38)), raw = l.dull ? filter(filter(full, lowpass(l.dull)), lowpass(l.dull)) : full
    const own = l.way === 'keep' || l.way === 'loop'
    const fixed = l.way === 'loop' ? Math.round(l.secs * RATE) : 0
    let cut = l.way === 'hit' ? trimmed(raw, l.secs) : l.way === 'blow' ? trimmed(raw, l.secs, -9) : l.way === 'flow' || l.way === 'bed' ? piece(l.way === 'flow' ? trimmed(raw, l.secs + 1) : raw, l.secs, OVER[l.way]) : raw
    if (fixed) { const y = new Float32Array(fixed); y.set(cut.subarray(0, fixed)); cut = y }
    const now = l.way === 'bed' ? strength(weighed(cut), 0, cut.length) : loudest(weighed(cut), 0.1)
    const gain = own ? amp(KEEP + l.loud) : amp((l.way === 'bed' ? BED : LOUD) + l.loud) / Math.max(now, 1e-6), to = join(out, `${l.name}-${k + 1}.m4a`)
    // What comes out of the coder is not quite what went in: where it goes over the top it is made again under a lower ceiling.
    let y, peak = 0
    for (let ceiling = PEAK, tries = 0; tries < 4; tries++, ceiling -= peak - TOP + 0.5) {
      y = louder(cut, gain, ceiling)
      await run(['-f', 'f32le', '-ar', `${RATE}`, '-ac', '1', '-i', '-', '-c:a', 'aac', '-b:a', `${l.kbps}k`, '-movflags', '+faststart', '-map_metadata', '-1', '-fflags', '+bitexact', to], Buffer.from(y.buffer, y.byteOffset, y.byteLength))
      peak = top(await read(to))
      if (peak <= TOP) break
    }
    long = Math.max(long, y.length / RATE); size += statSync(to).size
    peaks.push(peak); louds.push(db(l.way === 'bed' ? strength(weighed(y), 0, y.length) : loudest(weighed(y), 0.1)))
  }
  told.set(l.name, [files.length, long]); bytes += size
  const span = (a) => `${Math.min(...a).toFixed(1)}…${Math.max(...a).toFixed(1)}`
  console.log(`${l.name.padEnd(13)} ${from.padEnd(17)} ${files.length} × ${long.toFixed(2).padStart(5)} s  ${(size / 1024).toFixed(0).padStart(4)} KB  loud ${span(louds)}  peak ${span(peaks)}`)
}
const jobs = lines.filter((l) => !names.length || names.includes(l.name))
await Promise.all([0, 1, 2].map(async () => { while (jobs.length) await make(jobs.shift()) }))

const row = (l) => { const [n, secs] = told.get(l.name); return `        "${l.name}" => (${n}u64, ${secs.toFixed(2)})` }
writeFileSync(table, `/// Which noises there are in assets/sounds: made by art/sounds/sounds.mjs, not by hand.
namespace realm

/// How many variations of a noise there are, and how many seconds the longest is; none of what is not made yet.
fn noise_made(name: str) -> (u64, f64) {
    match name {
${lines.filter((l) => told.has(l.name)).map(row).join('\n')}
        _ => (0u64, 0.0)
    }
}
`)
console.log(`${(bytes / 1024).toFixed(0)} KB made; ${(readdirSync(out).reduce((s, f) => s + statSync(join(out, f)).size, 0) / 1024).toFixed(0)} KB in assets/sounds`)
