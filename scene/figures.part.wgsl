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

var<private> beast: bool;
var<private> king: bool;
const CLOTH: u32 = 19u;
const RAG: u32 = 170u;   // a strip: its corner lies as many millimetres aside of its middle as it is over this
const CLOTH_LONG: f32 = 3.0;

const HIP: i32 = 0; const CHEST: i32 = 1; const HEAD: i32 = 2;
const ARM: i32 = 3; const FORE: i32 = 4; const HAND: i32 = 5;   // the left; the right ones are 3 further
const LEG: i32 = 9; const SHIN: i32 = 10; const FOOT: i32 = 11;

// Where each bone turns, as the models stand (art/assassin.py, art/wolf.py).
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

// A chain of blows: one pose after another, each reached at its time, and the first again at the end. What a blow drives
// through is short, what it is drawn back for and held in is long.
struct Key {
    when: f32,
    body: vec4<f32>,  // how far the hips are raised, how the chest leans, which way it is wound, how far ahead they have gone
    right: vec4<f32>, // the arms: swung forward, away from the side, folded, twisted
    left: vec4<f32>,
    feet: vec4<f32>,  // the left foot ahead and up, the right one ahead and up
}

// The king: down from the right, back from the left, once round himself, and up and down on them with all he weighs.
fn king_key(i: i32) -> Key {
    switch (i) {
        case 1: { return Key(0.07, vec4<f32>(-0.02, -0.22, -0.55, -0.06), vec4<f32>(2.60, 0.45, 1.30, 0.0), vec4<f32>(0.95, 0.55, 0.75, 0.2), vec4<f32>(0.16, 0.0, -0.20, 0.0)); }
        case 2: { return Key(0.13, vec4<f32>(-0.13, 0.46, 0.85, 0.16), vec4<f32>(0.80, -0.30, 0.10, -0.3), vec4<f32>(-0.55, 0.60, 0.70, 0.0), vec4<f32>(0.42, 0.0, -0.24, 0.0)); }
        case 3: { return Key(0.22, vec4<f32>(-0.09, 0.28, 1.05, 0.14), vec4<f32>(0.95, -0.65, 0.75, 0.6), vec4<f32>(-0.45, 0.70, 0.60, 0.0), vec4<f32>(0.40, 0.0, -0.20, 0.0)); }
        case 4: { return Key(0.28, vec4<f32>(-0.10, 0.12, -0.95, 0.24), vec4<f32>(1.30, 1.45, 0.08, 0.5), vec4<f32>(0.50, 0.75, 0.90, 0.0), vec4<f32>(0.14, 0.0, 0.16, 0.0)); }
        case 5: { return Key(0.38, vec4<f32>(-0.14, 0.20, -0.75, 0.24), vec4<f32>(1.05, 1.35, 0.25, 0.4), vec4<f32>(0.70, 0.95, 0.50, 0.0), vec4<f32>(0.18, 0.0, 0.05, 0.0)); }
        case 6: { return Key(0.52, vec4<f32>(-0.12, 0.10, 0.20, 0.34), vec4<f32>(1.35, 1.25, 0.05, 0.2), vec4<f32>(0.90, 1.10, 0.30, 0.0), vec4<f32>(0.24, 0.0, -0.14, 0.0)); }
        case 7: { return Key(0.60, vec4<f32>(-0.20, 0.30, -0.25, 0.30), vec4<f32>(1.90, 0.55, 1.10, 0.0), vec4<f32>(1.40, 0.45, 0.90, 0.0), vec4<f32>(0.22, 0.0, -0.18, 0.0)); }
        case 8: { return Key(0.70, vec4<f32>(0.52, -0.34, -0.20, 0.44), vec4<f32>(3.05, 0.20, 0.95, 0.0), vec4<f32>(2.75, 0.10, 0.95, 0.0), vec4<f32>(0.30, 0.50, -0.30, 0.42)); }
        case 9: { return Key(0.77, vec4<f32>(-0.30, 0.78, 0.15, 0.56), vec4<f32>(0.85, -0.05, 0.05, -0.1), vec4<f32>(0.95, -0.20, 0.45, 0.0), vec4<f32>(0.46, 0.0, -0.36, 0.0)); }
        case 10: { return Key(0.87, vec4<f32>(-0.26, 0.66, 0.12, 0.52), vec4<f32>(0.80, 0.02, 0.12, -0.1), vec4<f32>(0.70, 0.10, 0.60, 0.0), vec4<f32>(0.44, 0.0, -0.34, 0.0)); }
        default: { return Key(1.0, vec4<f32>(-0.04, 0.06, -0.25, 0.0), vec4<f32>(0.75, 0.40, 1.15, 0.1), vec4<f32>(0.35, 0.40, 0.75, 0.0), vec4<f32>(0.15, 0.0, -0.17, 0.0)); }
    }
}

