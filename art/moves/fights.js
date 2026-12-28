// Blows and what they do to people, as key poses. A blow has four parts: the weight goes back and the shoulders wind up,
// slowly; hips, shoulders and hand go after one another into it, fast; it runs out past the foe; and they gather themselves.
import { REST, unit, shoulder } from './rig.js';

const stance = { rfx: -0.165, rfz: 0.090, rfp: 0.12, lfx: 0.145, lfz: -0.060, hy: 0.468, lean: 0.10 };
export const GUARDS = {
  // Sword or axe in the right hand, shield before the left shoulder.
  sword: { ...REST, ...stance, turn: 0.38, yaw: 0.25, rhx: 0.030, rhy: 0.740, rhz: 0.215, rhe: 0.15, tx: 0.30, ty: 0.93, tz: 0.12, lhx: 0.200, lhy: 0.690, lhz: -0.060, shield: 1.15 },
  spear: { ...REST, ...stance, turn: 0.45, yaw: 0.28, rhx: -0.060, rhy: 0.640, rhz: 0.170, rhe: 0.10, tx: 1, ty: 0.16, tz: -0.10, lhx: 0.205, lhy: 0.685, lhz: -0.060, shield: 1.20 },
  // Both hands on a long shaft: the left goes where the shaft is.
  pike: { ...REST, ...stance, turn: 0.42, yaw: 0.28, rhx: -0.100, rhy: 0.585, rhz: 0.130, tx: 1, ty: 0.24, tz: -0.12, two: 0.30, shield: 1 },
  bow: { ...REST, ...stance, hy: 0.482, lean: 0.03, turn: 0.55, yaw: 0.45, rhx: 0.060, rhy: 0.600, rhz: 0.120, tx: 0.45, ty: 0.9, tz: 0.0, lhx: 0.190, lhy: 0.640, lhz: -0.110, shield: 0 },
  staff: { ...REST, ...stance, hy: 0.480, turn: 0.20, yaw: 0.15, rhx: 0.130, rhy: 0.660, rhz: 0.140, tx: 0.10, ty: 1, tz: 0.05, lhx: 0.190, lhy: 0.700, lhz: -0.110, shield: 1 },
};
const lunge = x => ({ lfx: x });
const down = { hy: 0.100, rfy: 0.045, lfy: 0.045 };

