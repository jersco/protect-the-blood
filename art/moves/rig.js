// The body that all moves are made on: what a pose is made of, and how a shape hangs on it. The game's shader
// (scene/folk.part.wgsl, `hung`) hangs the same shapes by the same rules, so what is seen here is what the game shows.
//
// x is ahead, y up, z to the right, in the body's own height.
export const CHANNELS = [
  'hx', 'hy', 'hz', 'knee', // the hips; how far up the knees bend
  'lean', 'turn', 'side', 'yaw', // the chest: forward, right shoulder back, to the right; and the hips' own turn
  'rfx', 'rfy', 'rfz', 'rfp', 'lfx', 'lfy', 'lfz', 'lfp', // where the ankles are, and how far up the heel is
  'rhx', 'rhy', 'rhz', 'rhe', 'lhx', 'lhy', 'lhz', 'lhe', // where the hands are, and how far out the elbow is
  'tx', 'ty', 'tz', 'shield', // where what the right hand holds points; the shield from the side to the front
  'eyes', 'nod', 'moves', 'tip', // the head; how much what is loose flies; the hips from upright to lying on the face
];
export const REST = {
  hx: 0, hy: 0.5, hz: 0, knee: 0, lean: 0.03, turn: 0, side: 0, yaw: 0,
  rfx: -0.02, rfy: 0.057, rfz: 0.062, rfp: 0, lfx: 0.03, lfy: 0.057, lfz: -0.062, lfp: 0,
  rhx: 0.04, rhy: 0.5, rhz: 0.15, rhe: 0, lhx: 0.035, lhy: 0.5, lhz: -0.15, lhe: 0,
  tx: 0, ty: 1, tz: 0, shield: 0.35, eyes: 0, nod: 0, moves: 0, tip: 0,
};

const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const mul = (a, k) => [a[0] * k, a[1] * k, a[2] * k];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = a => Math.sqrt(dot(a, a));
export const unit = a => mul(a, 1 / Math.max(len(a), 1e-6));
const yawed = (v, a) => [v[0] * Math.cos(a) - v[2] * Math.sin(a), v[1], v[2] * Math.cos(a) + v[0] * Math.sin(a)];
const pitched = (v, a) => [v[0] * Math.cos(a) - v[1] * Math.sin(a), v[1] * Math.cos(a) + v[0] * Math.sin(a), v[2]];
const rolled = (v, a) => [v[0], v[1] * Math.cos(a) - v[2] * Math.sin(a), v[2] * Math.cos(a) + v[1] * Math.sin(a)];
const swung = (v, a, b) => {
  const c = Math.max(dot(a, b), -0.985), w = cross(a, b);
  return add(add(mul(v, c), cross(w, v)), mul(w, dot(w, v) / (1 + c)));
};
const bent = (a, b, one, two, way) => {
  const d = sub(b, a), far = Math.max(len(d), 0.001), long = Math.min(far, one + two), u = mul(d, 1 / far);
  const along = (long * long + one * one - two * two) / (2 * long);
  const off = Math.sqrt(Math.max(one * one - along * along, 0));
  const side = sub(way, mul(u, dot(way, u)));
  return add(add(a, mul(d, along / long)), mul(side, off / Math.max(len(side), 0.001)));
};

export const hipsWay = (k, o) => pitched(yawed(o, k.yaw), -k.tip);
export const chestWay = (k, o) => pitched(yawed(rolled(o, k.side), k.turn), -k.lean);
export const hips = k => [k.hx, k.hy, k.hz];
export const shoulder = (k, s) => add(hips(k), chestWay(k, [0, 0.282, 0.106 * s]));
/** Where a hand is whose arm hangs `swing` ahead of the chest and `out` to the side, bent by `flex` at the elbow. */
export const armed = (k, s, swing, flex, out = 0.1) => {
  const way = a => chestWay(k, [Math.sin(a) * Math.cos(out), -Math.cos(a) * Math.cos(out), Math.sin(out) * s]);
  return add(add(shoulder(k, s), mul(way(swing), 0.155)), mul(way(swing + flex), 0.165));
};

