#include "life/light.part.wgsl"
#include "life/lamps.part.wgsl"
#include "life/herd.part.wgsl"
#include "life.part.wgsl"

// The soft shadow under every beast: faded at its rim, so it is `discard`ed where it is nothing.
@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    let cover = min(v.at.w, 1.0) * door_cover(v.at.xy);
    let d = length(v.n.xy);
    let a = (1.0 - smoothstep(0.25, 1.0, d)) * mix(0.26, 0.56, v.sun * smoothstep(0.0, 0.2, numbers.sun.w)) * cover;
    if (a < 0.004) { discard; }
    return vec4<f32>(0.0, 0.0, 0.0, a);
}
