// Clouds over a land: where nobody has been they lie thick, and thin out toward what is known; from high up a few more
// drift between the eye and the land, and their shadows go over it.
struct Corner {
    @location(0) at: vec2<f32>,  // in the world's points
    @location(1) cover: f32,  // 0 none to 1 closed
    @location(2) low: f32,  // how much mist would gather there: most over water and in hollows, none on heights
}

struct Numbers {
    sun: vec4<f32>,
    sky: vec4<f32>,
    ground: vec4<f32>,
    haze: vec4<f32>,
    how: vec4<f32>,
    drift: vec4<f32>,  // how much is drawn of what drifts
}
@group(0) @binding(3) var<uniform> numbers: Numbers;
@group(0) @binding(4) var noise: texture_2d_array<f32>;

struct Varying {
    @builtin(position) position: vec4<f32>,
    @location(0) at: vec2<f32>,
    @location(1) world: vec2<f32>,
    @location(2) cover: f32,
    @location(3) low: f32,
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

const MIST_FROM: f32 = 0.45; // 0..1.5 mist: how low land must lie to have it
const MIST_TORN: f32 = 0.55; // 0..2 mist: how torn it is
const MIST_FAR: f32 = 0.50; // 0..1 mist: how thick from afar
const CLOUDS_FROM: f32 = 0.50; // 0..1 how few clouds drift over the land

@vertex
fn vs(shape: Corner) -> Varying {
    let at = on_screen(shape.at);
    var out: Varying;
    out.position = door_place(at);
    out.at = at;
    out.world = shape.at;
    out.cover = shape.cover;
    out.low = shape.low;
    return out;
}

// A slow swell without a picture: -1 to 1.
fn swell(p: vec2<f32>) -> f32 {
    let a = sin(p.x + 1.7 * sin(p.y * 0.73 + 0.6)) * 0.5 + sin(p.y * 1.31 - 1.3 * sin(p.x * 0.57 + 2.1)) * 0.5;
    return a * 0.72 + 0.28 * sin(p.x * 2.3 + p.y * 1.9 + 1.4 * sin(p.y * 1.7 - p.x));
}

// The field of heads at `q`, points of the screen at the world's own size. It repeats, so two places of it are laid into
// one another, now more of this one and now of that, and nobody finds it twice.
fn heads(q: vec2<f32>, wind: vec2<f32>, dx: vec2<f32>, dy: vec2<f32>) -> vec3<f32> {
    let uv = q / 1500.0;
    let where_ = swell(uv * 1.9) * 2.4 + 3.0;
    let i = floor(where_);
    let f = where_ - i;
    let a = textureSampleGrad(noise, door_round, uv + wind + fract(sin(vec2<f32>(3.1, 7.7) * i) * 3.7), 0, dx * 0.8, dy * 0.8).rgb;
    let b = textureSampleGrad(noise, door_round, uv + wind + fract(sin(vec2<f32>(3.1, 7.7) * (i + 1.0)) * 3.7), 0, dx * 0.8, dy * 0.8).rgb;
    return mix(a, b, smoothstep(0.2, 0.8, f + (b.g - a.g) * 0.3));
}

// The few that drift over the open land: how bright, and how thick.
fn drifting(q: vec2<f32>, go: vec2<f32>, dx: vec2<f32>, dy: vec2<f32>) -> vec2<f32> {
    // By a reckoning, not from the picture: that has a seam, and a cloud must not end at a ruler's edge.
    let at = q / 1500.0 - go * 0.77;
    let there = smoothstep(CLOUDS_FROM, CLOUDS_FROM + 0.30, 0.5 + 0.5 * (swell(at * vec2<f32>(0.62, 1.10) + 1.3) * 0.62 + swell(at.yx * vec2<f32>(1.70, 0.93) + 4.1) * 0.38));
    if (there <= 0.0) { return vec2<f32>(0.0); }
    let k = heads(q * 0.55, -go * 0.42, dx * 0.55, dy * 0.55);
    return vec2<f32>(k.r, smoothstep(0.02, 0.85, there * 1.6 - (1.0 - k.g) * 0.95));
}

@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    let q = v.world;
    let wind = vec2<f32>(door.time, door.time * 0.4) * 0.00055;
    let dx = dpdx(q) / 1500.0;
    let dy = dpdy(q) / 1500.0;
    // From high up the heads are larger, or they would be gravel.
    let far_ = smoothstep(0.62, 0.22, door.zoom);
    // Sun on their heads, sky in their folds.
    let sunny = numbers.sun.rgb * (0.35 + 0.65 * smoothstep(0.0, 0.5, numbers.sun.w));
    let dim_ = numbers.sky.rgb * 0.55 + vec3<f32>(0.006, 0.008, 0.014);
    var out = vec4<f32>(0.0);
    // Over open land there is no head to look for, and most of the screen is that: nothing of the cloud is read.
    if (v.cover > 0.0) {
        var h = vec3<f32>(0.0);
        let covered = v.cover > 0.001;
        if (covered && far_ < 1.0) { h += heads(q, wind, dx, dy) * (1.0 - far_); }
        if (covered && far_ > 0.0) { h += heads(q * 0.36, wind * 0.5, dx * 0.36, dy * 0.36) * far_; }
        let torn = textureSampleBias(noise, door_round, q / 610.0 + wind * 5.0, 0, 0.0).b - 0.5;
        // Heads that stand high come first as the cover closes, and their rims are torn to wisps.
        let full = v.cover * 1.62 - (1.0 - h.g) * 0.80 + torn * 0.30 * (1.0 - v.cover);
        let a = smoothstep(0.02, 0.42, full) * smoothstep(0.0, 0.12, v.cover);
        // Light comes through where it is thin.
        let bright = clamp(h.r + (1.0 - a) * 0.30, 0.0, 1.0);
        let c = as_seen(dim_ * mix(0.35, 1.0, smoothstep(0.0, 0.52, bright)) + sunny * 0.62 * smoothstep(0.34, 1.0, bright));
        // The bank's shadow on the land in front of it; who walks under it still sees.
        let shade = smoothstep(0.02, 0.55, v.cover) * mix(0.38, 0.06, smoothstep(1.8, 3.0, door.zoom));
        out = vec4<f32>(c * a, a);
        out = vec4<f32>(out.rgb + vec3<f32>(0.006, 0.008, 0.016) * shade * (1.0 - a), a + shade * (1.0 - a));
    }

