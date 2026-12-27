// ---- The folk: the same in every folk shader. Change it in folk.part.wgsl.txt and run `node realm/scene/parts.mjs`.
// The people of a land, their horses and carts. One record is one of them; the shapes come from realm/art/folk.py, with all
// that anybody may have on, and `wears` says which pieces of it this one has. How they stand and go is made here from what
// they do and how far they are in it (`pose_of`), and their shape is hung on that. It needs a depth buffer.

struct Numbers {
    sun: vec4<f32>,
    sky: vec4<f32>,
    ground: vec4<f32>,
    haze: vec4<f32>,
    how: vec4<f32>,
    sheet: vec4<f32>,  // how many stuffs come after the last, spare, how dark it is 0 to 1, how many lamps
    lamps: array<vec4<f32>, 40>,  // where, how far they reach, how strong
    more: vec4<f32>,  // spare, and how many of `spots` there are
    spots: array<vec4<f32>, 8>,  // whom nothing may hide: where they stand, their lift, and 1 for a fire
}
@group(0) @binding(3) var<uniform> numbers: Numbers;

struct Person {
    @location(0) place: vec4<f32>,  // where they stand on the ground, how far that is lifted, and how many points one height is
    @location(1) how: vec4<f32>,    // unorm16: the way they face from the right toward whoever looks, how far they are in what they do, which of many they are, what they do
    @location(2) wears: u32,        // a bit for each piece (folk.py); 30: a woman
    @location(3) tint: vec4<f32>,   // unorm8: their town's colour, and how much of them there is
    @location(4) own: vec4<f32>,    // unorm8: how high the sun must stand to be seen from there; the dyes of what they wear, twice, 0 for the town's; how broad they are
}
struct Corner {
    @location(5) p: vec4<i32>,  // i16: heights over 16384: ahead, up, to the right; and how loose it hangs
    @location(6) n: vec4<f32>,  // snorm8, the last how open the sky is
    @location(7) c: vec4<f32>,  // unorm8, over 2
    @location(8) b: vec4<u32>,  // u8: the two bones it hangs on, how much on the second, and the piece it is of
    @location(9) d: vec4<u32>,  // u8: what dyes it, what it is made of
}
struct Varying {
    @builtin(position) position: vec4<f32>,
    @location(0) c: vec3<f32>,
    @location(1) n: vec4<f32>,
    @location(2) at: vec4<f32>,     // on the screen; what it is made of, or 20 for a shadow; how much of it there is
    @location(3) own: vec4<f32>,    // where on them, and which of many they are
    @location(4) lamp: vec3<f32>,
    @location(5) sun: f32,
}

// Tints and light are given as the screen shows colours, and multiply pictures as amounts of light.
fn lit(c: vec3<f32>) -> vec3<f32> {
    return select(c / 12.92, pow((c + vec3<f32>(0.055)) / 1.055, vec3<f32>(2.4)), c > vec3<f32>(0.04045));
}

// ---- The light: the same in every shader that has it. Change it in sky.part.wgsl.txt and run `node realm/scene/sky.mjs`.

const EYE_OPEN: f32 = 1.0; // 0.4..2 how wide the eye is open
const NIGHT_BLUE: f32 = 0.62; // 0..1 how far colour is lost in the dark
const CONTRAST: f32 = 0.14; // 0.02..0.4 how much light white takes
// Toward the sun. x and y run along the tiles, both toward whoever looks; z is up. It comes from the left and from this side.
fn to_sun() -> vec3<f32> { return normalize(vec3<f32>(-0.28, 0.96, max(numbers.sun.w, 0.02))); }

// How much of the sun is over the horizon that a place has: `dark` is how high it must stand, over 2.5.
fn over_ridge(dark: f32) -> f32 {
    let soft = 0.05 + 0.10 * min(numbers.sun.w, 1.0);
    return smoothstep(-soft, soft * 0.6, numbers.sun.w - dark * 2.5);
}

// Amounts of light as a screen shows them: bright things run softly into white, and in the dark the eye loses hue and sees blue.
fn as_seen(light_: vec3<f32>) -> vec3<f32> {
    let light = light_ * EYE_OPEN;
    let much = dot(light, vec3<f32>(0.25, 0.60, 0.15));
    let blind = NIGHT_BLUE * numbers.sky.w * (1.0 - smoothstep(0.03, 0.30, much));
    let x = mix(light, much * vec3<f32>(0.66, 0.96, 1.42), blind);
    let y = clamp((x * (2.51 * x + 0.03)) / (x * (2.43 * x + 0.59) + CONTRAST), vec3<f32>(0.0), vec3<f32>(1.0));
    return pow(y, vec3<f32>(1.0 / 2.2));
}

// What was painted, as amounts of light.
fn as_light(c: vec3<f32>) -> vec3<f32> { return pow(max(c, vec3<f32>(0.0)), vec3<f32>(2.2)); }

// Ground that fingers turn (`door.orbit`) keeps its places; the eye goes round it. Toward the eye, as `to_sun` has it.
fn to_eye() -> vec3<f32> {
    let c = door.orbit.x;
    let s = door.orbit.z * 2.0;
    return vec3<f32>((s + c) * 0.6123724, (c - s) * 0.6123724, 0.5);
}

// A way over the ground as it is before the eye: x to the right, y toward it, and no shorter for that.
fn seen_way(v: vec2<f32>) -> vec2<f32> {
    let s = door.orbit.z * 2.0;
    return vec2<f32>(door.orbit.x * v.x - s * v.y, s * v.x + door.orbit.x * v.y);
}

// The land's numbers are of a picture, whose points down are half as far as those across; the door's ground is flat and
// tilts by itself. A floor that is not tilted is as it is painted.
fn laid(p: vec2<f32>) -> vec2<f32> { return vec2<f32>(p.x, p.y / max(length(door.orbit.zw), 0.01)); }

// The place on the screen of a place of the land.
fn on_screen(p: vec2<f32>) -> vec2<f32> { return door_on_screen(vec3<f32>(laid(p), 0.0)); }

// From where on the screen the sun comes: x to the right, y toward the eye.
fn sun_side() -> vec2<f32> { return seen_way(vec2<f32>(-0.877, 0.481)); }

// How many points of ground, away from the eye, a door with `depth` tells apart: all that shows, and what is hidden by it.
fn how_far() -> f32 { return door.box_rect.w / max(door.zoom, 0.0001) * 1.3 + 1800.0; }

