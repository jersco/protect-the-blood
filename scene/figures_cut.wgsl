// ---- The figure: the same in every figure shader. Change it in figures.part.wgsl.txt and run `node realm/scene/parts.mjs`.
// People and beasts as models: a mesh with painted colours, moved by bones that this file bends. One record is one
// figure. It needs a depth buffer.

struct Numbers {
    light: vec4<f32>,   // what falls on everything, and how much of the night there is
    key: vec4<f32>,     // the strong light: its colour, and how much of the edge of things it catches
    toward: vec4<f32>,  // where that light comes from (x right, y up, z to the viewer)
    mist: vec4<f32>,    // the colour of the air, and how thick it is at the feet
}
@group(0) @binding(3) var<uniform> numbers: Numbers;
@group(0) @binding(4) var paint: texture_2d_array<f32>;

struct Figure {
    @location(0) at: vec4<f32>,   // the foot's place, points to a metre, which way it faces (0 to the viewer, turning to the right)
    @location(1) how: vec4<f32>,  // what it does, how far through it is (0 to 1), how fast it goes, which of many
    @location(2) tint: vec4<f32>, // unorm8: multiplied into it, and how much of it is there; with 0 it is its own shadow
    @location(7) from_: vec4<f32>, // what it did before: that, how far, how fast; and how much of it is gone (over 1: also in the cloth)
    @location(8) lift: vec2<f32>, // how far above its place on the ground it stands
}
struct Corner {
    @location(3) p: vec4<f32>,  // unorm16, five metres long from two below
    @location(4) n: vec4<f32>,  // snorm8, the last how light it is there
    @location(5) uv: vec2<f32>, // unorm16
    @location(6) b: vec4<u32>,  // u8
}
struct Out {
    @builtin(position) place: vec4<f32>,
    @location(0) uv: vec2<f32>,
    @location(1) n: vec3<f32>,
    @location(2) at: vec3<f32>,
    @location(3) screen: vec2<f32>,
    @location(4) shade: f32,
    @location(5) dark: f32,
    @location(6) tint: vec4<f32>,
    @location(7) toward: vec3<f32>,
    @location(8) half_: vec3<f32>,
}

const TAU: f32 = 6.2831853;
// The camera looks down so that a tile is twice as wide as high.
const DOWN: f32 = 0.5;
const FLAT: f32 = 0.8660254;

var<private> turn: array<vec3<f32>, 20>;
var<private> beast: bool;
var<private> king: bool;
const CLOTH: u32 = 19u;
const RAG: u32 = 170u;   // a strip: its corner lies as many millimetres aside of its middle as it is over this
const CLOTH_LONG: f32 = 3.0;
var<private> root: vec3<f32>;

fn about_x(v: vec3<f32>, a: f32) -> vec3<f32> { let c = cos(a); let s = sin(a); return vec3<f32>(v.x, v.y * c - v.z * s, v.y * s + v.z * c); }
fn about_y(v: vec3<f32>, a: f32) -> vec3<f32> { let c = cos(a); let s = sin(a); return vec3<f32>(v.x * c + v.z * s, v.y, v.z * c - v.x * s); }
fn about_z(v: vec3<f32>, a: f32) -> vec3<f32> { let c = cos(a); let s = sin(a); return vec3<f32>(v.x * c - v.y * s, v.x * s + v.y * c, v.z); }
fn bent(v: vec3<f32>, r: vec3<f32>) -> vec3<f32> { return about_y(about_x(about_z(v, r.z), r.x), r.y); }

const HIP: i32 = 0; const CHEST: i32 = 1; const HEAD: i32 = 2;
const ARM: i32 = 3; const FORE: i32 = 4; const HAND: i32 = 5;   // the left; the right ones are 3 further
const LEG: i32 = 9; const SHIN: i32 = 10; const FOOT: i32 = 11;

// Where each bone turns, as the models stand (realm/art/assassin.py, realm/art/wolf.py).
fn pivot(i: i32) -> vec3<f32> {
    if (beast) {
        switch (i) {
            case 0: { return vec3<f32>(0.0, 1.02, -0.1); }
            case 1: { return vec3<f32>(0.0, 1.22, -0.04); }
            case 2: { return vec3<f32>(0.0, 1.78, 0.06); }
            case 3: { return vec3<f32>(0.0, 1.95, 0.24); }
            case 4: { return vec3<f32>(0.0, 1.9343, 0.4573); }
            case 5: { return vec3<f32>(0.31, 1.67, 0.02); }
            case 6: { return vec3<f32>(0.45, 1.27, -0.06); }
            case 7: { return vec3<f32>(0.5, 0.84, 0.09); }
            case 8: { return vec3<f32>(-0.31, 1.67, 0.02); }
            case 9: { return vec3<f32>(-0.45, 1.27, -0.06); }
            case 10: { return vec3<f32>(-0.5, 0.84, 0.09); }
            case 11: { return vec3<f32>(0.145, 1.0, -0.09); }
            case 12: { return vec3<f32>(0.2, 0.62, 0.12); }
            case 13: { return vec3<f32>(0.2, 0.31, -0.24); }
            case 14: { return vec3<f32>(-0.145, 1.0, -0.09); }
            case 15: { return vec3<f32>(-0.2, 0.62, 0.12); }
            case 16: { return vec3<f32>(-0.2, 0.31, -0.24); }
            default: { return vec3<f32>(0.0, 1.03, -0.23); }
        }
    }
    if (king && i > 2) {
        let side = vec3<f32>(select(1.0, -1.0, (i > 5 && i < 9) || i > 11), 1.0, 1.0);
        switch (i) {
            case 3, 6: { return vec3<f32>(0.262, 1.405, -0.012) * side; }
            case 4, 7: { return vec3<f32>(0.3285, 1.128, -0.0037) * side; }
            case 5, 8: { return vec3<f32>(0.3574, 0.887, 0.030) * side; }
            case 9, 12: { return vec3<f32>(0.105, 0.93, 0.0) * side; }
            case 10, 13: { return vec3<f32>(0.115, 0.515, 0.012) * side; }
            default: { return vec3<f32>(0.120, 0.115, -0.018) * side; }
        }
    }
    switch (i) {
        case 0: { return vec3<f32>(0.0, 0.95, 0.0); }
        case 1: { return vec3<f32>(0.0, 1.06, 0.0); }
        case 2: { return vec3<f32>(0.0, 1.55, -0.01); }
        case 3: { return vec3<f32>(0.166, 1.405, -0.012); }
        case 4: { return vec3<f32>(0.2377, 1.1293, -0.0037); }
        case 5: { return vec3<f32>(0.2665, 0.889, 0.0347); }
        case 6: { return vec3<f32>(-0.166, 1.405, -0.012); }
        case 7: { return vec3<f32>(-0.2377, 1.1293, -0.0037); }
        case 8: { return vec3<f32>(-0.2665, 0.889, 0.0347); }
        case 9: { return vec3<f32>(0.072, 0.93, 0.0); }
        case 10: { return vec3<f32>(0.082, 0.515, 0.012); }
        case 11: { return vec3<f32>(0.086, 0.115, -0.018); }
        case 12: { return vec3<f32>(-0.072, 0.93, 0.0); }
        case 13: { return vec3<f32>(-0.082, 0.515, 0.012); }
        default: { return vec3<f32>(-0.086, 0.115, -0.018); }
    }
}
fn parent(i: i32) -> i32 {
    if (beast) {
        switch (i) {
            case 0: { return -1; }
            case 5, 8: { return 1; }
            case 11, 14, 17: { return 0; }
            default: { return i - 1; }
        }
    }
    switch (i) {
        case 0: { return -1; }
        case 1: { return HIP; }
        case 2, 3, 6: { return CHEST; }
        case 9, 12: { return HIP; }
        default: { return i - 1; }
    }
}

