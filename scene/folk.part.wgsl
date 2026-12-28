// The people of a land, their horses and carts. One record is one of them; the shapes come from art/folk.py, with all
// that anybody may have on, and `wears` says which pieces of it this one has. How they stand and go follows from what
// they do and how far they are in it: that is worked out once for each of them (pose.blood, doing.blood) and comes with
// their record, and here their shape is hung on it, by the rules of art/moves/rig.js. It needs a depth buffer.

struct Numbers {
    sun: vec4<f32>,
    sky: vec4<f32>,
    ground: vec4<f32>,
    haze: vec4<f32>,
    how: vec4<f32>,
    mood: vec4<f32>,  // how the hour is felt (`life.Sky.mood`)
    sheet: vec4<f32>,  // how many stuffs come after the last, spare, how dark it is 0 to 1, how many lamps
    lamps: array<vec4<f32>, 40>,  // where, how far they reach, how strong
    stands: array<vec4<f32>, 24>,  // what lamplight does not go through
    hides: array<vec4<f32>, 10>,  // for each lamp which of them are about it
    carried: array<vec4<f32>, 8>,  // of the first lamps, how they go in a second, from when and for how long
    grid: vec4<f32>,  // the patches of land that `near` is for: where the first begins, and how many there are to a point
    near: array<vec4<f32>, 144>,  // for each of 12 by 12 patches the lamps that reach it, four to a number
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
    @location(5) was: vec4<f32>,    // unorm8: what is gone from them, or from 128 on what alone is left (limp.blood); how much blood is on them; spare; how dark it is about them
    @location(6) p0: vec4<u32>,     // how they hold themselves, two numbers in each word (`pose_in`)
    @location(7) p1: vec4<u32>,
    @location(8) p2: vec4<u32>,
    @location(9) p3: vec4<u32>,
    @location(15) flows: u32,       // how far the hem of a cloak is from where it would hang: ahead, and to the right
}
struct Corner {
    @location(10) p: vec4<i32>,  // i16: heights over 16384: ahead, up, to the right; and how loose it hangs
    @location(11) n: vec4<f32>,  // snorm8, the last how open the sky is
    @location(12) c: vec4<f32>,  // unorm8, over 2
    @location(13) b: vec4<u32>,  // u8: the two bones it hangs on, how much on the second, and the piece it is of
    @location(14) d: vec4<u32>,  // u8: what dyes it, what it is made of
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

struct Pose { hips: vec3<f32>, knee: f32, lean: f32, turn: f32, side: f32, yaw: f32, rf: vec3<f32>, rheel: f32, lf: vec3<f32>, lheel: f32, rh: vec3<f32>, relbow: f32, lh: vec3<f32>, lelbow: f32, tool: vec3<f32>, shield: f32, eyes: f32, nod: f32, moves: f32, tip: f32, hem: vec2<f32> }
fn pose_in(s: Person) -> Pose {
    let a = vec4<f32>(unpack2x16snorm(s.p0.x), unpack2x16snorm(s.p0.y)) * 4.0;
    let b = vec4<f32>(unpack2x16snorm(s.p0.z), unpack2x16snorm(s.p0.w)) * 4.0;
    let c = vec4<f32>(unpack2x16snorm(s.p1.x), unpack2x16snorm(s.p1.y)) * 4.0;
    let d = vec4<f32>(unpack2x16snorm(s.p1.z), unpack2x16snorm(s.p1.w)) * 4.0;
    let e = vec4<f32>(unpack2x16snorm(s.p2.x), unpack2x16snorm(s.p2.y)) * 4.0;
    let f = vec4<f32>(unpack2x16snorm(s.p2.z), unpack2x16snorm(s.p2.w)) * 4.0;
    let g = vec4<f32>(unpack2x16snorm(s.p3.x), unpack2x16snorm(s.p3.y)) * 4.0;
    let h = vec4<f32>(unpack2x16snorm(s.p3.z), unpack2x16snorm(s.p3.w)) * 4.0;
    return Pose(a.xyz, a.w, b.x, b.y, b.z, b.w, c.xyz, c.w, d.xyz, d.w, e.xyz, e.w, f.xyz, f.w, normalize(g.xyz + vec3<f32>(0.0, 0.0001, 0.0)), g.w, h.x, h.y, h.z, h.w, unpack2x16snorm(s.flows));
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
// `v` as the shortest turn from `a` to `b` takes it.
fn swung(v: vec3<f32>, a: vec3<f32>, b: vec3<f32>) -> vec3<f32> {
    let c = max(dot(a, b), -0.985);
    let w = cross(a, b);
    return v * c + cross(w, v) + w * (dot(w, v) / (1.0 + c));
}
fn yawed(v: vec3<f32>, a: f32) -> vec3<f32> { return vec3<f32>(v.x * cos(a) - v.z * sin(a), v.y, v.z * cos(a) + v.x * sin(a)); }
fn pitched(v: vec3<f32>, a: f32) -> vec3<f32> { return vec3<f32>(v.x * cos(a) - v.y * sin(a), v.y * cos(a) + v.x * sin(a), v.z); }

fn rolled(v: vec3<f32>, a: f32) -> vec3<f32> { return vec3<f32>(v.x, v.y * cos(a) - v.z * sin(a), v.z * cos(a) + v.y * sin(a)); }
// What goes with the hips, and what goes with the chest.
// Whoever has fallen has hips that roll with the chest.
fn limp(k: Pose) -> f32 { return step(k.moves, -0.5); }
fn hips_way(k: Pose, o: vec3<f32>) -> vec3<f32> { return pitched(yawed(rolled(o, k.side * limp(k)), k.yaw), -k.tip); }
fn chest_way(k: Pose, o: vec3<f32>) -> vec3<f32> { return pitched(yawed(rolled(o, k.side), k.turn), -k.lean); }

// The back is no board: the shoulders turn on the hips a rib at a time, and it bows as it bends. `o` is from the belt.
fn spine(k: Pose, o: vec3<f32>) -> vec3<f32> {
    let live = 1.0 - limp(k);
    let u = clamp(o.y / 0.27, 0.0, 1.0);
    let turn = mix(k.turn, mix(k.yaw, k.turn, u * u * (3.0 - 2.0 * u)), live);
    let bow = sin(u * 3.14159265) * live;
    return pitched(yawed(rolled(o, k.side), turn), -k.lean) - vec3<f32>(0.085 * (k.lean - k.tip) * bow, 0.0, 0.070 * k.side * bow);
}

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
fn hung(b: u32, p: vec3<f32>, n: vec3<f32>, loose: f32, k: Pose, seed: f32, clock: f32, broad: f32) -> Hung {
    var h: Hung;
    let belt = vec3<f32>(0.0, 0.500, 0.0);
    if (b == 0u) {
        let tip = k.tip + (k.lean - k.tip) * 0.35;
        let roll = k.side * limp(k);
        h.p = k.hips + pitched(yawed(rolled(p - belt, roll), k.yaw), -tip);
        h.n = pitched(yawed(rolled(n, roll), k.yaw), -tip);
        return h;
    }
    let neck0 = vec3<f32>(0.0, 0.845, 0.0);
    if (b == 1u || b == 2u || b == 17u) {
        var o = p;
        var m = n;
        // Whoever is broad is so from the ribs up.
        if (b != 2u && broad > 1.0) { o = vec3<f32>(o.x * mix(1.0, broad, 0.5), o.y, o.z * mix(1.0, broad, smoothstep(0.52, 0.70, p.y))); }
        if (b == 2u) {
            // The head keeps upright, and looks about.
            let down = limp(k);
            let roll = mix(-k.side * 0.7, k.eyes, down);
            let yaw = mix(k.eyes - k.turn * 0.85, 0.3 * k.eyes, down);
            let up = (k.lean - k.tip) * 0.7 - k.nod;
            o = neck0 + pitched(yawed(rolled((p - neck0) * select(1.0, 0.93, broad > 1.0), roll), yaw), up);
            m = pitched(yawed(rolled(n, roll), yaw), up);
        }
        if (b == 17u) {
            // A cloak is cloth: it hangs from the shoulders, is left behind by who goes and swings out of a turn, in one
            // long bow down to the hem; what stirs it runs down it in waves, and it lies in folds that shift.
            let l = clamp(loose, 0.0, 1.2);
            let still = 1.0 - limp(k);
            let far = length(k.hem);
            let away = k.hem / max(far, 0.001);
            let runs = clock * (2.2 + 9.0 * min(far, 0.35));
            let wave = l * l * ((0.008 + 0.105 * far) * sin(runs - l * 4.6 + seed * 30.0) + 0.045 * far * sin(runs * 1.73 - l * 7.5 + p.z * 9.0 + seed * 11.0)) * still;
            let bow = pow(l, 1.35);
            var d = vec2<f32>(k.hem.x, k.hem.y) * bow + away * wave;
            d.y += l * l * 0.012 * sin(clock * 1.3 - l * 3.0 + seed * 50.0) * still;
            // Fold beside fold, deeper toward the hem and where it is drawn out.
            let at_ = p.z * 58.0 + seed * 9.0 + 0.9 * sin(clock * 0.9 + l * 2.6 + seed * 20.0) * still;
            let deep = l * (0.0085 + 0.012 * min(far, 0.3));
            o.x -= deep * cos(at_);
            m = normalize(m + vec3<f32>(0.0, -0.25 * loose, -0.62 * l * sin(at_)));
            // The sides of it are drawn together when it streams, and stand off when it falls.
            o.z *= 1.0 + l * (0.05 - 0.75 * min(far, 0.35));
            // As long as it is it stays: what goes out comes up.
            let long = 0.62 * max(l, 0.001);
            let out_ = min(length(d), long * 0.94);
            let rises = long - sqrt(max(long * long - out_ * out_, 0.0));
            // What hangs loose hangs down, however they bend, unless they lie.
            let bends = clamp(k.lean - max(k.tip, 0.0), -0.5, 1.2) * still;
            let lean = k.lean - bends * 0.92 * smoothstep(0.05, 0.55, loose);
            let top = vec3<f32>(0.0, 0.300, 0.0);
            h.p = k.hips + chest_way(k, top) + pitched(yawed(rolled(o - belt - top, k.side * (1.0 - l * still)), k.turn), -lean) + vec3<f32>(d.x, rises, d.y);
            // On whoever lies it sinks to the ground beside them.
            h.p.y = mix(max(h.p.y - 0.16 * l * l, 0.010 + 0.010 * l), h.p.y, still);
            h.n = pitched(yawed(m, k.turn), -lean);
            // The outside of it looks up as it lifts.
            h.n = normalize(h.n + vec3<f32>(-away.x, 1.0, -away.y) * (out_ / long) * 0.55 * l * vec3<f32>(0.3, 1.0, 0.3));
            return h;
        }
        h.p = k.hips + select(chest_way(k, o - belt), spine(k, o - belt), b == 1u);
        h.n = chest_way(k, m);
        return h;
    }
    if (b == 16u) {
        // What hangs from the belt goes with the legs, and its foremost and hindmost with the leg that is there.
        let rs = k.hips + hips_way(k, vec3<f32>(0.0, -0.01, 0.042));
        let ls = k.hips + hips_way(k, vec3<f32>(0.0, -0.01, -0.042));
        let rk = bent(rs, k.rf, 0.2275, 0.2275, hips_way(k, vec3<f32>(1.0, k.knee, 0.12)));
        let lk = bent(ls, k.lf, 0.2275, 0.2275, hips_way(k, vec3<f32>(1.0, k.knee, -0.12)));
        let low = clamp((0.500 - p.y) / 0.2375, 0.0, 2.0);
        let r = select(mix(rk, k.rf, low - 1.0), mix(rs, rk, low), low < 1.0);
        let l = select(mix(lk, k.lf, low - 1.0), mix(ls, lk, low), low < 1.0);
        let side = smoothstep(-0.06, 0.06, p.z);
        var mine = mix(l, r, side);
        let ahead = clamp(p.x / 0.045, -1.0, 1.0);
        let most = mix(min(l.x, r.x), max(l.x, r.x), ahead * 0.5 + 0.5);
        mine.x = mix(mine.x, most, 0.60 * smoothstep(0.0, 0.25, low));
        h.p = mine + hips_way(k, vec3<f32>(p.x * 1.05, 0.0, p.z - mix(-0.042, 0.042, side)));
        // Over a thigh that is lifted it lies, and does not let the knee through.
        let thigh = normalize(mix(lk - ls, rk - rs, side));
        let lies = max(thigh.x, 0.0) * smoothstep(0.0, 0.30, low) * (1.0 - smoothstep(1.05, 1.60, low)) * clamp(p.x / 0.045, 0.0, 1.0);
        h.p += vec3<f32>(0.022, 0.075, 0.0) * lies;
        // It is cloth too, though short: it swings after them.
        h.p.x += loose * (0.010 * sin(clock * 1.9 + p.z * 20.0 + seed * 20.0) + 0.24 * k.hem.x + 0.02 * length(k.hem) * sin(clock * 6.0 + p.z * 24.0 + seed * 40.0));
        h.p.z += loose * 0.26 * k.hem.y;
        h.n = hips_way(k, n);
        return h;
    }
    let right = (b % 2u) == 1u;
    let s = select(-1.0, 1.0, right);
    if (b < 9u) {
        let hip = k.hips + hips_way(k, vec3<f32>(0.0, -0.01, 0.042 * s));
        let foot = select(k.lf, k.rf, right);
        let knee = bent(hip, foot, 0.2275, 0.2275, hips_way(k, vec3<f32>(1.0, k.knee, 0.12 * s)));
        if (b < 5u) { return on_bone(p, n, vec3<f32>(0.0, 0.490, 0.042 * s), 0.2275, hip, knee); }
        if (b < 7u) { return on_bone(p, n, vec3<f32>(0.0, 0.2625, 0.042 * s), 0.2275, knee, foot); }
        let up = select(k.lheel, k.rheel, right);
        h.p = foot + pitched(yawed(p - vec3<f32>(0.0, 0.035, 0.042 * s), k.yaw * 0.7), -up);
        h.n = pitched(yawed(n, k.yaw * 0.7), -up);
        return h;
    }
    let hand = select(k.lh, k.rh, right);
    if (b < 13u) {
        let shoulder = k.hips + chest_way(k, vec3<f32>(0.0, 0.282, 0.106 * s * broad));
        let out = select(k.lelbow, k.relbow, right);
        let elbow = bent(shoulder, hand, 0.155, 0.165, chest_way(k, normalize(vec3<f32>(-0.75, -0.55 + 1.3 * out, (0.45 + 0.6 * abs(out)) * s))));
        if (b < 11u) { return on_bone(p, n, vec3<f32>(0.0, 0.782, 0.106 * s), 0.155, shoulder, elbow); }
        return on_bone(p, n, vec3<f32>(0.0, 0.627, 0.106 * s), 0.165, elbow, hand);
    }
    let up = vec3<f32>(0.0, 1.0, 0.0);
    let o = p - vec3<f32>(0.0, 0.462, select(-0.106, 0.106, b == 13u));
    if (b == 13u) {
        // Shafts and blades are a little stouter than life, or nobody would see them from up here.
        let stout = o * vec3<f32>(1.18, 1.0, 1.18);
        h.p = k.rh + swung(stout, up, k.tool);
        h.n = swung(n, up, k.tool);
        return h;
    }
    if (b == 14u) {
        // The shield turns from the side to the front.
        // Past the front it goes up over the head, its face to the sky.
        let roof = 1.20 * smoothstep(1.7, 3.0, k.shield) - k.tip;
        h.p = k.lh + pitched(yawed(o, min(k.shield, 1.5)), roof);
        h.n = pitched(yawed(n, min(k.shield, 1.5)), roof);
        return h;
    }
    h.p = k.lh + swung(o, up, k.tool);
    h.n = swung(n, up, k.tool);
    // The string is in the right hand while it is drawn.
    if (b == 18u && loose > 0.5 && k.shield > 0.5) { h.p = k.rh; }
    return h;
}

// A foot of a horse at a gallop: a quarter of the round on the ground, then folded up high under it, far back first and far
// ahead before it comes down.
fn gallops(p: f32, long: f32) -> vec2<f32> {
    let t = fract(p);
    if (t < 0.25) { return vec2<f32>(long * (0.5 - t / 0.25), 0.0); }
    let s = (t - 0.25) / 0.75;
    return vec2<f32>(long * (-0.5 + s * s * (3.0 - 2.0 * s) - 0.20 * sin(s * TAU)), 0.29 * sin(pow(s, 0.85) * 3.14159) * (0.55 + 0.45 * sin(s * 3.14159)));
}
// Where a place on the trunk of a horse is (`riding.blood`): rounded or stretched along its back, pitched, and leaning into a bend.
fn on_back(p: vec3<f32>, k: Pose) -> vec3<f32> {
    let c = vec3<f32>(-0.05, 0.66, 0.0);
    var o = p - c;
    o.y -= k.hips.z * (0.30 * o.x * o.x - 0.012);
    o.x *= 1.0 - 0.035 * k.hips.z;
    return c + vec3<f32>(0.0, k.hips.y, 0.0) + rolled(pitched(o, k.lean), k.side);
}

// The same for a horse and for a cart.
fn borne(b: u32, p: vec3<f32>, n: vec3<f32>, loose: f32, kind: i32, t: f32, seed: f32, clock: f32, k: Pose, cloth: f32) -> Hung {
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
    let goes = clamp(k.hips.x, 0.0, 1.0);
    let run = smoothstep(1.0, 2.0, k.hips.x);
    if (b >= 23u && b < 31u) {
        let i = (b - 23u) / 2u;
        let fore = i < 2u;
        let side = select(-1.0, 1.0, (i % 2u) == 0u);
        // Walking, a hind foot and then the fore foot on the same side; at a gallop the hind feet and then the fore feet.
        let walks = stride(t + select(0.0, 0.5, i == 1u || i == 3u) + select(0.25, 0.0, fore), 0.60) * goes;
        let runs = gallops(t - select(select(0.10, 0.0, i == 2u), select(0.52, 0.40, i == 0u), fore), 0.61);
        let s = mix(walks, runs, run);
        let x = select(-0.300, 0.225, fore);
        let z = select(0.080, 0.078, fore) * side;
        let hip = on_back(vec3<f32>(x, 0.660, z), k);
        var hoof = vec3<f32>(x + s.x + 0.05 * run * select(-1.0, 1.0, fore), s.y * 0.95, z);
        if (k.knee > 0.0) {
            // Up on its hind legs it paws the air, one fore foot after the other.
            let paw = sin(clock * 11.0 + side * 1.3 + seed * 40.0);
            if (fore) { hoof = mix(hoof, hip + vec3<f32>(0.215 + 0.085 * paw, -0.300 + 0.090 * cos(clock * 11.0 + side * 1.3 + seed * 40.0), 0.0), smoothstep(0.0, 0.35, k.knee)); }
            else { hoof.x += 0.10 * k.knee; }
        }
        let one = select(0.300, 0.330, fore);
        let knee = bent(hip, hoof, one, 0.660 - one, vec3<f32>(select(-1.0, 1.0, fore), 0.0, 0.0));
        if ((b - 23u) % 2u == 0u) { return on_bone(p, n, vec3<f32>(x, 0.660, z), one, hip, knee); }
        return on_bone(p, n, vec3<f32>(x, 0.660 - one, z), 0.660 - one, knee, hoof);
    }
    if (b == 21u) {
        // The neck from its root, the head a little more, so that it bows and does not nod like a board.
        let c = vec3<f32>(0.300, 0.800, 0.0);
        let far = smoothstep(0.05, 0.45, p.x - c.x);
        let a = -k.turn * (0.72 + 0.50 * far);
        h.p = c + yawed(pitched(p - c, a), k.eyes * far);
        h.n = yawed(pitched(n, a), k.eyes * far);
    }
    if (b == 22u) {
        // The tail streams behind it, and falls again; one that stands swishes it.
        let l = loose * loose;
        let c = vec3<f32>(-0.420, 0.800, 0.0);
        let a = l * (0.28 * goes + 0.82 * run) + 0.10 * loose * k.moves * sin(t * TAU - loose * 2.4);
        h.p = c + pitched(p - c, -a);
        h.n = pitched(n, -a);
        h.p.z += l * (0.055 * sin(clock * 1.7 + seed * 30.0 - loose * 2.0) + 0.045 * goes * sin(t * TAU - loose * 2.6));
    }
    if (cloth > 0.0) {
        // The long cloth hangs from its back, is blown against its flanks and slaps with every stride.
        let l = cloth * cloth;
        let w = p.x * 13.0 + t * TAU * select(2.0, 1.0, run > 0.5);
        h.p.x -= l * (0.045 * goes + 0.085 * run);
        h.p.y += l * (0.030 * run + 0.022 * k.moves * sin(w));
        h.p.z += sign(p.z) * l * (0.012 + 0.024 * k.moves * sin(w + 1.3 + 2.0 * cloth)) + l * 0.010 * sin(clock * 1.1 + p.x * 9.0 + seed * 20.0);
        h.n = normalize(h.n + vec3<f32>(-0.55 * l * k.moves * cos(w + 1.3 + 2.0 * cloth), 0.0, 0.0));
    }
    h.p = on_back(h.p, k);
    h.n = rolled(pitched(h.n, k.lean), k.side);
    return h;
}

// The same for what an army brings against a wall (art/engines.py), which has bones from 40 on: how far its wheels have
// turned, its log is swung and its bridge or the ladder leans is told where a person's knee, turn and lean are.
fn worked(b: u32, p: vec3<f32>, n: vec3<f32>, wears: u32, k: Pose) -> Hung {
    var h: Hung;
    h.p = p;
    h.n = n;
    let ladder = (wears & 1u) != 0u;
    if (ladder) { h.p = pitched(p, -k.lean); h.n = pitched(n, -k.lean); }
    if (b == 41u || b == 42u) {
        let x = select(0.52, 0.30, (wears & 4u) != 0u) * select(-1.0, 1.0, b == 41u);
        let c = vec3<f32>(x, 0.115, 0.0);
        h.p = c + pitched(p - c, k.knee);
        h.n = pitched(n, k.knee);
    }
    if (b == 43u) { h.p.x += k.turn; h.p.y += k.turn * k.turn * 0.9; }
    if (b == 45u) { let low = clamp((0.785 - p.y) / 0.435, 0.0, 1.0); h.p.x += k.turn * low; h.p.y += k.turn * k.turn * 0.9 * low; }
    if (b == 44u) {
        let c = vec3<f32>(0.455, 1.170, 0.0);
        h.p = c + pitched(p - c, -k.lean);
        h.n = pitched(n, -k.lean);
    }
    h.p = k.hips + pitched(rolled(h.p, k.side), -k.tip);
    h.n = pitched(rolled(h.n, k.side), -k.tip);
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
    if (i == 9) { return vec3<f32>(0.70, 0.64, 0.53); }
    if (i == 10) { return vec3<f32>(0.52, 0.44, 0.33); }
    if (i == 11) { return vec3<f32>(0.34, 0.10, 0.08); }
    if (i == 12) { return vec3<f32>(0.17, 0.12, 0.12); }
    if (i == 13) { return vec3<f32>(0.24, 0.29, 0.42); }
    if (i == 14) { return vec3<f32>(0.15, 0.18, 0.27); }
    if (i == 15) { return vec3<f32>(0.19, 0.22, 0.17); }
    if (i == 16) { return vec3<f32>(0.10, 0.115, 0.10); }
    // Of cold and of storms: old ice and white wool, bruised violet and lead.
    if (i == 17) { return vec3<f32>(0.42, 0.52, 0.60); }
    if (i == 18) { return vec3<f32>(0.74, 0.78, 0.80); }
    if (i == 19) { return vec3<f32>(0.21, 0.16, 0.31); }
    if (i == 20) { return vec3<f32>(0.13, 0.13, 0.17); }
    return vec3<f32>(0.27, 0.25, 0.25);
}
// The light of each craft: a candle's, a pyre's, a storm's, and that of a bog.
fn crafts(which: i32) -> vec3<f32> {
    if (which == 0) { return vec3<f32>(1.0, 0.66, 0.22); }
    if (which == 1) { return vec3<f32>(1.0, 0.16, 0.012); }
    if (which == 2) { return vec3<f32>(0.10, 0.36, 1.0); }
    if (which == 4) { return vec3<f32>(0.22, 0.74, 1.0); }
    if (which == 5) { return vec3<f32>(0.42, 0.30, 1.0); }
    return vec3<f32>(0.12, 1.0, 0.20);
}
fn towns(tint: vec3<f32>) -> vec3<f32> {
    // Dyed by hand, and worn: no cloth is as bright as a banner.
    let grey = dot(tint, vec3<f32>(0.30, 0.55, 0.15));
    return mix(vec3<f32>(grey) * vec3<f32>(1.08, 1.0, 0.88), tint, 0.72) * 0.74 + 0.010;
}
fn chosen(which: f32, tint: vec3<f32>) -> vec3<f32> {
    let i = i32(which * 255.0 + 0.5);
    if (i == 0) { return towns(tint); }
    return dye(i) * 0.62;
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
        if (k < 0.82) { return vec3<f32>(0.50, 0.38, 0.22); }
        if (k < 0.92) { return vec3<f32>(0.58, 0.27, 0.13); }
        return vec3<f32>(0.42, 0.41, 0.39);
    }
    if (what == 4u) {
        let k = fract(seed * 7.3);
        return mix(vec3<f32>(0.70, 0.53, 0.43), vec3<f32>(0.42, 0.27, 0.19), smoothstep(0.35, 1.0, k));
    }
    if (what == 5u) {
        let k = fract(seed * 5.1);
        return select(select(vec3<f32>(0.21, 0.21, 0.24), vec3<f32>(0.27, 0.28, 0.21), k > 0.75), vec3<f32>(0.31, 0.25, 0.20), k < 0.45);
    }
    if (what == 6u) { return mix(vec3<f32>(0.15, 0.12, 0.10), vec3<f32>(0.29, 0.205, 0.145), fract(seed * 3.9)); }
    if (what == 7u) {
        let k = fract(seed * 9.1);
        // Black from the forge, blacker, or gone brown.
        return select(select(vec3<f32>(0.30, 0.30, 0.32), vec3<f32>(0.235, 0.235, 0.25), k > 0.50), vec3<f32>(0.32, 0.265, 0.225), k > 0.85);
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

// Whether a corner on bone `b` is still there of somebody from whom `lost` is gone, or belongs to the piece that is left.
fn there(b: u32, lost: u32) -> bool {
    let right = b == 9u || b == 11u;
    let left = b == 10u || b == 12u;
    let bears = b == 14u || b == 15u || b == 18u;
    // The skirt of what they wear stays with the legs, the cloak with the chest.
    let legs = (b >= 3u && b <= 8u) || b == 16u;
    if (lost >= 128u) {
        let piece = lost - 128u;
        if (piece == 1u) { return b == 2u; }
        if (piece == 6u) { return b == 3u || b == 5u || b == 7u; }
        if (piece == 7u) { return b == 4u || b == 6u || b == 8u; }
        if (piece == 2u) { return right; }
        if (piece == 3u) { return left; }
        if (piece == 4u) { return b == 13u; }
        return piece == 5u && bears;
    }
    if ((lost & 32u) != 0u && legs || (lost & 64u) != 0u && b > 1u && !legs) { return false; }
    return !((lost & 1u) != 0u && b == 2u || (lost & 2u) != 0u && (right || b == 13u) || (lost & 4u) != 0u && (left || bears) || (lost & 8u) != 0u && b == 13u || (lost & 16u) != 0u && bears);
}
// The middle of such a piece as its shape was made.
fn middle(piece: u32) -> vec3<f32> {
    if (piece == 1u) { return vec3<f32>(0.0, 0.930, 0.0); }
    if (piece == 2u) { return vec3<f32>(0.0, 0.620, 0.106); }
    if (piece == 3u) { return vec3<f32>(0.0, 0.620, -0.106); }
    if (piece == 4u) { return vec3<f32>(0.0, 0.560, 0.106); }
    if (piece == 6u) { return vec3<f32>(0.0, 0.265, 0.042); }
    if (piece == 7u) { return vec3<f32>(0.0, 0.265, -0.042); }
    return vec3<f32>(0.0, 0.462, -0.120);
}

// Where somebody comes apart who is cut in two.
const WAIST: f32 = 0.575;
// The line inside a limb that its flesh lies about.
fn marrow(b: u32, p: vec3<f32>) -> vec3<f32> {
    let side = select(-1.0, 1.0, (b % 2u) == 1u);
    if (b == 2u) { return vec3<f32>(0.004, 0.935, 0.0); }
    if (b >= 3u && b < 7u) { return vec3<f32>(0.0, p.y, 0.042 * side); }
    if (b == 7u || b == 8u) { return vec3<f32>(p.x * 0.8, 0.015, 0.042 * side); }
    if (b >= 9u && b < 13u) { return vec3<f32>(0.0, p.y, 0.106 * side); }
    if (b >= 13u) { return vec3<f32>(0.0, p.y, select(-0.106, 0.106, b == 13u) * step(0.5, f32(b != 16u && b != 17u))); }
    return vec3<f32>(-0.030, p.y, 0.0);
}

// What somebody does, out of the number they were told: whether they ride, or push a cart, and which craft is theirs.
struct Told { kind: i32, craft: i32, casts: bool, dead: bool }
fn told_of(told: i32) -> Told {
    var o: Told;
    o.craft = select(-1, (told - 25) / 3, told >= 25 && told <= 36);
    if (told >= 76 && told <= 81) { o.craft = 4 + (told - 76) / 3; }
    o.casts = o.craft >= 0 && (told - 25) % 3 == 2;
    o.dead = told == 37 || told == 38;
    o.kind = told;
    if (told >= 56 && told <= 59) { o.kind = select(9, 19, told == 57); }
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
    let kind = doing.kind;
    let way = s.how.x * TAU;
    let t = s.how.y;
    let ahead = vec2<f32>(cos(way), sin(way));
    let piece = shape.b.w;
    let lost = u32(s.was.x * 255.0 + 0.5);
    if ((lost != 0u && (shape.b.x < 20u && !there(shape.b.x, lost) || shape.b.x == 255u && lost >= 128u)) || (piece != ALWAYS && ((s.wears >> piece) & 1u) == 0u) || beside(on_screen(s.place.xy) - vec2<f32>(0.0, s.place.z * door.zoom), 5.0 * s.place.w)) {
        out.position = vec4<f32>(0.0, 0.0, 2.0, 1.0);
        return out;
    }
    out.sun = over_ridge(s.own.x);
    let rides = kind == 9 || kind == 10 || kind == 19;
    if (shape.b.x == 255u) {
        // Their shadow: from under their feet away from the sun, as long as that is low.
        let c = vec2<f32>(shape.p.xz) / 16384.0;
        let low = clamp(0.62 / max(numbers.sun.w, 0.28), 0.30, 1.9);
        // Whoever falls or lies has it under them.
        let k = pose_in(s);
        if (told >= 82 && told <= 84) {
            // Under it and away from the sun, as broad as it is; a ladder has next to none.
            let half_ = select(select(vec2<f32>(0.62, 0.52), vec2<f32>(0.95, 0.50), told == 83), vec2<f32>(0.30, 0.05), told == 82);
            let away = vec2<f32>(0.877, -0.481) * select(low * select(0.55, 0.22, told == 83), 0.02, told == 82);
            let o = ahead * (c.x * half_.x + k.hips.x) + vec2<f32>(-ahead.y, ahead.x) * (c.y * half_.y + k.hips.z) + away * (c.x * 0.5 + 0.5);
            let g = s.place.xy + o * vec2<f32>(1.0, 0.5) * s.place.w;
            let screen = on_screen(g) - vec2<f32>(0.0, s.place.z * door.zoom);
            out.position = door_place(screen);
            out.position.z = how_deep(g, s.place.z + 0.7);
            out.n = vec4<f32>(c * 0.9, 1.0, 0.0);
            out.at = vec4<f32>(screen, 20.0, s.tint.a * select(1.0, 0.35, told == 82));
            return out;
        }
        let slack = limp(k);
        let down = select(smoothstep(0.40, 0.16, k.hips.y) * max(smoothstep(0.3, 1.2, abs(k.tip)), slack), 0.0, rides && slack < 0.5);
        var long = mix(select(low, low * 1.35, rides), 0.45, down);
        var wide = mix(select(0.135, 0.30, rides), 0.24, down);
        // The sun is at (-0.877, 0.481) of the ground, y counted twice.
        var from_sun = vec2<f32>(0.877, -0.481);
        // In a mood the lamps throw it, longer the farther off they are; `lamp.x` tells the shadow's shader so.
        out.lamp = vec3<f32>(0.0);
        if (numbers.mood.x > 0.0 && numbers.sheet.w > 0.5) {
            let lamps = lamps_from(s.place.xy);
            let by = smoothstep(0.008, 0.06, lamps.z) * numbers.mood.x;
            from_sun = normalize(mix(from_sun, lamps.xy, by) + vec2<f32>(0.0001, 0.0));
            long = mix(long, mix(clamp(0.70 + 0.10 / max(lamps.z, 0.04), 0.8, 2.3), 0.45, down), by);
            wide = mix(wide, wide * 1.35, by);
            out.lamp = vec3<f32>(by, down, 0.0);
        }
        var o = from_sun * (c.x * (long + 0.30) * 0.5 + (long - 0.30) * 0.5) + vec2<f32>(-from_sun.y, from_sun.x) * c.y * wide;
        if (slack > 0.5) {
            // Along how they lie.
            let up = chest_way(k, vec3<f32>(0.0, 1.0, 0.0));
            let l = ahead * up.x + vec2<f32>(-ahead.y, ahead.x) * up.z;
            o = mix(o, l * (c.x * 0.50 + 0.06) + vec2<f32>(-l.y, l.x) * c.y * 0.20, down);
        } else if (down > 0.0) { o = mix(o, ahead * (k.hips.x + c.x * 0.60) + vec2<f32>(-ahead.y, ahead.x) * (k.hips.z + c.y * 0.24), down); }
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
    if (craft >= 0) {
        // What they gather in the left hand swells until it is let go; the fire on a staff is never still.
        if (piece == 15u) { let c = vec3<f32>(0.030, 0.432, -0.106); p = c + (p - c) * gathered(craft, doing.casts, seed, door.time); }
        if (shape.d.y == 10u) { p.x += 0.010 * loose * sin(door.time * 11.0 + p.y * 34.0 + seed * 40.0); p.z += 0.010 * loose * sin(door.time * 8.3 + p.y * 27.0 + seed * 70.0); }
    }
    let woman = ((s.wears >> 30u) & 1u) == 1u && b < 20u;
    let fights = (kind >= 5 && kind <= 10) || kind == 13 || kind == 15 || kind == 16 || kind == 19 || kind == 22 || kind == 23 || (kind >= 44 && kind < 60);
    let broad = select(select(1.05, 1.13, fights), 0.90, woman);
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
    else if (b >= 3u && b < 13u) {
        // Whoever is heavy has the limbs for it.
        let right = (b % 2u) == 1u;
        let c = select(0.106, 0.042, b < 9u) * select(-1.0, 1.0, right);
        let stout = (0.93 + 0.17 * s.own.w) * select(1.0, 0.92, woman);
        p = vec3<f32>(p.x * select(stout, 1.0, b == 7u || b == 8u), p.y, c + (p.z - c) * stout);
    }
    let bare = shape.d.y == 14u;
    let rot = s.was.z;
    // Cut in two, the trunk ends at the cut.
    let severed = lost < 128u && (lost & 96u) != 0u && b < 2u;
    if (severed) {
        let over = select(p.y - WAIST, WAIST - p.y, (lost & 32u) != 0u);
        if (over > 0.0) { p = vec3<f32>(p.xz * clamp(1.0 - over * 11.0, 0.0, 1.0), WAIST).xzy; }
    }
    if (rot > 0.0 && b < 20u) {
        // Flesh and cloth fall in on the bones, here sooner and there later; and in the end the bones themselves go to dust.
        let q = rest * vec3<f32>(61.0, 43.0, 61.0) + seed * 70.0;
        let late = 0.5 + 0.25 * (sin(q.x + 1.9 * sin(q.y)) + sin(q.z * 1.2 + 1.7 * sin(q.y * 0.8 + 2.0)));
        let gone = smoothstep(late * 0.62, late * 0.62 + 0.38, rot);
        let iron = b == 13u || b == 14u || b == 15u || b == 18u;
        p = mix(p, marrow(b, p), select(gone, smoothstep(0.80, 1.0, rot), iron));
    }
    // Their swords are made longer than one could swing.
    if (b == 13u && kind >= 52 && kind < 60) { p.y = 0.462 + (p.y - 0.462) * 0.72; }
    // A shaft is never thinner than a pixel, or it would break up into dots from afar.
    if (b == 13u) { p += shape.n.xyz * clamp(0.6 / (s.place.w * door.zoom * door.scale) - 0.0088, 0.0, 0.02); }
    var h: Hung;
    var g: Hung;
    let w = f32(shape.b.z) / 255.0;
    if (b >= 40u) { h = worked(b, p, shape.n.xyz, s.wears, pose_in(s)); }
    else if (b >= 20u) {
        let k = pose_in(s);
        let cloth = select(0.0, clamp((0.70 - p.y) / 0.36, 0.0, 1.0), b == 20u && shape.d.x == 8u && shape.d.y == 1u);
        h = borne(b, p, shape.n.xyz, loose, kind, t, seed, door.time, k, cloth);
        if (w > 0.0) { g = borne(shape.b.y, p, shape.n.xyz, loose, kind, t, seed, door.time, k, 0.0); }
    } else {
        let k = pose_in(s);
        if (lost >= 128u) {
            var o = p - middle(lost - 128u);
            if (b == 13u) { o *= vec3<f32>(1.18, 1.0, 1.18); }
            h.p = k.hips + chest_way(k, o);
            h.n = chest_way(k, shape.n.xyz);
        } else { h = hung(b, p, shape.n.xyz, loose, k, seed, door.time, broad); }
        if (w > 0.0 && lost < 128u) { g = hung(shape.b.y, p, shape.n.xyz, loose, k, seed, door.time, broad); }
    }
    if (w > 0.0 && (lost < 128u || b >= 20u)) { h.p = mix(h.p, g.p, w); h.n = mix(h.n, g.n, w); }
    if (bare && rot > 0.0) { h.p.y = mix(h.p.y, min(h.p.y, 0.012), smoothstep(0.0, 0.7, rot)); }
    // Their right hand is toward whoever looks when they go to the right.
    let q = ahead * h.p.x + vec2<f32>(-ahead.y, ahead.x) * h.p.z;
    let m = ahead * h.n.x + vec2<f32>(-ahead.y, ahead.x) * h.n.z;
    let on = s.place.xy + q * vec2<f32>(1.0, 0.5) * s.place.w;
    let high = s.place.z + h.p.y * s.place.w * 0.8660254;
    let screen = on_screen(on) - vec2<f32>(0.0, high * door.zoom);
    out.position = door_place(screen);
    out.position.z = how_deep(on, high);
    // What is worn over all else (an apron and a jerkin, a tabard and plate) counts a little nearer about the hips, so that
    // the cloth under it does not come through where both bend.
    if ((piece == 2u || piece == 3u) && b < 20u) { out.position.z -= 0.010 * (1.0 - smoothstep(0.60, 0.70, rest.y)) * s.place.w / how_far(); }
    out.n = vec4<f32>(normalize(vec3<f32>((m.x + m.y) * 0.70710678, (m.y - m.x) * 0.70710678, h.n.y)), shape.n.w);
    out.c = lit(min(shape.c.rgb * 2.0 * dyed(shape.d.x, s, seed), vec3<f32>(1.0)));
    if (shape.d.x == 11u) { out.c = crafts(craft) * (0.85 + 0.15 * sin(door.time * 7.0 + seed * 50.0)) * select(1.0, 1.6, doing.casts); }
    if (dead) { out.c = mix(vec3<f32>(dot(out.c, vec3<f32>(0.3, 0.55, 0.15))), out.c, 0.25) * vec3<f32>(0.50, 0.86, 0.58) + vec3<f32>(0.004, 0.020, 0.008); }
    if (s.was.y > 0.0 && b < 20u) {
        // Blood runs where it was thrown: more of it the longer they have been at it, and on what they strike with.
        let q = rest * vec3<f32>(47.0, 26.0, 47.0) + seed * 90.0;
        let where_ = 0.5 + 0.25 * (sin(q.x + 1.7 * sin(q.y)) + sin(q.z * 1.3 + 2.1 * sin(q.y * 0.7 + 1.0)));
        var wet = smoothstep(1.04 - 0.46 * s.was.y, 1.12 - 0.46 * s.was.y, where_ + select(0.0, 0.30, b == 13u && rest.y > 0.62));
        let cut = ((lost & 1u) != 0u && lost < 128u && b < 2u && rest.y > 0.825) || (lost == 129u && rest.y < 0.880)
            || ((lost & 2u) != 0u && lost < 128u && b == 1u && rest.z > 0.075 && rest.y > 0.66) || ((lost & 4u) != 0u && lost < 128u && b == 1u && rest.z < -0.075 && rest.y > 0.66)
            || ((lost == 130u || lost == 131u) && rest.y > 0.740);
        if (cut) { wet = 1.0; }
        out.c = mix(out.c, vec3<f32>(0.055, 0.0020, 0.0018) * (0.7 + 0.6 * where_), wet * 0.90);
    }
    if (severed && abs(rest.y - WAIST) < 0.030 || severed && (rest.y < WAIST) == ((lost & 32u) != 0u) || (lost == 134u || lost == 135u) && rest.y > 0.455) { out.c = vec3<f32>(0.070, 0.0030, 0.0024); }
    if (rot > 0.0 && !bare && b < 20u) { out.c = mix(out.c, out.c * vec3<f32>(0.40, 0.42, 0.24) + vec3<f32>(0.004, 0.005, 0.001), smoothstep(0.0, 0.45, rot)); }
    if (s.was.w < 0.5) { out.c *= 1.0 - s.was.w * 2.0; }
    else {
        // In ice: pale through and through, and rimed where it looks up.
        let k = (s.was.w - 0.5) * 2.0;
        let q = rest * vec3<f32>(83.0, 61.0, 83.0) + seed * 50.0;
        let veins = 0.5 + 0.25 * (sin(q.x + 2.1 * sin(q.y)) + sin(q.z * 1.4 + 1.9 * sin(q.y * 0.7 + 1.0)));
        let grey = dot(out.c, vec3<f32>(0.3, 0.55, 0.15));
        out.c = mix(out.c, vec3<f32>(0.10, 0.30, 0.50) + grey * vec3<f32>(0.40, 0.62, 0.80) + vec3<f32>(0.42, 0.50, 0.55) * smoothstep(0.55, 0.95, veins + 0.35 * h.n.y), k * 0.92);
    }
    out.at = vec4<f32>(screen, f32(shape.d.y), s.tint.a);
    out.own = vec4<f32>(rest, seed);
    if (numbers.sheet.w > 0.5) {
        out.lamp = lamplight(on);
        if (numbers.mood.x > 0.0) {
            // Dark figures, with a warm rim on the side of the light.
            let g = lamps_on(on, h.p.y * s.place.w * 0.8660254, out.n.xyz, out.n.xyz, 6.0);
            let rim = 1.0 - max(dot(out.n.xyz, to_eye()), 0.0);
            out.lamp = mix(out.lamp, g.on * (0.22 + 1.5 * rim * rim) + g.glint * 0.05, numbers.mood.x);
        }
    }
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

// Heads are made larger than life about the chin (`HEADS` and `CHIN` of folk.py): where a place of one would be otherwise.
fn face_at(p: vec3<f32>) -> vec3<f32> { return vec3<f32>(p.x, p.y - 0.880, p.z) / 1.10 + vec3<f32>(0.0, 0.880, 0.0); }

// How it is on something round when the eye comes near: what it is made of, and how much of it shines.