// How deep in it a place of the ground is, `lift` points over it.
fn how_deep(p: vec2<f32>, lift: f32) -> f32 {
    let y = dot(door.orbit.zw, laid(p)) + (door.origin.y - door.box_rect.y - door.box_rect.w * 0.5) / max(door.zoom, 0.0001);
    return clamp(0.5 - (y + lift / 3.0) / how_far(), 0.001, 0.999);
}
// ---- End of the light.


// What the lamps throw on a point of the ground, as light to add.
fn lamplight(p: vec2<f32>) -> vec3<f32> {
    var sum = 0.0;
    let n = i32(numbers.sheet.w + 0.5);
    for (var i = 0; i < 40; i++) {
        if (i >= n) { break; }
        let l = numbers.lamps[i];
        let d = (p - l.xy) * vec2<f32>(1.0, 2.0);
        let r = dot(d, d) / (l.z * l.z);
        if (r < 1.0) {
            let f = 1.0 - r;
            let flick = 0.93 + 0.07 * sin(door.time * (7.0 + f32(i % 5)) + f32(i) * 1.7) * sin(door.time * 3.1 + f32(i));
            sum += f * f * (0.35 + 0.65 * f) * l.w * flick;
        }
    }
    return vec3<f32>(1.0, 0.43, 0.115) * min(sum, 1.8) * 2.5 * numbers.sheet.z;
}


const TAU: f32 = 6.2831853;
// Bones, dyes and stuffs as folk.py numbers them.
const ALWAYS: u32 = 31u;

fn stride(p: f32, long: f32) -> vec2<f32> {
    // On the ground for six tenths of it, the heel up at the end, then swung forward.
    let t = fract(p);
    if (t < 0.6) { return vec2<f32>(long * (0.5 - t / 0.6), 0.035 * smoothstep(0.38, 0.6, t)); }
    let s = (t - 0.6) / 0.4;
    return vec2<f32>(long * (-0.5 + s * s * (3.0 - 2.0 * s)), 0.035 * (1.0 - s) + 0.095 * sin(s * 3.14159) * (1.15 - 0.5 * s));
}

// Where the middle joint of a limb is that goes from `a` to `b` in two bones, bent toward `way`.
fn bent(a: vec3<f32>, b: vec3<f32>, one: f32, two: f32, way: vec3<f32>) -> vec3<f32> {
    let d = b - a;
    let long = clamp(length(d), 0.001, one + two);
    let u = d / max(length(d), 0.001);
    let along = (long * long + one * one - two * two) / (2.0 * long);
    let off = sqrt(max(one * one - along * along, 0.0));
    let side = way - u * dot(way, u);
    return a + d * (along / long) + side / max(length(side), 0.001) * off;
}

struct Pose { hips: vec3<f32>, lean: f32, turn: f32, rf: vec3<f32>, lf: vec3<f32>, rh: vec3<f32>, lh: vec3<f32>, tool: vec3<f32>, look: vec2<f32>, shield: f32, moves: f32 }