// The assassin: in with the right, across with the left, both open, low round, and away over their own head.
fn assassin_key(i: i32) -> Key {
    switch (i) {
        case 1: { return Key(0.09, vec4<f32>(-0.22, 0.70, -0.45, 0.10), vec4<f32>(-0.90, 0.45, 0.70, 0.0), vec4<f32>(-0.80, 0.50, 0.40, 0.0), vec4<f32>(0.42, 0.06, -0.55, 0.10)); }
        case 2: { return Key(0.16, vec4<f32>(-0.18, 0.40, 1.25, 0.72), vec4<f32>(1.50, 0.20, 0.10, -0.9), vec4<f32>(-0.75, 0.70, 1.00, 0.2), vec4<f32>(0.46, 0.0, -0.34, 0.0)); }
        case 3: { return Key(0.23, vec4<f32>(-0.16, 0.30, 1.05, 0.74), vec4<f32>(1.10, 0.35, 0.80, -0.5), vec4<f32>(0.90, 1.30, 1.30, 0.6), vec4<f32>(0.42, 0.0, -0.28, 0.0)); }
        case 4: { return Key(0.29, vec4<f32>(-0.18, 0.36, -1.20, 0.84), vec4<f32>(-0.40, 0.70, 1.20, 0.2), vec4<f32>(1.35, -0.35, 0.12, -0.7), vec4<f32>(0.10, 0.0, 0.34, 0.0)); }
        case 5: { return Key(0.37, vec4<f32>(-0.26, 0.55, 0.0, 0.86), vec4<f32>(1.15, -0.60, 1.10, 0.4), vec4<f32>(1.15, -0.60, 1.10, 0.4), vec4<f32>(0.24, 0.0, -0.12, 0.0)); }
        case 6: { return Key(0.43, vec4<f32>(-0.14, 0.05, 0.0, 0.94), vec4<f32>(1.10, 1.45, 0.06, -0.3), vec4<f32>(1.10, 1.45, 0.06, -0.3), vec4<f32>(0.36, 0.0, -0.30, 0.0)); }
        case 7: { return Key(0.60, vec4<f32>(-0.34, 0.25, 0.10, 0.96), vec4<f32>(1.15, 1.25, 0.05, 0.0), vec4<f32>(-0.60, 1.05, 0.10, 0.0), vec4<f32>(0.34, 0.0, -0.40, 0.0)); }
        case 8: { return Key(0.68, vec4<f32>(-0.36, 0.40, 0.0, 0.88), vec4<f32>(0.50, 0.60, 0.70, 0.0), vec4<f32>(0.50, 0.60, 0.70, 0.0), vec4<f32>(0.16, 0.0, -0.16, 0.0)); }
        case 9: { return Key(0.79, vec4<f32>(0.62, 0.35, 0.0, 0.40), vec4<f32>(0.90, 0.50, 1.30, 0.0), vec4<f32>(0.90, 0.50, 1.30, 0.0), vec4<f32>(0.20, 0.62, 0.12, 0.66)); }
        case 10: { return Key(0.89, vec4<f32>(-0.34, 0.55, 0.0, -0.06), vec4<f32>(-0.30, 0.90, 0.40, 0.0), vec4<f32>(0.40, 0.70, 0.60, 0.0), vec4<f32>(0.28, 0.0, -0.26, 0.0)); }
        default: { return Key(1.0, vec4<f32>(-0.06, 0.16, -0.32, 0.0), vec4<f32>(-0.10, 0.45, 0.60, 0.3), vec4<f32>(0.30, 0.36, 0.70, 0.1), vec4<f32>(0.15, 0.0, -0.17, 0.0)); }
    }
}
fn key_of(i: i32) -> Key { if (king) { return king_key(i); } return assassin_key(i); }

