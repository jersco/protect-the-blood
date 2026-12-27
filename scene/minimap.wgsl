// The land of the small map: one record for each diamond-shaped cell of the square of land the small map fits.
// One instanced draw, one diamond for a record, its colour straight from the record. It needs no texture and no depth.

struct Cell {
    @location(0) x: u32,            // u8: the cell's place across the fit
    @location(1) y: u32,            // u8: down the fit
    @location(2) spare: u32,        // u16: 1 where the cell is not known, 0 where it is
    @location(3) colour: vec4<f32>, // unorm8: the colour of the cell
}

struct Varying {
    @builtin(position) position: vec4<f32>,
    @location(0) colour: vec4<f32>,
    @location(1) local: vec2<f32>,  // which corner of the cell
    @location(2) at: vec2<f32>,     // the point of the window
    @location(3) @interpolate(flat) unknown: f32,
}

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
    out.unknown = f32(c.spare);
    return out;
}

@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    var rgb = v.colour.rgb;
    // What nobody has seen is dark parchment, with a little lighter rim to each diamond.
    if (v.unknown > 0.5) {
        let edge = min(min(v.local.x, 1.0 - v.local.x), min(v.local.y, 1.0 - v.local.y));
        let rim = 1.0 - smoothstep(0.03, 0.18, edge);
        rgb = mix(rgb, vec3<f32>(60.0 / 255.0, 52.0 / 255.0, 46.0 / 255.0), rim);
    }
    else { rgb = min(rgb * 1.15, vec3<f32>(1.0)); }
    return vec4<f32>(rgb, 1.0) * door_cover(v.at);
}