/** name: [the guard it comes from and goes back to, seconds, the moment it lands, whether it stays as it ends, keys]. */
export const MOVES = {
  cut: ['sword', 1.25, 0.46, false, [
    [0.30, { hx: -0.035, hy: 0.474, turn: 0.95, yaw: 0.40, lean: -0.05, side: 0.10, rhx: -0.085, rhy: 0.935, rhz: 0.215, rhe: 0.5, tx: -0.62, ty: 0.75, tz: 0.12, lhx: 0.225, lhy: 0.720, lfx: 0.150 }],
    [0.38, { hx: 0.010, hy: 0.470, turn: 0.62, yaw: 0.10, lean: 0.06, side: 0.05, rhx: 0.020, rhy: 0.985, rhz: 0.170, rhe: 0.4, tx: -0.35, ty: 0.92, tz: 0.05, lhx: 0.200, lhy: 0.690, lfx: 0.205, lfy: 0.092 }],
    [0.46, { hx: 0.075, hy: 0.446, turn: -0.12, yaw: -0.10, lean: 0.24, side: -0.04, rhx: 0.310, rhy: 0.770, rhz: 0.060, tx: 0.95, ty: 0.28, tz: -0.10, lhx: 0.120, lhy: 0.650, lhz: -0.140, rfp: 0.45, ...lunge(0.245) }],
    [0.55, { hx: 0.085, hy: 0.436, turn: -0.62, yaw: -0.18, lean: 0.36, side: -0.08, rhx: 0.215, rhy: 0.520, rhz: -0.110, tx: 0.52, ty: -0.62, tz: -0.58, lhx: 0.040, lhy: 0.620, lhz: -0.200, rfp: 0.55, ...lunge(0.245) }],
    [0.76, { hx: 0.075, hy: 0.440, turn: -0.58, yaw: -0.14, lean: 0.33, side: -0.07, rhx: 0.190, rhy: 0.500, rhz: -0.130, tx: 0.30, ty: -0.66, tz: -0.68, lhx: 0.060, lhy: 0.620, lhz: -0.190, rfp: 0.50, ...lunge(0.245) }]]],
  back: ['sword', 1.20, 0.44, false, [
    [0.28, { hx: -0.025, hy: 0.470, turn: -0.55, yaw: -0.10, lean: 0.06, side: -0.06, rhx: 0.070, rhy: 0.835, rhz: -0.150, rhe: 0.5, tx: -0.45, ty: 0.55, tz: -0.70, lhx: 0.150, lhy: 0.600, lhz: -0.130 }],
    [0.36, { hx: 0.020, hy: 0.462, turn: -0.35, yaw: 0.10, lean: 0.12, rhx: 0.180, rhy: 0.830, rhz: -0.100, rhe: 0.4, tx: 0.20, ty: 0.45, tz: -0.86, lhx: 0.120, lhy: 0.600, lhz: -0.150, lfx: 0.190, lfy: 0.085 }],
    [0.44, { hx: 0.065, hy: 0.450, turn: 0.22, yaw: 0.25, lean: 0.18, side: 0.04, rhx: 0.330, rhy: 0.760, rhz: 0.100, tx: 0.97, ty: 0.12, tz: 0.12, lhx: 0.060, lhy: 0.620, lhz: -0.200, rfp: 0.35, ...lunge(0.220) }],
    [0.54, { hx: 0.070, hy: 0.448, turn: 0.82, yaw: 0.36, lean: 0.16, side: 0.09, rhx: 0.120, rhy: 0.690, rhz: 0.375, tx: 0.05, ty: -0.05, tz: 1, lhx: 0.090, lhy: 0.640, lhz: -0.190, rfp: 0.35, ...lunge(0.220) }],
    [0.74, { hx: 0.055, hy: 0.452, turn: 0.86, yaw: 0.36, lean: 0.14, side: 0.08, rhx: 0.060, rhy: 0.670, rhz: 0.370, tx: -0.30, ty: -0.05, tz: 0.95, lhx: 0.120, lhy: 0.650, lhz: -0.160, rfp: 0.30, ...lunge(0.220) }]]],
  thrust: ['sword', 1.10, 0.42, false, [
    [0.27, { hx: -0.055, hy: 0.466, turn: 0.98, yaw: 0.45, lean: 0.04, rhx: -0.170, rhy: 0.735, rhz: 0.170, rhe: 0.4, tx: 1, ty: 0.05, tz: -0.10, lhx: 0.240, lhy: 0.710, lhz: -0.050, lfx: 0.150 }],
    [0.42, { hx: 0.105, hy: 0.432, turn: -0.30, yaw: -0.15, lean: 0.24, rhx: 0.420, rhy: 0.765, rhz: 0.050, tx: 1, ty: 0.02, tz: -0.03, lhx: -0.010, lhy: 0.600, lhz: -0.200, rfp: 0.60, ...lunge(0.290) }],
    [0.54, { hx: 0.110, hy: 0.430, turn: -0.34, yaw: -0.16, lean: 0.26, rhx: 0.425, rhy: 0.750, rhz: 0.045, tx: 1, ty: -0.03, tz: -0.04, lhx: -0.020, lhy: 0.590, lhz: -0.205, rfp: 0.62, ...lunge(0.290) }],
    [0.72, { hx: 0.040, hy: 0.452, turn: 0.35, yaw: 0.10, lean: 0.14, rhx: 0.080, rhy: 0.730, rhz: 0.170, tx: 0.9, ty: 0.35, tz: 0.0, lhx: 0.160, lhy: 0.660, lhz: -0.110, lfx: 0.230, lfy: 0.080 }]]],
  bash: ['sword', 1.05, 0.38, false, [
    [0.24, { hx: -0.045, hy: 0.452, turn: -0.05, yaw: 0.10, lean: 0.14, lhx: 0.080, lhy: 0.670, lhz: -0.120, shield: 1.0, rhx: 0.020, rhy: 0.680, rhz: 0.220 }],
    [0.38, { hx: 0.110, hy: 0.452, turn: 0.92, yaw: 0.45, lean: 0.20, lhx: 0.335, lhy: 0.755, lhz: 0.010, shield: 1.45, rhx: -0.100, rhy: 0.660, rhz: 0.250, tx: 0.1, ty: 0.9, tz: 0.35, rfp: 0.55, ...lunge(0.270) }],
    [0.52, { hx: 0.105, hy: 0.450, turn: 0.95, yaw: 0.45, lean: 0.22, lhx: 0.340, lhy: 0.750, lhz: 0.010, shield: 1.45, rhx: -0.100, rhy: 0.660, rhz: 0.250, tx: 0.1, ty: 0.9, tz: 0.35, rfp: 0.55, ...lunge(0.270) }]]],
  jab: ['spear', 1.10, 0.42, false, [
    [0.27, { hx: -0.060, hy: 0.462, turn: 0.95, yaw: 0.45, lean: 0.04, rhx: -0.230, rhy: 0.655, rhz: 0.160, rhe: 0.35, tx: 1, ty: 0.10, tz: -0.10, lhx: 0.240, lhy: 0.710 }],
    [0.42, { hx: 0.100, hy: 0.436, turn: -0.28, yaw: -0.12, lean: 0.24, rhx: 0.360, rhy: 0.735, rhz: 0.070, tx: 1, ty: 0.03, tz: -0.05, lhx: 0.060, lhy: 0.640, lhz: -0.180, rfp: 0.60, ...lunge(0.285) }],
    [0.53, { hx: 0.105, hy: 0.434, turn: -0.32, yaw: -0.12, lean: 0.26, rhx: 0.370, rhy: 0.720, rhz: 0.065, tx: 1, ty: -0.02, tz: -0.05, lhx: 0.050, lhy: 0.640, lhz: -0.180, rfp: 0.62, ...lunge(0.285) }],
    [0.72, { hx: 0.030, hy: 0.452, turn: 0.45, yaw: 0.15, lean: 0.12, rhx: -0.040, rhy: 0.680, rhz: 0.170, tx: 1, ty: 0.18, tz: -0.08, lhx: 0.190, lhy: 0.680, lhz: -0.080, lfx: 0.225, lfy: 0.080 }]]],
  stab: ['spear', 1.20, 0.46, false, [
    [0.30, { hx: -0.040, hy: 0.474, turn: 0.90, yaw: 0.42, lean: -0.04, side: 0.06, rhx: -0.150, rhy: 0.945, rhz: 0.170, rhe: 0.8, tx: 1, ty: -0.04, tz: -0.08, lhx: 0.235, lhy: 0.730 }],
    [0.46, { hx: 0.090, hy: 0.440, turn: -0.30, yaw: -0.12, lean: 0.30, side: -0.04, rhx: 0.330, rhy: 0.900, rhz: 0.090, rhe: 0.5, tx: 1, ty: -0.36, tz: -0.06, lhx: 0.090, lhy: 0.640, lhz: -0.170, rfp: 0.60, ...lunge(0.270) }],
    [0.57, { hx: 0.095, hy: 0.436, turn: -0.36, yaw: -0.12, lean: 0.34, side: -0.05, rhx: 0.340, rhy: 0.850, rhz: 0.080, rhe: 0.4, tx: 1, ty: -0.46, tz: -0.06, lhx: 0.080, lhy: 0.630, lhz: -0.170, rfp: 0.60, ...lunge(0.270) }],
    [0.78, { hx: 0.020, hy: 0.456, turn: 0.50, yaw: 0.20, lean: 0.10, rhx: -0.080, rhy: 0.800, rhz: 0.180, rhe: 0.4, tx: 1, ty: 0.10, tz: -0.08, lfx: 0.215, lfy: 0.078 }]]],
  push: ['pike', 1.15, 0.44, false, [
    [0.28, { hx: -0.060, hy: 0.458, turn: 0.80, yaw: 0.42, lean: 0.06, rhx: -0.215, rhy: 0.600, rhz: 0.150, tx: 1, ty: 0.12, tz: -0.10 }],
    [0.44, { hx: 0.095, hy: 0.434, turn: 0.10, yaw: 0.05, lean: 0.28, rhx: 0.110, rhy: 0.665, rhz: 0.110, tx: 1, ty: 0.06, tz: -0.08, rfp: 0.60, ...lunge(0.280) }],
    [0.56, { hx: 0.100, hy: 0.432, turn: 0.06, yaw: 0.05, lean: 0.30, rhx: 0.120, rhy: 0.655, rhz: 0.105, tx: 1, ty: 0.04, tz: -0.08, rfp: 0.62, ...lunge(0.280) }],
    [0.76, { hx: 0.010, hy: 0.454, turn: 0.45, yaw: 0.25, lean: 0.12, rhx: -0.120, rhy: 0.600, rhz: 0.135, tx: 1, ty: 0.18, tz: -0.10, lfx: 0.220, lfy: 0.080 }]]],
  chop: ['pike', 1.45, 0.56, false, [
    [0.36, { hx: -0.045, hy: 0.480, turn: 0.70, yaw: 0.38, lean: -0.12, side: 0.08, rhx: -0.080, rhy: 0.830, rhz: 0.170, rhe: 0.4, tx: -0.30, ty: 0.95, tz: 0.00, two: 0.26 }],
    [0.46, { hx: 0.010, hy: 0.478, turn: 0.40, yaw: 0.15, lean: 0.04, rhx: 0.050, rhy: 0.860, rhz: 0.130, rhe: 0.3, tx: 0.25, ty: 0.97, tz: -0.04, two: 0.24, lfx: 0.200, lfy: 0.090 }],
    [0.56, { hx: 0.080, hy: 0.436, turn: -0.10, yaw: -0.05, lean: 0.34, side: -0.03, rhx: 0.150, rhy: 0.640, rhz: 0.080, tx: 0.98, ty: 0.18, tz: -0.06, two: 0.22, rfp: 0.50, ...lunge(0.255) }],
    [0.67, { hx: 0.085, hy: 0.426, turn: -0.18, yaw: -0.08, lean: 0.48, rhx: 0.140, rhy: 0.520, rhz: 0.070, tx: 0.90, ty: -0.42, tz: -0.06, two: 0.22, rfp: 0.55, ...lunge(0.255) }],
    [0.92, { hx: 0.060, hy: 0.434, turn: -0.05, yaw: 0.00, lean: 0.42, rhx: 0.110, rhy: 0.520, rhz: 0.080, tx: 0.92, ty: -0.36, tz: -0.06, two: 0.22, rfp: 0.45, ...lunge(0.255) }]]],
  // A boot in the belly, the shield drawn in and the blade out for balance.
  kick: ['sword', 1.10, 0.42, false, [
    [0.24, { hx: 0.010, hy: 0.476, turn: -0.10, yaw: -0.05, lean: 0.06, side: -0.10, rfx: 0.090, rfy: 0.235, rfz: 0.050, rfp: 0.55, knee: 0.9, rhx: -0.060, rhy: 0.690, rhz: 0.250, rhe: 0.4, tx: -0.20, ty: 0.80, tz: 0.55, lhx: 0.150, lhy: 0.720, lhz: -0.050, lfx: 0.060 }],
    [0.42, { hx: 0.090, hy: 0.470, turn: -0.38, yaw: -0.30, lean: -0.26, side: -0.14, rfx: 0.470, rfy: 0.455, rfz: 0.030, rfp: -0.55, knee: 0.6, rhx: -0.140, rhy: 0.700, rhz: 0.300, rhe: 0.5, tx: -0.45, ty: 0.55, tz: 0.70, lhx: 0.170, lhy: 0.740, lhz: -0.060, lfx: 0.060, lfp: 0.30 }],
    [0.52, { hx: 0.095, hy: 0.466, turn: -0.34, yaw: -0.28, lean: -0.20, side: -0.12, rfx: 0.440, rfy: 0.420, rfz: 0.035, rfp: -0.45, knee: 0.6, rhx: -0.130, rhy: 0.690, rhz: 0.300, rhe: 0.5, tx: -0.45, ty: 0.55, tz: 0.70, lhx: 0.170, lhy: 0.720, lhz: -0.070, lfx: 0.060, lfp: 0.20 }],
    [0.74, { hx: 0.080, hy: 0.452, turn: 0.05, yaw: 0.05, lean: 0.16, side: 0.02, rfx: 0.100, rfy: 0.130, rfz: 0.080, rfp: 0.10, rhx: 0.000, rhy: 0.710, rhz: 0.240, tx: 0.10, ty: 0.92, tz: 0.30, lhx: 0.190, lhy: 0.700, lhz: -0.060, lfx: 0.080 }]]],
  // From over the head with all they weigh behind it, down to the knee, and dragged up again.
  over: ['sword', 1.55, 0.62, false, [
    [0.24, { hx: -0.050, hy: 0.450, turn: 0.75, yaw: 0.35, lean: 0.02, rhx: -0.060, rhy: 0.720, rhz: 0.235, rhe: 0.4, tx: -0.50, ty: 0.70, tz: 0.40, lhx: 0.210, lhy: 0.700, lhz: -0.050 }],
    [0.48, { hx: 0.015, hy: 0.508, turn: 0.42, yaw: 0.18, lean: -0.24, side: 0.06, nod: -0.10, rhx: -0.060, rhy: 1.060, rhz: 0.110, rhe: 0.8, tx: -0.80, ty: 0.55, tz: -0.05, lhx: 0.140, lhy: 0.930, lhz: -0.030, shield: 1.3, rfp: 0.55, lfx: 0.210, lfy: 0.125, lfp: -0.10 }],
    [0.62, { hx: 0.110, hy: 0.412, turn: -0.20, yaw: -0.12, lean: 0.46, rhx: 0.330, rhy: 0.660, rhz: 0.040, tx: 0.98, ty: 0.02, tz: -0.06, lhx: 0.050, lhy: 0.560, lhz: -0.200, rfp: 0.70, ...lunge(0.290) }],
    [0.71, { hx: 0.120, hy: 0.392, turn: -0.30, yaw: -0.16, lean: 0.68, nod: -0.10, rhx: 0.270, rhy: 0.440, rhz: 0.000, tx: 0.80, ty: -0.62, tz: -0.10, lhx: 0.010, lhy: 0.500, lhz: -0.230, rfp: 0.75, ...lunge(0.290) }],
    [1.02, { hx: 0.095, hy: 0.408, turn: -0.18, yaw: -0.08, lean: 0.54, rhx: 0.230, rhy: 0.450, rhz: 0.040, tx: 0.78, ty: -0.58, tz: 0.05, lhx: 0.060, lhy: 0.540, lhz: -0.190, rfp: 0.60, ...lunge(0.280) }]]],
  // Out of the quiver, on the string, drawn with the back, held, and let go.
  shoot: ['bow', 2.10, 1.42, false, [
    [0.32, { turn: 0.35, lean: -0.02, rhx: -0.060, rhy: 0.935, rhz: 0.090, rhe: 0.7, lhx: 0.200, lhy: 0.640 }],
    [0.62, { shield: 1, turn: 0.45, nod: 0.22, rhx: 0.205, rhy: 0.720, rhz: -0.030, rhe: 0.1, lhx: 0.250, lhy: 0.700, lhz: -0.080 }],
    [0.82, { shield: 1, tx: 0.10, ty: 1, tz: 0.14, turn: 0.62, yaw: 0.50, rhx: 0.250, rhy: 0.830, rhz: -0.030, rhe: 0.3, lhx: 0.315, lhy: 0.835, lhz: -0.070 }],
    [1.18, { shield: 1, tx: 0.02, ty: 1, tz: 0.10, hx: -0.010, turn: 1.08, yaw: 0.60, lean: -0.05, rhx: 0.015, rhy: 0.870, rhz: 0.055, rhe: 0.75, lhx: 0.330, lhy: 0.860, lhz: -0.075 }],
    [1.40, { shield: 1, tx: 0.02, ty: 1, tz: 0.10, hx: -0.012, turn: 1.12, yaw: 0.60, lean: -0.06, rhx: 0.005, rhy: 0.872, rhz: 0.060, rhe: 0.78, lhx: 0.332, lhy: 0.862, lhz: -0.075 }],
    [1.44, { shield: 0, tx: 0.04, ty: 1, tz: 0.10, hx: -0.016, turn: 1.20, yaw: 0.60, lean: -0.08, rhx: -0.100, rhy: 0.880, rhz: 0.120, rhe: 0.8, lhx: 0.340, lhy: 0.850, lhz: -0.085 }],
    [1.72, { tx: 0.25, ty: 1, tz: 0.10, turn: 1.00, yaw: 0.55, lean: -0.03, rhx: -0.060, rhy: 0.820, rhz: 0.140, rhe: 0.6, lhx: 0.315, lhy: 0.810, lhz: -0.090 }]]],
  block: ['sword', 0.72, 0.12, false, [
    [0.10, { hx: 0.010, hy: 0.440, turn: 0.62, yaw: 0.35, lean: 0.12, lhx: 0.235, lhy: 0.840, lhz: -0.020, shield: 1.45, rhx: -0.030, rhy: 0.700, rhz: 0.230, nod: 0.12 }],
    [0.19, { hx: -0.055, hy: 0.432, turn: 0.78, yaw: 0.38, lean: -0.02, lhx: 0.150, lhy: 0.800, lhz: -0.035, shield: 1.45, rhx: -0.050, rhy: 0.690, rhz: 0.240, nod: 0.16, rfp: 0.05 }],
    [0.36, { hx: -0.030, hy: 0.444, turn: 0.60, yaw: 0.32, lean: 0.06, lhx: 0.190, lhy: 0.770, lhz: -0.040, shield: 1.35 }]]],
  parry: ['pike', 0.74, 0.12, false, [
    [0.11, { hx: 0.000, hy: 0.448, turn: 0.30, yaw: 0.25, lean: 0.02, rhx: 0.080, rhy: 0.640, rhz: 0.130, tx: 0.35, ty: 0.90, tz: -0.35, two: 0.26 }],
    [0.21, { hx: -0.050, hy: 0.440, turn: 0.42, yaw: 0.28, lean: -0.05, rhx: 0.050, rhy: 0.650, rhz: 0.140, tx: 0.10, ty: 0.95, tz: -0.40, two: 0.26 }],
    [0.42, { hx: -0.020, hy: 0.456, turn: 0.45, lean: 0.06, rhx: -0.030, rhy: 0.610, rhz: 0.130, tx: 0.80, ty: 0.55, tz: -0.20, two: 0.28 }]]],
  // Struck: it goes through the chest first, the head after it, and a foot catches them.
  hit: ['sword', 0.80, 0, false, [
    [0.08, { hx: -0.045, hy: 0.456, turn: 0.85, side: 0.12, lean: -0.16, nod: 0.18, rhx: -0.060, rhy: 0.680, rhz: 0.270, lhx: 0.130, lhy: 0.620, lhz: -0.180 }],
    [0.20, { hx: -0.085, hy: 0.440, turn: 0.70, side: 0.16, lean: -0.24, nod: -0.18, rhx: -0.050, rhy: 0.620, rhz: 0.290, lhx: 0.110, lhy: 0.590, lhz: -0.210, rfx: -0.215, rfy: 0.075 }],
    [0.42, { hx: -0.075, hy: 0.438, turn: 0.50, side: 0.05, lean: 0.10, nod: 0.10, rhx: 0.000, rhy: 0.660, rhz: 0.230, lhx: 0.170, lhy: 0.650, lhz: -0.100, rfx: -0.255 }]]],
  jolt: ['sword', 0.85, 0, false, [
    [0.08, { hx: -0.040, hy: 0.452, turn: -0.10, side: -0.12, lean: -0.08, nod: 0.24, rhx: 0.080, rhy: 0.640, rhz: 0.200, lhx: 0.060, lhy: 0.600, lhz: -0.230 }],
    [0.22, { hx: -0.075, hy: 0.428, turn: -0.20, side: -0.16, lean: 0.26, nod: 0.12, rhx: 0.110, rhy: 0.560, rhz: 0.150, lhx: 0.080, lhy: 0.560, lhz: -0.200, rfx: -0.200, rfy: 0.070 }],
    [0.46, { hx: -0.060, hy: 0.436, turn: 0.15, side: -0.04, lean: 0.22, rhx: 0.050, rhy: 0.640, rhz: 0.190, lhx: 0.160, lhy: 0.640, lhz: -0.110, rfx: -0.240 }]]],
  // Thrown on their back.
  fallen: ['sword', 1.45, 0, true, [
    [0.09, { hx: -0.060, hy: 0.470, turn: 0.70, lean: -0.30, nod: 0.25, rhx: 0.020, rhy: 0.800, rhz: 0.300, lhx: 0.100, lhy: 0.760, lhz: -0.300 }],
    [0.30, { hx: -0.190, hy: 0.400, turn: 0.40, lean: -0.62, tip: -0.35, nod: -0.10, rhx: 0.080, rhy: 0.790, rhz: 0.320, lhx: 0.080, lhy: 0.760, lhz: -0.320, rfx: -0.060, rfy: 0.075, rfp: -0.20, lfx: 0.150, lfy: 0.100, lfp: -0.40, tx: 0.2, ty: 0.7, tz: 0.7 }],
    [0.52, { hx: -0.330, hy: 0.125, turn: 0.20, lean: -1.25, tip: -1.05, nod: 0.15, knee: 1.6, rhx: -0.420, rhy: 0.330, rhz: 0.330, lhx: -0.400, lhy: 0.300, lhz: -0.330, rfx: 0.010, rfy: 0.120, rfp: -0.70, lfx: 0.100, lfy: 0.240, lfp: -0.90, tx: 0.1, ty: 0.2, tz: 1 }],
    [0.64, { hx: -0.350, hy: 0.095, turn: 0.10, lean: -1.50, tip: -1.35, nod: -0.25, knee: 1.4, rhx: -0.560, rhy: 0.050, rhz: 0.330, lhx: -0.520, lhy: 0.050, lhz: -0.330, rfx: 0.010, rfy: 0.070, rfp: -0.60, lfx: 0.090, lfy: 0.110, lfp: -1.10, tx: 0.1, ty: -0.02, tz: 1 }],
    [0.76, { hx: -0.352, hy: 0.108, turn: 0.08, lean: -1.42, tip: -1.35, nod: 0.05, knee: 1.4, rhx: -0.560, rhy: 0.085, rhz: 0.330, lhx: -0.520, lhy: 0.080, lhz: -0.330, rfx: 0.010, rfy: 0.065, rfp: -0.50, lfx: 0.095, lfy: 0.070, lfp: -1.20, tx: 0.1, ty: 0.02, tz: 1 }],
    [0.95, { hx: -0.355, ...down, turn: 0.05, lean: -1.52, tip: -1.45, side: 0.10, nod: -0.10, eyes: 0.45, knee: 0.9, rhx: -0.570, rhy: 0.040, rhz: 0.335, lhx: -0.470, lhy: 0.040, lhz: -0.330, rfx: 0.030, rfy: 0.055, rfz: 0.110, rfp: -0.50, lfx: 0.090, lfy: 0.050, lfz: -0.090, lfp: -1.30, tx: 0.1, ty: 0, tz: 1 }],
    [1.45, { hx: -0.355, ...down, turn: 0.05, lean: -1.52, tip: -1.45, side: 0.10, nod: -0.10, eyes: 0.60, knee: 0.5, rhx: -0.570, rhy: 0.035, rhz: 0.335, lhx: -0.470, lhy: 0.035, lhz: -0.330, rfx: 0.055, rfy: 0.050, rfz: 0.125, rfp: -1.10, lfx: 0.095, lfy: 0.050, lfz: -0.095, lfp: -1.35, tx: 0.1, ty: 0, tz: 1 }]]],
  // The knees go first; a moment on them, and then on the face.
  sunk: ['sword', 2.05, 0, true, [
    [0.10, { hx: -0.030, hy: 0.450, turn: 0.10, lean: 0.20, nod: 0.25, rhx: 0.100, rhy: 0.600, rhz: 0.170, lhx: 0.120, lhy: 0.600, lhz: -0.080 }],
    [0.32, { hx: 0.010, hy: 0.350, turn: 0.00, lean: 0.46, nod: 0.20, rhx: 0.130, rhy: 0.430, rhz: 0.170, lhx: 0.150, lhy: 0.480, lhz: 0.000, rfp: 0.60, lfx: 0.060, tx: 0.5, ty: -0.5, tz: 0.4 }],
    [0.52, { hx: 0.020, hy: 0.250, turn: -0.05, lean: 0.24, nod: 0.35, rhx: 0.080, rhy: 0.300, rhz: 0.220, lhx: 0.130, lhy: 0.430, lhz: 0.020, rfx: -0.215, rfy: 0.055, rfp: 1.30, lfx: -0.160, lfy: 0.055, lfp: 1.30, tx: 0.7, ty: -0.45, tz: 0.4 }],
    [0.95, { hx: 0.000, hy: 0.238, turn: 0.05, lean: 0.10, side: 0.06, nod: 0.45, rhx: 0.040, rhy: 0.240, rhz: 0.200, lhx: 0.120, lhy: 0.440, lhz: 0.010, rfx: -0.225, rfy: 0.050, rfp: 1.40, lfx: -0.190, lfy: 0.050, lfp: 1.40, tx: 0.7, ty: -0.45, tz: 0.4 }],
    [1.22, { hx: 0.070, hy: 0.200, turn: 0.15, lean: 0.90, tip: 0.60, side: 0.10, nod: 0.10, rhx: 0.300, rhy: 0.120, rhz: 0.200, lhx: 0.250, lhy: 0.300, lhz: -0.050, rfx: -0.260, rfy: 0.050, rfp: 1.45, lfx: -0.230, lfy: 0.050, lfp: 1.45, tx: 0.9, ty: -0.2, tz: 0.4 }],
    [1.40, { hx: 0.110, hy: 0.090, turn: 0.18, lean: 1.52, tip: 1.40, side: 0.08, nod: -0.20, eyes: 0.4, rhx: 0.480, rhy: 0.045, rhz: 0.210, lhx: 0.260, lhy: 0.050, lhz: -0.220, rfx: -0.290, rfy: 0.050, rfp: 1.50, lfx: -0.270, lfy: 0.060, lfp: 1.50, tx: 1, ty: 0, tz: 0.4 }],
    [1.52, { hx: 0.112, hy: 0.098, turn: 0.18, lean: 1.46, tip: 1.40, side: 0.08, nod: -0.05, eyes: 0.6, rhx: 0.482, rhy: 0.055, rhz: 0.210, lhx: 0.260, lhy: 0.050, lhz: -0.220, rfx: -0.300, rfy: 0.050, rfp: 1.50, lfx: -0.285, lfy: 0.050, lfp: 1.50, tx: 1, ty: 0, tz: 0.4 }],
    [2.05, { hx: 0.112, hy: 0.088, turn: 0.18, lean: 1.52, tip: 1.45, side: 0.08, nod: -0.10, eyes: 0.8, rhx: 0.482, rhy: 0.040, rhz: 0.210, lhx: 0.255, lhy: 0.040, lhz: -0.225, rfx: -0.330, rfy: 0.048, rfp: 1.52, lfx: -0.310, lfy: 0.048, lfp: 1.52, tx: 1, ty: 0, tz: 0.4 }]]],
  // Doubled up over it, a step to stay up, and over forward.
  doubled: ['sword', 1.70, 0, true, [
    [0.08, { hx: -0.070, hy: 0.455, turn: 0.05, lean: 0.42, nod: -0.15, rhx: 0.160, rhy: 0.610, rhz: 0.090, lhx: 0.150, lhy: 0.570, lhz: -0.050 }],
    [0.30, { hx: -0.060, hy: 0.410, turn: -0.10, lean: 0.72, nod: 0.20, rhx: 0.150, rhy: 0.470, rhz: 0.040, lhx: 0.150, lhy: 0.440, lhz: -0.030, tx: 0.3, ty: -0.8, tz: 0.3 }],
    [0.55, { hx: 0.040, hy: 0.390, turn: -0.15, side: -0.10, lean: 0.86, nod: 0.25, rhx: 0.230, rhy: 0.410, rhz: 0.060, lhx: 0.230, lhy: 0.380, lhz: -0.030, rfx: 0.120, rfy: 0.080, rfp: 0.10, lfp: 0.5, tx: 0.4, ty: -0.8, tz: 0.3 }],
    [0.82, { hx: 0.130, hy: 0.270, turn: -0.20, side: -0.14, lean: 1.10, tip: 0.70, nod: 0.10, rhx: 0.420, rhy: 0.180, rhz: 0.150, lhx: 0.360, lhy: 0.180, lhz: -0.150, rfx: 0.110, rfy: 0.057, rfp: 0.60, lfx: -0.080, lfy: 0.060, lfp: 1.20, tx: 0.8, ty: -0.4, tz: 0.4 }],
    [1.00, { hx: 0.180, hy: 0.095, turn: -0.22, side: -0.10, lean: 1.52, tip: 1.35, nod: -0.20, eyes: -0.5, rhx: 0.560, rhy: 0.045, rhz: 0.260, lhx: 0.500, lhy: 0.045, lhz: -0.200, rfx: -0.140, rfy: 0.060, rfp: 1.40, lfx: -0.230, lfy: 0.055, lfp: 1.50, tx: 0.7, ty: 0, tz: 0.7 }],
    [1.13, { hx: 0.180, hy: 0.103, turn: -0.22, side: -0.10, lean: 1.45, tip: 1.38, nod: -0.05, eyes: -0.6, rhx: 0.560, rhy: 0.055, rhz: 0.260, lhx: 0.500, lhy: 0.050, lhz: -0.200, rfx: -0.180, rfy: 0.050, rfp: 1.45, lfx: -0.240, lfy: 0.050, lfp: 1.50, tx: 0.7, ty: 0, tz: 0.7 }],
    [1.70, { hx: 0.180, hy: 0.088, turn: -0.22, side: -0.10, lean: 1.52, tip: 1.45, nod: -0.10, eyes: -0.8, rhx: 0.560, rhy: 0.040, rhz: 0.260, lhx: 0.500, lhy: 0.040, lhz: -0.200, rfx: -0.200, rfy: 0.048, rfz: 0.090, rfp: 1.52, lfx: -0.245, lfy: 0.048, lfp: 1.52, tx: 0.7, ty: 0, tz: 0.7 }]]],
  // The day is theirs.
  cheer: ['sword', 1.50, 0, false, [
    [0.22, { hy: 0.440, lean: 0.14, turn: 0.10, yaw: 0, rhx: 0.080, rhy: 0.640, rhz: 0.190 }],
    [0.46, { hy: 0.505, lean: -0.12, turn: 0.05, yaw: 0, nod: -0.25, rhx: 0.060, rhy: 1.090, rhz: 0.170, rhe: 0.6, tx: 0.15, ty: 1, tz: 0.10, rfp: 0.4, lfp: 0.3, lhx: 0.120, lhy: 0.760, lhz: -0.220 }],
    [0.70, { hy: 0.485, lean: -0.06, turn: 0.10, yaw: 0, nod: -0.20, rhx: 0.080, rhy: 1.000, rhz: 0.180, rhe: 0.5, tx: 0.30, ty: 0.95, tz: 0.10, lhx: 0.140, lhy: 0.720, lhz: -0.200 }],
    [0.92, { hy: 0.500, lean: -0.12, turn: 0.05, yaw: 0, nod: -0.25, rhx: 0.050, rhy: 1.090, rhz: 0.170, rhe: 0.6, tx: 0.10, ty: 1, tz: 0.10, lhx: 0.120, lhy: 0.760, lhz: -0.220 }]]],
};