// A point (w 1) or a direction (w 0) of the model, carried by bone `k` and all it hangs from.
fn carried(v: vec4<f32>, k: i32) -> vec3<f32> {
    var p = v.xyz; var i = k;
    for (var n = 0; n < 7; n++) {
        if (i < 0) { break; }
        let c = pivot(i) * v.w;
        p = bent(p - c, turn[i]) + c;
        i = parent(i);
    }
    return p + root * v.w;
}

// Bends the limb that begins at bone `first` so that its third joint comes to `to` (y, z), with the middle one
// forward (`way` 1) or back (-1), and turns what follows by `tip` from how it stood. The body must be posed before.
fn limb(first: i32, to: vec2<f32>, way: f32, out: f32, tip: f32) {
    let up = parent(first);
    var lean = 0.0; var i = up;
    for (var n = 0; n < 4; n++) { if (i < 0) { break; } lean += turn[i].x; i = parent(i); }
    let from_ = carried(vec4<f32>(pivot(first), 1.0), up);
    let a = pivot(first + 1) - pivot(first); let b = pivot(first + 2) - pivot(first + 1);
    let la = length(a.yz); let lb = length(b.yz);
    let v = vec2<f32>(to.y - from_.z, from_.y - to.x);
    let d = clamp(length(v), abs(la - lb) + 0.01, la + lb - 0.004);
    let bend = way * acos(clamp((la * la + d * d - lb * lb) / (2.0 * la * d), -1.0, 1.0));
    let fold = way * (3.14159265 - acos(clamp((la * la + lb * lb - d * d) / (2.0 * la * lb), -1.0, 1.0)));
    let first_to = atan2(v.x, v.y) + bend;
    let a1 = atan2(a.z, -a.y) - first_to - lean;
    let a2 = atan2(b.z, -b.y) - (first_to - fold) - lean - a1;
    turn[first] = vec3<f32>(a1, 0.0, out);
    turn[first + 1] = vec3<f32>(a2, 0.0, 0.0);
    turn[first + 2] = vec3<f32>(tip - a1 - a2 - lean, 0.0, -out);
}
fn ease(x: f32) -> f32 { let t = clamp(x, 0.0, 1.0); return t * t * (3.0 - 2.0 * t); }
fn over(a: f32, b: f32, x: f32) -> f32 { return ease((x - a) / (b - a)); }

// Where a foot is in its step: ahead of the hip, over the ground, and how it tips. `stand` is the share it is on the ground.
fn tread(phase: f32, long: f32, high: f32, stand: f32) -> vec3<f32> {
    let p = fract(phase);
    if (p < stand) { let t = p / stand; return vec3<f32>(mix(0.5, -0.5, t) * long, 0.0, mix(-0.30, 0.0, over(0.0, 0.25, t)) + 0.55 * over(0.65, 1.0, t)); }
    let t = (p - stand) / (1.0 - stand);
    return vec3<f32>(mix(-0.5, 0.5, ease(t)) * long, high * sin(3.14159 * pow(t, 0.8)), mix(0.55, -0.30, ease(t)) + 0.25 * sin(3.14159 * t));
}

// One leg: its foot `ahead` of where it hangs, `over` the ground and tipped by `tip`.
fn leg(first: i32, f: vec3<f32>, out: f32) {
    limb(first, vec2<f32>(0.115 + f.y + 0.10 * max(f.z, 0.0), f.x - 0.018 - 0.06 * max(f.z, 0.0)), 1.0, out, f.z);
}
fn arm(first: i32, swing: f32, away: f32, fold: f32, twist: f32, wrist: vec3<f32>) {
    let side = select(-1.0, 1.0, first == ARM);
    turn[first] = vec3<f32>(-swing, twist * side, away * side);
    turn[first + 1] = vec3<f32>(-fold, 0.0, 0.0);
    turn[first + 2] = vec3<f32>(wrist.x, wrist.y * side, wrist.z * side);
}

