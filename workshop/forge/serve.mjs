// The forge's part of the studio's server: its page, the models it asks for, and what is kept.
import { existsSync, readFileSync, readdirSync } from 'node:fs'
import { dirname, join } from 'node:path'
import { fileURLToPath } from 'node:url'
import { facts, forget, keep, kept, models, reshape, sheet } from './store.mjs'

const here = dirname(fileURLToPath(import.meta.url)), realm = join(here, '../..'), text = (f) => readFileSync(join(realm, f), 'utf8')
const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript', mjs: 'text/javascript', webp: 'image/webp' }
/** The towns' colours, as `show/map.blood` has them. */
const towns = () => [...(text('show/map.blood').match(/fn colour\([\s\S]*?\n\}/)?.[0] ?? '').matchAll(/srgb\((\d+)u8, (\d+)u8, (\d+)u8/g)].map((m) => m.slice(1, 4).map((x) => x / 255)).slice(0, 10)

/** Answers what begins with `/studio/forge`: `[what, type]`, or null for what it does not have. */
export async function forge(path, url, body, codes) {
    const name = url.searchParams.get('name') ?? ''
    if (path === '') return [readFileSync(join(here, 'forge.html')), TYPES.html]
    if (/^\/\w+\.m?js$/.test(path) && existsSync(join(here, path))) return [readFileSync(join(here, path)), TYPES.js]
    if (path === '/facts') { const c = codes(); return [JSON.stringify({ ...(await facts()), sheet: sheet(), light: text('show/land/light.blood'), towns: towns(), kept: kept(), codes: { solids: c.solids, folk: c.folk } })] }
    if (path === '/raw' && /^[\w.]+$/.test(name)) return [(await models([name]))[0], 'application/octet-stream']
    if (path === '/asset' && /^(folk\/)?[\w.]+$/.test(name) && existsSync(join(realm, 'assets', name))) return [readFileSync(join(realm, 'assets', name)), TYPES[name.split('.').pop()] ?? 'application/octet-stream']
    if (path === '/body' && /^\w+\.\d\.v$/.test(name)) return [readFileSync(join(realm, 'art/bodies', name)), 'application/octet-stream']
    if (path === '/reshape') { const { chest, piece, shape } = JSON.parse(await body()); return [JSON.stringify(reshape(chest, piece, shape))] }
    if (path === '/keep') { const { kind, what } = JSON.parse(await body()); return [JSON.stringify(await keep(kind, what))] }
    if (path === '/forget') { const { kind, id } = JSON.parse(await body()); return [JSON.stringify(forget(kind, id))] }
    return null
}
/** The sources of the models: when one is saved, what is shown is made of it anew. */
export const sources = () => readdirSync(join(realm, 'art')).filter((f) => f.endsWith('.py')).map((f) => join(realm, 'art', f))
export const page = () => readdirSync(here).filter((f) => /\.(html|m?js)$/.test(f)).map((f) => join(here, f))
