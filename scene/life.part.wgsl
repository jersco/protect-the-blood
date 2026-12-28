// The beasts and birds of the open land. One record is one of them; its shape comes from art/life.py. Where it goes is
// told by the clock alone: from place to place about its home, grazing between, or round and round in the air. It keeps away
// from whoever is among `spots`. It needs a depth buffer.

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

struct Corner {
    @location(5) p: vec4<i32>,  // i16: metres over 8192: across, up, forward
    @location(6) q: vec4<i32>,  // i16: what it turns about: the hip or the root of the neck, up and forward, then the knee or the skull
    @location(7) n: vec4<f32>,  // snorm8, the last how open the sky is
    @location(8) c: vec4<f32>,  // unorm8
    @location(9) b: vec4<u32>,  // u8: which part it is, its turn or how far it bows, how much of the first turn it takes and of the second
}
struct Varying {
    @builtin(position) position: vec4<f32>,
    @location(0) c: vec3<f32>,
    @location(1) n: vec4<f32>,
    @location(2) at: vec4<f32>,     // on the screen; 1 for its shadow; how much of it there is
    @location(3) own: vec3<f32>,    // where on it
    @location(4) lamp: vec3<f32>,
    @location(5) sun: f32,
}

// Tints and light are given as the screen shows colours, and multiply pictures as amounts of light.
fn lit(c: vec3<f32>) -> vec3<f32> {
    return select(c / 12.92, pow((c + vec3<f32>(0.055)) / 1.055, vec3<f32>(2.4)), c > vec3<f32>(0.04045));
}

fn lamps_now() -> vec2<f32> { return numbers.sheet.zw; }
const TAU: f32 = 6.2831853;

// One the app leads picture by picture: its place, the way it looks, its legs and its head are said (`Led` in life.blood).
fn led(s: Roamer) -> Roamed {
    var r: Roamed;
    let goes = -s.home.w - 1.0;
    r.at = s.place.xy;
    r.way = s.home.x;
    r.steps = s.home.y;
    r.moves = min(goes, 1.0);
    r.afraid = clamp(goes - 1.0, 0.0, 1.0);
    return r;
}

// Turned forward and down about `at`: up is x, forward is y.
fn bowed(p: vec2<f32>, at: vec2<f32>, a: f32) -> vec2<f32> {
    let d = p - at;
    return at + vec2<f32>(d.x * cos(a) - d.y * sin(a), d.y * cos(a) + d.x * sin(a));
}

