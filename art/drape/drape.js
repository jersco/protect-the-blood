const spec = JSON.parse(fs.read('spec.json')), K = 1.8
for (const o of [...D.objects]) D.objects.remove(o)
const at = (p) => [p[0] * K, -p[2] * K, p[1] * K]
function grid(name, g, closed) {
  const m = g.length, n = g[0].length, v = [], f = []
  for (const r of g) for (const p of r) v.push(at(p))
  for (let i = 0; i < m - 1; i++) for (let j = 0; j < (closed ? n : n - 1); j++) { const e = (j + 1) % n; f.push([i * n + j, i * n + e, (i + 1) * n + e, (i + 1) * n + j]) }
  const me = D.meshes.new(name); me.from_pydata(v, [], f); me.update(); const o = D.objects.new(name, me); C.scene.collection.objects.link(o); return o
}
spec.body.forEach((g, i) => { const o = grid('body' + i, g, true), c = o.modifiers.new('c', 'COLLISION'); o.collision.thickness_outer = 0.006; o.collision.cloth_friction = 8 })
const c = spec.cloth[params.name], o = grid(params.name, c.g, c.closed), n = c.g[0].length
const vg = o.vertex_groups.new({ name: 'pin' }); vg.add(c.pins.flatMap((i) => Array.from({ length: n }, (_, j) => i * n + j)), 1, 'REPLACE')
const mod = o.modifiers.new('cloth', 'CLOTH'), s = mod.settings
s.quality = 6; s.mass = 0.6; s.tension_stiffness = 14; s.compression_stiffness = 14; s.shear_stiffness = 4; s.bending_stiffness = 9 * c.stiff; s.air_damping = 2.5
s.vertex_group_mass = 'pin'; s.shrink_min = -c.more
mod.collision_settings.collision_quality = 2; mod.collision_settings.distance_min = 0.006; mod.collision_settings.use_self_collision = true; mod.collision_settings.self_distance_min = 0.004
C.scene.frame_start = 1; C.scene.frame_end = params.frames; mod.point_cache.frame_end = params.frames
for (let i = 1; i <= params.frames; i++) C.scene.frame_set(i)
const dg = C.evaluated_depsgraph_get(), ev = o.evaluated_get(dg), me = ev.to_mesh(), out = []
for (const v of me.vertices) out.push([+(v.co[0] / K).toFixed(5), +(v.co[2] / K).toFixed(5), +(-v.co[1] / K).toFixed(5)])
fs.write(params.name + '.json', JSON.stringify(out)); return out.length
