// Puts the code that sibling shaders share (the `.part.wgsl.txt` files) into each of them, the way sky.mjs puts the light
// into every shader that has it: a shader cannot name another file. Run `node scene/parts.mjs` after changing one.
import { readFileSync, readdirSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
const here = dirname(fileURLToPath(import.meta.url))
const light = readFileSync(join(here, 'sky.part.wgsl.txt'), 'utf8').trimEnd()
const parts = [
    ['solids.part.wgsl.txt', /\/\/ ---- The solid:[\s\S]*?\/\/ ---- End of the solid\./],
    ['folk.part.wgsl.txt', /\/\/ ---- The folk:[\s\S]*?\/\/ ---- End of the folk\./],
    ['life.part.wgsl.txt', /\/\/ ---- The life:[\s\S]*?\/\/ ---- End of the life\./],
    ['figures.part.wgsl.txt', /\/\/ ---- The figure:[\s\S]*?\/\/ ---- End of the figure\./],
]
for (const name of readdirSync(here).filter((f) => f.endsWith('.wgsl'))) {
    const path = join(here, name)
    const was = readFileSync(path, 'utf8')
    let now = was
    for (const [file, marks] of parts) {
        if (!marks.test(now)) continue
        const body = readFileSync(join(here, file), 'utf8').trimEnd().replace(/\/\/ ---- The light:[\s\S]*?\/\/ ---- End of the light\./, () => light)
        now = now.replace(marks, () => body)
    }
    if (now !== was) { writeFileSync(path, now); console.log(name) }
}