// What the assassin does: 0 waits, 1 steals along, 2 runs, 3 strikes, 4 falls back, 5 dies, 6 leaps.
fn pose(how: vec4<f32>) {
    let what = i32(how.x + 0.5); let t = how.y; let a = t * TAU; let breath = sin(door.time * 1.9 + how.w * 7.0);
    root = vec3<f32>(0.0);
    for (var i = 0; i < 20; i++) { turn[i] = vec3<f32>(0.0); }
    if (what == 5) {
        // The knees give, then he lies on his back.
        let k = over(0.0, 0.45, t); let d = over(0.25, 1.0, t);
        root = vec3<f32>(0.0, -0.42 * k - 0.40 * d, -0.10 * k - 0.20 * d);
        turn[HIP] = vec3<f32>(0.25 * k - 1.72 * d, 0.0, 0.12 * d); turn[CHEST] = vec3<f32>(0.35 * k - 0.38 * d, 0.0, 0.10 * d); turn[HEAD] = vec3<f32>(0.5 * k - 0.35 * d, 0.5 * d, 0.0);
        turn[LEG] = vec3<f32>(-1.1 * k + 0.85 * d, 0.0, 0.22 * d); turn[LEG + 1] = vec3<f32>(1.7 * k - 1.15 * d, 0.0, 0.0);
        turn[LEG + 3] = vec3<f32>(-1.1 * k + 1.05 * d, 0.0, -0.16 * d); turn[LEG + 4] = vec3<f32>(1.7 * k - 1.55 * d, 0.0, 0.0);
        arm(ARM, 0.3 * k - 0.2 * d, 0.3 + 0.9 * d, 0.7 - 0.2 * d, 0.0, vec3<f32>(0.0)); arm(ARM + 3, 0.2 * k, 0.3 + 0.6 * d, 0.5, 0.0, vec3<f32>(0.0));
        return;
    }
    if (what == 6) {
        // Low through the air, one leg ahead, everything else trailing.
        let up = sin(3.14159 * clamp(t, 0.0, 1.0));
        root = vec3<f32>(0.0, -0.30 + 0.24 * up, 0.0);
        turn[HIP] = vec3<f32>(0.75, 0.35, 0.0); turn[CHEST] = vec3<f32>(0.35, -0.55, 0.0); turn[HEAD] = vec3<f32>(-0.95, 0.15, 0.0);
        leg(LEG, vec3<f32>(0.42, 0.10 + 0.16 * up, -0.4), 0.05); leg(LEG + 3, vec3<f32>(-0.62, 0.12 + 0.20 * up, 0.8), -0.08);
        arm(ARM, 0.55, 0.50, 0.9, 0.2, vec3<f32>(0.3, 0.0, 0.0)); arm(ARM + 3, -1.25, 0.55, 0.2, -0.2, vec3<f32>(0.5, 0.0, 0.0));
        return;
    }
    if (what == 1 || what == 2) {
        let run = f32(what - 1);
        let long = mix(0.74, 1.30, run); let stand = mix(0.58, 0.36, run); let high = mix(0.09, 0.30, run);
        root = vec3<f32>(mix(0.016, 0.0, run) * sin(a), mix(-0.115, -0.120, run) + mix(0.014, 0.045, run) * cos(2.0 * a + mix(3.6, 2.3, run)), 0.0);
        turn[HIP] = vec3<f32>(mix(0.20, 0.40, run), 0.20 * cos(a) * mix(0.8, 1.3, run), 0.035 * sin(a));
        turn[CHEST] = vec3<f32>(mix(0.24, 0.42, run), -0.40 * cos(a) * mix(0.7, 1.2, run), -0.05 * sin(a));
        turn[HEAD] = vec3<f32>(mix(-0.36, -0.70, run), 0.22 * cos(a) * mix(0.7, 1.0, run), 0.02 * sin(a));
        leg(LEG, tread(t, long, high, stand) + vec3<f32>(0.03, 0.0, 0.0), 0.02);
        leg(LEG + 3, tread(t + 0.5, long, high, stand) + vec3<f32>(0.03, 0.0, 0.0), -0.02);
        // He steals along with the knives low before him, and runs with them flung out behind.
        let sw = cos(a) * mix(0.26, 0.16, run);
        arm(ARM, mix(0.42, -1.02, run) - sw, mix(0.34, 0.42, run), mix(1.05, 0.28, run) - sw * 0.4, mix(0.10, -0.20, run), vec3<f32>(mix(0.30, 0.55, run), 0.0, 0.0));
        arm(ARM + 3, mix(0.42, -1.02, run) + sw, mix(0.34, 0.42, run), mix(1.05, 0.28, run) + sw * 0.4, mix(0.10, -0.20, run), vec3<f32>(mix(0.30, 0.55, run), 0.0, 0.0));
        return;
    }
    // Low, side on, one knife ahead: ready.
    var k = vec4<f32>(-0.050 + 0.006 * breath, 0.13, -0.32, 0.0);
    var left = vec3<f32>(0.15, 0.0, 0.0); var right = vec3<f32>(-0.17, 0.0, 0.18);
    var ra = vec4<f32>(-0.10, 0.40, 0.55, 0.30); var la = vec4<f32>(0.22, 0.34, 0.62, 0.10); var head = -0.26 + 0.03 * sin(door.time * 0.6);
    if (what == 3) {
        // Drawn back, through, and held there a moment before it comes back.
        let back = over(0.0, 0.26, t) * (1.0 - over(0.26, 0.42, t)); let cut = over(0.27, 0.42, t) * (1.0 - over(0.62, 1.0, t));
        k += vec4<f32>(-0.05 * cut - 0.03 * back, 0.20 * cut - 0.12 * back, 1.35 * cut - 0.35 * back, 0.12 * cut);
        left.x += 0.30 * cut; right.x += -0.10 * cut; right.z += 0.25 * cut;
        ra = mix(mix(ra, vec4<f32>(-0.30, 1.75, 1.75, 0.9), back), vec4<f32>(1.45, 0.25, 0.28, -0.9), cut);
        la = mix(la, vec4<f32>(-0.55, 0.65, 1.25, 0.2), cut);
    }
    if (what == 4) {
        // Thrown back by a blow.
        let j = 1.0 - over(0.35, 1.0, t); k += vec4<f32>(-0.10, -0.62, 0.45, -0.12) * j; right.x -= 0.18 * j; ra += vec4<f32>(0.5, 0.5, 0.3, 0.0) * j; la += vec4<f32>(0.7, 0.4, 0.2, 0.0) * j; head -= 0.25 * j;
    }
    root = vec3<f32>(0.0, k.x, k.w); turn[HIP] = vec3<f32>(k.y * 0.4, k.z * 0.45, 0.0);
    turn[CHEST] = vec3<f32>(k.y + 0.012 * breath, k.z * 0.55, 0.0); turn[HEAD] = vec3<f32>(head - k.y * 0.5, -k.z * 0.85, 0.0);
    leg(LEG, left, 0.10); leg(LEG + 3, right, -0.16);
    arm(ARM, la.x, la.y, la.z, la.w, vec3<f32>(0.25, 0.0, 0.0)); arm(ARM + 3, ra.x, ra.y + 0.02 * breath, ra.z, ra.w, vec3<f32>(0.2, 0.0, 0.0));
}

