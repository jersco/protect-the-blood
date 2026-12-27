// Puts the light that all shaders share (sky.part.wgsl.txt) into each of them that has its marks: a shader cannot name another file.
import { readFileSync, readdirSync, writeFileSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
const here = dirname(fileURLToPath(import.meta.url))
const part = readFileSync(join(here, 'sky.part.wgsl.txt'), 'utf8').trimEnd()
for (const name of readdirSync(here).filter((f) => f.endsWith('.wgsl'))) {
    const was = readFileSync(join(here, name), 'utf8')
    const now = was.replace(/\/\/ ---- The light:[\s\S]*?\/\/ ---- End of the light\./, () => part)
    if (now !== was) { writeFileSync(join(here, name), now); console.log(name) }
}