// How a body stands: x is ahead, y up, z to its right, in its own height. Feet are where the ankles are.
fn pose_of(kind: i32, t: f32, seed: f32, clock: f32) -> Pose {
    var p: Pose;
    let breath = sin(clock * 1.7 + seed * 40.0);
    p.hips = vec3<f32>(0.0, 0.500, 0.010 * sin(clock * 0.31 + seed * 70.0));
    p.lean = 0.02 + 0.006 * breath;
    p.turn = 0.0;
    p.rf = vec3<f32>(-0.022, 0.057, 0.062);
    p.lf = vec3<f32>(0.030, 0.057, -0.062);
    p.rh = vec3<f32>(0.040, 0.500 + 0.004 * breath, 0.150);
    p.lh = vec3<f32>(0.035, 0.500 + 0.004 * breath, -0.150);
    p.tool = vec3<f32>(0.0, 1.0, 0.0);
    p.look = vec2<f32>(0.55 * sin(clock * 0.23 + seed * 90.0) * smoothstep(0.1, 0.6, sin(clock * 0.41 + seed * 33.0)), 0.0);
    p.shield = 0.35;
    p.moves = 0.0;
    let loaded = kind == 1 || kind == 2;
    if (kind == 0 || loaded || kind == 5 || kind == 7 || kind == 11) {
        let long = select(0.47, 0.36, loaded);
        let r = stride(t, long);
        let l = stride(t + 0.5, long);
        p.rf = vec3<f32>(r.x, 0.057 + r.y, 0.040);
        p.lf = vec3<f32>(l.x, 0.057 + l.y, -0.040);
        p.hips = vec3<f32>(0.0, 0.488 + 0.012 * cos(t * 2.0 * TAU + 0.6), 0.010 * sin(t * TAU));
        p.lean = 0.07;
        // The arms go against the legs, and the shoulders with them.
        let s = cos((t - 0.05) * TAU);
        p.turn = 0.16 * s;
        p.rh = vec3<f32>(0.030 - 0.145 * s, 0.505 + 0.040 * abs(s), 0.140);
        p.lh = vec3<f32>(0.030 + 0.145 * s, 0.505 + 0.040 * abs(s), -0.140);
        p.look = vec2<f32>(0.25 * sin(clock * 0.37 + seed * 90.0), 0.0);
        p.moves = 1.0;
    }
    if (kind == 20) {
        // Running for their life: long strides, bent forward, the arms up and all over the place.
        let r = stride(t, 0.66);
        let l = stride(t + 0.5, 0.66);
        p.rf = vec3<f32>(r.x - 0.03, 0.057 + r.y * 1.9, 0.040);
        p.lf = vec3<f32>(l.x - 0.03, 0.057 + l.y * 1.9, -0.040);
        p.hips = vec3<f32>(0.0, 0.478 + 0.030 * cos(t * 2.0 * TAU + 0.6), 0.012 * sin(t * TAU));
        p.lean = 0.14;
        let s = cos((t - 0.05) * TAU);
        p.turn = 0.28 * s;
        p.rh = vec3<f32>(0.17 - 0.10 * s, 0.80 + 0.07 * s, 0.150);
        p.lh = vec3<f32>(0.17 + 0.10 * s, 0.80 - 0.07 * s, -0.150);
        p.look = vec2<f32>(0.5 * sin(t * TAU + seed * 9.0), 0.0);
        p.moves = 1.0;
    }
    if (kind == 1) { p.rh = vec3<f32>(0.115, 0.855, 0.110); p.lean = 0.10; p.turn *= 0.4; }
    if (kind == 2) { p.rh = vec3<f32>(0.030, 0.865, 0.066); p.lh = vec3<f32>(0.080, 0.770, -0.050); p.lean = 0.20; p.turn *= 0.4; }
    if (kind == 3 || kind == 4 || kind == 17) {
        // An axe, a hoe, a pick: up slowly, down fast, and a rest where it struck.
        let up = smoothstep(0.0, 0.52, t);
        let down = smoothstep(0.56, 0.70, t);
        let w = up * (1.0 - down * down);
        let reach = 1.0 - w;
        let rest = 1.0 - smoothstep(0.70, 0.78, t) * (1.0 - smoothstep(0.78, 0.9, t)) * 0.06;
        var a = mix(-0.45, 2.45, w);
        if (kind == 4) { a = mix(-0.75, 1.45, w); }
        // An axe comes from the side, a pick from above.
        let aside = select(0.0, 0.75, kind == 3);
        p.lean = mix(0.36, -0.12, w) * rest;
        p.turn = select(0.0, mix(0.45, -0.65, w), kind == 3);
        p.hips = vec3<f32>(-0.03 * w, mix(0.468, 0.490, w), 0.0);
        p.rf = vec3<f32>(-0.13, 0.057, 0.085);
        p.lf = vec3<f32>(0.12, 0.057, -0.070);
        let d = normalize(vec3<f32>(cos(a), sin(a) * (1.0 - 0.35 * aside), aside * (w - 0.35)));
        let mid = vec3<f32>(0.13 + 0.10 * reach, 0.79 - 0.16 * reach, 0.02 + 0.06 * aside * w) + d * 0.07;
        p.rh = mid + d * 0.04;
        p.lh = mid - d * 0.10;
        p.tool = d;
        p.look = vec2<f32>(0.0, 0.25 * reach);
    }
    if (kind == 14) {
        // A hammer: short blows, two and a rest, the left hand where they fall.
        let k = fract(t * 2.0);
        let w = smoothstep(0.0, 0.50, k) * (1.0 - smoothstep(0.56, 0.68, k));
        let low = step(0.5, seed);
        p.hips = vec3<f32>(-0.01, 0.485 - 0.10 * low, 0.0);
        p.lean = 0.16 + 0.14 * low - 0.10 * w;
        p.turn = 0.20 - 0.35 * w;
        p.rf = vec3<f32>(-0.10 - 0.05 * low, 0.057 + 0.03 * low, 0.070);
        p.lf = vec3<f32>(0.10 + 0.05 * low, 0.057, -0.060);
        let spot_ = vec3<f32>(0.235, 0.690 - 0.24 * low, -0.02);
        p.lh = spot_ + vec3<f32>(-0.02, -0.02, -0.045);
        p.rh = mix(spot_ + vec3<f32>(-0.045, 0.030, 0.09), vec3<f32>(0.060, 0.870 - 0.20 * low, 0.175), w);
        p.tool = normalize(mix(vec3<f32>(0.75, 0.40, -0.45), vec3<f32>(-0.45, 0.95, 0.05), w));
        p.look = vec2<f32>(0.0, 0.30);
    }
    if (kind == 18) {
        // Bent over what grows, one hand after the other to the ground and back to the bag.
        let a = smoothstep(0.0, 0.35, t) * (1.0 - smoothstep(0.40, 0.62, t));
        let c = smoothstep(0.45, 0.75, t) * (1.0 - smoothstep(0.80, 1.0, t));
        p.hips = vec3<f32>(-0.09, 0.330, 0.0);
        p.lean = 0.62;
        p.turn = 0.20 * (c - a);
        p.rf = vec3<f32>(-0.12, 0.080, 0.075);
        p.lf = vec3<f32>(0.10, 0.057, -0.075);
        p.rh = mix(vec3<f32>(0.17, 0.310, 0.080), vec3<f32>(0.27, 0.080, 0.050), a);
        p.lh = mix(vec3<f32>(0.17, 0.310, -0.080), vec3<f32>(0.25, 0.090, -0.060), c);
        p.look = vec2<f32>(0.0, 0.20);
    }
    if (kind == 12) {
        // At ease: a hand on the hip, both before the belt, or telling somebody something.
        if (seed < 0.3) { p.rh = vec3<f32>(0.035, 0.560, 0.105); p.hips.z += 0.012; }
        else if (seed < 0.55) { p.rh = vec3<f32>(0.115, 0.590, 0.020); p.lh = vec3<f32>(0.110, 0.575, -0.020); }
        else if (seed < 0.8) {
            let says = smoothstep(-0.1, 0.4, sin(clock * 0.5 + seed * 50.0));
            p.rh = mix(p.rh, vec3<f32>(0.17 + 0.03 * sin(clock * 3.1 + seed * 9.0), 0.700 + 0.05 * sin(clock * 4.3), 0.110), says);
        }
    }
    if (kind == 5) { p.rh = vec3<f32>(0.105 - 0.05 * p.rf.x, 0.600, 0.155); p.lh = vec3<f32>(0.115, 0.625, -0.140); p.tool = normalize(vec3<f32>(0.06, 1.0, 0.02)); p.turn *= 0.4; }
    if (kind == 15) { p.rh = vec3<f32>(0.095, 0.600 + 0.003 * breath, 0.165); p.lh = vec3<f32>(0.100, 0.600, -0.150); p.tool = normalize(vec3<f32>(0.02, 1.0, 0.03)); }
    if (kind == 6) {  // a thrust
        let draw = smoothstep(0.0, 0.42, t);
        let hit = smoothstep(0.46, 0.58, t) * (1.0 - smoothstep(0.72, 1.0, t));
        let w = draw * (1.0 - smoothstep(0.44, 0.54, t));
        p.lean = 0.10 + 0.24 * hit - 0.10 * w;
        p.turn = -0.45 * w + 0.35 * hit;
        p.hips = vec3<f32>(0.10 * hit - 0.05 * w, 0.470 - 0.035 * hit, 0.0);
        p.rf = vec3<f32>(-0.17, 0.057, 0.080);
        p.lf = vec3<f32>(0.15 + 0.10 * hit, 0.057, -0.070);
        p.rh = vec3<f32>(0.06 + 0.30 * hit - 0.16 * w, 0.700, 0.140);
        p.lh = vec3<f32>(0.20 + 0.08 * hit, 0.660, -0.085);
        p.tool = normalize(vec3<f32>(1.0, 0.02 - 0.10 * hit, -0.08));
        p.shield = 1.25;
    }
    if (kind == 7 || kind == 16) { p.lh = vec3<f32>(0.090, 0.560, -0.155); p.tool = normalize(vec3<f32>(0.35, 1.0, 0.0)); }
    if (kind == 8) {  // drawn, held, loosed
        let draw = smoothstep(0.05, 0.50, t) * (1.0 - smoothstep(0.66, 0.69, t));
        p.lean = -0.03;
        p.turn = -0.85;
        p.rf = vec3<f32>(-0.12, 0.057, 0.080);
        p.lf = vec3<f32>(0.12, 0.057, -0.060);
        p.hips.y = 0.485;
        p.lh = vec3<f32>(0.33, 0.845, -0.045);
        p.rh = vec3<f32>(0.25 - 0.22 * draw, 0.845, 0.010 + 0.045 * draw);
        p.look = vec2<f32>(0.70, 0.0);
    }
    if (kind == 11) { p.rh = vec3<f32>(0.225, 0.545, 0.130); p.lh = vec3<f32>(0.225, 0.545, -0.130); p.lean = 0.24; p.turn = 0.0; }
    if (kind == 13) {
        // Down, one arm out, a knee up.
        p.lean = 0.0;
        p.rh = vec3<f32>(0.02, 0.72, 0.30);
        p.lh = vec3<f32>(0.05, 0.56, -0.20);
        p.rf = vec3<f32>(0.10 + 0.05 * seed, 0.12, 0.11);
        p.look = vec2<f32>(0.6 * seed, 0.0);
    }
    if (kind == 9 || kind == 10 || kind == 19) {  // on a horse
        var bob = 0.018 * sin(t * 2.0 * TAU);
        if (kind == 19) { bob = 0.0; } else { p.moves = 1.0; }
        p.hips = vec3<f32>(-0.045, 0.905 + bob, 0.0);
        p.lean = 0.04;
        p.rf = vec3<f32>(0.075, 0.545 + bob, 0.170);
        p.lf = vec3<f32>(0.075, 0.545 + bob, -0.170);
        p.rh = vec3<f32>(0.120, 1.045 + bob, 0.170);
        p.lh = vec3<f32>(0.150, 1.000 + bob, -0.030);
        p.tool = normalize(vec3<f32>(0.10, 1.0, 0.03));
        if (kind == 10) { p.lean = 0.28; p.rh = vec3<f32>(0.10, 1.100 + bob, 0.170); p.tool = normalize(vec3<f32>(1.0, 0.04, -0.05)); }
    }
    return p;
}

