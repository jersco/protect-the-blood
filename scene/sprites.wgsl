// One thing in the world: a picture cut from the sheet, its shadow, a cloud of dust, or somebody's shadow on the ground.
struct Sprite {
    @location(0) place: vec4<f32>,  // where on the ground it stands, how far it is lifted, and how much nearer it counts
    @location(1) rect: vec4<f32>,  // from there, in points: to its left and top, and how large it is
    @location(2) uv: vec4<u32>,  // u16: from and to, in the sheet's pixels
    @location(3) tint: vec4<f32>,  // unorm8
    // 1 gives its own light, 2 is a mark (`marked`; which one is in the upper half), 4 sways in the wind, 8 turns about its middle, 16 is a cloud of dust, 32 is a
    // shadow, 64 shines by night alone, 128 lies on the ground; bits 8 to 15: how high the sun must stand to be seen from
    // there; the upper half: how far it is turned (65535: the one tree of a far wood; 65534: a small thing beside it).
    @location(4) flags: u32,
}

struct Numbers {
    sun: vec4<f32>,
    sky: vec4<f32>,
    ground: vec4<f32>,
    haze: vec4<f32>,
    how: vec4<f32>,
    sheet: vec4<f32>,  // wide, high, how dark it is 0 to 1, how many lamps
    lamps: array<vec4<f32>, 40>,  // where, how far they reach, how strong
    more: vec4<f32>,  // how dark shadows are, how many of `spots` there are, and where the one that is chosen stands
    spots: array<vec4<f32>, 8>,  // whom nothing may hide: where they stand, their lift, and 1 for a fire that clears its place
    forest: vec4<f32>,  // how large and dark the one tree of a far wood is, and how much of the small things beside it shows
}
@group(0) @binding(3) var<uniform> numbers: Numbers;
@group(0) @binding(4) var sheet: texture_2d<f32>;
@group(0) @binding(5) var chance: texture_2d_array<f32>;

struct Varying {
    @builtin(position) position: vec4<f32>,
    @location(0) uv: vec4<f32>,  // in the sheet's pixels; z, w: where in a cloud
    @location(1) @interpolate(flat) tint: vec4<f32>,
    @location(2) at: vec4<f32>,  // z, w: the point of the world
    @location(3) light: vec4<f32>,  // w: pixels of the screen to one of the sheet
    @location(4) @interpolate(flat) bounds: vec4<f32>,
    @location(5) @interpolate(flat) who: vec4<f32>,  // under 0 how it is lit; whether the sun reaches it; how tall a tree
    @location(6) @interpolate(flat) j0: vec4<f32>,  // a cloud's own number, under 0 somebody's shadow
    @location(7) @interpolate(flat) j1: vec4<f32>,  // of a long shadow: its foot, its width, how much longer
    @location(8) @interpolate(flat) j2: vec4<f32>,  // pixels of the sheet to a point
}

// Tints and light are given as the screen shows colours, and multiply pictures as amounts of light.
fn lit(c: vec3<f32>) -> vec3<f32> {
    return select(c / 12.92, pow((c + vec3<f32>(0.055)) / 1.055, vec3<f32>(2.4)), c > vec3<f32>(0.04045));
}

const TAU: f32 = 6.2831853;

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

