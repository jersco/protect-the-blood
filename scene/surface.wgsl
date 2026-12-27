// One piece of the land: its triangles. `scripts/shaders.mjs` of Vein puts its door prelude in front and writes
// shaders.gen.blood.
struct Piece {
    @location(0) at: vec4<f32>,  // where its points count from in the world, their step, the step of their texture places
    @location(1) first: vec4<f32>,  // where in the texture its places count from; how coarse it is
}

struct Corner {
    @location(2) place: vec4<u32>,  // u16: x and y, and across and down the texture, in steps
    // Of the ground: how open the sky is, its tone (a half is none), its height over 48 steps, how far the layer covers.
    // Of water: how far out from land over 9 tiles, how much waves break here, how fast it runs, how far it covers.
    @location(3) color: vec4<f32>,  // unorm8
    // The paint over 255; how the ground leans along x and along y, a half being level; and how high the sun must
    // stand to be seen from here.
    @location(4) lie: vec4<f32>,  // unorm8
    @location(5) lift: vec2<i32>,  // i16: how far it is lifted, in 64ths of a point
}

struct Look {
    tint: vec4<f32>,
    how: vec4<f32>,  // texture, soft, ragged, cover
    more: vec4<f32>,  // copies of the texture gone by in a second across and down, band, vary: and 2 more if it is water, 4 if rock
}

struct Numbers {
    sun: vec4<f32>,
    sky: vec4<f32>,
    ground: vec4<f32>,
    haze: vec4<f32>,
    how: vec4<f32>,
    art: vec4<f32>,  // 1 when there are textures; how coarse what is seen now is; how dark it is, how many lamps
    looks: array<Look, 16>,
    lamps: array<vec4<f32>, 40>,  // where, how far they reach, how strong
}
@group(0) @binding(3) var<uniform> numbers: Numbers;
@group(0) @binding(4) var art: texture_2d_array<f32>;
@group(0) @binding(5) var chance: texture_2d_array<f32>;

