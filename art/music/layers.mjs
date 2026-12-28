#!/usr/bin/env node
// The music that is made with Sinew:  node layers.mjs FOLDER CALM
// First that of threat and battle, in layers, and the calm one of a threat far off, which goes round with them.
// FOLDER holds `loops.json` and a wav for each part ("battle-drums.wav"): all as long as each other, to go round without a
// gap. Each is made mono, louder by GAIN, all by the same, and written as AAC into ../../assets/music. A coder adds
// silence at both ends, so a file has LEAD seconds of its own end before the loop and of its beginning after it: wherever
// the loop came to lie, a stretch as long as the loop is whole (layers/layers.blood plays it).
// Then the calm pieces of the town, out of CALM: played once from end to end, for a long silence follows. Needs ffmpeg.
import { spawnSync } from 'node:child_process'
import { existsSync, readFileSync, statSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'

const [folder, calm] = process.argv.slice(2), out = join(dirname(fileURLToPath(import.meta.url)), '../../assets/music')
if (!folder || !calm || !existsSync(join(folder, 'loops.json'))) { console.error('node layers.mjs FOLDER CALM   FOLDER holds loops.json, CALM threat_calm.wav'); process.exit(2) }
/** `VIGIL_LEAD` in app/sound/vigil.blood is the same. The parts are quiet by themselves; the game turns many down. */
const LEAD = 0.3, GAIN = 8, RATE = 44100, KBPS = 40
/** The calm pieces are made as loud as the others. */
const PIECE_GAIN = 2, PIECE_KBPS = 64
const { seconds, loops } = JSON.parse(readFileSync(join(folder, 'loops.json'), 'utf8'))
const ffmpeg = (args, input) => { const r = spawnSync('ffmpeg', ['-hide_banner', '-loglevel', 'error', '-y', ...args], { input, maxBuffer: 1 << 28 }); if (r.status) throw new Error(String(r.stderr)); return r.stdout }
const samples = (b) => new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + (b.length & ~3)))
const peak = (x) => 20 * Math.log10(x.reduce((m, v) => Math.max(m, Math.abs(v)), 1e-9))

/** One part, out of the wav `from`. */
function layer(name, from) {
  const to = join(out, `${name}.m4a`), many = Math.round(seconds * RATE), lead = Math.round(LEAD * RATE)
  const x = samples(ffmpeg(['-i', from, '-af', `pan=mono|c0=0.5*c0+0.5*c1,volume=${GAIN}dB`, '-ar', `${RATE}`, '-f', 'f32le', '-']))
  if (Math.abs(x.length - many) > 2) throw new Error(`${name} is ${x.length / RATE} s long, not ${seconds}`)
  const y = Float32Array.from({ length: many + 2 * lead }, (_, i) => x[(i - lead + many) % many] ?? 0)
  ffmpeg(['-f', 'f32le', '-ar', `${RATE}`, '-ac', '1', '-i', '-', '-c:a', 'aac', '-b:a', `${KBPS}k`, '-movflags', '+faststart', '-map_metadata', '-1', '-fflags', '+bitexact', to], Buffer.from(y.buffer))
  console.log(`${name.padEnd(22)} ${(statSync(to).size / 1024).toFixed(0)} KB  peak ${peak(samples(ffmpeg(['-i', to, '-f', 'f32le', '-']))).toFixed(1)} dB`)
}
/** A whole piece, out of the wav `from`: a loop begins and ends in the middle of its sound, so both ends are faded. */
function piece(name, from, secs) {
  const to = join(out, `${name}.m4a`)
  ffmpeg(['-i', from, '-af', `volume=${PIECE_GAIN}dB,afade=t=in:d=1.5,afade=t=out:st=${secs - 5}:d=5`, '-c:a', 'aac', '-b:a', `${PIECE_KBPS}k`, '-movflags', '+faststart', '-map_metadata', '-1', '-fflags', '+bitexact', to])
  console.log(`${name.padEnd(22)} ${(statSync(to).size / 1024).toFixed(0)} KB  peak ${peak(samples(ffmpeg(['-i', to, '-f', 'f32le', '-']))).toFixed(1)} dB`)
}

// Not taken: the strings and brass of a threat, for a threat is to be quiet.
for (const [kind, { parts }] of Object.entries(loops)) for (const part of parts) if (`${kind}-${part}` !== 'threat-strings_brass') layer(`${kind}-${part}`, join(folder, `${kind}-${part}.wav`))
layer('threat-calm', join(calm, 'threat_calm.wav'))
piece('town-calm', join(calm, 'town_calm.wav'), 106.67)
piece('night-calm', join(calm, 'night_calm.wav'), 96)