// What the king does, and all who are built like him, by the same numbers (an archer's begin at 300): he is heavy, stands straight, and his sword comes from above.
fn pose_king(how: vec4<f32>) {
    let what = i32(how.x + 0.5) % 100; let bow = how.x > 299.0; let t = how.y; let a = t * TAU; let breath = sin(door.time * 1.6 + how.w * 7.0);
    if (what == 5) { pose(vec4<f32>(5.0, how.yzw)); let d = over(0.4, 1.0, t); turn[ARM + 5] = vec3<f32>(1.35 * d, 0.0, 0.0); return; }
    root = vec3<f32>(0.0);
    for (var i = 0; i < 20; i++) { turn[i] = vec3<f32>(0.0); }
    if (what == 6) {
        // Aside, behind his shoulder.
        let up = sin(3.14159 * clamp(t, 0.0, 1.0));
        root = vec3<f32>(0.0, -0.20 + 0.10 * up, 0.0); turn[HIP] = vec3<f32>(0.30, 0.45, 0.0); turn[CHEST] = vec3<f32>(0.25, 0.20, 0.0); turn[HEAD] = vec3<f32>(-0.40, -0.50, 0.0);
        leg(LEG, vec3<f32>(0.38, 0.04 + 0.08 * up, -0.2), 0.05); leg(LEG + 3, vec3<f32>(-0.42, 0.04 + 0.08 * up, 0.5), -0.08);
        arm(ARM, 0.75, 0.30, 1.4, 0.3, vec3<f32>(0.0)); arm(ARM + 3, -0.35, 0.45, 0.7, 0.0, vec3<f32>(0.0));
        return;
    }
    if (what == 1 || what == 2) {
        let run = f32(what - 1); let long = mix(0.66, 1.06, run); let stand = mix(0.62, 0.42, run); let high = mix(0.08, 0.22, run);
        root = vec3<f32>(mix(0.028, 0.012, run) * sin(a), mix(-0.050, -0.085, run) + mix(0.018, 0.045, run) * cos(2.0 * a + mix(3.6, 2.6, run)), 0.0);
        turn[HIP] = vec3<f32>(mix(0.04, 0.16, run), 0.16 * cos(a), 0.045 * sin(a)); turn[CHEST] = vec3<f32>(mix(0.03, 0.20, run), -0.30 * cos(a), -0.07 * sin(a));
        turn[HEAD] = vec3<f32>(mix(-0.06, -0.30, run), 0.14 * cos(a), 0.02 * sin(a));
        leg(LEG, tread(t, long, high, stand) + vec3<f32>(0.02, 0.0, 0.0), 0.05); leg(LEG + 3, tread(t + 0.5, long, high, stand) + vec3<f32>(0.02, 0.0, 0.0), -0.05);
        let sw = cos(a) * mix(0.30, 0.62, run);
        arm(ARM, -sw, 0.20, mix(0.35, 1.15, run) - 0.2 * sw, 0.0, vec3<f32>(0.0)); arm(ARM + 3, 0.10 + sw * 0.35, 0.24, mix(1.05, 1.30, run), 0.1, vec3<f32>(0.1, 0.0, 0.0));
        return;
    }
    var k = vec4<f32>(-0.030 + 0.006 * breath, 0.04, -0.22, 0.0); var left = vec3<f32>(0.13, 0.0, 0.0); var right = vec3<f32>(-0.15, 0.0, 0.12);
    var ra = vec4<f32>(0.30, 0.26, 0.95, 0.15); var la = vec4<f32>(0.10, 0.26, 0.55, 0.0); var head = -0.06 + 0.02 * sin(door.time * 0.6);
    if (bow) { ra = vec4<f32>(0.15, 0.22, 0.45, 0.0); la = vec4<f32>(0.35, 0.24, 0.55, 0.0); }
    if (bow && what == 3) {
        // Side on, the bow up at arm's length, the string drawn to the cheek; it flies at 0.4.
        let up = over(0.0, 0.16, t) * (1.0 - over(0.70, 1.0, t)); let draw = over(0.12, 0.34, t) * (1.0 - over(0.395, 0.42, t)); let off = over(0.395, 0.45, t) * (1.0 - over(0.7, 1.0, t));
        k += vec4<f32>(-0.01, -0.04, -0.95, 0.0) * up; right.z += 0.2 * up;
        la = mix(la, vec4<f32>(1.30, 0.62, 0.06, 0.0), up); ra = mix(ra, mix(vec4<f32>(1.15, 0.10, 0.95, -0.6), vec4<f32>(1.05, 0.95, 2.15, 0.0), max(draw, off)), up);
    } else if (what == 3) {
        let back = over(0.0, 0.26, t) * (1.0 - over(0.27, 0.40, t)); let cut = over(0.28, 0.41, t) * (1.0 - over(0.64, 1.0, t));
        k += vec4<f32>(-0.10 * cut + 0.02 * back, 0.42 * cut - 0.24 * back, 0.75 * cut - 0.40 * back, 0.14 * cut); left.x += 0.30 * cut; right.x -= 0.06 * cut; right.z += 0.3 * cut;
        ra = mix(mix(ra, vec4<f32>(2.55, 0.35, 1.35, 0.0), back), vec4<f32>(0.95, 0.05, 0.05, -0.3), cut); la = mix(mix(la, vec4<f32>(1.0, 0.5, 0.7, 0.2), back), vec4<f32>(-0.45, 0.5, 0.8, 0.0), cut);
    }
    if (what == 4) { let j = 1.0 - over(0.35, 1.0, t); k += vec4<f32>(-0.05, -0.36, 0.35, -0.08) * j; right.x -= 0.14 * j; ra += vec4<f32>(0.35, 0.35, 0.2, 0.0) * j; la += vec4<f32>(0.6, 0.35, 0.2, 0.0) * j; head -= 0.15 * j; }
    root = vec3<f32>(0.0, k.x, k.w); turn[HIP] = vec3<f32>(k.y * 0.4, k.z * 0.45, 0.0); turn[CHEST] = vec3<f32>(k.y + 0.012 * breath, k.z * 0.55, 0.0); turn[HEAD] = vec3<f32>(head - k.y * 0.8, -k.z * 0.85, 0.0);
    leg(LEG, left, 0.08); leg(LEG + 3, right, -0.12);
    arm(ARM, la.x, la.y + 0.02 * breath, la.z, la.w, vec3<f32>(0.1, 0.0, 0.0)); arm(ARM + 3, ra.x, ra.y + 0.02 * breath, ra.z, ra.w, vec3<f32>(0.1, 0.0, 0.0));
}