fn pose_chain(at: f32, seed: f32) {
    let t = fract(at);
    var i = 1;
    for (; i < 11; i++) { if (t < key_of(i).when) { break; } }
    let b = key_of(i); var a = key_of(i - 1);
    if (i == 1) { a.when = 0.0; }
    // A blow goes off as if it were let go, and all else flows.
    let u = clamp((t - a.when) / max(b.when - a.when, 0.001), 0.0, 1.0);
    let quick = b.when - a.when < 0.075;
    let k = select(ease(u), 1.0 - (1.0 - u) * (1.0 - u) * (1.0 - u), quick);
    let body = mix(a.body, b.body, k); let ra = mix(a.right, b.right, k); let la = mix(a.left, b.left, k); let feet = mix(a.feet, b.feet, k);
    // Once round: the king between his fifth and sixth, the assassin low down between the sixth and the seventh.
    var round_ = 0.0; var over_ = 0.0;
    if (king) { if (t > 0.36 && t < 0.54) { round_ = -TAU * over(0.36, 0.54, t); } }
    else {
        if (t > 0.42 && t < 0.62) { round_ = TAU * over(0.42, 0.62, t); }
        if (t > 0.69 && t < 0.88) { over_ = -TAU * over(0.69, 0.88, t); }
    }
    root = vec3<f32>(0.0, body.x, body.w);
    turn[HIP] = vec3<f32>(body.y * 0.4 + over_, body.z * 0.45 + round_, 0.0);
    turn[CHEST] = vec3<f32>(body.y, body.z * 0.55, 0.0);
    turn[HEAD] = vec3<f32>(-body.y * 0.9 - 0.10, -body.z * 0.80, 0.0);
    // In the air the legs go with the body; on the ground its feet are where they are.
    if (abs(over_) > 0.01) {
        let tuck = sin(3.14159 * over(0.69, 0.88, t));
        turn[LEG] = vec3<f32>(-1.5 * tuck, 0.0, 0.08); turn[LEG + 1] = vec3<f32>(2.0 * tuck, 0.0, 0.0);
        turn[LEG + 3] = vec3<f32>(-1.2 * tuck, 0.0, -0.08); turn[LEG + 4] = vec3<f32>(1.8 * tuck, 0.0, 0.0);
    } else {
        leg(LEG, vec3<f32>(feet.x + body.w, max(feet.y, 0.0), 0.4 * feet.y), 0.10);
        leg(LEG + 3, vec3<f32>(feet.z + body.w, max(feet.w, 0.0), 0.6 * feet.w), -0.14);
    }
    let breath = 0.015 * sin(door.time * 3.0 + seed * 7.0);
    arm(ARM, la.x, la.y + breath, la.z, la.w, vec3<f32>(0.15, 0.0, 0.0)); arm(ARM + 3, ra.x, ra.y + breath, ra.z, ra.w, vec3<f32>(0.15, 0.0, 0.0));
}

// 7: the whole chain round and round. 8, 9, 10: one blow out of it, landing at 0.40 as a plain one does.
fn in_chain(what: i32, t: f32) -> f32 {
    if (what == 7) { return t; }
    var part = select(vec3<f32>(0.0, 0.16, 0.23), vec3<f32>(0.0, 0.12, 0.20), king);
    if (what == 9) { part = select(vec3<f32>(0.24, 0.29, 0.36), vec3<f32>(0.20, 0.28, 0.36), king); }
    if (what == 10) { part = select(vec3<f32>(0.37, 0.50, 0.66), vec3<f32>(0.61, 0.77, 0.94), king); }
    return select(mix(part.y, part.z, clamp((t - 0.4) / 0.6, 0.0, 1.0)), mix(part.x, part.y, clamp(t / 0.4, 0.0, 1.0)), t < 0.4);
}

