// ---- The life: the same in every life shader. Change it in life.part.wgsl.txt and run `node realm/scene/parts.mjs`.
// The beasts and birds of the open land. One record is one of them; its shape comes from realm/art/life.py. Where it goes is
// told by the clock alone: from place to place about its home, grazing between, or round and round in the air. It keeps away
// from whoever is among `spots`. It needs a depth buffer.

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

struct Beast {
    @location(0) place: vec4<f32>,  // the middle of its home on the ground, how far that is lifted, points to a metre
    @location(1) home: vec4<f32>,   // how far from its herd it keeps, across and down; which herd, 0 to 1; how far the herd roams
    @location(2) more: vec4<f32>,   // which of many it is, 0 to 1; how the ground rises across and down; how it goes: 0 on foot, or how high it flies
    @location(3) tint: vec4<f32>,   // unorm8, over 2
    @location(4) own: vec4<f32>,    // unorm8: how high the sun must stand to be seen from there; how fast it is, over 4 metres a second, or 40 in the air; its stride, over 4 metres; spare
}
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
// Seconds from one going to the next. An hour of the clock is a whole number of them.
const REST: f32 = 24.0;
const ROUNDS: f32 = 150.0;

fn chance(p: vec2<f32>) -> vec2<f32> {
    var q = fract(vec3<f32>(p.x, p.y, p.x) * vec3<f32>(0.1031, 0.1030, 0.0973));
    q += dot(q, q.yzx + 33.33);
    return fract((q.xx + q.yz) * q.zy);
}

// The `i`th place a herd goes to, about its home, in points.
fn goes_to(herd: f32, own: f32, i: f32) -> vec2<f32> {
    let k = i - floor(i / ROUNDS) * ROUNDS;
    let c = chance(vec2<f32>(k + 1.0, herd * 977.0 + 3.0));
    let o = chance(vec2<f32>(k + 211.0, own * 811.0 + 5.0)) - 0.5;
    let r = sqrt(c.x);
    return vec2<f32>(cos(c.y * TAU), sin(c.y * TAU) * 0.5) * r + o * vec2<f32>(0.30, 0.15);
}

// A way over the ground, in points, as the angle it is to the tiles.
fn angle_of(d: vec2<f32>) -> f32 { return atan2(d.x / 48.0 + d.y / 24.0, d.y / 24.0 - d.x / 48.0); }

fn round_to(a: f32, b: f32, k: f32) -> f32 {
    let d = b - a;
    return a + (d - TAU * floor(d / TAU + 0.5)) * k;
}

// Turned forward and down about `at`: up is x, forward is y.
fn bowed(p: vec2<f32>, at: vec2<f32>, a: f32) -> vec2<f32> {
    let d = p - at;
    return at + vec2<f32>(d.x * cos(a) - d.y * sin(a), d.y * cos(a) + d.x * sin(a));
}