// `v` as the shortest turn from `a` to `b` takes it.
fn swung(v: vec3<f32>, a: vec3<f32>, b: vec3<f32>) -> vec3<f32> {
    let c = max(dot(a, b), -0.985);
    let w = cross(a, b);
    return v * c + cross(w, v) + w * (dot(w, v) / (1.0 + c));
}
fn yawed(v: vec3<f32>, a: f32) -> vec3<f32> { return vec3<f32>(v.x * cos(a) - v.z * sin(a), v.y, v.z * cos(a) + v.x * sin(a)); }
fn pitched(v: vec3<f32>, a: f32) -> vec3<f32> { return vec3<f32>(v.x * cos(a) - v.y * sin(a), v.y * cos(a) + v.x * sin(a), v.z); }

struct Hung { p: vec3<f32>, n: vec3<f32> }

// A corner that is `long` of a bone from `a` at rest, straight down, when that goes from `from_` to `to`.
fn on_bone(p: vec3<f32>, n: vec3<f32>, a: vec3<f32>, long: f32, from_: vec3<f32>, to: vec3<f32>) -> Hung {
    let d = to - from_;
    let far = max(length(d), 0.001);
    let down = vec3<f32>(0.0, -1.0, 0.0);
    var o = p - a;
    if (o.y < 0.0) { o.y *= far / long; }
    var h: Hung;
    h.p = from_ + swung(o, down, d / far);
    h.n = swung(n, down, d / far);
    return h;
}