@vertex
fn vs(s: Sprite, @builtin(vertex_index) i: u32) -> Varying {
    let corner = vec2<f32>(f32(i == 1u || i == 3u || i == 4u), f32(i == 2u || i == 4u || i == 5u));
    let tag = s.flags >> 16u;
    let tree = tag == 65535u;
    let minor = tag == 65534u;
    let grow = select(1.0, numbers.forest.x, tree);
    let dark = select(1.0, numbers.forest.y, tree);
    let veil = select(1.0, numbers.forest.w, minor);
    let rect = vec4<f32>(s.rect.xy * grow, s.rect.zw * grow);
    // From its foot. What stands faces the eye wherever that is; what lies is part of the ground.
    var spot = rect.xy + corner * rect.zw;
    let lies = (s.flags & 128u) != 0u;
    // Leaves give with the wind, the more the higher.
    if ((s.flags & 4u) != 0u && door.time > 0.0) {
        let high = 1.0 - corner.y;
        spot.x += high * high * rect.w * (0.012 * sin(door.time * 1.3 + s.place.x * 0.021 + s.place.y * 0.013) + 0.006 * sin(door.time * 3.1 + s.place.x * 0.11));
    }
    // A cloud is as high as it is wide, and rises from where it began.
    if ((s.flags & 16u) != 0u) {
        spot = rect.xy + rect.zw * vec2<f32>(0.5, 0.5) + (corner - vec2<f32>(0.5, 0.62)) * rect.z * vec2<f32>(1.0, 0.8);
    }
    let shadow = (s.flags & 32u) != 0u && numbers.how.w > 0.5;
    var thrown_ = vec4<f32>(0.0);
    if (shadow) {
        // A shadow is as long as the light is low. It falls to the right and away; what lies on this side of its foot stays.
        let d = spot;
        let long = clamp(0.95 / max(numbers.sun.w, 0.05), 0.72, 2.6);
        let along = max(d.x, 0.0);
        thrown_ = vec4<f32>(s.place.xy, max(rect.x + rect.z, 1.0), long);
        spot = d + vec2<f32>(1.0, -0.42) * along * (long - 1.0);
    }
    // Turned about its middle as it tumbles, or about its foot as a felled tree is.
    let turned = select(f32(tag) / 65536.0 * TAU, 0.0, (s.flags & 34u) != 0u || tree || minor);
    if (turned != 0.0) {
        let about = rect.xy + rect.zw * vec2<f32>(0.5, select(0.96, 0.5, (s.flags & 8u) != 0u));
        let d = spot - about;
        spot = about + vec2<f32>(d.x * cos(turned) - d.y * sin(turned), d.x * sin(turned) + d.y * cos(turned));
    }
    let shade = lies && (s.flags & 16u) != 0u;
    if (shade) {
        // The soft shadow of somebody, as wide as `rect` and longer the lower the sun is.
        let long = rect.w * clamp(0.80 / max(numbers.sun.w, 0.05), 0.45, 1.9);
        spot = vec2<f32>(0.95, -0.26) * (corner.y * 1.15 - 0.15) * long + vec2<f32>(0.48, 0.44) * (corner.x - 0.5) * rect.z;
    }
    var at = on_screen(s.place.xy) + spot * door.zoom;
    if (lies) { at = on_screen(s.place.xy + spot); }
    at.y -= s.place.z * door.zoom;
    var deep = how_deep(s.place.xy + spot, s.place.z + 90.0 + 3.0 * s.place.w);
    // Upright, and no part of it before its foot under the ground.
    if (!lies) { deep = how_deep(s.place.xy, s.place.z - spot.y + 3.0 * s.place.w + 4.0 * max(rect.y + rect.w, 0.0)); }
    // What stands before somebody who must be seen is seen through, and lies behind them for whatever is drawn later.
    var left_ = select(1.0, numbers.more.x, (s.flags & 32u) != 0u);
    let spots_ = i32(numbers.more.y + 0.5);
    for (var k = 0; k < 8; k++) {
        if (k >= spots_) { break; }
        let who_ = numbers.spots[k];
        let away = s.place.xy - who_.xy;
        let d = vec2<f32>(dot(door.orbit.xy, laid(away)), dot(door.orbit.zw, laid(away)));
        if (lies) {
            if (who_.w > 0.5 && (s.flags & 32u) != 0u && abs(d.x) < 46.0 && d.y > -6.0 && d.y < 78.0) { left_ = 0.0; }
            continue;
        }
        if (d.y <= 0.0 || d.y > 130.0) { continue; }
        let corner_ = vec2<f32>(d.x, d.y - s.place.z + who_.z) + rect.xy;
        let aside = max(corner_.x - 11.0, -11.0 - corner_.x - rect.z);
        let above = max(corner_.y, -23.0 - corner_.y - rect.w);
        let off = max(max(aside / 26.0, above / 16.0), 1.0 - d.y / 2.5);
        if (off < 1.0) {
            left_ = min(left_, 0.05 + 0.95 * max(off, 0.0));
            // Laid down, a little over the ground that is seen there: before that, and behind who stands on it.
            deep = how_deep(s.place.xy, s.place.z + 3.0 * (spot.y + 1.5));
        }
    }
    let uv = vec4<f32>(s.uv);
    var out: Varying;
    out.position = door_place(at);
    out.position.z = deep;
    out.at = vec4<f32>(at, s.place.xy + spot - vec2<f32>(0.0, select(s.place.z, 0.0, shadow)));
    out.tint = vec4<f32>(lit(s.tint.rgb) * dark, s.tint.a * left_ * veil);
    out.who = vec4<f32>(-1.0, 0.0, 1.0, 0.0);
    // What has leaves lets the light through: a wood is not a dark mass by day.
    if ((s.flags & 4u) != 0u) {
        // Woods are not one green: warmer here, bluer there, and whole stands of it darker.
        let tall = smoothstep(18.0, 34.0, rect.w);
        let place = vec2<f32>(s.place.x, s.place.y * 2.0);
        let stand_ = grain(vec3<f32>(place * 0.0036, 5.0)) - 0.5;
        let one = fract(sin(dot(floor(place), vec2<f32>(12.99, 78.23))) * 43758.5) - 0.5;
        let hue = mix(vec3<f32>(0.70, 0.96, 0.84), vec3<f32>(1.20, 1.04, 0.66), clamp(0.5 + stand_ * 1.7 + one * 0.55, 0.0, 1.0));
        out.tint = vec4<f32>(out.tint.rgb * mix(vec3<f32>(1.0), hue * (1.06 + stand_ * 0.35 + one * 0.28), tall), out.tint.a);
        out.who.w = tall;
    }
    out.light = vec4<f32>(1.0);
    out.bounds = vec4<f32>(min(uv.xy, uv.zw), max(uv.xy, uv.zw));
    out.uv = vec4<f32>(mix(uv.xy, uv.zw, corner), 0.0, 0.0);
    out.j0 = vec4<f32>(0.0); out.j1 = vec4<f32>(0.0); out.j2 = vec4<f32>(0.0);
    out.j1 = thrown_;
    if (shadow) { out.j2.x = abs(uv.z - uv.x) / rect.z; }
    if ((s.flags & 16u) != 0u) { out.uv = vec4<f32>(out.uv.xy, corner * 2.0 - vec2<f32>(1.0)); }
    out.j0.x = f32((s.flags >> 4u) & 1u) * (1.0 + fract(s.place.y * 0.37) * 40.0) * select(1.0, -1.0, shade);
    if ((s.flags & 2u) != 0u) {
        out.uv = vec4<f32>(corner, corner * 2.0 - vec2<f32>(1.0));
        // How long ago it came, in seconds: `uv.x` counts hundredths in a clock of ten minutes, from 1; 0 is long ago.
        let came = (f32(s.uv.x) - 1.0) * 0.01;
        let ten = door.time - 600.0 * floor(door.time / 600.0);
        let age = ten - came + select(0.0, 600.0, ten < came - 1.0);
        out.j0 = vec4<f32>(0.0, 0.0, f32(s.flags >> 16u), select(max(age, 0.0), 100.0, s.uv.x == 0u));
        out.light = vec4<f32>(1.0, 1.0, 1.0, rect.z * door.zoom * 0.5);
        return out;
    }
    if (numbers.more.z > 0.0 && !shadow && abs(s.place.x - numbers.more.z) < 0.6 && abs(s.place.y - numbers.more.w) < 0.6) { out.j0.y = 1.0; }
    if ((s.flags & 1u) == 0u) {
        // Lit as the ground it stands on is.
        var here = s.place.xy + vec2<f32>(door.orbit.x, -door.orbit.z) * spot.x;
        if (lies) { here = s.place.xy + spot; }
        out.light = vec4<f32>(1.0);
        out.who.x = -1.0;
        // Whether the sun is over the ridge from here.
        out.who.y = over_ridge(f32((s.flags >> 8u) & 255u) / 255.0);
        // Without a sky nothing is lit by lamps, so they are not asked for.
        if (numbers.how.w >= 0.5) { out.light = vec4<f32>(lamplight(here), 1.0); out.who.x = -2.0; }
        if (shadow) { out.who.x = -3.0; out.who.z = out.who.y; }
    }
    // Lit windows and the light they throw come up with the dark.
    if ((s.flags & 64u) != 0u) { out.tint.a *= numbers.ground.w; }
    out.light.w = door.zoom * door.scale * abs(rect.z / max(abs(uv.z - uv.x), 1.0));
    return out;
}