// A paw: `f` as for a foot, from where it stands when the beast stands.
fn paw(first: i32, f: vec3<f32>, way: f32, out: f32) {
    let c = pivot(first + 2);
    limb(first, vec2<f32>(c.y + f.y + 0.10 * max(f.z, 0.0), c.z + f.x - 0.06 * max(f.z, 0.0)), way, out, f.z);
}

// A hand set on the ground, `f` as for a foot, from a little before the hips.
fn knuckles(first: i32, f: vec3<f32>, out: f32) { limb(first, vec2<f32>(0.20 + f.y, 0.62 + f.x), -1.0, out, -1.15 + 0.9 * f.z); }
// An arm of the beast: forward, away from the body, bent, turned in, and the hand.
fn reach(first: i32, swing: f32, away: f32, fold: f32, twist: f32, hand: f32) {
    let side = select(-1.0, 1.0, first == 5);
    turn[first] = vec3<f32>(-swing, twist * side, away * side); turn[first + 1] = vec3<f32>(-fold, 0.0, 0.0); turn[first + 2] = vec3<f32>(hand, 0.0, 0.0);
}

// What the beast does: 0 waits, 1 stalks, 2 runs, 3 strikes and bites, 4 falls back, 5 dies.
fn pose_beast(how: vec4<f32>) {
    let what = i32(how.x + 0.5) - 100; let t = how.y; let a = t * TAU; let breath = sin(door.time * 2.1 + how.w * 7.0);
    root = vec3<f32>(0.0);
    for (var i = 0; i < 20; i++) { turn[i] = vec3<f32>(0.0); }
    turn[17] = vec3<f32>(0.10 + 0.06 * breath, 0.22 * sin(door.time * 1.3 + how.w * 5.0), 0.0);
    if (what == 1) {
        // Upright and bent low, the shoulders rolling, the hands swinging by the knees.
        let c = cos(a); let s = sin(a);
        root = vec3<f32>(0.030 * s, -0.10 + 0.022 * cos(2.0 * a), 0.0);
        turn[0] = vec3<f32>(0.24, 0.12 * c, 0.05 * s); turn[1] = vec3<f32>(0.20 + 0.02 * cos(2.0 * a), -0.26 * c, -0.07 * s);
        turn[2] = vec3<f32>(-0.14, 0.08 * c, 0.0); turn[3] = vec3<f32>(-0.26 + 0.03 * cos(2.0 * a), 0.06 * c, 0.02 * s);
        turn[4] = vec3<f32>(-0.10 + 0.06 * breath, 0.0, 0.0);
        reach(5, 0.42 - 0.42 * c, 0.10, 0.55 - 0.22 * c, -0.10, 0.15); reach(8, 0.42 + 0.42 * c, 0.10, 0.55 + 0.22 * c, -0.10, 0.15);
        paw(11, tread(t, 0.74, 0.16, 0.62), 1.0, 0.02); paw(14, tread(t + 0.5, 0.74, 0.16, 0.62), 1.0, -0.02);
        return;
    }
    if (what == 2) {
        // On all fours: gathered under itself and flung out again.
        let g = sin(a + 0.6);
        root = vec3<f32>(0.0, -0.22 + 0.08 * sin(a - 0.9), -0.05);
        turn[0] = vec3<f32>(0.92 + 0.14 * g, 0.0, 0.0); turn[1] = vec3<f32>(0.26 - 0.32 * g, 0.0, 0.0);
        turn[2] = vec3<f32>(-0.42 + 0.10 * g, 0.0, 0.0); turn[3] = vec3<f32>(-0.62 + 0.06 * g, 0.0, 0.0); turn[4] = vec3<f32>(0.05, 0.0, 0.0);
        turn[17] = vec3<f32>(-0.30 + 0.25 * g, 0.0, 0.0);
        knuckles(5, tread(t, 1.12, 0.24, 0.36), 0.02); knuckles(8, tread(t - 0.12, 1.12, 0.24, 0.36), -0.02);
        paw(11, tread(t + 0.52, 1.14, 0.24, 0.36), 1.0, 0.0); paw(14, tread(t + 0.42, 1.14, 0.24, 0.36), 1.0, 0.0);
        return;
    }
    if (what == 5) {
        // To its knees, then down on its face, and still.
        let k = over(0.0, 0.35, t); let d = over(0.25, 0.85, t);
        root = vec3<f32>(0.05 * d, -0.36 * k - 0.44 * d, 0.10 * k + 0.05 * d);
        turn[0] = vec3<f32>(0.10 * k + 1.36 * d, 0.12 * d, 0.10 * d); turn[1] = vec3<f32>(0.35 * k - 0.28 * d, 0.0, 0.08 * d); turn[2] = vec3<f32>(0.3 * k - 0.30 * d, 0.30 * d, 0.0); turn[3] = vec3<f32>(0.2 * k - 0.35 * d, 0.55 * d, 0.25 * d);
        turn[4] = vec3<f32>(0.10 * d, 0.0, 0.0); turn[17] = vec3<f32>(0.2, 0.3 * d, 0.0);
        reach(5, 0.3 * k + 2.0 * d, 0.30 * d, 0.5 * k + 0.35 * d, 0.0, 0.2); reach(8, 0.5 * k - 0.35 * d, 0.35 * d, 0.9 * k - 1.2 * d, 0.0, 0.0);
        turn[11] = vec3<f32>(-0.95 * k + 1.55 * d, 0.0, 0.10 * d); turn[12] = vec3<f32>(1.15 * k - 2.45 * d, 0.0, 0.0); turn[13] = vec3<f32>(1.30 * d, 0.0, 0.0);
        turn[14] = vec3<f32>(-0.85 * k + 1.10 * d, 0.0, -0.22 * d); turn[15] = vec3<f32>(1.20 * k - 2.10 * d, 0.0, 0.0); turn[16] = vec3<f32>(1.30 * d, 0.0, 0.0);
        return;
    }
    // On its hind legs, bowed, the claws open and the head swinging.
    var up = 0.0; var leap = 0.0; var bite = 0.0; var lift = 0.0; var j = 0.0;
    if (what == 3) {
        // It rears, a claw behind its head, and comes down with claw and teeth.
        up = over(0.0, 0.26, t) * (1.0 - over(0.28, 0.42, t)); leap = over(0.28, 0.42, t) * (1.0 - over(0.62, 1.0, t));
        bite = over(0.10, 0.30, t) * (1.0 - over(0.42, 0.50, t)); lift = sin(3.14159 * clamp((t - 0.28) / 0.22, 0.0, 1.0));
        root.z = -0.14 * up + 0.52 * leap; root.y = 0.10 * lift - 0.12 * leap;
    }
    if (what == 4) { j = 1.0 - over(0.3, 1.0, t); root.z = -0.24 * j; root.y = -0.06 * j; }
    root.y += -0.02 + 0.008 * breath;
    let look = 0.20 * sin(door.time * 0.7 + how.w * 9.0) * (1.0 - leap) * (1.0 - up); let sway = 0.03 * sin(door.time * 0.9 + how.w * 4.0);
    turn[0] = vec3<f32>(0.12 - 0.22 * up + 0.34 * leap - 0.22 * j, -0.10 * up + 0.14 * leap, sway);
    turn[1] = vec3<f32>(0.16 + 0.025 * breath - 0.34 * up + 0.38 * leap - 0.30 * j, -0.50 * up + 0.55 * leap + 0.35 * j, -sway);
    turn[2] = vec3<f32>(-0.16 + 0.10 * up - 0.22 * leap - 0.25 * j, look * 0.5 + 0.35 * up - 0.35 * leap, 0.0);
    turn[3] = vec3<f32>(-0.26 - 0.20 * bite - 0.18 * leap - 0.30 * j, look + 0.15 * up - 0.20 * leap + 0.4 * j, 0.5 * look);
    turn[4] = vec3<f32>(-0.08 + 0.05 * breath + 0.34 * bite + 0.3 * j - 0.30 * over(0.44, 0.50, t) * leap, 0.0, 0.0);
    reach(5, 0.34 + 0.05 * breath + 0.55 * up + 0.35 * leap + 0.5 * j, 0.16 + 0.35 * up + 0.10 * leap + 0.5 * j, 0.55 + 0.55 * up - 0.15 * leap, -0.12, 0.10 - 0.5 * up);
    reach(8, 0.26 - 0.05 * breath + 2.25 * up + 0.72 * leap + 0.3 * j, 0.18 + 0.45 * up - 0.10 * leap + 0.6 * j, 0.50 + 0.65 * up - 0.20 * leap, -0.12 - 0.45 * leap, 0.10 - 0.7 * up + 0.3 * leap);
    let hop = vec3<f32>(0.52 * leap, 0.12 * lift, 0.0);
    paw(11, vec3<f32>(0.13, 0.0, 0.0) + hop * vec3<f32>(1.35, 1.3, 1.0), 1.0, 0.07); paw(14, vec3<f32>(-0.13 - 0.10 * j, 0.0, 0.0) + hop * vec3<f32>(0.55, 0.5, 1.0), 1.0, -0.07);
}

