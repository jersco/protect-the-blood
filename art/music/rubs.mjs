#!/usr/bin/env node
// Where notes a half tone apart sound together for long, by piece and beat: some are meant, a slip shows as many.
const { songs } = await import('./songs.mjs')
const N = ['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B'], name = (h) => { const k = Math.round(69 + 12 * Math.log2(h / 440)); return [k, N[k % 12] + (Math.floor(k / 12) - 1)] }
for (const s of songs()) {
  const t = s.notes.filter((n) => ['bow','sing','horn','pluck','pipe','bell'].includes(n[0])).map((n) => { const held = (n[3] - n[1]); const end = n[0] === 'pluck' ? n[1] + Math.min(held, 0.8) : n[0] === 'bell' ? n[1] + 1.2 : n[1] + held / 1.28; return { who: n[0], a: n[1] / s.beat, b: end / s.beat, k: name(n[4]) } })
  const out = []; let total = 0
  for (let i = 0; i < t.length; i++) for (let j = i + 1; j < t.length; j++) { const x = t[i], y = t[j]; const d = Math.abs(x.k[0] - y.k[0]) % 12; if (d !== 1 && d !== 11) continue; const from = Math.max(x.a, y.a), over = Math.min(x.b, y.b) - from; if (over > 0.8) { total += over; out.push(`${from.toFixed(1)}:${x.who} ${x.k[1]}/${y.who} ${y.k[1]}(${over.toFixed(1)})`) } }
  console.log(s.name.padEnd(9), 'rubs', total.toFixed(0).padStart(4), 'of', (Math.max(...t.map((x) => x.b))).toFixed(0), out.slice(0, 7).join('  '))
}