// The same on the flat, from a picture of chance: cheap enough for every pixel (see surface.wgsl).
fn speck(p: vec2<f32>) -> f32 {
    let i = floor(p);
    let f = p - i;
    return textureSampleLevel(chance, door_round, (i + f * f * (3.0 - 2.0 * f) + 0.5) / 256.0, 0, 0.0).r;
}

fn dice(p: vec3<i32>) -> f32 {
    var h = u32(p.x) * 374761393u + u32(p.y) * 668265263u + u32(p.z) * 2147483647u;
    h = (h ^ (h >> 13u)) * 1274126177u;
    h = h ^ (h >> 16u);
    return f32(h & 65535u) / 65535.0;
}

fn grain(p: vec3<f32>) -> f32 {
    let i = vec3<i32>(floor(p));
    let f = fract(p);
    let u = f * f * (3.0 - 2.0 * f);
    let a = mix(mix(dice(i), dice(i + vec3<i32>(1, 0, 0)), u.x), mix(dice(i + vec3<i32>(0, 1, 0)), dice(i + vec3<i32>(1, 1, 0)), u.x), u.y);
    let b = mix(mix(dice(i + vec3<i32>(0, 0, 1)), dice(i + vec3<i32>(1, 0, 1)), u.x), mix(dice(i + vec3<i32>(0, 1, 1)), dice(i + vec3<i32>(1, 1, 1)), u.x), u.y);
    return mix(a, b, u.z);
}

