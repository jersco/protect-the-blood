#!/usr/bin/env node
// Plays the music and the short calls of the game into its assets:  node score.mjs PLAYER [WORK] [NAME …]
// PLAYER is `score.film` built with bloodshot (`score.sh` does both). Needs ffmpeg for AAC.
import { execFile } from 'node:child_process'
import { mkdirSync, writeFileSync, statSync } from 'node:fs'
import { cpus } from 'node:os'
import { join, dirname } from 'node:path'
import { fileURLToPath } from 'node:url'
import { songs } from './songs.mjs'
import { cues } from './cues.mjs'

const [player, work = '/tmp/score', ...names] = process.argv.slice(2)
const assets = process.env.OUT ?? join(dirname(fileURLToPath(import.meta.url)), '../../assets')
const run = (what, args) => new Promise((done, fail) => execFile(what, args, { maxBuffer: 1 << 26 }, (e, out, err) => (e ? fail(new Error(`${what}: ${e.message}\n${err}`)) : done(out + err))))
mkdirSync(work, { recursive: true })
const wanted = (n) => !names.length || names.some((x) => n === x || (x.endsWith('*') && n.startsWith(x.slice(0, -1))))
const jobs = [...songs().map((s) => ['music', s]), ...cues().map((s) => ['calls', s])].filter(([, s]) => wanted(s.name))
async function one([kind, s]) {
  const notes = join(work, `${s.name}.notes`), wav = join(work, `${s.name}.wav`), out = join(assets, kind, `${s.name}.m4a`)
  mkdirSync(join(assets, kind), { recursive: true })
  writeFileSync(notes, s.text())
  const since = Date.now()
  await run(player, [notes, wav])
  // The silence after the last of the hall is cut.
  const cut = 'areverse,silenceremove=start_periods=1:start_threshold=-62dB,areverse'
  await run('ffmpeg', ['-y', '-loglevel', 'error', '-i', wav, '-af', cut, '-c:a', 'aac', '-b:a', kind === 'music' ? '88k' : '96k', '-movflags', '+faststart', '-map_metadata', '-1', out])
  console.log(`${s.name.padEnd(12)} ${s.notes.length} notes, ${((Date.now() - since) / 1000).toFixed(1)} s, ${(statSync(out).size / 1024).toFixed(0)} KB`)
}
const many = Math.max(2, Math.min(4, cpus().length - 4))
await Promise.all(Array.from({ length: many }, async () => { while (jobs.length) await one(jobs.shift()) }))