struct Varying {
    @builtin(position) position: vec4<f32>,
    @location(0) uv: vec2<f32>,
    @location(1) color: vec4<f32>,
    @location(2) @interpolate(flat) tint: vec4<f32>,
    @location(3) @interpolate(flat) how: vec4<f32>,
    @location(4) @interpolate(flat) more: vec2<f32>,  // band, vary
    @location(5) at: vec2<f32>,
    @location(6) world: vec2<f32>,
    @location(7) lie: vec3<f32>,  // the lean along x and y, and what the sun must stand over
    @location(8) lamp: vec3<f32>,
    @location(9) high: f32,  // how far it is lifted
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

// ---- The meadow: every number that sets the look of grass. ----
const MEADOW_ZOOM: f32 = 0.45; // below this zoom of the eye only the grade of the meadow is worked out, no patches
const MEADOW_FULL: f32 = 0.9; // and from this one its patches are all there: they come in little by little
const MEADOW_SAT: f32 = 0.80; // 0..1 how much of grass's own colour stays: a quarter less than painted
const MEADOW_DIM: f32 = 0.86; // 0.5..1 grass's light against what was painted: about 15 percent darker on screen at noon
const PATCH_WIDE: f32 = 27.0; // 15..60 how broad the meadow patches are, in points over the grain's own size
const PATCH_FINE: f32 = 6.0; // 4..12 the smaller break-up inside them, likewise
const PATCH_WIDTH: f32 = 0.65; // 0.5..0.8 how much the broad patches weigh against the smaller ones
const MOSS_TO: f32 = 0.26; // 0.25..0.45 patch value below which all is dark moss
const MOSS_FROM: f32 = 0.54; // 0.38..0.60 patch value above which none is moss
const STRAW_FROM: f32 = 0.50; // 0.45..0.65 patch value where dry straw starts to show
const STRAW_TO: f32 = 0.82; // 0.56..0.85 patch value where all is dry straw
const MOSS_TINT: vec3<f32> = vec3<f32>(0.62, 0.74, 0.74); // grass turned to dark moss, times the graded colour
const STRAW_TINT: vec3<f32> = vec3<f32>(1.42, 1.14, 0.96); // grass turned to dry straw, times the graded colour
const SLOPE_FROM: f32 = 0.04; // 0..0.2 how far a slope must face away from the sun before it turns mossy
const SLOPE_TO: f32 = 0.36; // 0.2..0.6 where a slope facing away is all mossy
const SLOPE_MOSS: f32 = 0.60; // 0..1 how far such a slope goes toward moss
const SLOPE_DIM: f32 = 0.20; // 0..0.5 how much darker its own light is there
const HILL_FROM: f32 = 3.0; // 2..4 steps up where hilltops begin to dry
const HILL_TO: f32 = 5.0; // 4..6 steps up where they are all dry
const HILL_DRY: f32 = 0.55; // 0..1 how far a hilltop turns to straw
const BLADE_ZOOM: f32 = 1.5; // blades begin to show above this zoom, and are full at BLADE_FULL
const BLADE_FULL: f32 = 2.4; // 2..3.5 zoom where blades are full
const BLADE_LEVEL: f32 = 2.0; // 0..4 how much brighter tips lift and darker roots sink, by brightness alone
const BLADE_GAIN: f32 = 3.5; // 1..8 how strongly bright tips catch the sun by its direction
const BLADE_LIMIT: f32 = 0.45; // 0..0.8 most that roots darken or tips lighten
const EDGE_MEAN: f32 = 0.43; // mean brightness of the grass texture: at it the edge does not move
const EDGE_REACH: f32 = 3.5; // 0..6 how far tall grass pushes the edge of worn earth back

// What the lamps throw on a point of the ground.
fn lamplight(p: vec2<f32>) -> vec3<f32> {
    var sum = 0.0;
    let n = i32(numbers.art.w + 0.5);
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
    return vec3<f32>(1.0, 0.43, 0.115) * min(sum, 1.8) * 2.5 * numbers.art.z;
}

// Chance that changes softly from one whole number to the next, 0 to 1. The picture holds a number for each, and the
// sampler mixes the four round a place in one go: that is what makes it cheap enough to ask twenty times a pixel.
fn grain(p: vec2<f32>) -> f32 {
    let i = floor(p);
    let f = p - i;
    return textureSampleLevel(chance, door_round, (i + f * f * (3.0 - 2.0 * f) + 0.5) / 256.0, 0, 0.0).r;
}

const R1 = mat2x2<f32>(0.80, 0.60, -0.60, 0.80);
const R2 = mat2x2<f32>(0.28, 0.96, -0.96, 0.28);
const R3 = mat2x2<f32>(-0.45, 0.893, -0.893, -0.45);

// The height of the water at a point: long swells one way, ripples across them. `px` is pixels to a point: the smaller
// waves are left out, one by one, when they are under a pixel, and only the long swell is read there.
fn swell(q: vec2<f32>, px: f32) -> f32 {
    let t = door.time;
    let oct = smoothstep(0.60, 0.75, door.zoom);
    let w2 = smoothstep(0.45, 0.90, px) * oct;
    let w3 = smoothstep(1.10, 2.20, px) * oct;
    var sum = grain(R1 * q * 0.085 + vec2<f32>(t * 0.22, t * 0.10)) * 0.55;
    var total = 0.55;
    if (w2 > 0.0) {
        sum += grain(R2 * q * 0.21 + vec2<f32>(-t * 0.30, t * 0.22)) * 0.30 * w2;
        total += 0.30 * w2;
    }
    if (w3 > 0.0) {
        sum += grain(R3 * q * 0.52 + vec2<f32>(t * 0.42, t * 0.35)) * 0.15 * w3;
        total += 0.15 * w3;
    }
    return sum / total;
}

// Water: the bed shows through where it is shallow and is lost where it is deep, red first; the sky lies on its waves, the
// sun or the moon breaks on them, and it foams along the shore. `q` is the place on the level, `out` tiles from land.
fn water(q: vec2<f32>, v: Varying, bed: vec3<f32>, over: f32, px: f32) -> vec3<f32> {
    let out = v.color.x * 9.0;
    // From high up there are no single waves, only their sheen in broad streaks.
    let close = smoothstep(0.35, 1.5, px);
    var slope = vec2<f32>(0.0);
    var h = 0.5;
    if (close > 0.0) {
        h = swell(q, px);
        slope = seen_way(vec2<f32>(swell(q + vec2<f32>(1.3, 0.0), px) - h, swell(q + vec2<f32>(0.0, 1.3), px) - h)) * close;
    }
    let t = door.time;
    let broad = grain(R1 * q * vec2<f32>(0.010, 0.022) + vec2<f32>(t * 0.025, t * 0.012)) - 0.5;
    var streak = 0.0;
    let streak_w = smoothstep(0.08, 0.45, px);
    if (streak_w > 0.0) { streak = (grain(R2 * q * vec2<f32>(0.027, 0.050) + vec2<f32>(-t * 0.05, t * 0.03)) - 0.5) * streak_w; }
    let lit_ = over_ridge(v.lie.z);
    let day = numbers.sun.rgb * lit_ * 0.62 + numbers.sky.rgb;
    // How much water is over the bed, in no measure but that of its look.
    let deep = smoothstep(0.42, 0.95, v.color.a) * 0.55 + out * WATER_DEEP + broad * 0.5 * min(out, 1.0);
    let through = exp(vec3<f32>(-2.30, -0.92, -0.72) * deep);
    let body = mix(vec3<f32>(0.020, 0.110, 0.105), vec3<f32>(0.010, 0.040, 0.066), smoothstep(0.6, 4.5, out + broad * 1.5));
    let ripple = 1.0 + (h - 0.5) * 0.9 * close * through.g;
    var c = (bed * through * ripple + body * (1.0 - through)) * day;
    // The sky on it: more of it on the far side of each wave.
    let face = clamp(WATER_FACE + slope.y * 0.95 - slope.x * 0.55 + (broad + streak) * 0.075, 0.015, 0.75);
    c += (numbers.sky.rgb * 1.15 + numbers.haze.rgb * numbers.haze.w * 0.35) * face;
    // The path of light: a sun behind the land, as painters set it, breaks on whatever wave leans toward it.
    let low = 1.0 - smoothstep(0.25, 1.3, numbers.sun.w);
    var glint = 0.0;
    if (close > 0.0) {
        glint = smoothstep(0.66, 1.0, 0.44 + slope.y * 2.8 - slope.x * 3.2 + streak * 1.15 + broad * 0.6) * smoothstep(0.52, 0.80, grain(R2 * q * 0.9 + vec2<f32>(t * 0.8, 0.0))) * close;
    }
    let face_sh = clamp(0.42 + broad + streak * 0.8, 0.0, 1.0);
    let face_sh2 = face_sh * face_sh;
    let sheen = face_sh2 * face_sh2 * (0.30 + 0.70 * low);
    c += numbers.sun.rgb * lit_ * (glint * (WATER_GLINT + 1.5 * low + 0.5 * numbers.sky.w) + sheen * (0.03 + 0.09 * low)) * smoothstep(0.3, 1.2, out + 0.25);
    // Lamps by the water lie on it as long broken lights.
    c += v.lamp * (0.05 + face * 1.3 + glint * 1.5);
    // Foam: a thin line that comes and goes on every shore, and rows of breakers where the sea runs in.
    let edge = v.color.a;
    var torn = grain(R1 * q * 0.16 + vec2<f32>(t * 0.10, 0.0)) * 0.6;
    var torn_w = 0.6;
    let torn_oct = smoothstep(0.60, 0.75, door.zoom);
    if (torn_oct > 0.0) {
        torn += grain(R3 * q * 0.42 - vec2<f32>(0.0, t * 0.16)) * 0.4 * torn_oct;
        torn_w += 0.4 * torn_oct;
    }
    torn /= torn_w;
    let lap = 0.560 + 0.035 * sin(t * 0.7 + grain(q * 0.03) * 9.0);
    var foam = smoothstep(0.075, 0.0, abs(edge - lap)) * smoothstep(0.42, 0.70, torn) * WATER_FOAM;
    let run = fract(out * 0.55 + t * 0.085 + grain(q * 0.012) * 1.3);
    foam += v.color.y * smoothstep(0.0, 0.10, run) * smoothstep(0.42, 0.10, run) * smoothstep(0.42, 0.72, torn + v.color.y * 0.12) * smoothstep(2.3, 0.4, out) * 0.95;
    return mix(c, vec3<f32>(0.80, 0.86, 0.88) * day, clamp(foam, 0.0, 0.9));
}

const SNOW: f32 = 0.40; // 0.1..0.8 how white snow is
const WATER_FACE: f32 = 0.085; // 0..0.5 water: sky lying on it
const WATER_DEEP: f32 = 0.62; // 0.1..2 water: how fast the bed is lost
const WATER_GLINT: f32 = 0.09; // 0..1 water: glitter under a high sun
const WATER_FOAM: f32 = 0.55; // 0..1.5 water: foam on the shore
const PATCHES: f32 = 0.44; // 0..1.2 land: broad light and dark patches
const HOLLOWS: f32 = 0.25; // 0..1 land: how light deep hollows stay
@vertex
fn vs(piece: Piece, shape: Corner) -> Varying {
    let paint = min(u32(shape.lie.x * 255.0 + 0.5), 15u);
    let look = numbers.looks[paint];
    let place = vec4<f32>(shape.place);
    let flat_ = piece.at.xy + place.xy * piece.at.z;
    let lift = f32(shape.lift.x) / 64.0;
    let at = on_screen(flat_) - vec2<f32>(0.0, lift * door.zoom);
    // What the ground is made of is read a little aside for its height, or steep walls would be all streaks.
    let world = flat_ + vec2<f32>(lift * 0.40, -lift * 0.29);
    var out: Varying;
    out.position = door_place(at);
    // A coarser piece lies under a finer one wherever both are.
    out.position.z = clamp(how_deep(flat_, lift) + max(piece.first.z - numbers.art.y, 0.0) * 70.0 / how_far(), 0.001, 0.999);
    // The open sea is behind everything: its corners are too far off to be told how deep they are.
    if (piece.first.z > 8.5) { out.position.z = 0.9996; }
    out.high = lift;
    out.uv = piece.first.xy + place.zw * piece.at.w + fract(look.more.xy * door.time);
    out.color = shape.color;
    out.tint = look.tint;
    out.how = look.how;
    out.more = look.more.zw;
    out.at = at;
    out.world = world;
    out.lie = shape.lie.yzw;
    out.lamp = vec3<f32>(0.0);
    if (numbers.art.w > 0.5) { out.lamp = lamplight(flat_); }
    return out;
}

// From below zoom 0.6 a layer is read once: the second, turned copy comes in smoothly from 0.6 to 0.75 and is skipped at zero.
fn varied(uv: vec2<f32>, dx: vec2<f32>, dy: vec2<f32>, layer: u32, vary: f32, c: vec4<f32>) -> vec4<f32> {
    let keep = vary * smoothstep(0.60, 0.75, door.zoom);
    if (keep <= 0.0) { return c; }
    // The same texture, larger and turned a quarter, so that a repeat stops showing.
    let turned = vec2<f32>(uv.y, -uv.x) * 0.41 + vec2<f32>(0.31, 0.73);
    return mix(c, textureSampleGrad(art, door_round, turned, layer, vec2<f32>(dx.y, -dx.x) * 0.41, vec2<f32>(dy.y, -dy.x) * 0.41), keep);
}

fn painted(uv: vec2<f32>, dx: vec2<f32>, dy: vec2<f32>, layer: u32, vary: f32) -> vec4<f32> {
    return varied(uv, dx, dy, layer, vary, textureSampleGrad(art, door_round, uv, layer, dx, dy));
}

// A place of a wall as each way along the tiles sees it: along the one, along the other, and up.
fn sides(world: vec2<f32>, high: f32) -> vec3<f32> {
    let g = vec2<f32>(world.x - high * 0.40, (world.y + high * 0.29) * 2.0);
    return vec3<f32>((g.y - g.x) * 0.7071, (g.x + g.y) * 0.7071, -high * 1.1547);
}

// The meadow: grass only. Its colour turned toward a cool olive with broad patches of straw and moss, mossier where a
// slope faces away from the sun and drier on hilltops; near by, relief of the grass texture's own blades; and on worn
// earth and soil over grass, the same blade heights push the edge back, so tufts reach into the path. Gives a colour to
// multiply grass's own light by, and a push to an earth layer's edge (w). Nothing is read or worked out below MEADOW_ZOOM.
fn meadow(v: Varying, c: vec4<f32>, base: vec4<f32>, n: vec3<f32>, px: f32) -> vec4<f32> {
    let layer = u32(v.how.x + 0.5);
    if (numbers.art.x <= 0.5 || (layer != 0u && layer != 3u) || (layer == 3u && door.zoom < MEADOW_ZOOM)) { return vec4<f32>(1.0, 1.0, 1.0, 0.0); }
    let own = as_light(c.rgb * v.tint.rgb);
    let glow = dot(own, vec3<f32>(0.2126, 0.7152, 0.0722));
    var tint = mix(vec3<f32>(1.0), vec3<f32>(glow) / max(own, vec3<f32>(0.00001)), 1.0 - MEADOW_SAT) * MEADOW_DIM;
    if (door.zoom < MEADOW_ZOOM) { return vec4<f32>(tint, 0.0); }
    let much = smoothstep(MEADOW_ZOOM, MEADOW_FULL, door.zoom);
    // The grass texture under this point, read once: the brightness of its blades is their height. On the grass layer
    // that is the sample already in hand (`base`); on worn earth over it, a read of the grass layer below.
    var grass = base;
    if (layer != 0u) { grass = textureSampleGrad(art, door_round, v.uv, 0u, dpdx(v.uv), dpdy(v.uv)); }
    let h = dot(grass.rgb, vec3<f32>(0.30, 0.55, 0.15));
    if (layer != 0u) { return vec4<f32>(1.0, 1.0, 1.0, (h - EDGE_MEAN) * EDGE_REACH * much); }
    // Grass only: a quarter less colour and a fifth less light than painted, toward a cool olive.
    // Broad soft patches in two sizes, between dry straw, olive and dark moss.
    let q = v.world * vec2<f32>(1.0, 2.0);
    let field = grain(R2 * q / PATCH_WIDE) * PATCH_WIDTH + grain(R3 * q / PATCH_FINE) * (1.0 - PATCH_WIDTH);
    let moss = 1.0 - smoothstep(MOSS_TO, MOSS_FROM, field);
    let dry_ = smoothstep(STRAW_FROM, STRAW_TO, field);
    // A slope facing away from the sun is darker and mossier; a hilltop is drier.
    let away = smoothstep(SLOPE_FROM, SLOPE_TO, -dot(n.xy, normalize(to_sun().xy)));
    let hill = smoothstep(HILL_FROM, HILL_TO, v.color.z * 48.0);
    let straw = clamp(dry_ + hill * HILL_DRY, 0.0, 1.0) * (1.0 - moss) * much;
    let dark_ = clamp(moss + away * SLOPE_MOSS, 0.0, 1.0) * much;
    tint *= mix(vec3<f32>(1.0), STRAW_TINT, straw);
    tint = mix(tint, tint * MOSS_TINT, dark_);
    tint *= 1.0 - SLOPE_DIM * away;
    // Blades near by: the grass texture's bright tips catch the sun along its direction and its dark roots fall away.
    let blade = smoothstep(BLADE_ZOOM, BLADE_FULL, door.zoom);
    if (blade > 0.0) {
        let from_ = sun_side();
        let slope = (h - EDGE_MEAN) * BLADE_LEVEL - (dpdx(h) * from_.x + dpdy(h) * from_.y) * px * BLADE_GAIN;
        tint *= 1.0 + blade * clamp(slope, -BLADE_LIMIT, BLADE_LIMIT);
    }
    return vec4<f32>(tint, 0.0);
}

@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    let dx = dpdx(v.uv);
    let dy = dpdy(v.uv);
    let wx = dpdx(v.world);
    let wy = dpdy(v.world);
    let hx = dpdx(v.high);
    let hy = dpdy(v.high);
    let change = fwidth(v.color.a);
    let px = door.zoom * door.scale;
    // A layer wholly under a covering one shows nothing.
    if (v.more.x > 1.5) { return vec4<f32>(0.0); }
    // The second octave of each noise comes in from zoom 0.6 to 0.75; below it the first alone is read.
    let oct = smoothstep(0.60, 0.75, door.zoom);
    // From far enough that the finest grain is under a pixel, the edge and snow noise are left out, softer and softer.
    let under = smoothstep(0.85, 0.50, px);
    let q = v.world * vec2<f32>(1.0, 2.0);
    let rock = v.more.y >= 4.0;
    let wet = v.more.y >= 2.0 && !rock;
    let vary = v.more.y - select(select(0.0, 2.0, wet), 4.0, rock);
    // The way the ground faces, from its lean.
    let lean = (v.lie.xy - vec2<f32>(0.50196)) * 7.97;
    let n = normalize(vec3<f32>(-lean, 1.0));
    let steep = smoothstep(0.80, 0.52, n.z);
    let layer = u32(v.how.x + 0.5);
    var c = vec4<f32>(1.0);
    var base = vec4<f32>(1.0);
    if (numbers.art.x > 0.5) {
        base = textureSampleGrad(art, door_round, v.uv, layer, dx, dy);
        c = varied(v.uv, dx, dy, layer, vary, base);
        // A wall is painted as it faces the eye, or its texture would run down it in streaks.
        if (rock && steep > 0.0) {
            // From both ways along the tiles, each as much as it faces that way.
            let k = 1.0 / 205.0;
            let a_ = sides(v.world, v.high) * k;
            let ax = sides(wx, hx) * k;
            let ay = sides(wy, hy) * k;
            let nx2 = n.x * n.x;
            let ny2 = n.y * n.y;
            let nx4 = nx2 * nx2;
            let ny4 = ny2 * ny2;
            let w_ = nx4 / max(nx4 + ny4, 0.0001);
            var wall = vec4<f32>(0.0);
            if (w_ > 0.03) { wall += painted(a_.xz, ax.xz, ay.xz, layer, vary) * w_; }
            if (w_ < 0.97) { wall += painted(a_.yz, ax.yz, ay.yz, layer, vary) * (1.0 - w_); }
            wall /= select(1.0, w_, w_ >= 0.97) * select(1.0, 1.0 - w_, w_ <= 0.03);
            c = mix(c, wall, steep);
        }
    }
    let meadow_ = meadow(v, c, base, n, px);
    var a: f32;
    if (v.how.y == 0.0 && v.how.z == 0.0) {
        a = clamp(v.color.a + v.how.w, 0.0, 1.0);
    } else {
        // An edge where the coverage passes a half, pushed to and fro by the texture's alpha.
        var e = v.color.a + v.how.w - 0.5;
        let soft = max(max(v.how.y, change * 0.7), 0.000001);
        e += (c.a - 0.5) * v.how.z;
        e += meadow_.w;
        // Shores and borders wander: the land is told in squares and must not look it.
        let free = smoothstep(0.0, 0.22, v.color.a) * (1.0 - smoothstep(0.80, 1.0, v.color.a)) * (1.0 - under);
        if (free > 0.0) {
            var edge_n = (grain(R1 * q * 0.050) - 0.5) * 0.52;
            if (oct > 0.0) { edge_n += ((grain(R2 * q * 0.140) - 0.5) * 0.26 + (grain(R3 * q * 0.42) - 0.5) * 0.09) * oct; }
            e += edge_n * free;
        }
        // It ends before the squares that it was left out of (`least` in ground.blood).
        let least = select(0.022, 0.405, wet);
        a = smoothstep(-soft, soft, e) * smoothstep(least, least + 0.07, v.color.a);
    }
    if (a <= 0.002) { return vec4<f32>(0.0); }
    if (wet) {
        let bed = as_light(painted(v.uv * 1.3, dx * 1.3, dy * 1.3, 4u, 0.3).rgb * vec3<f32>(0.70, 0.68, 0.58));
        return vec4<f32>(as_seen(water(q, v, bed, a, px)), 1.0) * a * v.tint.a * door_cover(v.at);
    }