// The body as it stood `ago` turns of its step back, between what it did and what it does.
fn stand(f: Figure, ago: f32) {
    let gone = ease(clamp(f.from_.w - ago * 1.2, 0.0, 1.0));
    var kept: array<vec3<f32>, 20>; var at = vec3<f32>(0.0);
    for (var k = select(0, 1, gone > 0.999); k < 2; k++) {
        var h = f.how;
        if (k == 0) { h = vec4<f32>(f.from_.xyz, h.w); }
        let once = i32(h.x) % 100 > 2;
        h.y = select(h.y - ago, max(h.y - ago * 0.8, 0.0), once);
        if (beast) { pose_beast(h); } else if (king) { pose_king(h); } else { pose(h); }
        if (k == 0) { kept = turn; at = root; }
    }
    if (gone > 0.999) { return; }
    for (var i = 0; i < 18; i++) { turn[i] = mix(kept[i], turn[i], gone); }
    root = mix(at, root, gone);
}

// The land's numbers are of a picture, whose points down are half as far as those across; the door's ground is flat and
// tilts by itself. A floor that is not tilted is as it is painted.
fn laid(p: vec2<f32>) -> vec2<f32> { return vec2<f32>(p.x, p.y / max(length(door.orbit.zw), 0.01)); }
fn on_screen(p: vec2<f32>) -> vec2<f32> { return door_on_screen(vec3<f32>(laid(p), 0.0)); }

