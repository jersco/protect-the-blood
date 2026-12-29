#include "life/records.part.wgsl"
#include "life/bones.part.wgsl"
#include "life/numbers.part.wgsl"
#include "figures.part.wgsl"

// Cut-out, faded or shadowed figures: `discard`s what the picture leaves out, what is half gone and the back of a shadow.
@fragment fn fs(v: Out, @builtin(front_facing) front: bool) -> @location(0) vec4<f32> {
    var s = textureSample(paint, door_round, v.uv, 0);
    // Between the hairs of a lock and in the holes of a rag there is nothing.
    // Between the two it is as sharp as the screen can show, and no sharper.
    let rough = length(fwidth(v.n));
    let edge = clamp((s.a - 0.10) / max(fwidth(s.a), 0.004) + 0.5, 0.0, 1.0);
    if (edge < 0.25) { discard; }
    // Whoever is half gone is so by pixels, in the pattern of a fine mist.
    if (v.dark < 0.5 && v.tint.a < 0.99 && fract(52.98 * fract(dot(floor(v.screen * door.scale), vec2<f32>(0.0671, 0.00584)))) > v.tint.a) { discard; }
    if (v.dark > 0.5) {
        // Of what is closed one side is enough.
        if (v.dark < 0.7 && !front) { discard; }
        return vec4<f32>(numbers.mist.rgb * 0.05, 1.0) * 0.55 * door_cover(v.screen);
    }
    s = vec4<f32>(pow(s.rgb, vec3<f32>(2.2)) * v.tint.rgb, s.a);
    let t = vec4<f32>(s.rgb * v.shade, clamp((s.a - 0.2) * 1.25, 0.0, 1.0));
    // What gives its own light keeps none of the light that falls on it.
    let glow = t.a > 0.985;
    var c: vec3<f32>;
    if (glow) {
        c = t.rgb * 2.4;
    } else {
        let eye = vec3<f32>(0.0, DOWN, FLAT); var n = normalize(v.n);
        if (dot(n, eye) < 0.0 && (!front || v.dark > 0.1)) { n = -n; } let l = v.toward;
        // Where the surface turns a lot from one pixel to the next, as fur from afar, single glints would only sparkle.
        let calm = 1.0 / (1.0 + 5.0 * rough);
        let turned = clamp(1.0 - dot(n, eye), 0.0, 1.0);
        let lit = clamp(dot(n, l) * 0.72 + 0.28, 0.0, 1.0);
        c = t.rgb * (numbers.light.rgb * (0.72 + 0.28 * n.y) + numbers.key.rgb * lit * lit);
        // The edge that the strong light catches from behind: it cuts a dark figure out of a dark land.
        let rim = pow(turned, 2.6) * smoothstep(-0.15, 0.75, dot(n, l) + 0.45 * n.y) * numbers.key.a;
        c += numbers.key.rgb * rim * sqrt(calm) * (0.05 + t.rgb * 2.2);
        let facing = max(dot(n, v.half_), 0.0);
        if (facing > 0.0) { c += numbers.key.rgb * pow(facing, 26.0) * t.a * t.a * 1.4 * calm * (0.25 + t.rgb); }
    }
    if (numbers.mist.a > 0.0) { c = mix(c, numbers.mist.rgb, numbers.mist.a * smoothstep(0.75, 0.0, v.at.y)); }
    let k = door_cover(v.screen) * edge;
    return vec4<f32>(pow(clamp(c, vec3<f32>(0.0), vec3<f32>(1.0)), vec3<f32>(1.0 / 2.2)) * k, k);
}