@vertex
fn vs(s: Beast, shape: Corner) -> Varying {
    var p = vec3<f32>(shape.p.xyz) / 8192.0;
    let q = vec4<f32>(shape.q) / 8192.0;
    var n = shape.n.xyz;
    let part = shape.b.x;
    let w = vec2<f32>(shape.b.zw) / 255.0;
    let mine = f32(shape.b.y) / 255.0;
    let seed = s.more.x;
    let flies = s.more.w > 0.5;
    let time = door.time;

    var at = s.place.xy + s.home.xy;
    var lift = 0.0;
    var way = 0.0;
    var tip = 0.0;
    if (flies) {
        // Round and round, wider and narrower; a whole number of rounds to the hour.
        let wide = s.home.w * (0.75 + 0.25 * sin(time * TAU * 9.0 / 3600.0 * 5.0 + seed * 40.0));
        let speed = s.own.y * 40.0 * s.place.w;
        let turns = floor(speed * 3600.0 / (TAU * max(s.home.w, 1.0)) + 1.0);
        let side = select(-1.0, 1.0, fract(s.home.z * 7.0) > 0.5);
        let a = side * (time / 3600.0 * turns * TAU) + seed * 1.7 + s.home.z * TAU;
        at += vec2<f32>(cos(a), sin(a) * 0.5) * wide;
        way = angle_of(vec2<f32>(-sin(a), cos(a) * 0.5) * side);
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
        // The herd sets out together, each a little after another.
        let u = time / REST + s.home.z * 31.0;
        let i = floor(u);
        let f = fract(u) * REST - seed * 2.5;
        let a = goes_to(s.home.z, seed, i - 1.0) * s.home.w;
        let b = goes_to(s.home.z, seed, i) * s.home.w;
        let before = goes_to(s.home.z, seed, i - 2.0) * s.home.w;
        let far = length((b - a) * vec2<f32>(1.0, 2.0));
        let speed = s.own.y * 4.0 * s.place.w;
        let long = max(far / speed, 0.5) * 1.25;
        let k = clamp((f - 1.4) / long, 0.0, 1.0);
        // It sets off and stops softly.
        let gone = clamp(k + (sin(k * TAU) * -0.10) * step(0.0, k), 0.0, 1.0);
        at += mix(a, b, gone);
        let turning = smoothstep(0.2, 1.8, f);
        way = round_to(angle_of(a - before), angle_of(b - a), turning);
        var moves = smoothstep(0.0, 0.06, k) * (1.0 - smoothstep(0.94, 1.0, k));
        var steps = gone * far / (s.own.z * 4.0 * s.place.w);
        // It makes off from whoever comes near.
        var afraid = 0.0;
        let spots = i32(numbers.more.y + 0.5);
        for (var j = 0; j < 8; j++) {
            if (j >= spots) { break; }
            let d = (at - numbers.spots[j].xy) * vec2<f32>(1.0, 2.0);
            let r = max(length(d), 0.5);
            let reach = 78.0 + 30.0 * seed;
            let off = max(reach - r, 0.0);
            if (off > 0.0) {
                at += d / r * vec2<f32>(1.0, 0.5) * off * 1.5;
                steps += off * 1.5 / (s.own.z * 8.0 * s.place.w);
                let k2 = smoothstep(0.0, 14.0, off);
                way = round_to(way, angle_of(d * vec2<f32>(1.0, 0.5)), k2);
                afraid = max(afraid, k2);
            }
        }
        let grazes = (1.0 - moves) * (1.0 - afraid) * smoothstep(-0.45, -0.1, sin(time * TAU * (190.0 + floor(seed * 40.0)) / 3600.0 + seed * 60.0));
        let swing = max(moves * 0.42, afraid * 0.62);
        if (part == 2u) {
            let a1 = TAU * (steps + mine);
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
        if (part != 7u) { p.y += abs(sin(TAU * steps)) * swing * 0.05; }
    }

    let c = cos(way);
    let z = sin(way);
    var out: Varying;
    let size = s.place.w / 33.94;
    if (part == 7u) {
        // As long as the sun is low, away from it.
        let low = clamp(1.0 / max(numbers.sun.w, 0.35), 0.4, 2.2);
        let wide = select(0.42, 0.16, flies);
        let from_sun = normalize(vec2<f32>(0.28, -0.96));
        let along = p.z * (0.55 + 0.30 * low) + select(0.30 * low, 0.0, flies);
        let t = (from_sun * along + vec2<f32>(from_sun.y, -from_sun.x) * p.x * wide) * size * (0.55 + s.own.z * 1.6);
        let over = vec2<f32>((t.x - t.y) * 24.0, (t.x + t.y) * 12.0);
        let g = at + over;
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
    // Its right hand is up times forward.
    let t = vec2<f32>(p.x * c + p.z * z, p.z * c - p.x * z) * size;
    let m = vec3<f32>(n.x * c + n.z * z, n.z * c - n.x * z, n.y);
    let over = vec2<f32>((t.x - t.y) * 24.0, (t.x + t.y) * 12.0);
    let g = at + over;
    let ground = s.place.z + dot(s.more.yz, at + over - s.place.xy);
    let high = ground + lift + p.y * size * 29.394;
    let screen = on_screen(g) - vec2<f32>(0.0, high * door.zoom);
    out.position = door_place(screen);
    // A little in front of the ground it stands on, so that a foot level with it is not hidden when the ground is drawn after.
    out.position.z = how_deep(g, high + 0.3);
    out.c = lit(shape.c.rgb) * lit(s.tint.rgb) * 4.0;
    out.n = vec4<f32>(m, shape.n.w);
    out.at = vec4<f32>(screen, 0.0, s.tint.a);
    out.own = vec3<f32>(shape.p.xyz) / 8192.0;
    out.lamp = vec3<f32>(0.0);
    if (numbers.sheet.w > 0.5 && !flies) { out.lamp = lamplight(at); }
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
// ---- End of the life.

// The beasts' bodies: the shadow triangles are their own draw, so nothing here is `discard`ed.
@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    let fine = length(fwidth(v.own));
    let cover = min(v.at.w, 1.0) * door_cover(v.at.xy);
    // Without a sky it is shown as it was painted: none of the light and none of the grain is worked out.
    if (numbers.how.w < 0.5) { return vec4<f32>(v.c, 1.0) * cover; }
    var own = v.c;
    // Hair lies back along it; seen from far it is one colour.
    let hide = 1.0 - smoothstep(0.012, 0.05, fine);
    if (hide > 0.0) {
        let hair = grain(v.own * vec3<f32>(120.0, 120.0, 34.0)) * 0.6 + grain(v.own * vec3<f32>(260.0, 260.0, 60.0)) * 0.4;
        own *= mix(1.0, 0.62 + 0.76 * hair, hide);
    }
    own *= 0.86 + 0.28 * grain(v.own * 9.0);
    let n = normalize(v.n.xyz);
    let open = clamp(v.n.w, 0.0, 1.0);
    let face = max(dot(n, to_sun()) * 0.88 + 0.12, 0.0);
    let bright = numbers.sun.rgb * v.sun * face;
    let around = numbers.sky.rgb * (0.50 + 0.50 * n.z) * open * 1.15 + numbers.ground.rgb * (0.35 + 0.65 * (1.0 - n.z)) * (0.25 + 0.75 * open);
    let away = 1.0 - max(dot(n, to_eye()), 0.0);
    let turned = away * away * away;
    var light = own * (bright + around + v.lamp * (0.40 + 0.60 * open));
    light += (numbers.sun.rgb * v.sun * 0.05 + numbers.sky.rgb * 0.05) * turned * open;
    return vec4<f32>(as_seen(light), 1.0) * cover;
}
