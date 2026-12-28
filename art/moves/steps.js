// Walking and running, from how people walk: how long a foot is on the ground and how it rolls over it, how the hips rise,
// sway and turn, and how the shoulders and arms go against them. A foot that is down stays where it is on the ground.
import { REST, armed } from './rig.js';
const TAU = Math.PI * 2;
const mix = (a, b, t) => a + (b - a) * t;
const ease = t => { const x = Math.min(Math.max(t, 0), 1); return x * x * (3 - 2 * x); };
/** Through (time, value) pairs without a stop at any of them, and never past one. */
const along = (keys, t) => {
  const n = keys.length;
  if (t <= keys[0][0]) return keys[0][1];
  if (t >= keys[n - 1][0]) return keys[n - 1][1];
  let i = 0;
  while (t > keys[i + 1][0]) i++;
  const rise = k => (keys[k + 1][1] - keys[k][1]) / (keys[k + 1][0] - keys[k][0]);
  const slope = k => { if (k <= 0 || k >= n - 1) return 0; const l = rise(k - 1), r = rise(k); return l * r <= 0 ? 0 : (2 * l * r) / (l + r); };
  const w = keys[i + 1][0] - keys[i][0], x = (t - keys[i][0]) / w;
  return (2 * x ** 3 - 3 * x ** 2 + 1) * keys[i][1] + (x ** 3 - 2 * x ** 2 + x) * slope(i) * w + (3 * x ** 2 - 2 * x ** 3) * keys[i + 1][1] + (x ** 3 - x ** 2) * slope(i + 1) * w;
};
const HEEL = 0.034, BALL = 0.078, ANKLE = 0.057;

/** One foot at `t` of a round: ahead of the hips, high, and how far its heel is up. */
const foot = (o, t) => {
  const { stride, down } = o, t1 = t - Math.floor(t);
  const flat = u => stride * (o.ahead * down - u); // where the middle of a foot that is down is
  const roll = u => along(o.roll, u / down);
  const on = u => {
    const a = roll(u);
    // Over the ball of the foot, or over the heel.
    const pivot = a >= 0 ? BALL : -HEEL;
    return [flat(u) + pivot - (pivot * Math.cos(a) - ANKLE * Math.sin(a)), Math.abs(pivot) * Math.sin(Math.abs(a)) + ANKLE * Math.cos(a), a];
  };
  if (t1 < down) return on(t1);
  const s = (t1 - down) / (1 - down), a = on(down), b = on(0);
  // Swung: it leaves as fast as the ground takes it back, and comes down with the ground.
  const v = -stride * (1 - down), h = (p, m0, q, m1) => (2 * s ** 3 - 3 * s ** 2 + 1) * p + (s ** 3 - 2 * s ** 2 + s) * m0 + (-2 * s ** 3 + 3 * s ** 2) * q + (s ** 3 - s ** 2) * m1;
  const x = h(a[0], v * o.off, b[0], v * o.lands);
  const y = mix(a[1], b[1], ease(s)) + along(o.lift, s);
  return [x, y, along([[0, a[2]], [o.folds[0], o.folds[1]], [o.folds[2], o.folds[3]], [1, b[2]]], s)];
};