const REACH = 0.314;
/** Both hands on a shaft, and what points somewhere is one long. */
export const settled = k => {
  const [x, y, z] = unit([k.tx, k.ty, k.tz]);
  const o = { ...k, tx: x, ty: y, tz: z };
  if (k.two) { o.lhx = k.rhx + x * k.two; o.lhy = k.rhy + y * k.two; o.lhz = k.rhz + z * k.two; }
  delete o.two;
  // No arm is longer than it is.
  for (const [h, side] of [['rh', 1], ['lh', -1]]) {
    const a = shoulder(o, side), d = [o[h + 'x'] - a[0], o[h + 'y'] - a[1], o[h + 'z'] - a[2]], far = Math.hypot(...d);
    if (far > REACH) ['x', 'y', 'z'].forEach((c, i) => { o[h + c] = a[i] + (d[i] * REACH) / far; });
  }
  return o;
};

/** How long before the hand each goes: the feet and hips first, the chest after them, and last the point of what is held. */
const AHEAD = { hx: 0.055, hy: 0.050, hz: 0.050, knee: 0.050, yaw: 0.050, rfx: 0.055, rfy: 0.055, rfz: 0.055, rfp: 0.045, lfx: 0.055, lfy: 0.055, lfz: 0.055, lfp: 0.045, side: 0.035, turn: 0.030, lean: 0.022, eyes: 0.070, nod: -0.030, rhe: 0.010, lhe: 0.0, lhx: 0.012, lhy: 0.012, lhz: 0.012, tx: -0.012, ty: -0.012, tz: -0.012 };
const eased = x => { const k = Math.min(Math.max(x, 0), 1); return k * k * (3 - 2 * k); };

