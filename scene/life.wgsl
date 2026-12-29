#include "life/light.part.wgsl"
#include "life/lamps.part.wgsl"
#include "life/records.part.wgsl"
#include "life/herd.part.wgsl"
#include "life/numbers.part.wgsl"
#include "life.part.wgsl"

// The beasts' bodies: the shadow triangles are their own draw, so nothing here is `discard`ed.
@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    let fine = length(fwidth(v.own));
    let cover = min(v.at.w, 1.0) * door_cover(v.at.xy);
    // Without a sky it is shown as it was painted: none of the light and none of the grain is worked out.
    if (numbers.hour.how.w < 0.5) { return vec4<f32>(v.c, 1.0) * cover; }
    var own = v.c;
    // Hair lies back along it; seen from far it is one colour.
    let hide = 1.0 - smoothstep(0.012, 0.05, fine);
    if (hide > 0.0) {
        let hair = grain(v.own * vec3<f32>(120.0, 120.0, 34.0)) * 0.6 + grain(v.own * vec3<f32>(260.0, 260.0, 60.0)) * 0.4;
        own *= mix(1.0, 0.62 + 0.76 * hair, hide);
    }
    own *= 0.86 + 0.28 * grain(v.own * 9.0);
    let n = normalize(v.n.xyz);
    let open = clamp(v.n.w, 0.0, 1.0);
    let face = max(dot(n, to_sun()) * 0.88 + 0.12, 0.0);
    let bright = numbers.hour.sun.rgb * v.sun * face;
    let around = numbers.hour.sky.rgb * (0.50 + 0.50 * n.z) * open * 1.15 + numbers.hour.ground.rgb * (0.35 + 0.65 * (1.0 - n.z)) * (0.25 + 0.75 * open);
    let away = 1.0 - max(dot(n, to_eye()), 0.0);
    let turned = away * away * away;
    var light = own * (bright + around + v.lamp * (0.40 + 0.60 * open));
    light += (numbers.hour.sun.rgb * v.sun * 0.05 + numbers.hour.sky.rgb * 0.05) * turned * open;
    return vec4<f32>(as_seen(light), 1.0) * cover;
}
