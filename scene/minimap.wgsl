// The land of the small map: one record for each diamond-shaped cell of the square of land the small map fits.
// One instanced draw, one diamond for a record, and the veil of the large map over it: dark mist where nothing is
// known, burning back as the land is known, a cold dim wash where it is known but not watched, and clear where watched.
struct Cell {
    @location(0) x: u32,      // u8: the cell's place across the fit
    @location(1) y: u32,      // u8: down the fit
    @location(2) known: u32,  // u8: how known the cell is, 0 not at all to 255 wholly
    @location(3) watched: u32,// u8: how watched it is now, 0 to 255
    @location(4) colour: vec4<f32>, // unorm8: the colour of the land
}

struct Varying {
    @builtin(position) position: vec4<f32>,
    @location(0) colour: vec4<f32>,
    @location(1) local: vec2<f32>,  // which corner of the cell
    @location(2) at: vec2<f32>,     // the point of the window
    @location(3) @interpolate(flat) known: f32,
    @location(4) @interpolate(flat) watched: f32,
    @location(5) @interpolate(flat) cell: vec2<f32>, // the cell's place in the fit
}

// The look of the small map's veil, to tune by eye. Colours are display colours, 0 to 1.
const MINI_MIST_DEEP: vec3<f32> = vec3<f32>(0.105, 0.135, 0.185); // 0..1: thick unknown mist, dark blue-grey
const MINI_MIST_LIT: vec3<f32> = vec3<f32>(0.270, 0.330, 0.420); // 0..1: lit mist where the bank rolls and at its edge
const MINI_MIST_EDGE: f32 = 0.55; // 0..1: how much lighter the mist is toward its thin edge
const MINI_NOISE: f32 = 0.34; // 0.1..1: noise cells to a cell of the fit; smaller is broader rolls
const MINI_DRIFT: vec2<f32> = vec2<f32>(0.030, 0.010); // 0..0.1: noise cells a second the bank rolls
const MINI_TEAR: f32 = 0.50; // 0..0.9: how far noise tears the edge as the mist burns back
const MINI_RIM: f32 = 0.40; // 0..1: brightness of the pale rim on the burning edge
const MINI_RIM_COLOR: vec3<f32> = vec3<f32>(0.72, 0.82, 0.96); // pale rim of light on the moving edge
const MINI_KNOWN_CLEAR: f32 = 0.85; // 0..1: how bright the land is where watched
const MINI_MEMORY: f32 = 0.45; // 0..1: how much known-but-unwatched land is darkened, cooled and faded
const MINI_MEMORY_DIM: vec3<f32> = vec3<f32>(0.62, 0.72, 0.84); // 0..1: how much darker and colder it turns

// Cells run across and down a square of the land, which lies as a diamond in the area of the small map: 64 cells
// make the 192 by 96 points of it, as the whole land does in miniature.
@vertex
fn vs(c: Cell, @builtin(vertex_index) i: u32) -> Varying {
    let u = f32(i == 1u || i == 2u || i == 4u);
    let v = f32(i == 2u || i == 4u || i == 5u);
    let gx = f32(c.x) + u;
    let gy = f32(c.y) + v;
    var out: Varying;
    out.at = door.origin + vec2<f32>(96.0 + (gx - gy) * 1.5, (gx + gy) * 0.75) * door.zoom;
    out.position = door_place(out.at);
    out.colour = c.colour;
    out.local = vec2<f32>(u, v);
    out.known = f32(c.known) / 255.0;
    out.watched = f32(c.watched) / 255.0;
    out.cell = vec2<f32>(f32(c.x), f32(c.y));
    return out;
}

fn dice(p: vec2<f32>) -> f32 {
    return fract(sin(dot(p, vec2<f32>(12.9898, 78.233))) * 43758.5453);
}

// Smooth chance at `p`, from -1 to 1 is not needed: 0 to 1, eased between its corners.
fn soft(p: vec2<f32>) -> f32 {
    let i = floor(p);
    let f = p - i;
    let u = f * f * (3.0 - 2.0 * f);
    let a = mix(dice(i), dice(i + vec2<f32>(1.0, 0.0)), u.x);
    let b = mix(dice(i + vec2<f32>(0.0, 1.0)), dice(i + vec2<f32>(1.0, 1.0)), u.x);
    return mix(a, b, u.y);
}

@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    let q = v.cell * MINI_NOISE;
    let roll = soft(q + door.time * MINI_DRIFT);
    let wisp = soft(q * 2.4 + vec2<f32>(-door.time * MINI_DRIFT.y, door.time * MINI_DRIFT.x) * 1.8 + vec2<f32>(13.7, 4.1));
    // The mist where nothing is known, torn as it burns back from the edge.
    let r = 1.0 - v.known;
    let burn = r * (1.0 - r) * 4.0;
    let tear = ((roll - 0.5) * 0.7 + (wisp - 0.5) * 0.5) * MINI_TEAR * (0.3 + 0.7 * burn) * smoothstep(0.0, 0.12, r);
    let cover = smoothstep(0.34, 0.64, r + tear) * smoothstep(0.0, 0.06, r);
    let thin = 1.0 - smoothstep(0.40, 1.0, r);
    let lit = clamp((roll - 0.38) * 1.2 + thin * MINI_MIST_EDGE, 0.0, 1.0);
    let mist = mix(MINI_MIST_DEEP, MINI_MIST_LIT, lit);
    let band = smoothstep(0.04, 0.20, r) * (1.0 - smoothstep(0.48, 0.92, r));
    let rim = MINI_RIM * band * (0.4 + 0.8 * wisp);

    // The land: clear where watched, colder and dimmer where known but not watched now.
    let luma = dot(v.colour.rgb, vec3<f32>(0.30, 0.59, 0.11));
    let cold = mix(vec3<f32>(luma), v.colour.rgb, 1.0 - MINI_MEMORY) * MINI_MEMORY_DIM;
    let remembered = (1.0 - v.watched) * smoothstep(0.25, 0.95, v.known);
    var rgb = mix(v.colour.rgb * MINI_KNOWN_CLEAR, cold, remembered);
    rgb = mix(rgb, mist, cover);
    rgb += MINI_RIM_COLOR * rim * (1.0 - remembered * 0.5);
    return vec4<f32>(min(rgb, vec3<f32>(1.0)), 1.0) * door_cover(v.at);
}