    let tone = (v.color.y - 0.50196) * 2.0;
    let high = v.color.z * 48.0;
    var own = as_light(c.rgb * v.tint.rgb) * meadow_.xyz;
    // Broad patches, a little lighter and darker, so that no field is one flat colour: here lusher, there paler.
    let broad = grain(R1 * q * 0.0052) - 0.5;
    var patchy = (grain(R1 * q * 0.011) - 0.5) * PATCHES;
    if (oct > 0.0) { patchy += (grain(R2 * q * 0.037) - 0.5) * 0.26 * oct; }
    own *= (1.0 + patchy) * (vec3<f32>(1.0) + tone * vec3<f32>(0.30, 0.06, -0.20) + broad * vec3<f32>(0.32, 0.10, -0.10));
    var bump = 0.0;
    if (rock) {
        // Each range has its stone: blue slate, brown and warm sandstone, and it lies in beds that show in the walls.
        let kind = grain(q * 0.00095 + vec2<f32>(3.7, 1.3));
        let stone = mix(vec3<f32>(0.74, 0.86, 1.10), vec3<f32>(1.42, 1.02, 0.70), smoothstep(0.38, 0.66, kind));
        var bend = high + grain(q * 0.016) * 5.0;
        if (oct > 0.0) { bend += grain(R2 * q * 0.06) * 1.2 * oct; }
        var beds = grain(vec2<f32>(bend * 1.15, 3.0)) * 0.6;
        var beds_w = 0.6;
        if (oct > 0.0) { beds += grain(vec2<f32>(bend * 3.1, 9.0)) * 0.4 * oct; beds_w += 0.4 * oct; }
        beds = beds / beds_w - 0.5;
        own *= stone * (1.0 + beds * 0.95 * steep) * mix(1.0, 0.82, steep);
        // Moss and dry grass hold where it is not steep, up to where nothing does.
        let grown = smoothstep(0.70, 0.86, n.z + (c.a - 0.5) * 0.25) * smoothstep(17.0, 9.0, high + broad * 8.0);
        own = mix(own, vec3<f32>(0.105, 0.115, 0.045) * (0.7 + c.a * 0.6), grown * 0.75);
        // The painting has its own hollows: they catch the light too.
        let lum = dot(c.rgb, vec3<f32>(0.33));
        let from_ = sun_side();
        bump = clamp((-dpdx(lum) * from_.x - dpdy(lum) * from_.y) * 5.6, -0.5, 0.5);
    }
    // From near by the painting runs out of grain, so it is given some of its own: fine, and lit as if it were a relief.
    // Each size of it lies turned from the last, or it would look woven.
    let near_ = clamp((px - 2.4) * 0.35, 0.0, 1.0);
    // Snow: on the heights all year, first where it can lie; in winter on the plain, blown thin here and there.
    // Where snow cannot lie, or its drift is under a pixel, the three reads are left out.
    var drift = 0.0;
    let snow_w = 1.0 - under;
    if (snow_w > 0.0 && (numbers.how.y > 0.0 || high + (n.z - 0.62) * 9.0 + 5.4 > numbers.how.x)) {
        var drift_sum = grain(R1 * q * 0.030) * 0.5;
        var drift_w = 0.5;
        if (oct > 0.0) {
            drift_sum += (grain(R2 * q * 0.085) * 0.3 + grain(R3 * q * 0.31) * 0.2) * oct;
            drift_w += 0.5 * oct;
        }
        drift = (drift_sum / drift_w - 0.5) * snow_w;
    }
    let up = smoothstep(numbers.how.x - 1.2, numbers.how.x + 2.2, high + (n.z - 0.62) * 9.0 + drift * 6.0 + (c.a - 0.5) * 2.4) * smoothstep(0.34, 0.52, n.z + drift * 0.12);
    let lying = smoothstep(0.0, 0.16, numbers.how.y * 1.25 - 0.42 + drift * 0.62 + (c.a - 0.5) * 0.20 - (1.0 - n.z) * 1.1) * step(0.01, numbers.how.y);
    let snow = clamp(max(up, lying), 0.0, 1.0);
    if (near_ > 0.0) {
        let here = grain(R1 * q * 1.1) * 0.5 + grain(R2 * q * 2.7) * 0.3 + grain(R3 * q * 5.3) * 0.2;
        var earth = (here - 0.5) * 0.45;
        // On a layer under a covering one the offset shadow taps do not show, so they are not read.
        if (v.more.x <= 0.5) {
            let o = q + vec2<f32>(-0.24, 0.20);
            let there = grain(R1 * o * 1.1) * 0.5 + grain(R2 * o * 2.7) * 0.3 + grain(R3 * o * 5.3) * 0.2;
            earth += clamp((here - there) * 2.6, -0.45, 0.45);
        }
        // Grass stands: strokes from the root up, light at the tip.
        let green = smoothstep(1.05, 1.6, own.g / max(own.r, 0.0001)) * smoothstep(1.3, 2.6, own.g / max(own.b, 0.0001));
        // Whichever way the ground is turned they stand upright: rows across, or rows down.
        let aside = smoothstep(0.62, 0.78, abs(door.orbit.z) * 2.0);
        var row = 0.0;
        var blade = 0.0;
        if (aside < 1.0) {
            row = v.world.y * 0.42 * sign(door.orbit.x) + grain(vec2<f32>(v.world.x * 0.9, 3.0)) * 1.0;
            blade = grain(vec2<f32>(v.world.x * 2.3 + floor(row) * 17.3 + 0.7 * fract(row), floor(row))) * (1.0 - aside);
        }
        if (aside > 0.0) {
            let r = v.world.x * 0.21 * sign(door.orbit.z) + grain(vec2<f32>(v.world.y * 1.8, 3.0)) * 1.0;
            blade += grain(vec2<f32>(v.world.y * 4.6 + floor(r) * 17.3 + 0.7 * fract(r), floor(r))) * aside;
            if (aside > 0.5) { row = r; }
        }
        let grass = earth * 0.5 + (blade - 0.5) * 1.05 * (1.0 - 0.6 * fract(row));
        own *= 1.0 + near_ * mix(earth, grass, green) * (1.0 - snow);
    }
    // It is blue in its shadows of itself and white where the light falls.
    own = mix(own, vec3<f32>(0.90, 0.985, 1.13) * SNOW * (1.0 + drift * 0.22), snow);