// The light on the one that is chosen.
const CHOSEN: vec3<f32> = vec3<f32>(1.0, 0.70, 0.26);

// ---- A picture ----

// The sheet's picture by a cubic of its sixteen nearest pixels, so that it is not smeared where it is seen larger than
// it was painted, and its outline drawn tighter. Taken in five looks (Sigg and Hadwiger's way, and
// without its corners).
fn sharp(uv: vec2<f32>, bounds: vec4<f32>, grown: f32) -> vec4<f32> {
    let low = bounds.xy + vec2<f32>(0.5);
    let high = bounds.zw - vec2<f32>(0.5);
    let i = floor(uv - 0.5) + 0.5;
    let f = uv - i;
    let w0 = f * (-0.5 + f * (1.0 - 0.5 * f));
    let w1 = 1.0 + f * f * (-2.5 + 1.5 * f);
    let w2 = f * (0.5 + f * (2.0 - 1.5 * f));
    let w3 = f * f * (-0.5 + 0.5 * f);
    let w12 = w1 + w2;
    let a = clamp(i - 1.0, low, high) / numbers.sheet.xy;
    let b = clamp(i + w2 / w12, low, high) / numbers.sheet.xy;
    let c = clamp(i + 2.0, low, high) / numbers.sheet.xy;
    var sum = vec4<f32>(0.0);
    var lo = vec4<f32>(9.0);
    var hi = vec4<f32>(0.0);
    let mid = took(vec2<f32>(b.x, b.y));
    sum += mid * w12.x * w12.y;
    let l = took(vec2<f32>(a.x, b.y));
    let r = took(vec2<f32>(c.x, b.y));
    let u = took(vec2<f32>(b.x, a.y));
    let d = took(vec2<f32>(b.x, c.y));
    sum += l * w0.x * w12.y + r * w3.x * w12.y + u * w12.x * w0.y + d * w12.x * w3.y;
    // The four corners weigh next to nothing: what they had is shared out among the rest.
    sum /= w12.x * w12.y + (w0.x + w3.x) * w12.y + w12.x * (w0.y + w3.y);
    lo = min(mid, min(min(l, r), min(u, d)));
    hi = max(mid, max(max(l, r), max(u, d)));
    // Contrast taken up where it is small, as an eye takes it for sharpness.
    let more = clamp(grown - 1.0, 0.0, 1.0) * 0.55;
    var out = sum + (sum - (l + r + u + d) * 0.25) * more;
    out = clamp(out, lo * 0.86, hi * 1.10 + vec4<f32>(0.002));
    return max(out, vec4<f32>(0.0));
}

fn took(uv: vec2<f32>) -> vec4<f32> {
    let c = textureSampleLevel(sheet, door_edge, uv, 0.0);
    return vec4<f32>(c.rgb * c.a, c.a);
}

