#include "life/light.part.wgsl"
#include "life/lamps.part.wgsl"
#include "life/leaves.part.wgsl"
#include "solids.part.wgsl"

// A pattern of the screen's pixels, 0 to 1: with it a thing is seen through by leaving some of them out.
fn sieve(p: vec2<f32>) -> f32 { return fract(52.9829189 * fract(dot(floor(p), vec2<f32>(0.06711056, 0.00583715)))); }

// What can be seen through where somebody stands behind it: the `discard`ing solid.
@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    let dx = dpdx(v.uv);
    let dy = dpdy(v.uv);
    let wx = dpdx(v.world);
    let wy = dpdy(v.world);
    // Whoever stands behind it is seen through a round opening in it.
    var left_ = v.at.w;
    let spots_ = i32(numbers.more.y + 0.5);
    for (var k = 0; k < 8; k++) {
        if (k >= spots_ || left_ <= 0.1) { break; }
        let who = numbers.spots[k];
        if (v.position.z >= how_deep(who.xy, who.z) - 0.0004) { continue; }
        let d = (v.at.xy - on_screen(who.xy)) / door.zoom + vec2<f32>(0.0, who.z + 9.0);
        // Round a crowd it is as wide as the crowd.
        let more_ = max(-who.w, 0.0);
        left_ = min(left_, 0.10 + 0.90 * smoothstep(17.0 + more_, 34.0 + more_ * 1.25, length(d * vec2<f32>(1.0, 1.0 + 0.35 * step(1.0, more_)))));
    }
    if (left_ < 0.995 && sieve(v.position.xy) >= left_) { discard; }
    return shade_solid(v, dx, dy, wx, wy);
}