    let open = v.color.x;
    let sun_ = over_ridge(v.lie.z);
    // Under a low sun level ground would be all but dark; grass stands up into its light, and glows.
    let low = 1.0 - smoothstep(0.12, 0.90, numbers.sun.w);
    let stands = select(0.40, 0.10, rock) * low;
    let face = clamp((dot(n, to_sun()) + stands) / (1.0 + stands * 0.4) + bump * (1.0 - snow), 0.0, 1.0);
    // Broken ground is lit a little even where it leans away.
    let bright = numbers.sun.rgb * sun_ * (face * 0.94 + 0.06);
    let round = numbers.sky.rgb * (0.42 + 0.58 * n.z) * (HOLLOWS + (1.0 - HOLLOWS) * open) + numbers.ground.rgb * (0.30 + 0.70 * (1.0 - n.z)) * (0.4 + 0.6 * open);
    var light = own * (bright + round + v.lamp);
    // Snow glitters under sun and moon, and every ridge has a thin edge of sky on it.
    let turned = 1.0 - max(dot(n, to_eye()), 0.0);
    let turned2 = turned * turned;
    light += numbers.sky.rgb * (turned2 * turned2) * 0.55 * smoothstep(3.5, 7.0, high) * open;
    if (snow > 0.0 && px > 0.8) { light += numbers.sun.rgb * sun_ * snow * smoothstep(0.93, 0.985, grain(q * 2.3)) * 0.8 * face; }
    return vec4<f32>(as_seen(light), 1.0) * a * v.tint.a * door_cover(v.at);
}
