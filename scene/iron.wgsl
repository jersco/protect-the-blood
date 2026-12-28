// The face of a panel, laid over its plate: beaten iron with a fine grain, darker toward its edges, one faint shaft of
// pale light across it, and as it opens a glint that leaves the stone at its head and runs down both edges.
struct Iron {
    age: f32,    // seconds since the panel opened; far on when nothing runs
    cut: f32,    // points cut off its corners
    glint: f32,  // 0..1: how bright the glint is
    shaft: f32,  // 0..1: how bright the shaft of light is
}
@group(0) @binding(3) var<uniform> iron: Iron;

struct Varying {
    @builtin(position) position: vec4<f32>,
    @location(0) at: vec2<f32>,
}

const IRON_GLINT_SECS: f32 = 1.1;  // how long the glint takes from the head to the foot
const IRON_REACH: f32 = 34.0;      // points of the edge that are lit at once
const IRON_VIGNETTE: f32 = 0.34;   // how dark the edges are
const IRON_DENTS: f32 = 0.11;      // how deep the hammer went

@vertex
fn vs(@builtin(vertex_index) i: u32) -> Varying {
    let corner = vec2<f32>(f32(i == 1u || i == 2u || i == 4u), f32(i == 2u || i == 4u || i == 5u));
    var out: Varying;
    out.at = door.box_rect.xy + corner * door.box_rect.zw;
    out.position = door_place(out.at);
    return out;
}

fn iron_dice(p: vec2<f32>) -> f32 {
    let q = fract(p * vec2<f32>(0.1031, 0.1030));
    let r = q + dot(q, q.yx + 33.33);
    return fract((r.x + r.y) * r.x);
}

fn iron_soft(p: vec2<f32>) -> f32 {
    let i = floor(p);
    let f = p - i;
    let u = f * f * (3.0 - 2.0 * f);
    return mix(mix(iron_dice(i), iron_dice(i + vec2<f32>(1.0, 0.0)), u.x), mix(iron_dice(i + vec2<f32>(0.0, 1.0)), iron_dice(i + vec2<f32>(1.0, 1.0)), u.x), u.y);
}

@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    let p = v.at - door.box_rect.xy;
    let size = door.box_rect.zw;
    let half = size * 0.5;
    // How far inside the plate, whose corners are cut.
    let q = half - abs(p - half);
    let deep = min(min(q.x, q.y), (q.x + q.y - iron.cut) * 0.7071);
    let inside = clamp(deep * max(door.scale, 1.0) + 0.5, 0.0, 1.0);

    // The dents of the hammer, lit from the upper left, and the grain of the metal.
    let to_light = vec2<f32>(1.4, 1.8);
    let dents = iron_soft((p + to_light) / 11.0) - iron_soft((p - to_light) / 11.0) + 0.6 * (iron_soft((p + to_light) / 29.0 + 7.0) - iron_soft((p - to_light) / 29.0 + 7.0));
    let grain = iron_dice(floor(p * 2.0)) - 0.5;
    let relief = dents * IRON_DENTS + grain * 0.022;

    let edge = 1.0 - smoothstep(0.0, 40.0, deep);
    let shade = IRON_VIGNETTE * edge * edge + max(-relief, 0.0);

    // The shaft falls from the upper right, broad and soft, and is gone toward the foot.
    let across = (p.x + p.y * 0.55 - size.x * 0.74) / 58.0;
    let shaft = exp(-across * across) * exp(-p.y / 170.0) * iron.shaft;
    var light = vec3<f32>(0.80, 0.86, 1.0) * (shaft * 0.075 + max(relief, 0.0) * (0.55 + 2.2 * shaft));

    // How far along the edge this is, from the middle of the head down either side.
    if (iron.age < IRON_GLINT_SECS + 0.3 && iron.glint > 0.0) {
        let x = abs(p.x - half.x);
        var along = x;
        if (q.x < q.y) { along = half.x + p.y; } else if (p.y > half.y) { along = size.x + size.y - x; }
        let t = clamp(iron.age / IRON_GLINT_SECS, 0.0, 1.4);
        let off = (along - (size.x + size.y) * t * (1.6 - 0.6 * t)) / IRON_REACH;
        let near = deep - 2.2;
        let run = exp(-off * off) * iron.glint * (1.0 - smoothstep(0.75, 1.0, t));
        light += vec3<f32>(1.0, 0.86, 0.58) * run * (0.85 * exp(-near * near / 1.6) + 0.17 * exp(-deep / 9.0));
    }
    return vec4<f32>(light, clamp(shade, 0.0, 1.0)) * inside * door_cover(v.at);
}