@vertex fn vs(f: Figure, shape: Corner, @builtin(vertex_index) nth: u32) -> Out {
    let c = shape; let c_p = c.p.xyz * 5.0 - 2.0;
    beast = f.how.x > 99.0 && f.how.x < 199.0; king = f.how.x > 199.0;
    let old = clamp(f.from_.w, 0.0, 1.0); let go = mix(f.from_.z, f.how.z, ease(old));
    var p = c_p; var n = c.n.xyz;
    let a = i32(c.b.x); let b = i32(c.b.y); let w = f32(c.b.z) / 255.0;
    stand(f, select(0.0, w * CLOTH_LONG * mix(0.12, 0.17, go), c.b.y >= CLOTH));
    if (c.b.y >= CLOTH) {
        // A rag hangs from its bone: `w` is how far down it this is, the last byte which one. The body it follows is the
        // body of a moment ago, the longer the further down, so every turn runs through it to the tip like through a whip.
        let id = f32(c.b.w); let time = door.time; let far = w * CLOTH_LONG;
        let hang = c_p + vec3<f32>(0.0, far, 0.0);
        p = carried(vec4<f32>(hang, 1.0), a); n = carried(vec4<f32>(c.n.xyz, 0.0), a);
        // Laid down piece by piece, each leaning as wind, speed and the waves that run down it say; its length stays.
        // Neighbours swing nearly together, so the whole cloak rolls like one cloth that has been torn.
        let gust = 0.5 + 0.5 * sin(time * 0.8 + id * 0.06 + f.how.w * 9.0); let q = id * 0.30; let own = id * select(1.7, 0.45, king);
        let wild = (0.45 + 0.55 * go) * select(1.0, 0.55, king); var lean = 0.0; var aside = 0.0; var along = vec3<f32>(0.0, -1.0, 0.0);
        // The pieces are the same for every corner of a strip, so that all of it lies on one line.
        for (var i = 0; i < 16; i++) {
            let d = min(far - f32(i) * 0.19, 0.19); if (d <= 0.0) { break; }
            let s = 0.19 * (f32(i) + 0.5); let k = min(s * 1.4, 1.0); let loose = k * wild * (0.7 + 0.30 * s);
            lean = (0.08 + 0.20 * gust + 1.30 * go) * k + loose * (0.46 * sin(s * 4.0 - time * (1.7 + 5.6 * go) + q) + 0.15 * sin(s * 8.3 - time * (2.7 + 7.6 * go) + own));
            // Near the ground it begins to lie down.
            lean += 1.25 * (1.0 - smoothstep(0.02, 0.42, p.y)) * (1.0 - go);
            aside = loose * (0.40 * sin(s * 2.9 - time * (1.2 + 4.2 * go) + q * 1.3) + 0.14 * sin(s * 6.7 - time * (2.3 + 6.3 * go) + own));
            var to = vec3<f32>(sin(aside), -cos(lean) * cos(aside), -sin(lean) * cos(aside)) * d;
            // What reaches the ground trails along it in slow curves.
            if (p.y + to.y < 0.035) {
                let bow = 0.60 * sin(s * 3.3 + own - time * 0.5 * (1.0 - go)); let y = 0.035 - p.y + 0.012 * sin(s * 9.0 + own);
                let l = sqrt(max(d * d - y * y, 0.0)); to = vec3<f32>(sin(bow) * l, y, -cos(bow) * l);
            }
            p += to; along = to;
        }
        if (c.b.y > 60u) {
            // A strip turns its broad side to the wind.
            let aside_ = (f32(c.b.y) - f32(RAG)) * 0.001; let o = normalize(vec3<f32>(hang.x, 0.0, hang.z * 1.28 + 0.015));
            let t = normalize(along); let s = carried(vec4<f32>(o.z, 0.0, -o.x, 0.0), a); let hand = select(-1.0, 1.0, o.z > 0.0);
            var flat_ = cross(vec3<f32>(0.0, 1.0, 0.0), t); flat_ = flat_ / max(length(flat_), 0.001) * -hand;
            let k = smoothstep(0.25, 0.85, length(t.xz));
            var across = mix(s - t * dot(s, t), flat_, k); let roll = 0.5 * wild * sin(far * 3.7 - time * (1.2 + 2.8 * go) + own) * min(far, 1.0);
            across = across / max(length(across), 0.001); n = normalize(cross(t, across)); across = across * cos(roll) + n * sin(roll);
            p += across * aside_; n = normalize(cross(t, across));
            p.y = max(p.y, 0.02);
        } else { n = normalize(about_y(about_x(n, lean), -aside)); }
    } else {
        p = mix(carried(vec4<f32>(c_p, 1.0), a), carried(vec4<f32>(c_p, 1.0), b), w);
        n = mix(carried(vec4<f32>(c.n.xyz, 0.0), a), carried(vec4<f32>(c.n.xyz, 0.0), b), w);
    }
    var o: Out;
    // Ground that is turned turns them with it.
    let way = f.at.w - atan2(door.orbit.z * 2.0, door.orbit.x);
    p = about_y(p, way); n = normalize(about_y(n, way));
    // With no alpha in its tint a record is the shadow of the figure, thrown flat on the ground.
    let shadow = f.tint.a < 0.01; o.tint = f.tint;
    if (shadow) { let l = normalize(numbers.toward.xyz); p = vec3<f32>(p.x - l.x / max(l.y, 0.55) * p.y, 0.0, p.z - l.z / max(l.y, 0.55) * p.y); }
    let foot = on_screen(f.at.xy) - vec2<f32>(0.0, f.lift.x * door.zoom);
    var s = foot + vec2<f32>(p.x, p.z * DOWN - p.y * FLAT) * f.at.z * door.zoom;
    o.screen = s;
    o.place = door_place(s);
    // Nearer to the viewer is a smaller depth, as all that stands on the ground has it (sky.part.wgsl.txt).
    let far = door.box_rect.w / max(door.zoom, 0.0001) * 1.3 + 1800.0;
    let y = dot(door.orbit.zw, laid(f.at.xy)) + (door.origin.y - door.box_rect.y - door.box_rect.w * 0.5) / max(door.zoom, 0.0001);
    o.place.z = clamp(0.5 - (y + f.lift.x / 3.0 + 1.5 + (p.z * DOWN + p.y * FLAT / 3.0) * f.at.z) / far, 0.001, 0.999);
    // Each triangle of a shadow lies under the ones before it, so that no place is darkened twice.
    if (shadow) { o.place.z = 0.90 + 0.09 * f32(nth) / 65536.0; }
    o.dark = select(0.0, 0.25, c.b.y >= CLOTH) + select(0.0, 0.6, shadow);   // a quarter more: cloth, which has two sides
    o.uv = c.uv; o.n = n; o.at = p; o.shade = c.n.w * 2.0 * select(1.0, 1.0 - 0.80 * w, c.b.y > 60u);
    // The same for every pixel of every figure: the way the light comes, and half way to the eye.
    let lit_way = normalize(numbers.toward.xyz);
    o.toward = lit_way;
    o.half_ = normalize(lit_way + vec3<f32>(0.0, DOWN, FLAT));
    return o;
}
// ---- End of the figure.