    let open = 1.0 - smoothstep(0.0, 0.4, v.cover);
    if (numbers.drift.x > 0.0 && open > 0.0) {
        // A few go over the open land: their shadows always, faint from close by, where one would lie over all there is to see; and themselves for who looks from high up.
        let go = vec2<f32>(door.time, door.time * 0.4) * 0.006;
        let s = drifting(q + vec2<f32>(-260.0, -330.0), go, dx, dy).y * mix(0.30, 0.10, smoothstep(1.6, 3.4, door.zoom)) * numbers.drift.x * open * (1.0 - numbers.sky.w * 0.5);
        out = vec4<f32>(out.rgb, 1.0 - (1.0 - out.a) * (1.0 - s * (1.0 - out.a)));
        let up = smoothstep(0.42, 0.14, door.zoom) * numbers.drift.x * open;
        if (up > 0.0) {
            let k = drifting(q, go, dx, dy);
            let w = k.y * up * 0.92;
            let cc = as_seen(dim_ * 0.85 + sunny * 0.62 * smoothstep(0.10, 0.90, k.x + (1.0 - k.y) * 0.3));
            out = vec4<f32>(cc * w + out.rgb * (1.0 - w), w + out.a * (1.0 - w));
        }
    }
    // What hangs in the air. Mist lies on water and in hollows and creeps with the wind, thin near by and in banks from
    // afar; the light of the hour is in it.
    if (open > 0.0 && numbers.haze.w > 0.01) {
        let t = door.time;
        let near_ = smoothstep(0.35, 2.2, door.zoom);
        let creep = swell(q * vec2<f32>(0.0042, 0.0085) + vec2<f32>(t * 0.030, -t * 0.012)) * 0.5 + 0.5;
        // Two long veils sliding over one another, both read blurred: sharp noise here looks like dirt on the glass.
        let veil = textureSampleBias(noise, door_round, q * vec2<f32>(0.50, 1.15) / 1500.0 + vec2<f32>(t * 0.0022, t * 0.0007), 0, 2.5).g;
        let wisp = textureSampleBias(noise, door_round, q * vec2<f32>(0.62, 1.55) / 1500.0 + vec2<f32>(-t * 0.0013, t * 0.0011) + 0.37, 0, 2.0).g;
        let lies = v.low * (0.80 + 0.40 * creep) + (veil + wisp - 1.0) * MIST_TORN;
        let thick = smoothstep(MIST_FROM, MIST_FROM + 1.15, lies) * numbers.haze.w * mix(MIST_FAR, 0.38, near_) * open;
        // Shafts: where the light is low it comes in beams between what stands in its way. Without shafts none is worked out.
        var beam = 0.0;
        var shaft = 0.0;
        if (numbers.how.z > 0.0) {
            let ray = q.y * 0.5 + q.x * 0.36;
            beam = smoothstep(0.12, 0.95, sin(ray * 0.0105 + 1.3 * sin(ray * 0.0037 + t * 0.021)) * 0.5 + 0.35 * sin(ray * 0.027 - t * 0.03 + 0.8) + 0.20);
            shaft = beam * (0.55 + 0.45 * swell(q * 0.0031 + vec2<f32>(t * 0.02, 0.0))) * numbers.how.z * open;
        }
        if (thick > 0.0) {
            let air = numbers.haze.rgb * (0.80 + 0.35 * creep) + numbers.sun.rgb * beam * numbers.how.z * 0.22;
            out = vec4<f32>(as_seen(air) * thick + out.rgb * (1.0 - thick), thick + out.a * (1.0 - thick));
        }
        // A beam is light added, not a cloth hung before the land.
        if (shaft > 0.0) {
            out = vec4<f32>(out.rgb + pow(max(numbers.sun.rgb, vec3<f32>(0.0)), vec3<f32>(0.6)) * shaft * 0.115 * (1.0 - out.a * 0.5), out.a);
        }
    }
    return out * door_cover(v.at);
}