// A corner of somebody as it hangs on bone `b`.
fn hung(b: u32, p: vec3<f32>, n: vec3<f32>, loose: f32, k: Pose, kind: i32, seed: f32, clock: f32, narrow: f32) -> Hung {
    var h: Hung;
    let belt = vec3<f32>(0.0, 0.500, 0.0);
    if (b == 0u) {
        h.p = k.hips + pitched(p - belt, -k.lean * 0.35);
        h.n = n;
        return h;
    }
    let neck0 = vec3<f32>(0.0, 0.845, 0.0);
    if (b == 1u || b == 2u || b == 17u) {
        var o = p;
        var m = n;
        if (b == 2u) {
            // The head keeps upright, and looks about.
            o = yawed(p - neck0, k.look.x - k.turn);
            o = pitched(o, k.lean * 0.7 - k.look.y);
            m = pitched(yawed(n, k.look.x - k.turn), k.lean * 0.7 - k.look.y);
            o += neck0;
        }
        if (b == 17u) {
            // A cloak hangs from the shoulders and is left behind by who goes.
            let l = loose * loose;
            let back = 0.045 + 0.13 * k.moves;
            o.x -= l * (back + 0.030 * sin(clock * (1.3 + 3.2 * k.moves) - loose * 3.0 + seed * 30.0));
            o.z += l * 0.022 * sin(clock * (0.9 + 2.0 * k.moves) - loose * 2.0 + seed * 50.0);
            m = normalize(m + vec3<f32>(0.0, -0.25 * loose, 0.0));
        }
        // What hangs loose hangs down, however they bend.
        let lean = k.lean * select(1.0, 1.0 - 0.85 * smoothstep(0.1, 0.7, loose), b == 17u && k.lean > 0.0);
        let s = pitched(yawed(o - belt, k.turn), -lean);
        h.p = k.hips + s;
        h.n = pitched(yawed(m, k.turn), -lean);
        if (lean != k.lean) {
            // From where the shoulders are.
            let top = vec3<f32>(0.0, 0.300, 0.0);
            h.p += (pitched(top, -k.lean) - pitched(top, -lean));
        }
        return h;
    }
    if (b == 16u) {
        // What hangs from the belt goes with the knees.
        let rs = k.hips + vec3<f32>(0.0, -0.01, 0.042);
        let ls = k.hips + vec3<f32>(0.0, -0.01, -0.042);
        let rk = bent(rs, k.rf, 0.2275, 0.2275, vec3<f32>(1.0, 0.0, 0.12));
        let lk = bent(ls, k.lf, 0.2275, 0.2275, vec3<f32>(1.0, 0.0, -0.12));
        let low = clamp((0.500 - p.y) / 0.2375, 0.0, 2.0);
        let r = select(mix(rk, k.rf, low - 1.0), mix(rs, rk, low), low < 1.0);
        let l = select(mix(lk, k.lf, low - 1.0), mix(ls, lk, low), low < 1.0);
        let side = smoothstep(-0.06, 0.06, p.z);
        let mine = mix(l, r, side);
        let ahead = clamp(p.x / 0.045, -1.0, 1.0);
        let most = mix(min(l.x, r.x), max(l.x, r.x), ahead * 0.5 + 0.5);
        let w = smoothstep(0.0, 0.25, low);
        // Knees lift it as well.
        let sinks = mix(0.500 - p.y, k.hips.y - mine.y, 0.75 * w);
        h.p = vec3<f32>(k.hips.x + p.x + (mix(mine.x, most, 0.60) - k.hips.x) * w, k.hips.y - sinks, k.hips.z + p.z + (mine.z - k.hips.z - mix(-0.042, 0.042, side)) * w * 0.9);
        h.p.x += loose * 0.010 * sin(clock * 1.9 + p.z * 20.0 + seed * 20.0);
        h.n = n;
        return h;
    }
    let right = (b % 2u) == 1u;
    let s = select(-1.0, 1.0, right);
    if (b < 9u) {
        let hip = k.hips + vec3<f32>(0.0, -0.01, 0.042 * s);
        let foot = select(k.lf, k.rf, right);
        let knee = bent(hip, foot, 0.2275, 0.2275, vec3<f32>(1.0, 0.0, 0.12 * s));
        if (b < 5u) { return on_bone(p, n, vec3<f32>(0.0, 0.490, 0.042 * s), 0.2275, hip, knee); }
        if (b < 7u) { return on_bone(p, n, vec3<f32>(0.0, 0.2625, 0.042 * s), 0.2275, knee, foot); }
        let up = clamp((foot.y - 0.057) * 7.0, 0.0, 0.85) * select(0.0, 1.0, foot.y < 0.3);
        h.p = foot + pitched(p - vec3<f32>(0.0, 0.035, 0.042 * s), -up);
        h.n = pitched(n, -up);
        return h;
    }
    let shoulder = k.hips + pitched(yawed(vec3<f32>(0.0, 0.282, 0.106 * s * narrow), k.turn), -k.lean);
    let hand = select(k.lh, k.rh, right);
    if (b < 13u) {
        let elbow = bent(shoulder, hand, 0.155, 0.165, normalize(vec3<f32>(-0.75, -0.55, 0.45 * s)));
        if (b < 11u) { return on_bone(p, n, vec3<f32>(0.0, 0.782, 0.106 * s), 0.155, shoulder, elbow); }
        return on_bone(p, n, vec3<f32>(0.0, 0.627, 0.106 * s), 0.165, elbow, hand);
    }
    let up = vec3<f32>(0.0, 1.0, 0.0);
    let o = p - vec3<f32>(0.0, 0.462, select(-0.106, 0.106, b == 13u));
    if (b == 13u) {
        h.p = k.rh + swung(o, up, k.tool);
        h.n = swung(n, up, k.tool);
        return h;
    }
    if (b == 14u) {
        // The shield turns from the side to the front.
        h.p = k.lh + yawed(o, k.shield);
        h.n = yawed(n, k.shield);
        return h;
    }
    let bow = select(k.tool, up, kind == 8);
    h.p = k.lh + swung(o, up, bow);
    h.n = swung(n, up, bow);
    if (b == 18u && loose > 0.5 && kind == 8 && k.rh.x < k.lh.x - 0.10) { h.p = k.rh; }
    return h;
}

// The same for a horse and for a cart.
fn borne(b: u32, p: vec3<f32>, n: vec3<f32>, loose: f32, kind: i32, t: f32, seed: f32, clock: f32) -> Hung {
    var h: Hung;
    h.p = p;
    h.n = n;
    if (b == 32u) {
        let c = vec3<f32>(0.640, 0.190, 0.0);
        let a = -t * TAU * 0.62;
        h.p = c + pitched(p - c, a);
        h.n = pitched(n, a);
        return h;
    }
    if (kind == 11) { h.p.y += 0.006 * sin(t * 2.0 * TAU); return h; }
    let goes = select(1.0, 0.0, kind == 19 || kind == 13);
    let bob = 0.015 * goes * sin(t * 2.0 * TAU);
    if (b == 21u) {
        let c = vec3<f32>(0.300, 0.800, 0.0);
        let grazes = (1.0 - goes) * smoothstep(0.35, 0.8, sin(clock * 0.13 + seed * 60.0));
        let a = 0.06 * goes * sin(t * 2.0 * TAU + 1.1) + 0.03 * sin(clock * 0.8 + seed * 20.0) - 0.45 * grazes;
        h.p = c + pitched(p - c, a);
        h.n = pitched(n, a);
    }
    if (b == 22u) {
        let l = loose * loose;
        h.p.x -= l * 0.16 * goes;
        h.p.y += l * 0.06 * goes;
        h.p.z += l * (0.05 * sin(clock * 1.7 + seed * 30.0 - loose * 2.0) + 0.05 * goes * sin(t * TAU));
    }
    if (b >= 23u && b < 31u) {
        let i = (b - 23u) / 2u;
        let fore = i < 2u;
        let side = select(-1.0, 1.0, (i % 2u) == 0u);
        // The near fore goes with the off hind.
        let s = stride(t + select(0.0, 0.5, i == 1u || i == 2u), 0.62) * goes;
        let x = select(-0.300, 0.225, fore);
        let z = select(0.080, 0.078, fore) * side;
        let hip = vec3<f32>(x, 0.660 + bob, z);
        let hoof = vec3<f32>(x + s.x, s.y * 0.95, z);
        let one = select(0.300, 0.330, fore);
        let knee = bent(hip, hoof, one, 0.660 - one, vec3<f32>(select(-1.0, 1.0, fore), 0.0, 0.0));
        if ((b - 23u) % 2u == 0u) { return on_bone(p, n, vec3<f32>(x, 0.660, z), one, hip, knee); }
        return on_bone(p, n, vec3<f32>(x, 0.660 - one, z), 0.660 - one, knee, hoof);
    }
    h.p.y += bob;
    return h;
}

