// Shows moves: each row a move, each figure a moment of it, as the game's eye sees them and from the side.
import { shape, posed } from './rig.js';
const DYES = [[1, 1, 1], [0.45, 0.09, 0.08], [0.34, 0.24, 0.16], [0.18, 0.12, 0.08], [0.62, 0.40, 0.29], [0.26, 0.24, 0.22], [0.24, 0.15, 0.09], [0.50, 0.52, 0.56], [0.45, 0.07, 0.07]];
export const WEARS = { spear: ['fighter', [0, 1, 24, 2, 7, 8, 16, 18, 20]], worker: ['worker', [0, 13, 5, 8, 2]], sword: ['heavy', [0, 1, 3, 4, 5, 6, 15, 18, 23, 7, 11, 2]], pike: ['heavy', [0, 3, 11, 19, 10, 27, 6]], bow: ['fighter', [0, 5, 21, 22, 12, 28]], bare: ['fighter', [0, 5, 9]] };

/** `rows`: [{as, poses, turn}]; saves a picture. */
export async function sheet(D, C, bulk, fs, ba, rows, path, { wide = 1.1, tall = 1.35, px = 150, up = 0.5 } = {}) {
  await ba.session.reset({ width: 100, height: 100, fps: 30 });
  const sc = C.scene;
  const made = {};
  let most = 0;
  for (let r = 0; r < rows.length; r++) {
    const row = rows[r], [body, on] = WEARS[row.as];
    const s = (made[row.as] ??= shape(fs.read_bytes(`folk/${body}.0.v`), fs.read_bytes(`folk/${body}.0.i`), on));
    most = Math.max(most, row.poses.length);
    for (let i = 0; i < row.poses.length; i++) {
      const me = D.meshes.new(`m${r}.${i}`), ob = D.objects.new(`o${r}.${i}`, me);
      sc.collection.objects.link(ob);
      const n = s.faces.length / 3;
      await bulk.mesh_upload({ object: ob.name, positions: posed(s, row.poses[i]), face_vertices: Int32Array.from(s.faces), face_sizes: new Int32Array(n).fill(3) });
      const col = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT');
      const c = new Float32Array(s.all.length * 4);
      s.all.forEach((a, j) => { const d = DYES[a.dye] ?? [1, 1, 1]; for (let q = 0; q < 3; q++) c[j * 4 + q] = Math.min(a.c[q] * d[q], 1); c[j * 4 + 3] = 1; });
      col.data.foreach_set('color', c);
      me.shade_smooth();
      ob.location = [i * wide, 0, -r * tall];
      ob.rotation_euler = [0, 0, row.turn ?? 0];
    }
  }
  // The eye is square to the sheet, so that figures stand in rows; a tilt shows them from above.
  const cam = D.objects.new('eye', D.cameras.new('eye'));
  sc.collection.objects.link(cam);
  cam.data.type = 'ORTHO';
  const w = most * wide, h = rows.length * tall;
  cam.data.ortho_scale = Math.max(w, h);
  for (const ob of sc.collection.objects) if (ob.type === 'MESH') { ob.rotation_mode = 'XYZ'; }
  cam.location = [(most - 1) * wide / 2, -30, -(rows.length - 1) * tall / 2 + 0.5];
  cam.rotation_euler = [Math.PI / 2, 0, 0];
  if (up) {
    // Each leans toward the eye by as much as the eye would be above them.
    const { Matrix } = await import('mathutils');
    for (const ob of sc.collection.objects) if (ob.type === 'MESH') {
      const at = Array.from(ob.location), z = ob.rotation_euler[2];
      ob.matrix_world = Matrix.Translation(at).matmul(Matrix.Rotation(up, 4, 'X')).matmul(Matrix.Rotation(z, 4, 'Z'));
    }
  }
  sc.camera = cam;
  sc.render.resolution_x = Math.round(w * px); sc.render.resolution_y = Math.round(h * px);
  const sh = sc.display.shading;
  sh.light = 'STUDIO'; sh.color_type = 'VERTEX'; sh.show_shadows = false; sh.show_cavity = true; sh.show_object_outline = false;
  sc.render.engine = 'BLENDER_WORKBENCH'; sc.display.render_aa = '8';
  sc.render.film_transparent = false;
  await ba.render.frame({ path, preset: 'scene' });
  return path;
}