// A cloud of dust: lumps that roll as it spreads, light where the sky falls on them.
fn dust(v: Varying) -> vec4<f32> {
    let p = v.uv.zw;
    let roll = vec3<f32>(p.x * 2.1, p.y * 1.7 + door.time * 0.9, v.j0.x * 3.7);
    let n = grain(roll) * 0.55 + grain(roll * 2.3 + vec3<f32>(5.0, 1.0, 0.0)) * 0.30 + grain(roll * 5.1) * 0.15;
    let thick = smoothstep(0.02, 0.62, 1.0 - dot(p, p) + (n - 0.60) * 1.9);
    let a = thick * v.tint.a * (1.0 - smoothstep(0.75, 1.0, dot(p, p)));
    let bright = mix(0.42, 1.10, clamp(0.45 - p.y * 0.42 + (n - 0.5) * 1.3, 0.0, 1.0));
    let c = vec3<f32>(0.86, 0.73, 0.57) * bright * v.tint.rgb * a;
    var seen = c;
    if (numbers.how.w > 0.5) { seen = as_seen(as_light(c / max(a, 0.001)) * (numbers.sun.rgb * 0.7 * v.who.y + numbers.sky.rgb + v.light.rgb)) * a; }
    return vec4<f32>(seen, a);
}

// A line of `wide` points of the screen where `d` is 0, `d` in points too, with a dark edge that shows it on bright ground.
fn line_of(d: f32, wide: f32) -> vec2<f32> {
    let e = abs(d) - wide * 0.5;
    return vec2<f32>(1.0 - smoothstep(-0.4, 0.8, e), (1.0 - smoothstep(0.0, 3.4, e)) * 0.72);
}

// Light over a darker edge, as one colour with what covers in its last.
fn inked(dye: vec3<f32>, bright: f32, dark: f32) -> vec4<f32> {
    let b = clamp(bright, 0.0, 1.0);
    return vec4<f32>(dye * b, b + (1.0 - b) * clamp(dark, 0.0, 1.0));
}

const SPRING_STIFF: f32 = 15.0; // 8..24 how soon a mark that comes is at rest
const SPRING_SWING: f32 = 21.0; // 0..30 how much it goes past its place on the way

// From 0 to 1 in a quarter of a second, a little past it and back: how all that answers the hand moves.
fn sprung(t: f32) -> f32 { return 1.0 - exp(-SPRING_STIFF * t) * cos(SPRING_SWING * t); }