// Undyed or poorly dyed: wool, flax, walnut, moss, ochre, madder, woad, black sheep.
fn dye(i: i32) -> vec3<f32> {
    if (i == 1) { return vec3<f32>(0.70, 0.64, 0.52); }
    if (i == 2) { return vec3<f32>(0.46, 0.35, 0.25); }
    if (i == 3) { return vec3<f32>(0.58, 0.55, 0.50); }
    if (i == 4) { return vec3<f32>(0.37, 0.41, 0.27); }
    if (i == 5) { return vec3<f32>(0.66, 0.50, 0.26); }
    if (i == 6) { return vec3<f32>(0.52, 0.26, 0.20); }
    if (i == 7) { return vec3<f32>(0.33, 0.40, 0.47); }
    return vec3<f32>(0.27, 0.25, 0.25);
}
fn towns(tint: vec3<f32>) -> vec3<f32> {
    // Dyed by hand, and worn: no cloth is as bright as a banner.
    let grey = dot(tint, vec3<f32>(0.30, 0.55, 0.15));
    return mix(vec3<f32>(grey) * vec3<f32>(1.08, 1.0, 0.88), tint, 0.56) * 0.64 + 0.02;
}
fn chosen(which: f32, tint: vec3<f32>) -> vec3<f32> {
    let i = i32(which * 255.0 + 0.5);
    if (i == 0) { return towns(tint); }
    return dye(i) * 0.80;
}
fn dyed(what: u32, s: Person, seed: f32) -> vec3<f32> {
    if (what == 0u) { return vec3<f32>(1.0); }
    if (what == 1u) { return chosen(s.own.y, s.tint.rgb); }
    if (what == 2u) { return chosen(s.own.z, s.tint.rgb); }
    if (what == 3u) {
        let k = fract(seed * 13.7);
        if (k < 0.26) { return vec3<f32>(0.17, 0.13, 0.11); }
        if (k < 0.52) { return vec3<f32>(0.33, 0.21, 0.14); }
        if (k < 0.70) { return vec3<f32>(0.50, 0.34, 0.20); }
        if (k < 0.82) { return vec3<f32>(0.76, 0.60, 0.36); }
        if (k < 0.92) { return vec3<f32>(0.58, 0.27, 0.13); }
        return vec3<f32>(0.68, 0.67, 0.65);
    }
    if (what == 4u) {
        let k = fract(seed * 7.3);
        return mix(vec3<f32>(0.76, 0.57, 0.46), vec3<f32>(0.42, 0.27, 0.19), smoothstep(0.35, 1.0, k));
    }
    if (what == 5u) {
        let k = fract(seed * 5.1);
        return select(select(vec3<f32>(0.28, 0.28, 0.31), vec3<f32>(0.36, 0.38, 0.29), k > 0.75), vec3<f32>(0.42, 0.35, 0.28), k < 0.45);
    }
    if (what == 6u) { return mix(vec3<f32>(0.30, 0.20, 0.14), vec3<f32>(0.50, 0.34, 0.21), fract(seed * 3.9)); }
    if (what == 7u) {
        let k = fract(seed * 9.1);
        // Bright, blackened, or gone brown.
        return select(select(vec3<f32>(0.46, 0.47, 0.50), vec3<f32>(0.30, 0.31, 0.34), k > 0.50), vec3<f32>(0.42, 0.37, 0.32), k > 0.85);
    }
    if (what == 8u) { return towns(s.tint.rgb); }
    let k = fract(seed * 17.3);
    if (what == 9u) {
        if (k < 0.45) { return vec3<f32>(0.33, 0.20, 0.13); }
        if (k < 0.65) { return vec3<f32>(0.19, 0.14, 0.12); }
        if (k < 0.82) { return vec3<f32>(0.46, 0.29, 0.17); }
        return vec3<f32>(0.55, 0.54, 0.52);
    }
    if (k >= 0.82) { return vec3<f32>(0.42, 0.41, 0.41); }
    if (k >= 0.65) { return vec3<f32>(0.74, 0.58, 0.38); }
    return vec3<f32>(0.14, 0.11, 0.10);
}

