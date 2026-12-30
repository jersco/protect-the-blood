// node art/heights.cjs : how high every shape of a building is, in tiles, out of assets/solids into show/pieces/heights.gen.blood.
// What breaks goes by it (life.Answer.Breaks). Run it after a building's shape was made anew.
const fs = require('fs'), path = require('path'), D = path.join(__dirname, '../assets/solids')
const KINDS = ['hall', 'house', 'farm', 'camp', 'quarry', 'store', 'barracks', 'stable', 'tower', 'smelter', 'smithy', 'orchard', 'piggery', 'bakery', 'granary', 'market', 'armoury', 'sanctum']
const high = f => { const v = fs.readFileSync(path.join(D, f)); let m = 0; for (let k = 0; k + 20 <= v.length; k += 20) m = Math.max(m, v.readInt16LE(k + 2)); return m / 4096 }
const all = fs.readdirSync(D).filter(f => f.endsWith('.0.v'))
const rows = KINDS.map(k => [1, 2, 3].map(a => { const own = k === 'farm' ? all.filter(f => f.startsWith('farm.')) : all.filter(f => f === `${k}.${a}.0.v` || k === 'house' && new RegExp(`^house\\.${a}\\.\\d\\.0\\.v$`).test(f)); return Math.max(...own.map(high)) }))
const KEPT = all.filter(f => f.startsWith('kept.')).length, kept = [...Array(KEPT)].map((_, n) => high(`kept.${n + 1}.0.v`))
if (process.argv[2]) { console.log(rows.map((r, i) => KINDS[i] + ' ' + r.map(x => x.toFixed(2))).join('\n')); process.exit() }
fs.writeFileSync(path.join(__dirname, '../show/pieces/heights.gen.blood'), `/// Made by \`node art/heights.cjs\`: how high each kind of building is as its shape has it, in tiles, for its three ages.
namespace realm.show

/// The shapes that are kept over the looks of an age (KEPT), by their number in the file's name.
pub const KEPT_HIGH: [f32; ${KEPT}] = [${kept.map(x => x.toFixed(2)).join(', ')}]
pub const BUILT_HIGH: [[f32; 3]; ${KINDS.length}] = [
${rows.map((r, i) => `    [${r.map(x => x.toFixed(2)).join(', ')}], // ${KINDS[i]}`).join('\n')}
]
`)
