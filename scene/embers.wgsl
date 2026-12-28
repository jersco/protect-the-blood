// The heat in the strong key: its red breathes slowly from the foot, and a few embers rise in it.
struct Embers { cut: f32, heat: f32 }
@group(0) @binding(3) var<uniform> embers: Embers;

struct Varying {
    @builtin(position) position: vec4<f32>,
    @location(0) at: vec2<f32>,
}

const EMBERS_BREATH: f32 = 2.1;   // radians a second: a breath of three seconds
const EMBERS_CELL: f32 = 26.0;    // points between one column of embers and the next
const EMBERS_RISE: f32 = 9.0;     // points a second

@vertex
fn vs(@builtin(vertex_index) i: u32) -> Varying {
    let corner = vec2<f32>(f32(i == 1u || i == 2u || i == 4u), f32(i == 2u || i == 4u || i == 5u));
    var out: Varying;
    out.at = door.box_rect.xy + corner * door.box_rect.zw;
    out.position = door_place(out.at);
    return out;
}

@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    let p = v.at - door.box_rect.xy;
    let size = door.box_rect.zw;
    let q = size * 0.5 - abs(p - size * 0.5);
    let deep = min(min(q.x, q.y), (q.x + q.y - embers.cut) * 0.7071) - 2.0;
    let inside = clamp(deep * max(door.scale, 1.0) + 0.5, 0.0, 1.0);

    let breath = 0.62 + 0.38 * sin(door.time * EMBERS_BREATH);
    let low = clamp(p.y / size.y, 0.0, 1.0);
    let wide = 1.0 - abs(p.x / size.x * 2.0 - 1.0);
    var light = vec3<f32>(0.85, 0.20, 0.07) * low * low * (0.35 + 0.65 * wide) * breath * 0.34;

    // One ember to a column, each with a place, a pace and a time of its own.
    let column = floor(p.x / EMBERS_CELL);
    let own = fract(sin(column * 127.1 + 3.7) * 43758.5453);
    let high = size.y + 6.0;
    let y = high - (door.time * EMBERS_RISE * (0.7 + 0.8 * own) + own * high * 3.0) % high;
    let x = (column + 0.25 + 0.5 * own) * EMBERS_CELL + 2.0 * sin(door.time * 1.3 + own * 9.0);
    let far = length(p - vec2<f32>(x, y));
    let life = smoothstep(0.0, 0.35, y / high) * f32(own > 0.35);
    light += vec3<f32>(1.0, 0.62, 0.25) * life * (0.75 * exp(-far * far / 0.9) + 0.18 * exp(-far * far / 12.0));
    return vec4<f32>(light * embers.heat, 0.0) * inside * door_cover(v.at);
}