@vertex
fn vs(s: Roamer, shape: Corner) -> Varying {
    var none_: Varying;
    let is_led = s.home.w < 0.0;
    let far_ = select(s.home.w * 1.4 + abs(s.home.x) + abs(s.home.y) + s.more.w * 1.2, 0.0, is_led) + 120.0;
    if (beside(on_screen(s.place.xy) - vec2<f32>(0.0, s.place.z * door.zoom), far_)) { none_.position = nowhere(); return none_; }
    var p = vec3<f32>(shape.p.xyz) / 8192.0;
    let q = vec4<f32>(shape.q) / 8192.0;
    var n = shape.n.xyz;
    let part = shape.b.x;
    let w = vec2<f32>(shape.b.zw) / 255.0;
    let mine = f32(shape.b.y) / 255.0;
    let seed = s.more.x;
    let flies = s.more.w > 0.5;
    let time = door.time;

    var lift = 0.0;
    var tip = 0.0;
    var r: Roamed;
    if (flies) {
        r = circled(s);
        let side = r.steps;
        lift = s.more.w * (1.0 + 0.16 * sin(time * TAU * 47.0 / 3600.0 + seed * 9.0));
        let beats = mix(0.10, 1.0, smoothstep(-0.25, 0.35, sin(time * TAU * 311.0 / 3600.0 + seed * 50.0)));
        if (part == 4u) {
            let b = time * TAU * floor(2.4 + seed * 1.2) + seed * 30.0;
            let up = sin(b) * 0.62 * beats + 0.10;
            let on = sign(p.x);
            // The hand comes after the arm.
            let hand = (sin(b - 0.9) * 0.55 * beats - 0.12) * w.y;
            let k = up * w.x;
            let x1 = abs(p.x);
            let bend = max(x1 - q.w, 0.0);
            let arm = x1 - bend;
            p = vec3<f32>(on * (arm * cos(k) + bend * cos(k + hand)), p.y + arm * sin(k) + bend * sin(k + hand), p.z);
            n = normalize(vec3<f32>(-on * sin(k + hand) * sign(n.y), n.y, n.z));
        }
        tip = -side * 0.38;
        p = vec3<f32>(p.x * cos(tip) - p.y * sin(tip), p.y * cos(tip) + p.x * sin(tip), p.z);
        n = vec3<f32>(n.x * cos(tip) - n.y * sin(tip), n.y * cos(tip) + n.x * sin(tip), n.z);
    } else {
        if (is_led) { r = led(s); } else { r = roamed(s, 78.0 + 30.0 * seed); }
        let moves = r.moves;
        let steps = r.steps;
        let afraid = r.afraid;
        // Whoever is led says how low its head is.
        var grazes = (1.0 - moves) * (1.0 - afraid) * smoothstep(-0.45, -0.1, sin(time * TAU * (190.0 + floor(seed * 40.0)) / 3600.0 + seed * 60.0));
        if (is_led) { grazes = s.home.z; }
        let swing = max(moves * 0.42, afraid * 0.62);
        if (part == 2u) {
            // At a gallop the fore legs go together and the hind legs after them.
            let gallop = select(0.0, afraid, is_led);
            let a1 = TAU * (steps + mix(mine, select(0.4, 0.0, q.y > 0.0) + 0.08 * sign(p.x), step(0.5, gallop)));
            // Back on the ground, forward through the air with the knee bent.
            let hip = sin(a1) * swing;
            let knee = max(cos(a1), 0.0) * swing * 1.7;
            var yz = bowed(p.yz, q.zw, knee * w.y * select(1.0, -1.0, q.y > 0.0));
            yz = bowed(yz, q.xy, -hip * w.x);
            p = vec3<f32>(p.x, yz);
        }
        if (part == 1u) {
            let bow = mine * 3.14159 * grazes + 0.05 * sin(TAU * steps * 2.0) * moves - 0.06 * afraid;
            let back = bow * 0.42 + 0.05 * grazes * sin(time * TAU * 2.0 + seed * 20.0);
            var yz = bowed(p.yz, q.zw, -back * w.y);
            yz = bowed(yz, q.xy, bow * w.x);
            p = vec3<f32>(p.x + 0.10 * w.x * sin(time * TAU * 97.0 / 3600.0 + seed * 30.0) * (1.0 - moves) * p.y, yz);
            let nn = bowed(n.yz, vec2<f32>(0.0), bow * w.x - back * w.y);
            n = vec3<f32>(n.x, nn);
        }
        if (part == 3u) {
            let flick = sin(time * TAU * 1.0 + seed * 40.0) * smoothstep(0.2, 0.8, sin(time * TAU * 401.0 / 3600.0 + seed * 17.0));
            p.x += flick * w.x * 0.45 * max(q.x - p.y + 0.04, 0.05);
        }
        if (part != 7u) { p.y += abs(sin(TAU * steps)) * swing * select(0.05, 0.14, is_led && afraid > 0.5); }
    }

    var out: Varying;
    let size = s.place.w / 33.94;
    if (part == 7u) {
        // As long as the sun is low, away from it.
        let low = clamp(1.0 / max(numbers.sun.w, 0.35), 0.4, 2.2);
        let wide = select(0.42, 0.16, flies);
        var from_sun = normalize(vec2<f32>(0.28, -0.96));
        if (numbers.mood.x > 0.0 && numbers.sheet.w > 0.5) {
            let lamps = lamps_from(r.at);
            let way = vec2<f32>(lamps.x + lamps.y, lamps.y - lamps.x) * 0.70710678;
            from_sun = normalize(mix(from_sun, way, smoothstep(0.02, 0.16, lamps.z) * numbers.mood.x) + vec2<f32>(0.0001, 0.0));
        }
        let along = p.z * (0.55 + 0.30 * low) + select(0.30 * low, 0.0, flies);
        let t = (from_sun * along + vec2<f32>(from_sun.y, -from_sun.x) * p.x * wide) * size * (0.55 + s.own.z * 1.6);
        let g = r.at + vec2<f32>((t.x - t.y) * 24.0, (t.x + t.y) * 12.0);
        let high = s.place.z + dot(s.more.yz, g - s.place.xy);
        let screen = on_screen(g) - vec2<f32>(0.0, high * door.zoom);
        out.position = door_place(screen);
        out.position.z = how_deep(g, high + 0.6);
        out.c = vec3<f32>(0.0);
        out.n = vec4<f32>(p.x, p.z, 0.0, 0.0);
        out.at = vec4<f32>(screen, 1.0, s.tint.a * select(1.0, 0.5, flies));
        out.own = p;
        out.lamp = vec3<f32>(0.0);
        out.sun = over_ridge(s.own.x);
        return out;
    }
    let place = herd_place(s, r, p, lift);
    if (beside(place.xy, 60.0)) { none_.position = nowhere(); return none_; }
    out.position = door_place(place.xy);
    out.position.z = place.z;
    out.c = lit(shape.c.rgb) * lit(s.tint.rgb) * 4.0;
    out.n = vec4<f32>(herd_faces(r.way, n), shape.n.w);
    out.at = vec4<f32>(place.xy, 0.0, s.tint.a);
    out.own = vec3<f32>(shape.p.xyz) / 8192.0;
    out.lamp = vec3<f32>(0.0);
    if (numbers.sheet.w > 0.5 && !flies) {
        out.lamp = lamplight(r.at);
        if (numbers.mood.x > 0.0) { out.lamp = mix(out.lamp, lamps_on(r.at, 12.0, out.n.xyz, out.n.xyz, 1.0).on * 0.75, numbers.mood.x); }
    }
    out.sun = over_ridge(s.own.x);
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
