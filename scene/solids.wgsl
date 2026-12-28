#include "life/light.part.wgsl"
#include "life/lamps.part.wgsl"
#include "life/leaves.part.wgsl"
#include "solids.part.wgsl"

// The usual solid: no part of it is left out, so nothing in it is `discard`ed.
@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    let dx = dpdx(v.uv);
    let dy = dpdy(v.uv);
    let wx = dpdx(v.world);
    let wy = dpdy(v.world);
    return shade_solid(v, dx, dy, wx, wy);
}
