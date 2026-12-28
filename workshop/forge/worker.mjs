// Makes shapes beside the page: `{ id, name, recipe, draft }` in, its corners and triangles out. `ready` gives it the models.
import { adapt } from './adapt.mjs'
import { bake, readRaw } from './bake.mjs'

let dense, names, budgets, asked = new Map()
const get = (name) => { if (!asked.has(name)) asked.set(name, fetch(`/studio/forge/raw?name=${name}`).then(async (r) => { if (!r.ok) throw new Error(await r.text()); return readRaw(await r.arrayBuffer()) })); return asked.get(name) }
onmessage = async ({ data }) => {
    if (data.facts) return void ({ dense, names, budgets } = data.facts)
    if (data.forget) return void asked.clear()
    try {
        const { recipe, draft, kit: where } = data, kit = {}
        await Promise.all([get(recipe.of), ...(recipe.parts ?? []).filter((p) => p.what in where).map(async ({ what }) => { kit[what] = { where: where[what][0], raw: await get(`kit.${what}`) } })])
        const [near, far] = budgets[recipe.of], t = performance.now(), made = bake(adapt(await get(recipe.of), recipe, kit, dense), { names, near, far, draft })
        const out = { near: { v: new Uint8Array(made.near.v), i: new Uint8Array(made.near.i), corners: made.near.corners, triangles: made.near.triangles }, high: made.high, wide: made.wide, ms: performance.now() - t }
        postMessage({ id: data.id, made: out }, [out.near.v.buffer, out.near.i.buffer])
    } catch (e) { asked.delete(data.recipe.of); postMessage({ id: data.id, wrong: String(e.stack ?? e) }) }
}