// What the assassin does: 0 waits, 1 steals along, 2 runs, 3 strikes, 4 falls back, 5 dies, 6 leaps, 7 to 10 fights on and on (`in_chain`).
fn pose_assassin(how: vec4<f32>) {
    let what = i32(how.x + 0.5); let t = how.y; let a = t * TAU; let breath = sin(door.time * 1.9 + how.w * 7.0);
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
    if (what == 5) { pose_assassin(vec4<f32>(5.0, how.yzw)); let d = over(0.4, 1.0, t); turn[ARM + 5] = vec3<f32>(1.35 * d, 0.0, 0.0); return; }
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

// What the king and those built like him do in peace: 11 he sits in the high seat, 12 sleeps, 13 warms his hands, 14 talks,
// 15 bows, 16 works at a table, 17 stirs a pot, 18 looks about, 19 sits on a bench.
fn pose_life(how: vec4<f32>) {
    let what = i32(how.x + 0.5) % 100; let t = how.y; let own = how.w * 40.0; let time = door.time;
    let breath = sin(time * 1.5 + own); let slow = sin(time * 0.37 + own * 1.7); let other = sin(time * 0.23 + own * 2.3);
    let glance = slow * smoothstep(0.1, 0.7, abs(slow)) * 0.75;
    if (what == 12) {
        root = vec3<f32>(0.0, -0.34, 0.0);
        turn[HIP] = vec3<f32>(-1.55, 0.0, 0.0); turn[CHEST] = vec3<f32>(0.02 + 0.012 * breath, 0.0, 0.0); turn[HEAD] = vec3<f32>(0.10, 0.30 * other, 0.0);
        turn[LEG] = vec3<f32>(-0.05, 0.0, 0.06); turn[LEG + 1] = vec3<f32>(0.10, 0.0, 0.0); turn[LEG + 3] = vec3<f32>(-0.16, 0.0, -0.10); turn[LEG + 4] = vec3<f32>(0.32, 0.0, 0.0);
        arm(ARM, 0.42, 0.20, 1.35, 0.9, vec3<f32>(0.0)); arm(ARM + 3, -0.02, 0.16, 0.10, 0.0, vec3<f32>(0.0));
        return;
    }
    if (what == 11 || what == 19) {
        let high = select(0.0, 1.0, what == 11);
        // Now and then he leans on one arm, or forward to hear better.
        let leans = smoothstep(0.35, 0.8, other); let hears = smoothstep(0.35, 0.8, -other);
        root = vec3<f32>(0.04 * leans, mix(-0.40, -0.17, high), -0.06);
        turn[HIP] = vec3<f32>(-0.06 + 0.12 * hears, 0.0, -0.05 * leans); turn[CHEST] = vec3<f32>(-0.04 + 0.22 * hears + 0.010 * breath, 0.10 * slow, -0.10 * leans);
        turn[HEAD] = vec3<f32>(0.04 - 0.20 * hears, glance, 0.10 * leans);
        leg(LEG, vec3<f32>(0.44, 0.19 * high, 0.0), 0.12); leg(LEG + 3, vec3<f32>(0.36 + 0.10 * leans, 0.19 * high, 0.0), -0.16);
        let taps = 0.05 * max(sin(time * 7.0), 0.0) * smoothstep(0.5, 0.9, slow);
        arm(ARM, 0.42 + 0.25 * hears, 0.32, 1.10 + 0.9 * leans, 0.1, vec3<f32>(taps, 0.0, 0.0)); arm(ARM + 3, 0.34, 0.34, 1.05, 0.0, vec3<f32>(0.1, 0.0, 0.0));
        return;
    }
    // On their feet: the weight goes from one leg to the other.
    let side = clamp(other * 2.2, -1.0, 1.0);
    root = vec3<f32>(0.030 * side, -0.020 + 0.004 * breath, 0.0);
    turn[HIP] = vec3<f32>(0.0, 0.05 * side, 0.030 * side); turn[CHEST] = vec3<f32>(0.03 + 0.010 * breath, 0.06 * slow, -0.045 * side); turn[HEAD] = vec3<f32>(-0.02, glance, 0.0);
    var la = vec4<f32>(-0.12, 0.40, 1.45, -0.5); var ra = vec4<f32>(0.10, 0.18, 0.32, 0.0); var lf = 0.05 + 0.03 * side; var rf = -0.04 + 0.03 * side;
    if (what == 13) {
        turn[CHEST].x += 0.10; turn[HEAD].x += 0.12; let rub = 0.05 * sin(time * 9.0) * smoothstep(0.3, 0.7, slow);
        la = vec4<f32>(0.78 + rub, 0.10, 0.72, 0.0); ra = vec4<f32>(0.70 - rub, 0.12, 0.62, 0.0);
    } else if (what == 14) {
        let says = sin(time * 2.6 + own) * 0.6 + sin(time * 4.3 + own * 0.7) * 0.4;
        la = vec4<f32>(0.52 + 0.22 * says, 0.30 + 0.12 * says, 1.25 - 0.35 * says, 0.35 * says); turn[HEAD].x += 0.06 * sin(time * 3.1); turn[HEAD].y *= 0.35; turn[CHEST].y += 0.08 * says;
    } else if (what == 15) {
        let b = over(0.0, 0.32, t) * (1.0 - over(0.62, 1.0, t));
        root.z = -0.12 * b; root.y -= 0.03 * b; turn[HIP].x = 0.30 * b; turn[CHEST].x += 0.62 * b; turn[HEAD] = vec3<f32>(0.10 * b, 0.0, 0.0);
        la = mix(la, vec4<f32>(0.50, 0.12, 1.95, 0.9), b); ra = mix(ra, vec4<f32>(-0.55, 0.55, 0.25, 0.0), b); lf += 0.12 * b;
    } else if (what == 16) {
        let k = 0.5 + 0.5 * sin(time * 9.0 + own);
        root.z = -0.08; turn[HIP].x = 0.14; turn[CHEST].x += 0.24; turn[HEAD] = vec3<f32>(0.22, 0.15 * slow, 0.0);
        la = vec4<f32>(0.82, 0.02, 0.62, 0.3); ra = vec4<f32>(0.72 + 0.22 * k, 0.02, 0.72, 0.2); lf = 0.10; rf = -0.10;
    } else if (what == 17) {
        let a = time * 3.0 + own;
        turn[HIP].x = 0.08; turn[CHEST].x += 0.16; turn[HEAD] = vec3<f32>(0.24, 0.12 * slow, 0.0);
        ra = vec4<f32>(0.80 + 0.10 * cos(a), 0.14 + 0.12 * sin(a), 0.55 + 0.12 * cos(a), 0.0); lf = 0.09; rf = -0.08;
    }
    leg(LEG, vec3<f32>(lf + root.z * 0.2, 0.0, 0.0), 0.08); leg(LEG + 3, vec3<f32>(rf + root.z * 0.2, 0.0, 0.10), -0.12);
    arm(ARM, la.x, la.y + 0.015 * breath, la.z, la.w, vec3<f32>(0.1, 0.0, 0.0)); arm(ARM + 3, ra.x, ra.y + 0.015 * breath, ra.z, ra.w, vec3<f32>(0.1, 0.0, 0.0));
}

// Whoever dies as the assassin does is posed as him first.
fn pose(how: vec4<f32>) { if (!beast && i32(how.x + 0.5) % 100 > 10) { pose_life(how); } else if (!beast && how.x < 299.0 && i32(how.x + 0.5) % 100 > 6) { pose_chain(in_chain(i32(how.x + 0.5) % 100, how.y), how.w); } else if (beast) { pose_beast(how); } else if (king) { pose_king(how); } else { pose_assassin(how); } }
fn once(act: f32) -> bool { let what = i32(act + 0.5) % 100; return what > 2 && what != 7 && (what < 11 || what == 15); }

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
    p = faced(f, p); n = normalize(faced(f, n));
    let shadow = is_shadow(f); o.tint = f.tint;
    if (shadow) { p = thrown(p, numbers.toward.xyz); }
    let s = stood(f, p, nth);
    o.screen = s.xy;
    o.place = door_place(s.xy);
    o.place.z = s.z;
    o.dark = select(0.0, 0.25, c.b.y >= CLOTH) + select(0.0, 0.6, shadow);   // a quarter more: cloth, which has two sides
    o.uv = c.uv; o.n = n; o.at = p; o.shade = c.n.w * 2.0 * select(1.0, 1.0 - 0.80 * w, c.b.y > 60u);
    // The same for every pixel of every figure: the way the light comes, and half way to the eye.
    let lit_way = normalize(numbers.toward.xyz);
    o.toward = lit_way;
    o.half_ = normalize(lit_way + vec3<f32>(0.0, DOWN, FLAT));
    return o;
}