@vertex
fn vs(s: Person, shape: Corner) -> Varying {
    var out: Varying;
    let kind = i32(s.how.w * 65535.0 + 0.5);
    let seed = s.how.z;
    let way = s.how.x * TAU;
    let t = s.how.y;
    let ahead = vec2<f32>(cos(way), sin(way));
    let piece = shape.b.w;
    if (piece != ALWAYS && ((s.wears >> piece) & 1u) == 0u) {
        out.position = vec4<f32>(0.0, 0.0, 2.0, 1.0);
        return out;
    }
    out.sun = over_ridge(s.own.x);
    let rides = kind == 9 || kind == 10 || kind == 19;
    if (shape.b.x == 255u) {
        // Their shadow: from under their feet away from the sun, as long as that is low.
        let c = vec2<f32>(shape.p.xz) / 16384.0;
        let low = clamp(0.62 / max(numbers.sun.w, 0.28), 0.30, 1.9);
        let lies = kind == 13;
        let long = select(select(low, low * 1.35, rides), 0.45, lies);
        let wide = select(select(0.135, 0.30, rides), 0.24, lies);
        // The sun is at (-0.877, 0.481) of the ground, y counted twice.
        let from_sun = vec2<f32>(0.877, -0.481);
        var o = from_sun * (c.x * (long + 0.30) * 0.5 + (long - 0.30) * 0.5) + vec2<f32>(-from_sun.y, from_sun.x) * c.y * wide;
        if (lies) { o = -ahead * (0.5 + c.x * 0.62) + vec2<f32>(-ahead.y, ahead.x) * c.y * 0.24; }
        let g = s.place.xy + o * vec2<f32>(1.0, 0.5) * s.place.w;
        let screen = on_screen(g) - vec2<f32>(0.0, s.place.z * door.zoom);
        out.position = door_place(screen);
        out.position.z = how_deep(g, s.place.z + 0.7);
        out.n = vec4<f32>(c, long, 0.0);
        out.at = vec4<f32>(screen, 20.0, s.tint.a);
        return out;
    }
    let rest = vec3<f32>(shape.p.xyz) / 16384.0;
    let loose = f32(shape.p.w) / 16384.0;
    var p = rest;
    let b = shape.b.x;
    let woman = ((s.wears >> 30u) & 1u) == 1u && b < 20u;
    let narrow = select(1.0, 0.90, woman);
    if (b < 2u || b == 16u) {
        // Some are broad, some thin; and a woman is made otherwise than a man.
        let wide = 0.90 + 0.28 * s.own.w;
        p = vec3<f32>(p.x * wide, p.y, p.z * mix(wide, 1.0, smoothstep(0.66, 0.78, p.y)));
        if (woman) {
            p.z *= 1.0 - 0.10 * smoothstep(0.62, 0.76, p.y) + 0.07 * (1.0 - smoothstep(0.50, 0.58, p.y));
            p.x *= 1.0 - 0.10 * smoothstep(0.54, 0.60, p.y) * (1.0 - smoothstep(0.62, 0.68, p.y));
            p.x += 0.014 * smoothstep(0.0, 0.04, p.x) * smoothstep(0.655, 0.715, p.y) * (1.0 - smoothstep(0.725, 0.79, p.y));
        }
    }
    var h: Hung;
    var g: Hung;
    let w = f32(shape.b.z) / 255.0;
    if (b >= 20u) {
        h = borne(b, p, shape.n.xyz, loose, kind, t, seed, door.time);
        if (w > 0.0) { g = borne(shape.b.y, p, shape.n.xyz, loose, kind, t, seed, door.time); }
    } else {
        let k = pose_of(kind, t, seed, door.time);
        h = hung(b, p, shape.n.xyz, loose, k, kind, seed, door.time, narrow);
        if (w > 0.0) { g = hung(shape.b.y, p, shape.n.xyz, loose, k, kind, seed, door.time, narrow); }
    }
    if (w > 0.0) { h.p = mix(h.p, g.p, w); h.n = mix(h.n, g.n, w); }
    if (kind == 13 && b < 20u) {
        // They fall on their back.
        let a = 1.50 * smoothstep(0.0, 0.8, t);
        h.p = pitched(h.p - vec3<f32>(0.0, 0.05, 0.0), a) + vec3<f32>(0.0, 0.05 + 0.115 * smoothstep(0.4, 0.9, t), 0.0);
        h.n = pitched(h.n, a);
    }
    // Their right hand is toward whoever looks when they go to the right.
    let q = ahead * h.p.x + vec2<f32>(-ahead.y, ahead.x) * h.p.z;
    let m = ahead * h.n.x + vec2<f32>(-ahead.y, ahead.x) * h.n.z;
    let on = s.place.xy + q * vec2<f32>(1.0, 0.5) * s.place.w;
    let high = s.place.z + h.p.y * s.place.w * 0.8660254;
    let screen = on_screen(on) - vec2<f32>(0.0, high * door.zoom);
    out.position = door_place(screen);
    out.position.z = how_deep(on, high);
    out.n = vec4<f32>(normalize(vec3<f32>((m.x + m.y) * 0.70710678, (m.y - m.x) * 0.70710678, h.n.y)), shape.n.w);
    out.c = lit(min(shape.c.rgb * 2.0 * dyed(shape.d.x, s, seed), vec3<f32>(1.0)));
    out.at = vec4<f32>(screen, f32(shape.d.y), s.tint.a);
    out.own = vec4<f32>(rest, seed);
    if (numbers.sheet.w > 0.5) { out.lamp = lamplight(s.place.xy + q * vec2<f32>(1.0, 0.5) * s.place.w); }
    return out;
}

fn speck(p: vec3<f32>) -> f32 {
    let q = fract(p * vec3<f32>(0.1031, 0.1030, 0.0973));
    let r = q + dot(q, q.yzx + 33.33);
    return fract((r.x + r.y) * r.z);
}
fn grain(p: vec3<f32>) -> f32 {
    let i = floor(p);
    let f = fract(p);
    let u = f * f * (3.0 - 2.0 * f);
    let a = mix(mix(speck(i), speck(i + vec3<f32>(1.0, 0.0, 0.0)), u.x), mix(speck(i + vec3<f32>(0.0, 1.0, 0.0)), speck(i + vec3<f32>(1.0, 1.0, 0.0)), u.x), u.y);
    let b = mix(mix(speck(i + vec3<f32>(0.0, 0.0, 1.0)), speck(i + vec3<f32>(1.0, 0.0, 1.0)), u.x), mix(speck(i + vec3<f32>(0.0, 1.0, 1.0)), speck(i + vec3<f32>(1.0, 1.0, 1.0)), u.x), u.y);
    return mix(a, b, u.z);
}

// How it is on something round when the eye comes near: what it is made of, and how much of it shines.
// ---- End of the folk.