// What shows who is chosen and where they go: 1 a ring under somebody, 2 the edge of a lot, 3 where they are bound, 4 an
// arrow over it, 5 what a mouse is over, 6 a wave from what was put down. All of it moves by the door's clock, and
// springs in from when it came.
fn marked(v: Varying) -> vec4<f32> {
    let p = v.uv.zw;
    let half = v.light.w;   // points of the screen from the middle to the edge
    let kind = v.j0.z;
    let age = v.j0.w;
    let into = sprung(age);
    let flash = exp(-9.0 * age);
    let beat = fract(select(door.time, age, age < 90.0) * 0.72);
    let a = v.tint.a * smoothstep(-0.02, 0.05, age);
    if (kind < 1.5) {
        let d = length(p) * half;
        // It closes round them from outside, and throws off a bright wave as it does.
        let r = half * mix(0.96, 0.60, into);
        let ring = line_of(d - r, clamp(half * 0.09, 1.6, 4.0) * (1.0 + flash));
        let burst = line_of(d - half * mix(0.55, 0.99, 1.0 - exp(-11.0 * age)), 3.0).x * flash;
        // Two arcs that go round outside it, and a wave that runs out from it.
        let way = atan2(p.y, p.x) + door.time * 1.5 - 4.0 * exp(-6.0 * age);
        let arc = line_of(d - half * 0.80, clamp(half * 0.07, 1.4, 3.4)) * smoothstep(0.15, 0.45, cos(way * 2.0));
        let wave = line_of(d - half * mix(0.60, 0.98, beat), 1.6).x * (1.0 - beat) * 0.55;
        let floor_ = ((1.0 - smoothstep(half * 0.1, half * 0.62, d)) * 0.10 + smoothstep(half * 0.30, half * 0.60, d) * step(d, r) * 0.22) * (1.0 + 2.5 * flash);
        return inked(v.tint.rgb, max(max(ring.x, arc.x), max(max(wave, burst), floor_)), max(ring.y, arc.y)) * a;
    }
    if (kind < 2.5) {
        // Straight edges, the corners heavier and a little out from it, in and out as it breathes.
        let breath = 0.5 + 0.5 * sin(door.time * 3.4);
        let d = (abs(p.x) + abs(p.y)) * half * 0.70;
        // The corners shoot in from outside and grip it; the edge follows from within.
        let at = half * 0.70 * mix(1.02, 0.84 + 0.05 * breath * min(age * 2.0, 1.0), into);
        let thin = line_of(d - half * 0.70 * mix(0.45, 0.80, into), 1.8) * vec2<f32>(0.75, 0.8);
        let near = max(abs(p.x), abs(p.y));
        let thick = line_of(d - at, clamp(half * 0.035, 2.6, 6.0) * (1.0 + 0.8 * flash)) * smoothstep(0.55, 0.60, near);
        let wave = line_of(d - half * 0.70 * mix(0.80, 1.0, beat), 1.6).x * (1.0 - beat) * 0.6;
        let floor_ = smoothstep(half * 0.30, half * 0.56, d) * step(d, half * 0.56) * 0.20 + step(d, half * 0.56) * 0.38 * flash;
        return inked(v.tint.rgb, max(max(thin.x, thick.x), max(wave, floor_)), max(thin.y, thick.y)) * a;
    }
    if (kind < 3.5) {
        // It draws in to the place, again and again.
        let d = length(p) * half;
        let ring = line_of(d - half * mix(0.95, 0.35, beat), clamp(half * 0.07, 1.4, 3.4)) * smoothstep(0.0, 0.25, beat) * (1.0 - smoothstep(0.8, 1.0, beat));
        let dot_ = line_of(max(d - half * 0.12 * into, 0.0), 2.0);
        // The order was heard: one bold ring snaps shut on the place at once, and four darts fly in with it.
        let snap = line_of(d - half * mix(0.97, 0.20, 1.0 - exp(-12.0 * age)), 4.5) * exp(-5.0 * age);
        let q = abs(vec2<f32>(p.x + p.y, p.x - p.y)) * 0.7071 * half;
        let far = half * mix(0.95, 0.30, clamp(into, 0.0, 1.2));
        let dart_ = max(line_of(q.x, 5.0) * step(abs(q.y - far), half * 0.13), line_of(q.y, 5.0) * step(abs(q.x - far), half * 0.13)) * exp(-4.0 * age);
        return inked(v.tint.rgb, max(max(ring.x, dot_.x), max(snap.x, dart_.x)), max(max(ring.y, dot_.y), max(snap.y, dart_.y))) * a;
    }
    if (kind > 5.5) {
        // One wave along the ground, from the edge of what was put down.
        let d = (abs(p.x) + abs(p.y)) * half * 0.70;
        let out_ = 1.0 - exp(-7.0 * age);
        let left_ = max(1.0 - age / 0.45, 0.0);
        let front = line_of(d - half * 0.70 * mix(0.42, 0.98, out_), 2.0 + 5.0 * left_);
        let back = line_of(d - half * 0.70 * mix(0.30, 0.80, out_), 1.6).x * 0.5;
        let floor_ = step(d, half * 0.70 * mix(0.42, 0.98, out_)) * 0.30 * left_;
        return inked(v.tint.rgb, max(max(front.x, back), floor_), front.y * 0.5) * v.tint.a * left_ * left_;
    }
    if (kind > 4.5) {
        // Quiet: only the corners, and a breath of light on the ground.
        let d = (abs(p.x) + abs(p.y)) * half * 0.70;
        let at = half * 0.70 * mix(0.92, 0.82, into);
        let near = max(abs(p.x), abs(p.y));
        let edge = line_of(d - at, 2.2) * smoothstep(0.50, 0.62, near);
        return inked(v.tint.rgb, max(edge.x * 0.9, step(d, at) * 0.10), edge.y * 0.7) * a;
    }
    // An arrow that points down, and rises and sinks.
    // It drops in, bounces twice and then only bobs.
    let up = 0.16 * (0.5 + 0.5 * sin(door.time * 5.0)) * min(age * 1.5, 1.0) + 0.36 * exp(-7.0 * age) * abs(cos(13.0 * age));
    let q = vec2<f32>(abs(p.x), p.y - 0.62 + up);
    // A kite: wide at the top, its point at the foot.
    let wing = max(q.x * 0.80 + q.y * 0.60, -q.y - q.x * 0.35 - 0.62) * half;
    let bright = 1.0 - smoothstep(-0.8, 0.4, wing);
    let dark = (1.0 - smoothstep(0.4, 3.2, wing)) * 0.6;
    return inked(v.tint.rgb * mix(1.15, 0.80, step(0.0, p.x)), bright, dark) * a;
}

