// ---- The solid: the same in every solid shader. Change it in solids.part.wgsl.txt and run `node realm/scene/parts.mjs`.
// What is built, as shapes: houses, walls, sites, ruins and rocks. One record is one of them where it stands; its shape
// comes from realm/art/solid.py, and each corner knows how open the sky over it is and how high the sun must stand to
// reach it. It needs a depth buffer.

struct Numbers {
    sun: vec4<f32>,
    sky: vec4<f32>,
    ground: vec4<f32>,
    haze: vec4<f32>,
    how: vec4<f32>,
    sheet: vec4<f32>,  // how many stuffs come after the last, spare, how dark it is 0 to 1, how many lamps
    lamps: array<vec4<f32>, 40>,  // where, how far they reach, how strong
    more: vec4<f32>,  // spare, how many of `spots` there are, and where the one that is chosen stands
    spots: array<vec4<f32>, 8>,  // whom nothing may hide: where they stand, their lift, and 1 for a fire
}
@group(0) @binding(3) var<uniform> numbers: Numbers;
@group(0) @binding(4) var stuff: texture_2d_array<f32>;  // how high it is in its alpha

struct Solid {
    @location(0) place: vec4<f32>,  // where on the ground its foot is, how far it is lifted, how large it is
    @location(1) when: vec4<f32>,   // on the door's clock when it begins to move, seconds from its first piece to its last, which way (1 comes together, 2 comes apart, 3 sinks), how much nearer it counts
    @location(2) tint: vec4<f32>,   // unorm8, over 2
    @location(3) own: vec4<f32>,    // unorm8: its town's colour; the last how high the sun must stand to be seen from there
    @location(4) red: f32,          // 1 in red stone
    @location(5) play: vec4<f32>,   // how it answers: 0 none, 1 give, 2 pop, 3 shake, 4 held; when it begins; its angle, or how far off it still is
}
struct Corner {
    @location(6) p: vec4<i32>,  // i16: in tiles over 4096, y up; and which piece of it: how high that lies over 255, 128 times, and one of 128
    @location(7) n: vec4<f32>,  // snorm8, the last how open the sky is
    @location(8) uv: vec2<i32>, // i16: over 2048
    @location(9) b: vec4<u32>,  // u8: of what it is, how high the sun must stand over 2.5, and 1 a window, 2 the town's cloth, 4 fire, 8 metal
}
struct Varying {
    @builtin(position) position: vec4<f32>,
    @location(0) uv: vec2<f32>,
    @location(1) n: vec4<f32>,
    @location(2) at: vec4<f32>,     // on the screen, how high in tiles, what is left of it
    @location(3) world: vec3<f32>,  // in tiles
    @location(4) lamp: vec3<f32>,
    @location(5) dark: f32,
    @location(6) @interpolate(flat) tint: vec4<f32>,
    @location(7) @interpolate(flat) own: vec4<f32>,
    @location(8) @interpolate(flat) what: vec4<u32>,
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

const FALLS: f32 = 0.14;    // seconds a piece takes to fall into its place
const GIVE_T: f32 = 0.52;   // seconds a shape takes to give and settle
const POP_T: f32 = 0.52;    // seconds a finished shape takes to pop up and settle
const SHAKE_T: f32 = 0.25;  // seconds a rock shakes

// Height and width of a shape giving under a touch: pressed down within three frames, then up past itself and still,
// as something sprung does. `deep` is how much of its height it gives.
fn sprung(age: f32, deep: f32) -> vec2<f32> {
    let swing = smoothstep(0.0, 0.05, age) * exp(-7.5 * age) * cos(6.2831853 * (age - 0.05) / 0.27);
    let last = 1.0 - smoothstep(0.75, 1.0, age / GIVE_T);
    return vec2<f32>(1.0 - deep * swing * last, 1.0 + 0.45 * deep * swing * last);
}

fn give_scale(age: f32) -> vec2<f32> {
    if (age < 0.0 || age >= GIVE_T) { return vec2<f32>(1.0, 1.0); }
    return sprung(age, 0.17);
}

// Scale of a finished shape popping up: from 0.82, past itself, and still.
fn pop_scale(age: f32) -> f32 {
    if (age < 0.0 || age >= POP_T) { return 1.0; }
    let last = 1.0 - smoothstep(0.75, 1.0, age / POP_T);
    return 1.0 - 0.18 * exp(-8.0 * age) * cos(6.2831853 * age / 0.30) * last;
}

// Two swings of 3 degrees.
fn shake_angle(age: f32) -> f32 {
    if (age < 0.0 || age >= SHAKE_T) { return 0.0; }
    return 0.05235988 * sin(6.2831853 * age / SHAKE_T);
}

@vertex
fn vs(s: Solid, shape: Corner) -> Varying {
    let c = shape;
    var p = vec3<f32>(c.p.xyz) / 4096.0 * s.place.w;
    let piece = u32(c.p.w);
    let high = f32(piece / 128u) / 255.0;
    let some = f32(piece % 128u) / 127.0;
    var out: Varying;
    var there = 1.0;
    var give_at = -1.0;
    if (s.when.z > 0.5 && door.time > 0.0) {
        let gone = door.time - s.when.x;
        if (s.when.z < 1.5) {
            // From the ground up, quickly, each piece with a tiny squash as it lands.
            let t = (gone - s.when.y * (0.8 * high + 0.2 * some)) / FALLS;
            if (t < 0.0) { there = 0.0; }
            let fall = clamp(t, 0.0, 1.0);
            let from_ = 1.4 + 1.2 * some;
            var over = 0.0;
            if (t < 1.0) { over = (1.0 - fall * fall) * from_; }
            else {
                let u = min(t - 1.0, 1.0);
                over = -0.045 * sin(u * 19.0) * exp(-u * 10.0);
            }
            p.y += over;
            // At the last piece the whole shape gives once.
            give_at = gone - (s.when.y + FALLS);
        } else if (s.when.z < 2.5) {
            // Apart: pieces fly out and fall away in a breath.
            let span = max(s.when.y, 0.01);
            let late = span * 0.22 * (0.75 * (1.0 - high) + 0.25 * some);
            let t = clamp((gone - late) / (span * 0.78), 0.0, 1.0);
            let dir = normalize(vec2<f32>(p.x, p.z) + vec2<f32>(sin(some * 21.0 + high * 9.0), cos(some * 13.0 + high * 7.0)) * 0.5 + vec2<f32>(0.001, 0.0));
            let out = (0.9 + 0.7 * some) * t * t;
            p.x += dir.x * out;
            p.z += dir.y * out;
            p.y += (0.8 * t - 1.3 * t * t) * (0.35 + 0.65 * high);
            there = 1.0 - smoothstep(0.55, 1.0, t);
            if (gone >= span) { there = 0.0; }
        } else {
            // Down: it drops away quickly.
            let t = clamp(gone / max(s.when.y, 0.01), 0.0, 1.0);
            p.y -= t * t * 1.4;
            there = 1.0 - smoothstep(0.70, 1.0, t);
            if (gone >= s.when.y) { there = 0.0; }
        }
    }
    // Cloth moves a little in the wind.
    if ((c.b.z & 2u) != 0u) {
        let w = sin(door.time * 2.6 + p.x * 9.0 + p.y * 6.0 + s.place.x * 0.13) * 0.6 + sin(door.time * 4.3 + p.z * 11.0) * 0.4;
        p += vec3<f32>(c.n.x, 0.0, c.n.z) * w * 0.018;
    }
    // Crops: the tops of stalks and rows take the wind as the leaves do, the more the higher the corner.
    let crop = (c.b.z & 224u) != 0u;
    if (crop && door.time > 0.0) {
        let high = clamp((p.y - 0.07) / 0.18, 0.0, 1.0);
        let sway = sin(door.time * 1.3 + s.place.x * 0.021 + s.place.y * 0.013) * 0.012 + sin(door.time * 3.1 + s.place.x * 0.11) * 0.006;
        p.x += high * high * sway * 1.5;
    }
    var trail = vec2<f32>(0.0);
    // The whole shape gives once the last piece is down, or answers the hand by its own record.
    if (give_at >= 0.0) {
        let gv = give_scale(give_at);
        p = vec3<f32>(p.x * gv.y, p.y * gv.x, p.z * gv.y);
    }
    if (door.time > 0.0) {
        let age = door.time - s.play.y;
        if (s.play.x > 0.5 && s.play.x < 1.5) {
            let gv = give_scale(age);
            p = vec3<f32>(p.x * gv.y, p.y * gv.x, p.z * gv.y);
        } else if (s.play.x > 1.5 && s.play.x < 2.5) {
            p *= pop_scale(age);
        } else if (s.play.x > 2.5 && s.play.x < 3.5) {
            let lean = 0.6124 * sin(shake_angle(age)) * p.y;
            p.x += lean;
            p.z -= lean;
        } else if (s.play.x > 3.5 && s.play.x < 4.5) {
            // Held: on its way to where it stands from as far off as its last two numbers say, quickly, its top a
            // little behind its foot.
            let rest = pow(1.0 - clamp(age / 0.085, 0.0, 1.0), 3.0);
            trail = s.play.zw * rest;
            let way = vec2<f32>(trail.x / 48.0 + trail.y / 24.0, trail.y / 24.0 - trail.x / 48.0);
            let far = way * (min(length(way), 1.2) / max(length(way), 0.001)) * 0.16 * p.y;
            p.x += far.x;
            p.z += far.y;
        }
    }
    let flat_ = s.place.xy + trail + vec2<f32>((p.x - p.z) * 24.0, (p.x + p.z) * 12.0);
    let lift = s.place.z + p.y * 29.394;
    let at = on_screen(flat_) - vec2<f32>(0.0, lift * door.zoom);
    out.position = door_place(at);
    out.position.z = how_deep(flat_, lift + 3.0 * s.when.w);
    // What is not there yet is no triangle.
    if (there <= 0.0) { out.position = vec4<f32>(2.0, 2.0, 2.0, 1.0); }
    out.at = vec4<f32>(at, p.y, there);
    var uv_ = vec2<f32>(c.uv) / 2048.0;
    // A crop's first place is along the wind over the whole land, in tiles; the second is how high up a stalk it is.
    if (crop) { uv_.x = dot(flat_, vec2<f32>(0.9284767, 0.3713907)) / 24.0; }
    out.uv = uv_;
    out.n = vec4<f32>(c.n.x, c.n.z, c.n.y, c.n.w);
    out.world = vec3<f32>(p.x, p.z, p.y);
    out.dark = max(f32(c.b.y) / 255.0, 0.0);
    out.lamp = vec3<f32>(0.0);
    if (numbers.sheet.w > 0.5) { out.lamp = lamplight(flat_ + vec2<f32>((c.n.x - c.n.z) * 10.0, (c.n.x + c.n.z) * 5.0)); }
    out.tint = vec4<f32>(lit(s.tint.rgb) * 4.0, s.tint.a);
    out.own = vec4<f32>(lit(s.own.rgb), over_ridge(s.own.a));
    var of_ = c.b.x;
    // Its pale stone stands first among the stuffs, and the same in red last.
    if (s.red > 0.5 && of_ < 3u) { of_ += u32(numbers.sheet.x + 0.5); }
    let chosen = numbers.more.z > 0.0 && abs(s.place.x - numbers.more.z) < 0.6 && abs(s.place.y - numbers.more.w) < 0.6;
    out.what = vec4<u32>(of_, c.b.z | (c.b.w << 8u), piece, select(0u, 1u, chosen));
    return out;
}


// A crop's colour: ripe and green stalks each take their own random ear colour, lighter toward the ear and 45% as
// light at the foot, with a slow wave of brightness over the upper third. The row's inside is a flat dark colour. Only
// the far row keeps the old sine-made streaks and ears, faded with distance, coloured as the average of ears and shade.
fn crop_tone(v: Varying, bits: u32, n: vec3<f32>) -> vec3<f32> {
    let ripe = (bits & 32u) != 0u;
    let grain = (bits & 16u) != 0u;
    let rnd = f32((bits >> 8u) & 255u) / 255.0;
    let far_shape = select(0.0, 1.0, door.zoom < 0.8);
    let wave = sin(v.uv.x * 0.9 - door.time * 1.4);
    let lo_ear = select(vec3<f32>(84.0, 112.0, 48.0) / 255.0, vec3<f32>(150.0, 112.0, 68.0) / 255.0, ripe);
    let hi_ear = select(vec3<f32>(124.0, 150.0, 72.0) / 255.0, vec3<f32>(204.0, 166.0, 98.0) / 255.0, ripe);
    if (far_shape > 0.5) {
        let far_c = select(select(vec3<f32>(80.0, 104.0, 46.0), vec3<f32>(78.0, 99.0, 45.0), (bits & 64u) != 0u) / 255.0,
                           vec3<f32>(126.0, 100.0, 59.0) / 255.0, ripe);
        var own = as_light(far_c);
        let detail = smoothstep(0.32, 0.55, door.zoom);
        if (detail > 0.0) {
            let row = fract(f32(v.what.z) * 0.6180339 + 0.37);
            let seed = row * 13.0;
            let top = smoothstep(0.42, 0.82, n.z);
            let side = 1.0 - top;
            let hdir = vec2<f32>(n.x, n.y);
            let hl = length(hdir);
            let dir = select(vec2<f32>(0.0, 1.0), hdir / max(hl, 0.001), hl > 0.001);
            let along = dot(v.world.xy, vec2<f32>(-dir.y, dir.x));
            let stalks = 0.5 + 0.5 * sin(along * 7.0 + 0.9 * sin(v.world.z * 17.0 + seed) + seed * 2.7);
            let fine = 0.5 + 0.5 * sin(along * 12.0 + seed * 5.1);
            let streak = mix(stalks, fine, 0.32);
            let cell = vec2<f32>(v.world.x * 8.0 + seed * 3.1, v.world.y * 8.0 + seed * 1.7);
            let id = floor(cell);
            let f = fract(cell) - vec2<f32>(0.5);
            let hsh = fract(sin(dot(id, vec2<f32>(127.1, 311.7)) + seed) * 43758.5453);
            let ear = (0.80 + 0.30 * hsh) * (0.86 + 0.14 * smoothstep(0.48, 0.12, length(f)));
            own *= mix(1.0, 0.78 + 0.38 * streak, side * detail);
            own *= mix(1.0, ear, top * detail);
        }
        own *= 1.0 + 0.10 * wave;
        return own;
    }
    if (!grain) {
        let dark = select(select(vec3<f32>(48.0, 62.0, 28.0) / 255.0, vec3<f32>(48.0, 60.0, 28.0) / 255.0, (bits & 64u) != 0u),
                          vec3<f32>(104.0, 74.0, 38.0) / 255.0, ripe);
        return as_light(dark);
    }
    var ear = mix(lo_ear, hi_ear, rnd);
    if (ripe) {
        if (rnd < 0.11111112) { ear = vec3<f32>(124.0, 88.0, 56.0) / 255.0; }
        else if (rnd < 0.18253968) { ear = vec3<f32>(128.0, 132.0, 64.0) / 255.0; }
        else { ear = mix(lo_ear, hi_ear, (rnd - 0.18253968) / 0.81746032); }
    }
    let hfrac = clamp(v.uv.y, 0.0, 1.0);
    let rise = smoothstep(0.25, 0.65, hfrac);
    var own = as_light(ear) * mix(0.45, 1.0, rise);
    let upper = smoothstep(0.64, 0.70, hfrac);
    own *= 1.0 + 0.10 * wave * upper;
    return own;
}

// What one shows, without what cuts it: the same in every solid shader.
fn shade_solid(v: Varying, dx: vec2<f32>, dy: vec2<f32>, wx: vec3<f32>, wy: vec3<f32>) -> vec4<f32> {
    let px = door.zoom * door.scale;
    let a = min(v.tint.a, 1.0) * door_cover(v.at.xy);
    if (a <= 0.0) { return vec4<f32>(0.0); }

    let c = textureSampleGrad(stuff, door_round, v.uv, v.what.x, dx, dy);
    if (numbers.how.w < 0.5) { return vec4<f32>(c.rgb, 1.0) * a; }
    let raw = as_light(c.rgb);
    var own = raw;
    var n = normalize(v.n.xyz);
    if ((v.what.y & 224u) != 0u) {
        own = crop_tone(v, v.what.y, n);
    } else {
        if ((v.what.y & 2u) != 0u) { own = v.own.rgb * (0.35 + 0.65 * clamp(own.g * 1.5, 0.0, 1.0)); }
        own *= v.tint.rgb;
    }
    // Its hollows and edges, from how high its picture says it is.
    let near_ = smoothstep(0.5, 1.6, px);
    if (near_ > 0.0 && (v.what.y & 224u) == 0u) {
        let hx = textureSampleGrad(stuff, door_round, v.uv + dx, v.what.x, dx, dy).a - c.a;
        let hy = textureSampleGrad(stuff, door_round, v.uv + dy, v.what.x, dx, dy).a - c.a;
        let r1 = cross(wy, n);
        let r2 = cross(n, wx);
        let det = dot(wx, r1);
        let lean = (hx * r1 + hy * r2) * sign(det) * 0.045;
        let m = abs(det) * n - clamp(lean, vec3<f32>(-abs(det)), vec3<f32>(abs(det))) * near_;
        n = normalize(m + n * 1e-9);
    }
    let open = clamp(v.n.w, 0.0, 1.0);
    let sun_ = over_ridge(v.dark) * v.own.a;
    let sun_dir = to_sun();
    let face = max(dot(n, sun_dir), 0.0);
    let bright = numbers.sun.rgb * sun_ * (face * 0.97 + 0.03);
    let ambient = open * open * 0.35 + open * 0.65;
    let around = numbers.sky.rgb * (0.50 + 0.50 * n.z) * ambient * 1.15 + numbers.ground.rgb * (0.35 + 0.65 * (1.0 - n.z)) * (0.25 + 0.75 * open);
    var light = own * (bright + around);
    if (max(v.lamp.r, max(v.lamp.g, v.lamp.b)) > 0.0) {
        light += own * v.lamp * (0.40 + 0.60 * open) * exp(-max(v.at.z, 0.0) * 0.55);
    }
    // The sky on whatever is turned away from the eye, more of it on metal and glass.
    let eye = to_eye();
    let away = 1.0 - max(dot(n, eye), 0.0);
    let away2 = away * away;
    let turned = away2 * away2;
    let metal = select(0.0, 1.0, (v.what.y & 9u) != 0u);
    light += numbers.sky.rgb * turned * (0.10 + 0.5 * metal) * open;
    if (sun_ > 0.0 && face >= 0.001) {
        let half_ = normalize(eye + sun_dir);
        light += numbers.sun.rgb * sun_ * pow(max(dot(n, half_), 0.0), mix(24.0, 60.0, metal)) * mix(0.035, 0.7, metal);
    }
    // Lamps are lit behind most windows when it gets dark.
    if ((v.what.y & 1u) != 0u) {
        let some = fract(f32(v.what.z) * 0.6180339 + v.own.r * 7.0);
        let burns = smoothstep(0.42, 0.95, numbers.ground.w) * step(0.22, some);
        light += vec3<f32>(1.0, 0.50, 0.15) * burns * (1.5 + 0.8 * some) * (0.93 + 0.07 * sin(door.time * (3.0 + some * 4.0) + some * 40.0));
    }
    if ((v.what.y & 4u) != 0u) { light = raw * (2.2 + 0.5 * sin(door.time * 9.0 + v.world.z * 30.0)); }
    if (v.what.w > 0u) {
        // Chosen: it glows, and its edges most.
        let edge = away2;
        light = light * 1.06 + vec3<f32>(1.0, 0.74, 0.34) * (own * 0.30 + 0.01 + 0.75 * edge) * (0.30 + 0.24 * sin(door.time * 4.2));
    }
    return vec4<f32>(as_seen(light), 1.0) * a;
}
// ---- End of the solid.

// A pattern of the screen's pixels, 0 to 1: with it a thing is seen through by leaving some of them out.
fn sieve(p: vec2<f32>) -> f32 { return fract(52.9829189 * fract(dot(floor(p), vec2<f32>(0.06711056, 0.00583715)))); }

// What can be seen through where somebody stands behind it: the `discard`ing solid.
@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    let dx = dpdx(v.uv);
    let dy = dpdy(v.uv);
    let wx = dpdx(v.world);
    let wy = dpdy(v.world);
    // Whoever stands behind it is seen through a round opening in it.
    var left_ = v.at.w;
    let spots_ = i32(numbers.more.y + 0.5);
    for (var k = 0; k < 8; k++) {
        if (k >= spots_ || left_ <= 0.1) { break; }
        let who = numbers.spots[k];
        if (v.position.z >= how_deep(who.xy, who.z) - 0.0004) { continue; }
        let d = (v.at.xy - on_screen(who.xy)) / door.zoom + vec2<f32>(0.0, who.z + 9.0);
        left_ = min(left_, 0.10 + 0.90 * smoothstep(17.0, 34.0, length(d)));
    }
    if (left_ < 0.995 && sieve(v.position.xy) >= left_) { discard; }
    return shade_solid(v, dx, dy, wx, wy);
}
