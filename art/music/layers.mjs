#!/usr/bin/env node
// The music of threat and battle in layers, out of Sinew:  node layers.mjs FOLDER
// FOLDER holds `loops.json` and a wav for each part ("battle-drums.wav"): all as long as each other, to go round without a
// gap. Each is made mono, louder by GAIN, all by the same, and written as AAC into ../../assets/music. A coder adds
// silence at both ends, so a file has LEAD seconds of its own end before the loop and of its beginning after it: wherever
// the loop came to lie, a stretch as long as the loop is whole (layers/layers.blood plays it). Needs ffmpeg.
import { spawnSync } from 'node:child_process'
import { existsSync, readFileSync, statSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const folder = process.argv[2], out = join(dirname(fileURLToPath(import.meta.url)), '../../assets/music')
if (!folder || !existsSync(join(folder, 'loops.json'))) { console.error('node layers.mjs FOLDER   FOLDER holds loops.json'); process.exit(2) }
/** `VIGIL_LEAD` in app/sound/vigil.blood is the same. The parts are quiet by themselves; the game turns many down. */
const LEAD = 0.3, GAIN = 8, RATE = 44100, KBPS = 40
const { seconds, loops } = JSON.parse(readFileSync(join(folder, 'loops.json'), 'utf8'))
const ffmpeg = (args, input) => { const r = spawnSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...args], { input, maxBuffer: 1 << 28 }); if (r.status) throw new Error(String(r.stderr)); return r.stdout }
const samples = (b) => new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + (b.length & ~3)))
const peak = (x) => 20 * Math.log10(x.reduce((m, v) => Math.max(m, Math.abs(v)), 1e-9))

for (const [kind, { parts }] of Object.entries(loops)) for (const part of parts) {
  const name = `${kind}-${part}`, to = join(out, `${name}.m4a`), many = Math.round(seconds * RATE), lead = Math.round(LEAD * RATE)
  const x = samples(ffmpeg(['-i', join(folder, `${name}.wav`), '-af', `pan=mono|c0=0.5*c0+0.5*c1,volume=${GAIN}dB`, '-ar', `${RATE}`, '-f', 'f32le', '-']))
  if (Math.abs(x.length - many) > 2) throw new Error(`${name} is ${x.length / RATE} s long, not ${seconds}`)
  const y = Float32Array.from({ length: many + 2 * lead }, (_, i) => x[(i - lead + many) % many] ?? 0)
  ffmpeg(['-f', 'f32le', '-ar', `${RATE}`, '-ac', '1', '-i', '-', '-c:a', 'aac', '-b:a', `${KBPS}k`, '-movflags', '+faststart', '-map_metadata', '-1', '-fflags', '+bitexact', to], Buffer.from(y.buffer))
  console.log(`${name.padEnd(22)} ${(statSync(to).size / 1024).toFixed(0)} KB  peak ${peak(samples(ffmpeg(['-i', to, '-f', 'f32le', '-']))).toFixed(1)} dB`)
}
