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
    @location(5) was: vec4<f32>,    // unorm8: the last how dark it is about them
    @location(6) p0: vec4<u32>,     // how they hold themselves, two numbers in each word (`pose_in`)
    @location(7) p1: vec4<u32>,
    @location(8) p2: vec4<u32>,
    @location(9) p3: vec4<u32>,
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

struct Pose { hips: vec3<f32>, knee: f32, lean: f32, turn: f32, side: f32, yaw: f32, rf: vec3<f32>, rheel: f32, lf: vec3<f32>, lheel: f32, rh: vec3<f32>, relbow: f32, lh: vec3<f32>, lelbow: f32, tool: vec3<f32>, shield: f32, eyes: f32, nod: f32, moves: f32, tip: f32 }
fn pose_in(s: Person) -> Pose {
    let a = vec4<f32>(unpack2x16snorm(s.p0.x), unpack2x16snorm(s.p0.y)) * 4.0;
    let b = vec4<f32>(unpack2x16snorm(s.p0.z), unpack2x16snorm(s.p0.w)) * 4.0;
    let c = vec4<f32>(unpack2x16snorm(s.p1.x), unpack2x16snorm(s.p1.y)) * 4.0;
    let d = vec4<f32>(unpack2x16snorm(s.p1.z), unpack2x16snorm(s.p1.w)) * 4.0;
    let e = vec4<f32>(unpack2x16snorm(s.p2.x), unpack2x16snorm(s.p2.y)) * 4.0;
    let f = vec4<f32>(unpack2x16snorm(s.p2.z), unpack2x16snorm(s.p2.w)) * 4.0;
    let g = vec4<f32>(unpack2x16snorm(s.p3.x), unpack2x16snorm(s.p3.y)) * 4.0;
    let h = vec4<f32>(unpack2x16snorm(s.p3.z), unpack2x16snorm(s.p3.w)) * 4.0;
    return Pose(a.xyz, a.w, b.x, b.y, b.z, b.w, c.xyz, c.w, d.xyz, d.w, e.xyz, e.w, f.xyz, f.w, normalize(g.xyz + vec3<f32>(0.0, 0.0001, 0.0)), g.w, h.x, h.y, h.z, h.w);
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
fn hips_way(k: Pose, o: vec3<f32>) -> vec3<f32> { return pitched(yawed(o, k.yaw), -k.tip); }
fn chest_way(k: Pose, o: vec3<f32>) -> vec3<f32> { return pitched(yawed(rolled(o, k.side), k.turn), -k.lean); }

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
        h.p = k.hips + pitched(yawed(p - belt, k.yaw), -tip);
        h.n = pitched(yawed(n, k.yaw), -tip);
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
            let roll = -k.side * 0.7;
            let yaw = k.eyes - k.turn * 0.85;
            let up = (k.lean - k.tip) * 0.7 - k.nod;
            o = neck0 + pitched(yawed(rolled((p - neck0) * select(1.0, 0.93, broad > 1.0), roll), yaw), up);
            m = pitched(yawed(rolled(n, roll), yaw), up);
        }
        if (b == 17u) {
            // A cloak hangs from the shoulders and is left behind by who goes.
            let l = loose * loose;
            let back = 0.045 + 0.13 * k.moves;
            o.x -= l * (back + 0.030 * sin(clock * (1.3 + 3.2 * min(k.moves, 1.0)) - loose * 3.0 + seed * 30.0));
            o.z += l * 0.022 * sin(clock * (0.9 + 2.0 * min(k.moves, 1.0)) - loose * 2.0 + seed * 50.0);
            m = normalize(m + vec3<f32>(0.0, -0.25 * loose, 0.0));
            // What hangs loose hangs down, however they bend, unless they lie.
            let bends = clamp(k.lean - max(k.tip, 0.0), 0.0, 1.2);
            let lean = k.lean - bends * 0.85 * smoothstep(0.1, 0.7, loose);
            let top = vec3<f32>(0.0, 0.300, 0.0);
            h.p = k.hips + chest_way(k, top) + pitched(yawed(rolled(o - belt - top, k.side * (1.0 - loose)), k.turn), -lean);
            h.n = pitched(yawed(m, k.turn), -lean);
            return h;
        }
        h.p = k.hips + chest_way(k, o - belt);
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
        h.p.x += loose * 0.010 * sin(clock * 1.9 + p.z * 20.0 + seed * 20.0);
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
        let stout = o * vec3<f32>(1.35, 1.0, 1.35);
        h.p = k.rh + swung(stout, up, k.tool);
        h.n = swung(n, up, k.tool);
        return h;
    }
    if (b == 14u) {
        // The shield turns from the side to the front.
        h.p = k.lh + pitched(yawed(o, k.shield), -k.tip);
        h.n = pitched(yawed(n, k.shield), -k.tip);
        return h;
    }
    h.p = k.lh + swung(o, up, k.tool);
    h.n = swung(n, up, k.tool);
    // The string is in the right hand while it is drawn.
    if (b == 18u && loose > 0.5 && k.shield > 0.5) { h.p = k.rh; }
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

// What somebody does, out of the number they were told: whether they ride, or push a cart, and which craft is theirs.
struct Told { kind: i32, craft: i32, casts: bool, dead: bool }
fn told_of(told: i32) -> Told {
    var o: Told;
    o.craft = select(-1, (told - 25) / 3, told >= 25 && told <= 36);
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
        // Whoever falls or lies has it under them.
        let k = pose_in(s);
        let down = select(smoothstep(0.40, 0.16, k.hips.y) * smoothstep(0.3, 1.2, abs(k.tip)), 0.0, rides);
        let long = mix(select(low, low * 1.35, rides), 0.45, down);
        let wide = mix(select(0.135, 0.30, rides), 0.24, down);
        // The sun is at (-0.877, 0.481) of the ground, y counted twice.
        let from_sun = vec2<f32>(0.877, -0.481);
        var o = from_sun * (c.x * (long + 0.30) * 0.5 + (long - 0.30) * 0.5) + vec2<f32>(-from_sun.y, from_sun.x) * c.y * wide;
        if (down > 0.0) { o = mix(o, ahead * (k.hips.x + c.x * 0.60) + vec2<f32>(-ahead.y, ahead.x) * (k.hips.z + c.y * 0.24), down); }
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
    var h: Hung;
    var g: Hung;
    let w = f32(shape.b.z) / 255.0;
    if (b >= 20u) {
        h = borne(b, p, shape.n.xyz, loose, kind, t, seed, door.time);
        if (w > 0.0) { g = borne(shape.b.y, p, shape.n.xyz, loose, kind, t, seed, door.time); }
    } else {
        let k = pose_in(s);
        h = hung(b, p, shape.n.xyz, loose, k, seed, door.time, broad);
        if (w > 0.0) { g = hung(shape.b.y, p, shape.n.xyz, loose, k, seed, door.time, broad); }
    }
    if (w > 0.0) { h.p = mix(h.p, g.p, w); h.n = mix(h.n, g.n, w); }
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
    if (shape.d.x == 11u) { out.c = crafts(craft) * (0.85 + 0.15 * sin(door.time * 7.0 + seed * 50.0)) * select(1.0, 1.6, doing.casts); }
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