/** The pose of a move `t` seconds into it: through its keys, never past any of them, one part of the body after the other. */
export const move = (name, t) => {
  const [from, secs, , stays, keys] = MOVES[name], guard = GUARDS[from];
  const all = [[0, guard], ...keys.map(([at, k]) => [at, { ...guard, ...k }])];
  if (!stays) all.push([secs, guard]);
  const n = all.length, out = {};
  // All begin together and are home together. Whoever is struck or draws a bow is moved by something else than the hips.
  const late = stays || /hit|jolt|shoot|block|parry/.test(name) ? 0.35 : 1;
  const free = eased(t / 0.14) * (1 - eased((t - secs + 0.20) / 0.20)) * late;
  for (const c of Object.keys(guard)) {
    const x = Math.min(Math.max(t + (AHEAD[c] ?? 0) * free, 0), secs);
    let i = 0;
    while (i < n - 2 && x > all[i + 1][0]) i++;
    const [ta, a] = all[i], [tb, b] = all[i + 1], w = tb - ta, s = Math.min((x - ta) / w, 1);
    const va = a[c], vb = b[c], d = (vb - va) / w;
    const slope = (j, here) => {
      if (j <= 0 || j >= n - 1) return 0;
      const l = (here - all[j - 1][1][c]) / (all[j][0] - all[j - 1][0]), r = (all[j + 1][1][c] - here) / (all[j + 1][0] - all[j][0]);
      return l * r <= 0 ? 0 : (2 * l * r) / (l + r);
    };
    const m0 = d === 0 ? 0 : slope(i, va), m1 = d === 0 ? 0 : slope(i + 1, vb);
    out[c] = (2 * s ** 3 - 3 * s ** 2 + 1) * va + (s ** 3 - 2 * s ** 2 + s) * m0 * w + (-2 * s ** 3 + 3 * s ** 2) * vb + (s ** 3 - s ** 2) * m1 * w;
  }
  return settled(out);
};
