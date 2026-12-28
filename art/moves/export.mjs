// Writes the moves as the game reads them:   node art/moves/export.mjs
// Each is sampled at even times, every channel of `rig.js` in its order, in 8192ths.
import { writeFileSync } from 'node:fs';
import { CHANNELS } from './rig.js';
import { GAITS, step } from './steps.js';
import { MOVES, GUARDS, move, settled } from './fights.js';

const ROUND = 24, FRAMES = 33;
const rows = [], word = k => rows.push(CHANNELS.map(c => Math.round((k[c] ?? 0) * 8192)).join(', ') + ',');
const upper = s => s[0].toUpperCase() + s.slice(1);
for (const g of Object.keys(GAITS)) for (let i = 0; i < ROUND; i++) word(step(g, i / ROUND));
const guards = rows.length;
for (const g of Object.keys(GUARDS)) word(settled(GUARDS[g]));
const moves = rows.length;
for (const m of Object.keys(MOVES)) for (let i = 0; i < FRAMES; i++) word(move(m, (MOVES[m][1] * i) / (FRAMES - 1)));
const arm = (names, value) => names.map((n, i) => `.${upper(n)} => ${value(n, i)}`).join(', ');
const m = Object.keys(MOVES), g = Object.keys(GAITS), s = Object.keys(GUARDS);
const f32 = x => (Number.isInteger(x) ? x.toFixed(1) : String(x)) + 'f32';
writeFileSync(new URL('../../scene/moves.gen.blood', import.meta.url), `/// Made by art/moves/export.mjs: how people walk, stand on guard, strike and fall, moment by moment.
namespace realm.scene

/// How somebody gets along.
@derive(Copy, Eq)
pub enum Gait { ${g.map(upper).join(', ')} }
/// How somebody stands who may be struck at any moment.
@derive(Copy, Eq)
pub enum Guard { ${s.map(upper).join(', ')} }
/// What somebody does once.
@derive(Copy, Eq)
pub enum Move { ${m.map(upper).join(', ')} }

const ROUND: u64 = ${ROUND}u64
const FRAMES: u64 = ${FRAMES}u64
/// How far a round of steps goes, in the body's own height.
pub fn Gait.stride(g: Gait) -> f32 { match g { ${arm(g, n => f32(GAITS[n].stride))} } }
fn Gait.row(g: Gait) -> u64 { match g { ${arm(g, (_, i) => i * ROUND + 'u64')} } }
fn Guard.row(g: Guard) -> u64 { match g { ${arm(s, (_, i) => guards + i + 'u64')} } }
fn Move.row(m: Move) -> u64 { match m { ${arm(m, (_, i) => moves + i * FRAMES + 'u64')} } }
/// How long it takes, in seconds, and how far into it a blow lands.
pub fn Move.secs(m: Move) -> f32 { match m { ${arm(m, n => f32(MOVES[n][1]))} } }
pub fn Move.lands(m: Move) -> f32 { match m { ${arm(m, n => f32(MOVES[n][2]))} } }
/// Whether they stay as it leaves them.
pub fn Move.stays(m: Move) -> bool { match m { ${arm(m, n => String(MOVES[n][3]))} } }

const TOLD: [i16; ${rows.length * CHANNELS.length}] = [
${rows.map(r => '    ' + r.replace(/(-?\d+)/g, '$1i16')).join('\n')}
]
`);
console.log(rows.length, 'poses');
