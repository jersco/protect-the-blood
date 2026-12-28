// The people of a land, their horses and carts. One record is one of them; the shapes come from art/folk.py, with all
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
    @location(5) was: vec4<f32>,    // unorm8: what they did before and one more, how far in that, how much of it is gone; and how dark it is about them
}
struct Corner {
    @location(6) p: vec4<i32>,  // i16: heights over 16384: ahead, up, to the right; and how loose it hangs
    @location(7) n: vec4<f32>,  // snorm8, the last how open the sky is
    @location(8) c: vec4<f32>,  // unorm8, over 2
    @location(9) b: vec4<u32>,  // u8: the two bones it hangs on, how much on the second, and the piece it is of
    @location(10) d: vec4<u32>,  // u8: what dyes it, what it is made of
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


fn lamps_now() -> vec2<f32> { return numbers.sheet.zw; }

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

struct Pose { hips: vec3<f32>, knee: f32, lean: f32, turn: f32, rf: vec3<f32>, lf: vec3<f32>, rh: vec3<f32>, lh: vec3<f32>, tool: vec3<f32>, look: vec2<f32>, shield: f32, moves: f32 }

// The same for who runs: on the ground for less than half of it, and in the air between two steps.
fn bound(p: f32, long: f32) -> vec2<f32> {
    let t = fract(p);
    if (t < 0.44) { return vec2<f32>(long * (0.5 - t / 0.44), 0.040 * smoothstep(0.26, 0.44, t)); }
    let s = (t - 0.44) / 0.56;
    return vec2<f32>(long * (-0.5 + s * s * (3.0 - 2.0 * s)), 0.040 * (1.0 - s) + 0.170 * sin(s * 3.14159) * (1.25 - 0.65 * s));
}

fn dice(a: f32, b: f32) -> f32 { return fract(sin(a * 12.9898 + b * 78.233) * 43758.5453); }

// Nobody who has nothing to do stands like a post. Every few seconds, each in a time of their own, they put their weight
// on the other leg, look somewhere else, and now and then do something with their hands: `kind` says who may do what.
// `x` is which of these stretches of time it is, `y` how far through it they are.
fn while_of(seed: f32, clock: f32) -> vec2<f32> {
    let at = clock / (4.5 + 4.0 * fract(seed * 7.7)) + seed * 91.0;
    return vec2<f32>(floor(at), fract(at));
}
// How far they have turned about, in turns.
fn turned(kind: i32, seed: f32, clock: f32) -> f32 {
    let far = select(select(0.0, 0.016, kind == 15 || kind == 16), 0.10, kind == 12);
    if (far == 0.0) { return 0.0; }
    let w = while_of(seed, clock);
    return far * 2.0 * mix(dice(w.x, seed + 0.9) - 0.5, dice(w.x + 1.0, seed + 0.9) - 0.5, smoothstep(0.86, 1.0, w.y));
}
fn at_rest(from_: Pose, kind: i32, seed: f32, clock: f32) -> Pose {
    var p = from_;
    let at = while_of(seed, clock);
    let next = smoothstep(0.86, 1.0, at.y);
    let w = smoothstep(0.03, 0.16, at.y) * (1.0 - smoothstep(0.74, 0.88, at.y));
    let which = dice(at.x, seed);
    let on = mix(sign(dice(at.x, seed + 0.3) - 0.5), sign(dice(at.x + 1.0, seed + 0.3) - 0.5), next);
    let sees = mix(dice(at.x, seed + 0.7) - 0.5, dice(at.x + 1.0, seed + 0.7) - 0.5, next);
    // One leg bears them, the other is a little ahead with its knee slack.
    p.hips += vec3<f32>(0.0, -0.010 * abs(on), 0.024 * on);
    p.rf += vec3<f32>(0.040, 0.0, 0.012) * max(-on, 0.0);
    p.lf += vec3<f32>(0.040, 0.0, -0.012) * max(on, 0.0);
    // Two small steps as they turn about.
    let steps = select(0.0, 1.0, kind == 12) * step(0.86, at.y) * (at.y - 0.86) / 0.14;
    p.rf.y += 0.035 * max(sin(steps * TAU), 0.0);
    p.lf.y += 0.035 * max(-sin(steps * TAU), 0.0);
    p.look.x = sees * select(1.5, 1.1, kind != 12);
    p.turn += sees * 0.22;
    let quick = sin(clock * 13.0);
    if (kind == 12) {
        if (which < 0.10) {
            // Scratches their head.
            p.rh = mix(p.rh, vec3<f32>(0.010 + 0.012 * quick, 0.960, 0.070), w);
            p.look.y += 0.18 * w;
        } else if (which < 0.18) {
            // Stretches, as tall as they are.
            p.rh = mix(p.rh, vec3<f32>(-0.02, 1.120, 0.110), w);
            p.lh = mix(p.lh, vec3<f32>(-0.02, 1.120, -0.110), w);
            p.lean -= 0.12 * w;
            p.look.y -= 0.25 * w;
        } else if (which < 0.36) {
            // Folds their arms.
            p.rh = mix(p.rh, vec3<f32>(0.120, 0.665, -0.045), w);
            p.lh = mix(p.lh, vec3<f32>(0.105, 0.640, 0.045), w);
        } else if (which < 0.46) {
            // Rubs their hands and blows into them.
            let rub = 0.012 * quick * w;
            p.rh = mix(p.rh, vec3<f32>(0.120 + rub, 0.800, 0.012), w);
            p.lh = mix(p.lh, vec3<f32>(0.120 - rub, 0.800, -0.012), w);
            p.look.y += 0.20 * w;
        } else if (which < 0.62) {
            // Tells somebody something, and shows how large it was.
            let says = 0.5 + 0.5 * sin(clock * 2.6 + seed * 9.0);
            p.rh = mix(p.rh, vec3<f32>(0.150 + 0.050 * says, 0.660 + 0.110 * says, 0.110 + 0.060 * says), w);
            p.lh = mix(p.lh, vec3<f32>(0.140, 0.640 + 0.060 * (1.0 - says), -0.110), w);
        } else if (which < 0.70) {
            // Bends down to a shoe.
            p.hips += vec3<f32>(-0.06, -0.150, 0.0) * w;
            p.lean += 0.72 * w;
            p.rh = mix(p.rh, vec3<f32>(0.105 + 0.008 * quick, 0.130, -0.030), w);
            p.lh = mix(p.lh, vec3<f32>(0.105 - 0.008 * quick, 0.130, -0.075), w);
            p.lf = mix(p.lf, vec3<f32>(0.090, 0.057, -0.055), w);
        } else if (which < 0.79) {
            // Kicks a stone about.
            let kick = max(sin(clock * 3.4), 0.0) * w;
            p.rf += vec3<f32>(0.120 * kick - 0.03 * w, 0.045 * kick, 0.0);
            p.look.y += 0.30 * w;
        } else if (which < 0.90) {
            p.rh = mix(p.rh, vec3<f32>(0.035, 0.560, 0.105), w);
            p.lh = mix(p.lh, vec3<f32>(0.035, 0.560, -0.105), w);
        }
    } else if (kind == 15) {
        if (which < 0.20) {
            // Leans on what they bear.
            p.lean += 0.10 * w;
            p.rh = mix(p.rh, vec3<f32>(0.120, 0.760, 0.090), w);
            p.hips += vec3<f32>(-0.02, -0.008, 0.0) * w;
        } else if (which < 0.34) {
            // Knocks it on the ground.
            p.rh.y += 0.040 * abs(sin(clock * 5.0)) * w;
        } else if (which < 0.48) {
            // Stamps the cold out of their feet.
            p.rf.y += 0.055 * max(sin(clock * 6.0), 0.0) * w;
            p.lf.y += 0.055 * max(-sin(clock * 6.0), 0.0) * w;
        } else if (which < 0.62) {
            // Rolls their shoulders under the mail.
            p.turn += 0.22 * sin(clock * 2.2) * w;
            p.lean -= 0.05 * w;
        } else if (which < 0.72) {
            // Weighs it in the hand, the point ahead.
            p.tool = normalize(mix(p.tool, vec3<f32>(0.55, 0.85, 0.0), w));
            p.rh.x += 0.04 * w;
        }
    } else if (kind == 16) {
        if (which < 0.22) {
            // Tries the string.
            p.lh = mix(p.lh, vec3<f32>(0.170, 0.700, -0.060), w);
            p.rh = mix(p.rh, vec3<f32>(0.120 - 0.030 * max(quick, 0.0), 0.720, 0.020), w);
        } else if (which < 0.40) {
            // A hand over the eyes: is that somebody?
            p.rh = mix(p.rh, vec3<f32>(0.080, 0.985, 0.035), w);
            p.look.x *= 1.0 + 0.4 * w;
        } else if (which < 0.54) {
            // Counts the arrows at their back.
            p.rh = mix(p.rh, vec3<f32>(-0.050, 0.900, 0.080), w);
        } else if (which < 0.66) {
            p.rf.y += 0.050 * max(sin(clock * 6.0), 0.0) * w;
            p.lf.y += 0.050 * max(-sin(clock * 6.0), 0.0) * w;
        }
    }
    return p;
}

// A spell takes so many seconds, and is let go when so much of them is gone (spells.blood has both).
const SPELL: f32 = 2.4;
const LETS_GO: f32 = 0.42;
fn spell_at(seed: f32, clock: f32) -> f32 { return fract(clock / SPELL + seed); }
// How large what they hold in the left hand is.
fn gathered(craft: i32, casts: bool, seed: f32, clock: f32) -> f32 {
    if (!casts) { return 0.30 + 0.08 * sin(clock * 2.1 + seed * 30.0); }
    let c = spell_at(seed, clock);
    if (craft == 0) { return 1.1 + 0.25 * sin(c * 2.0 * TAU); }
    return 0.25 + 1.55 * smoothstep(0.02, LETS_GO - 0.04, c) * (1.0 - smoothstep(LETS_GO, LETS_GO + 0.05, c));
}
fn casting(from_: Pose, craft: i32, seed: f32, clock: f32) -> Pose {
    var p = from_;
    let c = spell_at(seed, clock);
    let draw = smoothstep(0.0, LETS_GO - 0.08, c) * (1.0 - smoothstep(LETS_GO - 0.05, LETS_GO + 0.03, c));
    let hit = smoothstep(LETS_GO - 0.04, LETS_GO + 0.04, c) * (1.0 - smoothstep(0.66, 0.96, c));
    let shiver = 0.004 * sin(clock * 31.0 + seed * 9.0);
    p.rf = vec3<f32>(-0.12, 0.057, 0.085);
    p.lf = vec3<f32>(0.13, 0.057, -0.070);
    p.look = vec2<f32>(0.0, 0.0);
    p.moves = 0.55 + 0.9 * hit;
    if (craft == 0) {
        // Both arms up, and the light goes out from them to those about.
        let w = 0.5 + 0.5 * sin(c * TAU);
        p.hips.y = 0.492 + 0.010 * w;
        p.lean = -0.08 - 0.05 * w;
        p.rh = vec3<f32>(0.100, 0.840 + 0.070 * w, 0.170);
        p.lh = vec3<f32>(0.150 - 0.02 * w, 0.900 + 0.080 * w, -0.190);
        p.tool = normalize(vec3<f32>(0.10, 1.0, 0.10));
        p.look.y = -0.30;
        p.rf = vec3<f32>(-0.050, 0.057, 0.070);
        p.lf = vec3<f32>(0.060, 0.057, -0.065);
        p.moves = 0.55;
    } else if (craft == 1) {
        // Drawn back behind the head, and hurled with the whole body after it.
        p.lean = 0.04 - 0.22 * draw + 0.34 * hit;
        p.turn = -0.55 * draw + 0.65 * hit;
        p.hips = vec3<f32>(-0.05 * draw + 0.10 * hit, 0.480 - 0.040 * hit, 0.0);
        p.lf.x += 0.08 * hit;
        p.rh = vec3<f32>(0.080 - 0.150 * draw + 0.260 * hit, 0.700 + 0.200 * draw + 0.040 * hit, 0.170);
        p.lh = mix(vec3<f32>(0.120, 0.720, -0.090), vec3<f32>(0.040, 0.860 + shiver, -0.200), draw);
        p.lh = mix(p.lh, vec3<f32>(0.330, 0.800, -0.060), hit);
        p.tool = normalize(vec3<f32>(0.15 - 0.55 * draw + 1.15 * hit, 1.0 - 0.45 * hit, 0.05));
    } else if (craft == 2) {
        // Feet apart, bent into it, the staff planted before them and a hand held against what comes.
        p.lean = 0.16 + shiver + 0.06 * hit;
        p.hips = vec3<f32>(0.02, 0.452, 0.0);
        p.rf = vec3<f32>(-0.170, 0.057, 0.090);
        p.lf = vec3<f32>(0.170, 0.057, -0.080);
        p.rh = vec3<f32>(0.200, 0.690 + shiver, 0.080);
        p.lh = vec3<f32>(0.290 + 0.040 * hit, 0.780 + shiver, -0.090);
        p.tool = normalize(vec3<f32>(0.10 + 0.06 * hit, 1.0, 0.0));
    } else {
        // A hand down to the graves, and up with what was in them.
        let down = smoothstep(0.0, 0.24, c) * (1.0 - smoothstep(0.30, 0.52, c));
        let up = smoothstep(0.30, 0.52, c) * (1.0 - smoothstep(0.74, 1.0, c));
        p.lean = 0.10 + 0.50 * down - 0.20 * up;
        p.hips = vec3<f32>(-0.04 * down, 0.480 - 0.095 * down + 0.014 * up, 0.0);
        p.rh = vec3<f32>(0.080, 0.660 + 0.150 * up, 0.210);
        p.lh = mix(vec3<f32>(0.160, 0.620, -0.130), vec3<f32>(0.240, 0.260, -0.090), down);
        p.lh = mix(p.lh, vec3<f32>(0.190, 1.040 + shiver, -0.160), up);
        p.tool = normalize(vec3<f32>(0.12 * up, 1.0, 0.16));
        p.look.y = 0.25 * down - 0.35 * up;
    }
    return p;
}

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
    p.knee = 0.0;
    let loaded = kind == 1 || kind == 2;
    if (kind == 0 || loaded || kind == 5 || kind == 7 || kind == 11) {
        let long = select(0.51, 0.43, loaded);
        let r = stride(t, long);
        let l = stride(t + 0.5, long);
        p.rf = vec3<f32>(r.x, 0.057 + r.y, 0.040);
        p.lf = vec3<f32>(l.x, 0.057 + l.y, -0.040);
        p.hips = vec3<f32>(0.0, 0.480 + 0.013 * cos(t * 2.0 * TAU + 0.6), 0.010 * sin(t * TAU));
        p.lean = 0.07;
        // The arms go against the legs, and the shoulders with them.
        let s = cos((t - 0.05) * TAU);
        p.turn = 0.16 * s;
        p.rh = vec3<f32>(0.030 - 0.145 * s, 0.505 + 0.040 * abs(s), 0.140);
        p.lh = vec3<f32>(0.030 + 0.145 * s, 0.505 + 0.040 * abs(s), -0.140);
        p.look = vec2<f32>(0.25 * sin(clock * 0.37 + seed * 90.0), 0.0);
        p.moves = 1.0;
    }
    if (kind >= 21 && kind <= 23) {
        // At a run, as those go who are sent somewhere: the elbows bent, and off the ground between two steps.
        let r = bound(t, 0.47);
        let l = bound(t + 0.5, 0.47);
        p.rf = vec3<f32>(r.x - 0.02, 0.057 + r.y, 0.036);
        p.lf = vec3<f32>(l.x - 0.02, 0.057 + l.y, -0.036);
        p.hips = vec3<f32>(0.0, 0.482 - 0.026 * cos((t - 0.22) * 2.0 * TAU), 0.008 * sin(t * TAU));
        p.lean = 0.17;
        let s = cos((t - 0.05) * TAU);
        p.turn = 0.20 * s;
        p.rh = vec3<f32>(0.075 - 0.150 * s, 0.640 - 0.050 * s, 0.130);
        p.lh = vec3<f32>(0.075 + 0.150 * s, 0.640 + 0.050 * s, -0.130);
        p.look = vec2<f32>(0.15 * sin(clock * 0.37 + seed * 90.0), 0.0);
        p.moves = 1.4;
        if (kind == 22) { p.rh = vec3<f32>(0.090 - 0.050 * s, 0.610, 0.150); p.lh = vec3<f32>(0.120 + 0.020 * s, 0.650, -0.135); p.tool = normalize(vec3<f32>(0.62, 0.78 + 0.05 * s, 0.03)); p.turn *= 0.5; p.shield = 0.7; }
        if (kind == 23) { p.lh = vec3<f32>(0.120 + 0.050 * s, 0.600, -0.150); p.tool = normalize(vec3<f32>(0.70, 0.72, 0.0)); }
    }
    if (kind == 24) {
        // On the ground by a fire, the knees up, and now and then the hands held out to it.
        let warms = smoothstep(0.1, 0.6, sin(clock * 0.33 + seed * 60.0));
        p.hips = vec3<f32>(-0.09, 0.105 + 0.003 * breath, 0.0);
        p.knee = 2.4;
        p.lean = 0.16 + 0.10 * sin(clock * 0.17 + seed * 40.0);
        p.rf = vec3<f32>(0.215, 0.040, 0.070);
        p.lf = vec3<f32>(0.235, 0.040, -0.060);
        p.rh = mix(vec3<f32>(0.150, 0.300, 0.075), vec3<f32>(0.260 + 0.01 * breath, 0.400, 0.060), warms);
        p.lh = mix(vec3<f32>(0.150, 0.290, -0.065), vec3<f32>(0.260, 0.395 + 0.01 * breath, -0.055), warms);
        p.look = vec2<f32>(1.3 * sin(clock * 0.21 + seed * 90.0) * smoothstep(0.2, 0.7, sin(clock * 0.37 + seed * 33.0)), 0.10 * warms);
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
        // At ease, a hand on the hip or both before the belt.
        if (seed < 0.3) { p.rh = vec3<f32>(0.035, 0.560, 0.105); }
        else if (seed < 0.55) { p.rh = vec3<f32>(0.115, 0.590, 0.020); p.lh = vec3<f32>(0.110, 0.575, -0.020); }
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
    if (kind == 12 || kind == 15 || kind == 16) { p = at_rest(p, kind, seed, clock); }
    if (kind >= 40 && kind < 44) { p = casting(p, kind - 40, seed, clock); }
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

// How those in armour bear and use their arms: 0 a pike, 1 a crossbow, 2 a sword and a shield, 3 the same on a horse.
// `act`: 0 they go, 1 they stand, 2 they fight, 3 they run. The legs are those of `pose_of`.
fn in_harness(from_: Pose, arms: i32, act: i32, t: f32, seed: f32, clock: f32) -> Pose {
    var p = from_;
    let s = cos((t - 0.05) * TAU);
    let breath = sin(clock * 1.5 + seed * 40.0);
    if (arms == 0) {
        if (act == 0) {
            p.tool = normalize(vec3<f32>(-0.16, 1.0, 0.05));
            p.rh = vec3<f32>(0.115 - 0.020 * s, 0.610, 0.120);
            p.lh = vec3<f32>(0.030 + 0.145 * s, 0.505 + 0.040 * abs(s), -0.145);
        } else if (act == 1) {
            p.tool = normalize(mix(p.tool, vec3<f32>(0.03, 1.0, 0.02), 0.6));
        } else if (act == 3) {
            p.tool = normalize(vec3<f32>(0.90, 0.50 + 0.03 * s, 0.0));
            p.rh = vec3<f32>(-0.010, 0.600, 0.150);
            p.lh = vec3<f32>(0.215, 0.720, 0.040);
            p.turn = 0.10;
        } else {
            // Levelled in both hands, and thrust in one row with the others.
            let draw = smoothstep(0.0, 0.40, t) * (1.0 - smoothstep(0.44, 0.54, t));
            let hit = smoothstep(0.46, 0.56, t) * (1.0 - smoothstep(0.68, 1.0, t));
            p.lean = 0.16 + 0.16 * hit - 0.05 * draw;
            p.turn = -0.30 - 0.12 * draw + 0.30 * hit;
            p.tool = normalize(vec3<f32>(1.0, 0.07 - 0.07 * hit, -0.02));
            let push = 0.15 * hit - 0.09 * draw;
            p.rh = vec3<f32>(-0.050 + push, 0.640, 0.120);
            p.lh = vec3<f32>(0.200 + push, 0.665, 0.070);
            p.rf = vec3<f32>(-0.19, 0.057, 0.085);
            p.lf = vec3<f32>(0.17 + 0.05 * hit, 0.057, -0.060);
        }
        return p;
    }
    if (arms == 1) {
        if (act != 2) {
            // Across the chest, the bow up and to the left.
            p.tool = normalize(vec3<f32>(0.42, 0.62 + 0.03 * s * f32(act != 1), -0.62));
            p.rh = vec3<f32>(0.085, 0.585 + 0.006 * breath, 0.095);
            p.lh = p.rh + p.tool * 0.200 + vec3<f32>(0.0, -0.020, -0.010);
            p.turn *= 0.4;
            return p;
        }
        // The foot in the stirrup and the string drawn with the whole back; up, aimed, loosed, and down again.
        let down = 1.0 - smoothstep(0.36, 0.50, t) + smoothstep(0.88, 1.0, t);
        let pull = smoothstep(0.10, 0.32, t) * (1.0 - smoothstep(0.36, 0.44, t));
        let kick = smoothstep(0.665, 0.69, t) * (1.0 - smoothstep(0.69, 0.84, t));
        p.lean = mix(-0.02 - 0.07 * kick, 0.62 - 0.44 * pull, down);
        p.turn = mix(-0.45, 0.0, down);
        p.hips = vec3<f32>(-0.05 * down, mix(0.485, 0.440 + 0.040 * pull, down), 0.0);
        p.rf = vec3<f32>(mix(-0.12, 0.090, down), 0.057, mix(0.080, 0.035, down));
        p.lf = vec3<f32>(mix(0.13, -0.060, down), 0.057, -0.065);
        p.tool = normalize(mix(vec3<f32>(1.0, 0.03 + 0.12 * kick, -0.03), vec3<f32>(0.18, -1.0, 0.02), down));
        p.rh = mix(vec3<f32>(0.120 - 0.035 * kick, 0.815 + 0.020 * kick, 0.075), vec3<f32>(0.100, 0.365 + 0.02 * pull, 0.050), down);
        p.lh = mix(vec3<f32>(0.300 - 0.035 * kick, 0.795 + 0.030 * kick, 0.045), vec3<f32>(0.130, 0.255 + 0.150 * pull, -0.045), down);
        p.look = vec2<f32>(0.30 * (1.0 - down), 0.25 * down);
        return p;
    }
    let up = select(0.0, p.hips.y - 0.480, arms == 3);
    if (arms == 2) {
        if (act == 0) {
            // The blade over the shoulder.
            p.tool = normalize(vec3<f32>(-0.62, 0.74, 0.16));
            p.rh = vec3<f32>(0.105 - 0.030 * s, 0.655, 0.125);
        } else if (act == 1) {
            // The point on the ground before them; now and then they lift it and look along the edge.
            let w = while_of(seed, clock);
            let lifts = step(dice(w.x, seed), 0.22) * smoothstep(0.04, 0.16, w.y) * (1.0 - smoothstep(0.72, 0.86, w.y));
            p.tool = normalize(mix(vec3<f32>(0.10, -1.0, -0.02), vec3<f32>(0.40, 0.92, -0.30), smoothstep(0.0, 1.0, lifts)));
            p.rh = mix(vec3<f32>(0.120, 0.560 + 0.003 * breath, 0.095), vec3<f32>(0.160, 0.700, 0.070), lifts);
            p.lh = vec3<f32>(0.080, 0.575 + 0.004 * breath, -0.150);
            p.shield = 0.45;
        } else if (act == 3) {
            p.tool = normalize(vec3<f32>(-0.35, 0.55 + 0.10 * s, 0.70));
            p.rh = vec3<f32>(0.020 - 0.070 * s, 0.690, 0.165);
            p.lh = vec3<f32>(0.160, 0.690, -0.100);
            p.shield = 1.15;
        }
    } else if (act != 2) {
        p.tool = normalize(select(vec3<f32>(-0.40, 0.90, 0.16), vec3<f32>(0.10, 1.0, 0.06), act == 1));
        p.lh = vec3<f32>(0.120, 0.560 + up, -0.175);
        p.shield = 0.30;
    }
    if (act != 2) { return p; }
    // Three cuts one after the other, each fighter beginning with another: down from behind the head, back across from
    // the left, and round from the right with the whole body.
    let q = t * 3.0 + floor(seed * 3.0);
    let nth = i32(floor(q)) % 3;
    let c = fract(q);
    let raise = smoothstep(0.0, 0.40, c);
    let hit = smoothstep(0.42, 0.58, c);
    let rest = smoothstep(0.78, 1.0, c);
    var back = vec3<f32>(-0.55, 0.80, 0.10);
    var end = vec3<f32>(0.85, -0.45, -0.15);
    var high = vec3<f32>(0.020, 0.930, 0.120);
    var low = vec3<f32>(0.250, 0.600, 0.040);
    var mid = vec3<f32>(0.55, 0.75, 0.0);
    var spin = 0.35;
    if (nth == 1) { back = vec3<f32>(-0.10, 0.35, -0.95); end = vec3<f32>(0.35, 0.10, 0.95); high = vec3<f32>(0.150, 0.760, -0.080); low = vec3<f32>(0.190, 0.700, 0.200); mid = vec3<f32>(1.0, 0.25, 0.0); spin = -0.45; }
    if (nth == 2) { back = vec3<f32>(-0.75, 0.30, 0.65); end = vec3<f32>(0.30, -0.10, -0.95); high = vec3<f32>(-0.040, 0.760, 0.200); low = vec3<f32>(0.230, 0.650, -0.030); mid = vec3<f32>(1.0, 0.05, 0.25); spin = 0.60; }
    let guard_ = vec3<f32>(0.35, 0.90, 0.15);
    let from0 = normalize(mix(guard_, back, raise));
    let cut = mix(mix(from0, mid, min(hit * 2.0, 1.0)), end, max(hit * 2.0 - 1.0, 0.0));
    p.tool = normalize(mix(cut, guard_, rest));
    let hand = mix(mix(vec3<f32>(0.140, 0.700, 0.120), high, raise), low, hit);
    p.rh = mix(hand, vec3<f32>(0.140, 0.700, 0.120), rest) + vec3<f32>(0.0, up, 0.0);
    let w = hit * (1.0 - rest);
    p.turn = spin * (w * 1.1 - 0.6 * raise * (1.0 - hit));
    p.lean = 0.08 + 0.20 * w - 0.10 * raise * (1.0 - hit);
    p.shield = 1.15;
    p.lh = mix(vec3<f32>(0.185, 0.690, -0.080), vec3<f32>(0.080, 0.640, -0.160), w) + vec3<f32>(0.0, up, 0.0);
    if (arms == 2) {
        p.hips = vec3<f32>(0.05 * w - 0.02 * raise, 0.478 - 0.022 * w, 0.0);
        p.rf = vec3<f32>(-0.14 + 0.03 * w, 0.057, 0.090);
        p.lf = vec3<f32>(0.14 + 0.05 * w, 0.057, -0.070);
    } else {
        // Leaning out of the saddle after it.
        p.rh += vec3<f32>(0.040, -0.110 * w, 0.050);
        p.moves = 1.0;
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
        let rk = bent(rs, k.rf, 0.2275, 0.2275, vec3<f32>(1.0, k.knee, 0.12));
        let lk = bent(ls, k.lf, 0.2275, 0.2275, vec3<f32>(1.0, k.knee, -0.12));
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
        let knee = bent(hip, foot, 0.2275, 0.2275, vec3<f32>(1.0, k.knee, 0.12 * s));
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
    // What sorcerers wear: bone white and flax, dried blood and soot, night blue and slate, mould and pitch.
    if (i == 9) { return vec3<f32>(0.92, 0.87, 0.76); }
    if (i == 10) { return vec3<f32>(0.72, 0.62, 0.46); }
    if (i == 11) { return vec3<f32>(0.34, 0.10, 0.08); }
    if (i == 12) { return vec3<f32>(0.17, 0.12, 0.12); }
    if (i == 13) { return vec3<f32>(0.24, 0.29, 0.42); }
    if (i == 14) { return vec3<f32>(0.15, 0.18, 0.27); }
    if (i == 15) { return vec3<f32>(0.19, 0.22, 0.17); }
    if (i == 16) { return vec3<f32>(0.10, 0.115, 0.10); }
    return vec3<f32>(0.27, 0.25, 0.25);
}
// The light of each craft: a candle's, a pyre's, a storm's, and that of a bog.
fn crafts(which: i32) -> vec3<f32> {
    if (which == 0) { return vec3<f32>(1.0, 0.66, 0.22); }
    if (which == 1) { return vec3<f32>(1.0, 0.16, 0.012); }
    if (which == 2) { return vec3<f32>(0.10, 0.36, 1.0); }
    return vec3<f32>(0.12, 1.0, 0.20);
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

// Nobody fights on one spot. Every few seconds, each in a time of their own, they step in, give ground or go to a side:
// `at` is how far they are from their place, ahead and to their right, in their own height, and a foot stays where it
// was put until its turn comes. Riders come on and draw back.
struct Press { at: vec2<f32>, rf: vec3<f32>, lf: vec3<f32>, turn: f32 }
fn place_of(seed: f32, i: f32) -> vec3<f32> {
    return vec3<f32>(-0.16 + 0.44 * dice(seed * 71.0, i), (dice(seed * 37.0 + 5.0, i) - 0.5) * 0.30, (dice(seed * 19.0 + 9.0, i) - 0.5) * 0.10);
}
fn pressing(kind: i32, seed: f32, clock: f32) -> Press {
    var o: Press;
    let every = 1.7 + 1.1 * fract(seed * 23.0);
    let u = clock / every + seed * 17.0;
    let i = floor(u);
    let a = place_of(seed, i - 1.0);
    let b = place_of(seed, i);
    if (kind == 10) {
        let k = smoothstep(0.0, 0.75, fract(u));
        o.at = mix(a.xy, b.xy, k) * vec2<f32>(1.7, 1.0);
        o.turn = mix(a.z, b.z, k) * 0.5;
        return o;
    }
    let since = fract(u) * every;
    let k = smoothstep(0.02, 0.62, since);
    let r = smoothstep(0.0, 0.32, since);
    let l = smoothstep(0.30, 0.64, since);
    let far = b.xy - a.xy;
    let high = 0.10 * min(length(far) * 4.0, 1.0);
    o.at = a.xy + far * k;
    o.turn = mix(a.z, b.z, k);
    o.rf = vec3<f32>(far.x * (r - k), high * r * (1.0 - r) * 4.0 * 0.5, far.y * (r - k));
    o.lf = vec3<f32>(far.x * (l - k), high * l * (1.0 - l) * 4.0 * 0.5, far.y * (l - k));
    return o;
}

@vertex
fn vs(s: Person, shape: Corner) -> Varying {
    var out: Varying;
    let told = i32(s.how.w * 65535.0 + 0.5);
    let seed = s.how.z;
    let doing = told_of(told);
    let craft = doing.craft;
    let dead = doing.dead;
    let arms = doing.arms;
    let act = doing.act;
    let kind = doing.kind;
    // Who fights hand to hand moves about their place.
    let fights = (kind == 6 && arms != 1) || kind == 10;
    var press: Press;
    if (fights) { press = pressing(kind, seed, door.time); }
    let way = (s.how.x + press.turn + turned(select(kind, 12, kind == 72), seed, door.time)) * TAU;
    let t = s.how.y;
    let ahead = vec2<f32>(cos(way), sin(way));
    let moved = (ahead * press.at.x + vec2<f32>(-ahead.y, ahead.x) * press.at.y) * vec2<f32>(1.0, 0.5) * s.place.w;
    let piece = shape.b.w;
    if ((piece != ALWAYS && ((s.wears >> piece) & 1u) == 0u) || beside(on_screen(s.place.xy) - vec2<f32>(0.0, s.place.z * door.zoom), 5.0 * s.place.w)) {
        out.position = vec4<f32>(0.0, 0.0, 2.0, 1.0);
        return out;
    }
    out.sun = over_ridge(s.own.x);
    let rides = kind == 9 || kind == 10 || kind == 19;
    if (shape.b.x == 255u) {
        // Their shadow: from under their feet away from the sun, as long as that is low.
        let c = vec2<f32>(shape.p.xz) / 16384.0;
        let low = clamp(0.62 / max(numbers.sun.w, 0.28), 0.30, 1.9);
        let lies = kind == 13 || kind == 68;
        let long = select(select(low, low * 1.35, rides), 0.45, lies);
        let wide = select(select(0.135, 0.30, rides), 0.24, lies);
        // The sun is at (-0.877, 0.481) of the ground, y counted twice.
        let from_sun = vec2<f32>(0.877, -0.481);
        var o = from_sun * (c.x * (long + 0.30) * 0.5 + (long - 0.30) * 0.5) + vec2<f32>(-from_sun.y, from_sun.x) * c.y * wide;
        if (lies) { o = -ahead * (0.5 + c.x * 0.62) + vec2<f32>(-ahead.y, ahead.x) * c.y * 0.24; }
        let g = s.place.xy + moved + o * vec2<f32>(1.0, 0.5) * s.place.w;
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
    if (craft >= 0) {
        // What they gather in the left hand swells until it is let go; the fire on a staff is never still.
        if (piece == 15u) { let c = vec3<f32>(0.030, 0.432, -0.106); p = c + (p - c) * gathered(craft, kind >= 40, seed, door.time); }
        if (shape.d.y == 10u) { p.x += 0.010 * loose * sin(door.time * 11.0 + p.y * 34.0 + seed * 40.0); p.z += 0.010 * loose * sin(door.time * 8.3 + p.y * 27.0 + seed * 70.0); }
    }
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
        var k = pose_told(doing, t, seed, door.time);
        let before_ = i32(s.was.x * 255.0 + 0.5) - 1;
        if (before_ >= 0 && s.was.z < 0.999) { k = between(pose_told(told_of(before_), s.was.y, seed, door.time), k, s.was.z); }
        if (fights && !rides) { k.rf += press.rf; k.lf += press.lf; }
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
    if (kind == 68 && b < 20u) {
        h.p = pitched(h.p - vec3<f32>(0.0, 0.05, 0.0), 1.5708) + vec3<f32>(0.0, 0.055, 0.0);
        h.n = pitched(h.n, 1.5708);
    }
    // Their right hand is toward whoever looks when they go to the right.
    let q = ahead * h.p.x + vec2<f32>(-ahead.y, ahead.x) * h.p.z;
    let m = ahead * h.n.x + vec2<f32>(-ahead.y, ahead.x) * h.n.z;
    let on = s.place.xy + moved + q * vec2<f32>(1.0, 0.5) * s.place.w;
    let high = s.place.z + h.p.y * s.place.w * 0.8660254;
    let screen = on_screen(on) - vec2<f32>(0.0, high * door.zoom);
    out.position = door_place(screen);
    out.position.z = how_deep(on, high);
    out.n = vec4<f32>(normalize(vec3<f32>((m.x + m.y) * 0.70710678, (m.y - m.x) * 0.70710678, h.n.y)), shape.n.w);
    out.c = lit(min(shape.c.rgb * 2.0 * dyed(shape.d.x, s, seed), vec3<f32>(1.0)));
    if (shape.d.x == 11u) { out.c = crafts(craft) * (0.85 + 0.15 * sin(door.time * 7.0 + seed * 50.0)) * select(1.0, 1.6, kind >= 40); }
    if (dead) { out.c = mix(vec3<f32>(dot(out.c, vec3<f32>(0.3, 0.55, 0.15))), out.c, 0.25) * vec3<f32>(0.50, 0.86, 0.58) + vec3<f32>(0.004, 0.020, 0.008); }
    out.c *= 1.0 - s.was.w;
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