// Cut-out, faded or shadowed figures: `discard`s what the picture leaves out, what is half gone and the back of a shadow.
@fragment fn fs(v: Out, @builtin(front_facing) front: bool) -> @location(0) vec4<f32> {
    var s = textureSample(paint, door_round, v.uv, 0);
    // Between the hairs of a lock and in the holes of a rag there is nothing.
    // Between the two it is as sharp as the screen can show, and no sharper.
    let rough = length(fwidth(v.n));
    let edge = clamp((s.a - 0.10) / max(fwidth(s.a), 0.004) + 0.5, 0.0, 1.0);
    if (edge < 0.25) { discard; }
    // Whoever is half gone is so by pixels, in the pattern of a fine mist.
    if (v.dark < 0.5 && v.tint.a < 0.99 && fract(52.98 * fract(dot(floor(v.screen * door.scale), vec2<f32>(0.0671, 0.00584)))) > v.tint.a) { discard; }
    if (v.dark > 0.5) {
        // Of what is closed one side is enough.
        if (v.dark < 0.7 && !front) { discard; }
        return vec4<f32>(numbers.mist.rgb * 0.05, 1.0) * 0.55 * door_cover(v.screen);
    }
    s = vec4<f32>(pow(s.rgb, vec3<f32>(2.2)) * v.tint.rgb, s.a);
    let t = vec4<f32>(s.rgb * v.shade, clamp((s.a - 0.2) * 1.25, 0.0, 1.0));
    // What gives its own light keeps none of the light that falls on it.
    let glow = t.a > 0.985;
    var c: vec3<f32>;
    if (glow) {
        c = t.rgb * 2.4;
    } else {
        let eye = vec3<f32>(0.0, DOWN, FLAT); var n = normalize(v.n);
        if (dot(n, eye) < 0.0 && (!front || v.dark > 0.1)) { n = -n; } let l = v.toward;
        // Where the surface turns a lot from one pixel to the next, as fur from afar, single glints would only sparkle.
        let calm = 1.0 / (1.0 + 5.0 * rough);
        let turned = clamp(1.0 - dot(n, eye), 0.0, 1.0);
        let lit = clamp(dot(n, l) * 0.72 + 0.28, 0.0, 1.0);
        c = t.rgb * (numbers.light.rgb * (0.72 + 0.28 * n.y) + numbers.key.rgb * lit * lit);
        // The edge that the strong light catches from behind: it cuts a dark figure out of a dark land.
        let rim = pow(turned, 2.6) * smoothstep(-0.15, 0.75, dot(n, l) + 0.45 * n.y) * numbers.key.a;
        c += numbers.key.rgb * rim * sqrt(calm) * (0.05 + t.rgb * 2.2);
        let facing = max(dot(n, v.half_), 0.0);
        if (facing > 0.0) { c += numbers.key.rgb * pow(facing, 26.0) * t.a * t.a * 1.4 * calm * (0.25 + t.rgb); }
    }
    if (numbers.mist.a > 0.0) { c = mix(c, numbers.mist.rgb, numbers.mist.a * smoothstep(0.75, 0.0, v.at.y)); }
    let k = door_cover(v.screen) * edge;
    return vec4<f32>(pow(clamp(c, vec3<f32>(0.0), vec3<f32>(1.0)), vec3<f32>(1.0 / 2.2)) * k, k);
}