export const GAITS = {
  // Somebody with a way to go, and who carries something heavy.
  walk: { stride: 0.78, down: 0.62, ahead: 0.50, off: 0.6, lands: 0.25, roll: [[0, -0.30], [0.12, 0], [0.52, 0.03], [0.80, 0.48], [1, 1.02]], folds: [0.22, 0.95, 0.72, -0.12], lift: [[0, 0], [0.30, 0.050], [0.62, 0.016], [0.86, 0.022], [1, 0]],
    hy: 0.4925, bob: 0.0150, high: 0.31, sway: 0.021, yaw: 0.15, turn: 0.17, side: 0.040, lean: 0.050, arms: [0.50, 0.05, 0.26, 0.42], moves: 0.9 },
  laden: { stride: 0.66, down: 0.66, ahead: 0.50, off: 0.6, lands: 0.25, roll: [[0, -0.18], [0.14, 0], [0.60, 0.03], [0.84, 0.40], [1, 0.84]], folds: [0.24, 0.72, 0.72, -0.06], lift: [[0, 0], [0.32, 0.036], [0.64, 0.012], [1, 0]],
    hy: 0.474, bob: 0.010, high: 0.33, sway: 0.030, yaw: 0.10, turn: 0.07, side: 0.065, lean: 0.17, arms: [0.20, 0.05, 0.35, 0.15], moves: 0.8 },
  // Soldiers on the road: longer, and heavier on the heel.
  march: { stride: 0.94, down: 0.60, ahead: 0.50, off: 0.7, lands: 0.25, roll: [[0, -0.36], [0.11, 0], [0.48, 0.03], [0.78, 0.55], [1, 1.10]], folds: [0.22, 1.02, 0.70, -0.16], lift: [[0, 0], [0.30, 0.064], [0.62, 0.022], [0.86, 0.030], [1, 0]],
    hy: 0.480, bob: 0.0190, high: 0.31, sway: 0.019, yaw: 0.17, turn: 0.20, side: 0.036, lean: 0.075, arms: [0.60, 0.08, 0.42, 0.48], moves: 1.0 },
  jog: { stride: 1.30, down: 0.40, ahead: 0.46, off: 1.0, lands: 0.5, roll: [[0, -0.10], [0.16, 0.0], [0.46, 0.10], [0.80, 0.62], [1, 1.05]], folds: [0.30, 1.30, 0.80, -0.02], lift: [[0, 0], [0.34, 0.135], [0.72, 0.070], [1, 0]],
    hy: 0.470, bob: -0.030, high: 0.185, sway: 0.011, yaw: 0.18, turn: 0.30, side: 0.030, lean: 0.17, arms: [0.78, 0.02, 1.35, 0.42], moves: 1.35 },
  run: { stride: 1.85, down: 0.31, ahead: 0.44, off: 1.1, lands: 0.6, roll: [[0, 0.02], [0.18, 0.04], [0.46, 0.20], [0.80, 0.75], [1, 1.15]], folds: [0.32, 1.55, 0.82, 0.05], lift: [[0, 0], [0.36, 0.235], [0.70, 0.130], [1, 0]],
    hy: 0.462, bob: -0.030, high: 0.15, sway: 0.008, yaw: 0.20, turn: 0.36, side: 0.026, lean: 0.24, arms: [1.00, 0.02, 1.45, 0.40], moves: 1.7 },
};

export const step = (name, t) => {
  const o = GAITS[name], c = (n, at) => Math.cos(TAU * n * (t - at));
  const k = { ...REST };
  const r = foot(o, t), l = foot(o, t + 0.5);
  [k.rfx, k.rfy, k.rfp] = r; [k.lfx, k.lfy, k.lfp] = l;
  const apart = name === 'run' ? 0.026 : name === 'jog' ? 0.030 : 0.036;
  k.rfz = apart; k.lfz = -apart;
  k.hx = 0.006 * c(2, 0.45);
  k.hy = o.hy + o.bob * c(2, o.high);
  k.hz = o.sway * c(1, o.high);
  k.yaw = -o.yaw * c(1, 0.02);
  k.turn = o.turn * c(1, 0.07); // the shoulders are a little late
  k.side = o.side * c(1, o.high + 0.07);
  k.lean = o.lean + 0.030 * c(2, 0.08);
  k.nod = 0.02 - 0.026 * c(2, 0.15);
  k.eyes = 0.035 * c(1, 0.16);
  k.moves = o.moves;
  const [far, fore, flex, more] = o.arms;
  // The arm opposite the leg, the forearm after the upper arm.
  const arm = at => { const a = -c(1, at), b = -c(1, at + 0.085); return [fore + far * a * (a > 0 ? 0.80 : 1), flex + more * (0.5 + 0.5 * b)]; };
  const ra = arm(0.03), la = arm(0.53);
  [k.rhx, k.rhy, k.rhz] = armed(k, 1, ra[0], ra[1], 0.12);
  [k.lhx, k.lhy, k.lhz] = armed(k, -1, la[0], la[1], 0.12);
  if (flex > 1) { k.rhz -= 0.035 * Math.max(-c(1, 0.03), 0); k.lhz += 0.035 * Math.max(-c(1, 0.53), 0); }
  return k;
};
