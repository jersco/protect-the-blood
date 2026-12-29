#include "life/light.part.wgsl"
#include "life/lamps.part.wgsl"
#include "life/numbers.part.wgsl"
#include "records.part.wgsl"
#include "folk.part.wgsl"

// The soft shadow under every person, horse and cart: faded at its rim, so it is `discard`ed where it is nothing.
@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    let cover = min(v.at.w, 1.0) * door_cover(v.at.xy);
    let c = v.n.xy;
    // Dark by the feet, softer and fainter where the head falls.
    let far = c.x * 0.5 + 0.5;
    let edge = length(vec2<f32>(max(abs(c.x) - 0.40, 0.0) / 0.38, c.y / mix(0.55, 0.85, far)));
    let sunny = v.sun * smoothstep(0.0, 0.2, numbers.hour.sun.w);
    var a = (1.0 - smoothstep(mix(0.35, 0.08, far), 0.92, edge)) * mix(0.30, mix(0.80, 0.44, far), sunny);
    if (v.lamp.x > 0.0) {
        // Beside a lamp it is that of a person: coat, shoulders, neck and head, softer toward the head.
        let coat = mix(0.44, 0.62, smoothstep(-1.0, 0.25, c.x)) * (1.0 - smoothstep(0.30, 0.52, c.x));
        let head = sqrt(max(1.0 - pow((c.x - 0.68) / 0.24, 2.0), 0.0)) * 0.34;
        let half_ = max(max(coat, head), 0.16 * step(c.x, 0.70));
        let soft = mix(0.10, 0.34, far);
        let one = (1.0 - smoothstep(half_ - soft * 0.5, half_ + soft, abs(c.y))) * smoothstep(-1.0, -0.86, c.x) * (1.0 - smoothstep(0.84, 1.0, c.x));
        a = mix(a, max(one * mix(0.92, 0.50, far), max(a * 0.35, 0.80 * (1.0 - smoothstep(0.25, 1.0, length(vec2<f32>((c.x + 0.80) / 0.24, c.y / 0.95)))))), v.lamp.x * (1.0 - v.lamp.y));
    }
    a *= cover;
    if (a < 0.004) { discard; }
    return vec4<f32>(0.0, 0.0, 0.0, a);
}