const DOWN = [0, -1, 0], UP = [0, 1, 0];
const onBone = (p, a, long, from, to) => {
  const d = sub(to, from), far = Math.max(len(d), 0.001), o = sub(p, a);
  if (o[1] < 0) o[1] *= far / long;
  return add(from, swung(o, DOWN, mul(d, 1 / far)));
};
/** A corner of the shape as it hangs on bone `b`; `loose` is how freely. */
export const hung = (k, b, p, loose) => {
  const belt = [0, 0.5, 0], h = hips(k);
  if (b === 0) return add(h, hipsWay({ yaw: k.yaw, tip: k.tip + (k.lean - k.tip) * 0.35 }, sub(p, belt)));
  if (b === 1 || b === 2 || b === 17) {
    let o = p;
    if (b === 2) {
      const n = [0, 0.845, 0];
      o = add(n, pitched(yawed(rolled(sub(p, n), -k.side * 0.7), k.eyes - k.turn * 0.85), (k.lean - k.tip) * 0.7 - k.nod));
    }
    if (b === 17) o = [p[0] - loose * loose * (0.045 + 0.13 * k.moves), p[1], p[2]];
    return add(h, chestWay(k, sub(o, belt)));
  }
  if (b === 16) {
    const rs = add(h, hipsWay(k, [0, -0.01, 0.042])), ls = add(h, hipsWay(k, [0, -0.01, -0.042]));
    const rf = [k.rfx, k.rfy, k.rfz], lf = [k.lfx, k.lfy, k.lfz];
    const rk = bent(rs, rf, 0.2275, 0.2275, hipsWay(k, [1, k.knee, 0.12])), lk = bent(ls, lf, 0.2275, 0.2275, hipsWay(k, [1, k.knee, -0.12]));
    const low = Math.min(Math.max((0.5 - p[1]) / 0.2375, 0), 2);
    const leg = (s, kn, f) => (low < 1 ? add(s, mul(sub(kn, s), low)) : add(kn, mul(sub(f, kn), low - 1)));
    const t = Math.min(Math.max((p[2] + 0.06) / 0.12, 0), 1), side = t * t * (3 - 2 * t);
    const m = add(mul(leg(ls, lk, lf), 1 - side), mul(leg(rs, rk, rf), side));
    // Round the leg it hangs on, as the leg goes.
    return add(m, hipsWay(k, [p[0] * 1.05, 0, (p[2] - (side * 2 - 1) * 0.042) * 1.0]));
  }
  const s = b % 2 === 1 ? 1 : -1;
  if (b < 9) {
    const hip = add(h, hipsWay(k, [0, -0.01, 0.042 * s])), f = s > 0 ? [k.rfx, k.rfy, k.rfz] : [k.lfx, k.lfy, k.lfz];
    const kn = bent(hip, f, 0.2275, 0.2275, hipsWay(k, [1, k.knee, 0.12 * s]));
    if (b < 5) return onBone(p, [0, 0.49, 0.042 * s], 0.2275, hip, kn);
    if (b < 7) return onBone(p, [0, 0.2625, 0.042 * s], 0.2275, kn, f);
    return add(f, pitched(yawed(sub(p, [0, 0.035, 0.042 * s]), k.yaw * 0.7), -(s > 0 ? k.rfp : k.lfp)));
  }
  const sh = shoulder(k, s), hand = s > 0 ? [k.rhx, k.rhy, k.rhz] : [k.lhx, k.lhy, k.lhz], out = s > 0 ? k.rhe : k.lhe;
  if (b < 13) {
    const el = bent(sh, hand, 0.155, 0.165, chestWay(k, unit([-0.75, -0.55 + 1.3 * out, (0.45 + 0.6 * Math.abs(out)) * s])));
    if (b < 11) return onBone(p, [0, 0.782, 0.106 * s], 0.155, sh, el);
    return onBone(p, [0, 0.627, 0.106 * s], 0.165, el, hand);
  }
  const t = unit([k.tx, k.ty, k.tz]), o = sub(p, [0, 0.462, b === 13 ? 0.106 : -0.106]);
  if (b === 13) return add([k.rhx, k.rhy, k.rhz], swung(o, UP, t));
  if (b === 14) return add([k.lhx, k.lhy, k.lhz], pitched(yawed(o, k.shield), -k.tip));
  // The string is in the right hand while it is drawn.
  if (b === 18 && loose > 0.5 && k.shield > 0.5) return [k.rhx, k.rhy, k.rhz];
  return add([k.lhx, k.lhy, k.lhz], swung(o, UP, t));
};

/** The corners of a shape of assets/folk, those of the pieces that are worn. */
export const shape = (v, i, wears) => {
  const d = new DataView(v.buffer, v.byteOffset, v.byteLength), n = v.byteLength / 24, all = [];
  for (let k = 0; k < n; k++) {
    const o = k * 24, at = j => d.getInt16(o + j * 2, true) / 16384, u = j => d.getUint8(o + j);
    all.push({ p: [at(0), at(1), at(2)], loose: at(3), c: [u(12) / 127.5, u(13) / 127.5, u(14) / 127.5], b: u(16), b2: u(17), w: u(18) / 255, piece: u(19), dye: u(20) });
  }
  const t = i.byteLength % 4 === 0 && n > 65535 ? new Uint32Array(i.buffer, i.byteOffset, i.byteLength / 4) : new Uint16Array(i.buffer, i.byteOffset, i.byteLength / 2);
  const on = c => c.b !== 255 && (c.piece === 31 || wears.includes(c.piece)), faces = [];
  for (let k = 0; k < t.length; k += 3) if (on(all[t[k]]) && on(all[t[k + 1]]) && on(all[t[k + 2]])) faces.push(t[k], t[k + 1], t[k + 2]);
  return { all, faces };
};
/** Where they all are in a pose, as Blender has it: x ahead, y to the left, z up. */
export const posed = (s, k) => {
  const out = new Float32Array(s.all.length * 3);
  s.all.forEach((c, i) => {
    if (c.b > 18) return;
    let p = hung(k, c.b, c.p, c.loose);
    if (c.w > 0) p = add(mul(p, 1 - c.w), mul(hung(k, c.b2, c.p, c.loose), c.w));
    out[i * 3] = p[0]; out[i * 3 + 1] = -p[2]; out[i * 3 + 2] = p[1];
  });
  return out;
};