@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    if (v.j0.z > 0.5) { return marked(v) * door_cover(v.at.xy); }
    if (v.j0.x < 0.0) {
        // Somebody's shadow: soft all round, softer the farther from their feet. It needs no picture.
        let on = v.uv.zw * vec2<f32>(1.0, 0.5) + vec2<f32>(0.0, 0.5);
        let wide = abs(on.x) / mix(0.75, 1.0, on.y);
        let dark = smoothstep(1.0, mix(0.35, 0.0, on.y), wide) * smoothstep(1.0, 0.45, on.y) * smoothstep(0.0, 0.10, on.y);
        let sunny = smoothstep(0.02, 0.35, dot(numbers.sun.rgb, vec3<f32>(0.4)) + 0.12 * numbers.sky.w);
        return vec4<f32>(numbers.sky.rgb * 0.05, 1.0) * dark * (0.16 + 0.50 * v.who.y * sunny) * v.tint.a * door_cover(v.at.xy);
    }
    if (v.j0.x > 0.0) { return dust(v) * door_cover(v.at.xy); }
    var from_ = v.uv.xy;
    let long_ = v.who.x < -2.5 && v.j1.w > 1.0 && v.at.z > v.j1.x - 2.0;
    if (long_ && v.at.z > v.j1.x) {
        // A long shadow grows from its far end: close by what throws it, it stays as it is.
        let more_ = v.j1.w - 1.0;
        let wide = v.j1.z;
        let was = (v.at.z - v.j1.x) / v.j1.w;
        let x = (sqrt(1.0 + 4.0 * more_ * v.j1.w * was / wide) - 1.0) * wide / (2.0 * more_);
        from_ = clamp(from_ + vec2<f32>(x - was, -0.42 * more_ * (was - x * x / wide)) * v.j2.x, v.bounds.xy, v.bounds.zw);
    }
    var small = textureSampleGrad(sheet, door_edge, from_ / numbers.sheet.xy, dpdx(v.uv.xy) / numbers.sheet.xy, dpdy(v.uv.xy) / numbers.sheet.xy);
    // Half of every tree's square is air: said as soon as its one picture is read, or after a long shadow's others.
    if (!long_) {
        if (small.a <= 0.004) { discard; }
    } else {
        // Where the painting left out what the thing itself covers, there is shadow as well: whatever lies between a shadow
        // and the foot of what throws it is in it, but nothing aside of that line.
        let f_ = v.at.zw - v.j1.xy;
        let within = (1.0 - smoothstep(0.55, 1.0, abs(f_.y + 0.42 * f_.x) / (3.0 + 0.45 * max(f_.x, 0.0)))) * smoothstep(-2.0, 5.0, f_.x);
        for (var k = 1; k < 5; k++) {
            let on_ = from_ + vec2<f32>(1.0, -0.42) * v.j1.z * v.j2.x * 0.13 * f32(k);
            if (on_.x < v.bounds.z && on_.y > v.bounds.y) { small = max(small, textureSampleLevel(sheet, door_edge, on_ / numbers.sheet.xy, 0.0) * within); }
        }
        if (small.a <= 0.004) { discard; }
    }
    let grown = v.light.w;
    var c = vec4<f32>(small.rgb * small.a, small.a);
    // Sharpening and its grain come in softly from a little over the sheet's own size (1.4 to 1.7).
    let crisp = select(0.0, smoothstep(1.40, 1.70, grown), !long_);
    if (crisp > 0.0) {
        let up = sharp(from_, v.bounds, grown);
        // Its outline: half a pixel of the screen wide, however far it is enlarged.
        let tight = clamp((grown - 1.0) * 0.8, 0.0, 1.0);
        let hard = clamp((up.a - 0.5) * mix(1.0, grown * 0.8, tight) + 0.5, 0.0, 1.0);
        let solid = smoothstep(0.55, 0.85, max(small.a, up.a));
        let a = mix(up.a, hard, tight * step(0.35, up.a) * solid);
        let crisp_c = vec4<f32>(up.rgb * (a / max(up.a, 0.001)), a);
        // And the grain that the painting was too small to hold: only where its weight is not yet nothing.
        let grain_w = clamp((grown - 1.4) * 0.6, 0.0, 1.0);
        var gain = 1.0;
        if (grain_w > 0.0) {
            let g = speck(v.at.zw * 3.1) * 0.6 + speck(v.at.zw * 7.3 + 90.0) * 0.4 - 0.5;
            gain = 1.0 + g * 0.34 * grain_w;
        }
        c = mix(c, vec4<f32>(crisp_c.rgb * gain, crisp_c.a), crisp);
    }
    var dye = v.tint.rgb;
    if (v.who.w > 0.0) {
        // Leaves take the colour of their stand and of the season; the trunk, which is grey or brown, does not.
        let most = max(c.r, max(c.g, c.b));
        let leaf = smoothstep(0.18, 0.42, (most - min(c.r, min(c.g, c.b))) / max(most, 0.001)) * smoothstep(-0.10, 0.02, (c.g - c.r) / max(most, 0.001) + 0.06);
        dye = mix(vec3<f32>(dot(dye, vec3<f32>(0.3, 0.55, 0.15))), dye, mix(1.0, leaf, v.who.w));
    }
    c *= vec4<f32>(dye * v.tint.a, v.tint.a);
    if (v.who.x < -2.5) {
        // The sky still falls into a shadow, and where no sun comes there is none.
        return vec4<f32>(numbers.sky.rgb * 0.05, 1.0) * c.a * mix(0.86, 0.62, numbers.sky.w) * v.who.z * smoothstep(0.02, 0.35, dot(numbers.sun.rgb, vec3<f32>(0.4))+ 0.12 * numbers.sky.w) * door_cover(v.at.xy);
    }
    if (v.who.x > -1.5 || c.a <= 0.002) { return c * door_cover(v.at.xy); }

    // What is painted is lit from the left already, as at noon. Its bright parts are those the sun reaches, and take the
    // sun's colour; its dark ones see the sky alone.
    let own_ = c.rgb / max(c.a, 0.001);
    let much = dot(own_, vec3<f32>(0.3, 0.55, 0.15));
    var own = as_light(own_);
    let size = max(v.bounds.zw - v.bounds.xy, vec2<f32>(1.0));
    let on = (v.uv.xy - v.bounds.xy) / size;
    let low = 1.0 - smoothstep(0.15, 1.1, numbers.sun.w);
    if (numbers.how.y > 0.0) {
        // Snow lies on what faces up: the painting has that bright, and high.
        let flake = speck(v.at.zw * 0.31) * 0.6 + speck(v.at.zw * 1.3 + 40.0) * 0.4;
        let held = smoothstep(0.13, 0.42, much + (flake - 0.5) * 0.30) * smoothstep(1.02, 0.35, on.y) * smoothstep(0.1, 0.8, numbers.how.y) * mix(0.55, 0.86, v.who.w);
        own = mix(own, vec3<f32>(0.50, 0.545, 0.62), held);
    }
    let reached = smoothstep(0.05, 0.42, much);
    // A low sun lights the side it comes from, and the tops longest.
    let sun_ = sun_side();
    let side = mix(1.0, 1.0 + 1.31 * sun_.x * (on.x - 0.5) + 0.35 * (0.5 - on.y), low) * (1.0 + 0.28 * (sun_.y - 0.481));
    let bright = numbers.sun.rgb * v.who.y * mix(0.42, 1.0, reached) * side * 0.88;
    let round = numbers.sky.rgb * (1.12 - 0.42 * on.y) + numbers.ground.rgb * 0.45 * on.y;
    // Under a crown it is dark, and its top stands in the open.
    let under = mix(1.0, mix(1.16, 0.34, smoothstep(0.25, 0.95, on.y)), v.who.w);
    var light = own * ((bright + round) * under + v.light.rgb * (0.35 + 1.10 * on.y));
    // The edge toward sun or moon catches it: what stands is cut out of what is behind it.
    let step_ = vec2<f32>(1.48 * sun_.x, -0.9) * max(1.0 / max(grown, 0.3), 1.0);
    let beyond = textureSampleLevel(sheet, door_edge, clamp(v.uv.xy + step_, v.bounds.xy, v.bounds.zw) / numbers.sheet.xy, 0.0).a;
    let rim = clamp(small.a - beyond, 0.0, 1.0);
    light += numbers.sun.rgb * v.who.y * rim * (0.05 + own * 1.4) * mix(0.35, 1.25, max(low, numbers.sky.w));
    if (v.j0.y > 0.5) { light = light * 1.15 + CHOSEN * (own * 0.9 + 0.05 + 0.8 * rim) * (0.30 + 0.24 * sin(door.time * 4.2)); }
    return vec4<f32>(as_seen(light), 1.0) * c.a * door_cover(v.at.xy);
}
