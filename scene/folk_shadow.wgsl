#include "life/light.part.wgsl"
#include "life/lamps.part.wgsl"
#include "folk.part.wgsl"
#include "home.part.wgsl"

// The soft shadow under every person, horse and cart: faded at its rim, so it is `discard`ed where it is nothing.
@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    let cover = min(v.at.w, 1.0) * door_cover(v.at.xy);
    let c = v.n.xy;
    // Dark by the feet, softer and fainter where the head falls.
    let far = c.x * 0.5 + 0.5;
    let edge = length(vec2<f32>(max(abs(c.x) - 0.55, 0.0) / 0.45, c.y / mix(0.62, 1.0, far)));
    let sunny = v.sun * smoothstep(0.0, 0.2, numbers.sun.w);
    let a = (1.0 - smoothstep(mix(0.45, 0.10, far), 1.0, edge)) * mix(0.24, mix(0.66, 0.38, far), sunny) * cover;
    if (a < 0.004) { discard; }
    return vec4<f32>(0.0, 0.0, 0.0, a);
}