// People and what they bear: the shadow triangles are their own draw, so nothing here is `discard`ed.
@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    let cover = min(v.at.w, 1.0) * door_cover(v.at.xy);
    let fine = length(fwidth(v.own.xyz));
    let what = i32(v.at.z + 0.5);
    // Without a sky it is shown as it was painted: none of the light and none of the grain is worked out.
    if (numbers.how.w < 0.5) { return vec4<f32>(v.c, 1.0) * cover; }
    let p = v.own.xyz;
    let near_ = 1.0 - smoothstep(0.004, 0.016, fine);
    let some = 1.0 - smoothstep(0.012, 0.05, fine);
    var own = v.c;
    var shine = 0.03;
    var n = normalize(v.n.xyz);
    if (what == 0) {
        own *= 0.92 + 0.16 * grain(p * 30.0);
        shine = 0.10;
        if (some > 0.0 && p.y > 0.86 && p.x > 0.02 && p.y < 1.0) {
            // A face, for whoever comes that near.
            let e = vec2<f32>((abs(p.z) - 0.0235) / 0.0105, (p.y - 0.942) / 0.0062);
            let r = dot(e, e);
            let i = vec2<f32>((abs(p.z) - 0.0235) / 0.0050, (p.y - 0.942) / 0.0062);
            let sharp_ = clamp(fine * 60.0, 0.12, 0.9);
            own = mix(own, vec3<f32>(0.55, 0.52, 0.47), (1.0 - smoothstep(1.0 - sharp_, 1.0 + sharp_, r)) * some);
            own = mix(own, vec3<f32>(0.018, 0.014, 0.012), (1.0 - smoothstep(1.0 - sharp_, 1.0 + sharp_, dot(i, i))) * some);
            // Under the brow, beside the nose and under the lip it is darker.
            own *= 1.0 - 0.42 * (1.0 - smoothstep(0.2, 1.0, length(vec2<f32>((abs(p.z) - 0.024) / 0.022, (p.y - 0.944) / 0.016)))) * some;
            let brow = (1.0 - smoothstep(0.5, 1.0, abs(p.y - 0.958 + abs(abs(p.z) - 0.022) * 0.20) / 0.0050)) * (1.0 - smoothstep(0.7, 1.0, abs(abs(p.z) - 0.024) / 0.016));
            own *= 1.0 - 0.72 * brow * some;
            let mouth = (1.0 - smoothstep(0.4, 1.0, abs(p.y - 0.8985) / 0.0036)) * (1.0 - smoothstep(0.7, 1.0, abs(p.z) / 0.019));
            own = mix(own, own * vec3<f32>(0.50, 0.30, 0.30), mouth * some);
            own *= mix(vec3<f32>(1.0), vec3<f32>(1.12, 0.88, 0.84), (1.0 - smoothstep(0.3, 1.0, length(vec2<f32>((abs(p.z) - 0.034) / 0.018, (p.y - 0.918) / 0.016)))) * some);
        }
    } else if (what == 1 || what == 8) {
        if (near_ > 0.0) {
            let weave = sin(p.y * 900.0) * sin((p.x + p.z) * 900.0);
            own *= 1.0 + 0.10 * weave * near_;
        }
        own *= 0.88 + 0.22 * grain(vec3<f32>(p.x * 26.0, p.y * 6.0, p.z * 26.0));
        // Worn and dirty toward the hem.
        own *= mix(0.72, 1.0, smoothstep(0.05, 0.42, p.y)) * (0.90 + 0.18 * grain(p * 70.0));
        if (what == 8 && some > 0.0) {
            // Quilted in long seams.
            let a = atan2(p.z, p.x) * 11.0;
            let seam = abs(sin(a));
            own *= mix(1.0, 0.52 + 0.55 * smoothstep(0.0, 0.42, seam), some);
        }
    } else if (what == 2) {
        own *= 0.58 + 0.72 * grain(p * 46.0);
        own *= 0.88 + 0.22 * grain(p * 190.0);
        shine = 0.22;
    } else if (what == 3) {
        own *= 0.70 + 0.42 * grain(p * 58.0);
        // Scratches, and rust in the corners.
        if (near_ > 0.0) { own *= 1.0 + 0.30 * (grain(vec3<f32>(p.x * 60.0, p.y * 420.0, p.z * 60.0)) - 0.5) * near_; }
        own = mix(own, own * vec3<f32>(0.80, 0.56, 0.38), smoothstep(0.60, 0.82, grain(p * 27.0 + v.own.w * 40.0)) * 0.55);
        shine = 1.0;
    } else if (what == 4) {
        // Rings, with dark between them.
        if (near_ > 0.0) {
            let q = vec2<f32>(atan2(p.z, p.x) * 0.10 + (p.x + p.z) * 0.15, p.y) * 250.0;
            let ring = abs(sin(q.y * 1.5)) * abs(sin(q.x * 1.1 + floor(q.y * 0.4775) * 1.5708));
            own *= mix(0.86, 0.42 + 1.05 * ring, near_);
        } else {
            own *= 0.86;
        }
        own *= 0.76 + 0.40 * grain(p * 40.0);
        shine = 0.55;
    } else if (what == 5) {
        own *= 0.60 + 0.72 * grain(vec3<f32>(p.x * 110.0, p.y * 16.0, p.z * 110.0));
        shine = 0.08;
    } else if (what == 6) {
        if (some > 0.0) {
            let lock = grain(vec3<f32>(p.x * 130.0, p.y * 24.0, p.z * 130.0)) * 0.65 + grain(vec3<f32>(p.x * 330.0, p.y * 40.0, p.z * 330.0)) * 0.35;
            own *= mix(1.0, 0.45 + 1.05 * lock, some);
        }
        shine = 0.20;
    } else if (what == 7) {
        if (near_ > 0.0) {
            let a = atan2(p.z, p.x);
            own *= 1.0 + 0.45 * sin(a * 60.0) * sin(length(p.xz) * 700.0 + p.y * 500.0) * near_;
        }
        own *= 0.76 + 0.42 * grain(p * 52.0);
    } else if (what == 9) {
        own *= 0.40 + 1.10 * grain(p * vec3<f32>(150.0, 60.0, 150.0));
    }
    // Cloth and hide give a little where the light falls on them.
    if (some > 0.0 && (what == 1 || what == 2 || what == 8)) {
        let q = vec3<f32>(p.x * 30.0, p.y * 11.0, p.z * 30.0);
        let g = grain(q);
        n = normalize(n + vec3<f32>(grain(q + vec3<f32>(0.6, 0.0, 0.0)) - g, grain(q + vec3<f32>(0.0, 0.0, 0.6)) - g, grain(q + vec3<f32>(0.0, 0.6, 0.0)) - g) * 0.45 * some);
    }
    let open = clamp(v.n.w, 0.0, 1.0);
    let sun = to_sun();
    let face = max(dot(n, sun) * 0.92 + 0.08, 0.0);
    let bright = numbers.sun.rgb * v.sun * face;
    let around = numbers.sky.rgb * (0.50 + 0.50 * n.z) * open * 1.15 + numbers.ground.rgb * (0.35 + 0.65 * (1.0 - n.z)) * (0.25 + 0.75 * open);
    let eye = to_eye();
    let away = 1.0 - max(dot(n, eye), 0.0);
    let edge = away * away * away;
    var light = own * (bright + around + v.lamp * (0.40 + 0.60 * open));
    let half_ = normalize(sun + eye);
    let gloss = pow(max(dot(n, half_), 0.0), mix(14.0, 60.0, min(shine, 1.0))) * shine;
    light += numbers.sun.rgb * v.sun * gloss * mix(vec3<f32>(0.35), own * 2.2 + 0.10, step(0.5, shine));
    if (shine > 0.5) {
        // Metal shows the sky above and the ground below.
        let back = reflect(-eye, n);
        light += own * mix(numbers.ground.rgb * 0.5, numbers.sky.rgb * 1.6 + numbers.sun.rgb * v.sun * 0.25, smoothstep(-0.25, 0.75, back.z)) * shine * 0.55;
        let nz = max(n.z * 0.4 + 0.6, 0.0);
        let nz2 = nz * nz;
        light += v.lamp * own * (nz2 * nz2) * 0.6 * shine;
    }
    light += (numbers.sun.rgb * v.sun * 0.06 + numbers.sky.rgb * 0.06) * edge * open;
    return vec4<f32>(as_seen(light), 1.0) * cover;
}
