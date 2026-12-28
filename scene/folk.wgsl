#include "life/light.part.wgsl"
#include "life/lamps.part.wgsl"
#include "folk.part.wgsl"

// People and what they bear: the shadow triangles are their own draw, so nothing here is `discard`ed.
@fragment
fn fs(v: Varying) -> @location(0) vec4<f32> {
    let cover = min(v.at.w, 1.0) * door_cover(v.at.xy);
    let fine = length(fwidth(v.own.xyz));
    let stuff = i32(v.at.z + 0.5);
    // Cloth that smoulders and iron with runes are cloth and iron first.
    let what = select(select(stuff, 1, stuff == 12), 3, stuff == 13);
    // Without a sky it is shown as it was painted: none of the light and none of the grain is worked out.
    if (numbers.how.w < 0.5) { return vec4<f32>(v.c, 1.0) * cover; }
    if (what == 10) { return vec4<f32>(as_seen(v.c * (3.2 + 5.0 * max(dot(normalize(v.n.xyz), to_eye()), 0.0))), 1.0) * cover; }
    let p = v.own.xyz;
    let near_ = 1.0 - smoothstep(0.004, 0.016, fine);
    let some = 1.0 - smoothstep(0.012, 0.05, fine);
    var own = v.c;
    var shine = 0.03;
    var n = normalize(v.n.xyz);
    if (what == 0) {
        own *= 0.92 + 0.16 * grain(p * 30.0);
        shine = 0.10;
        if (some > 0.0 && p.y > 0.86 && p.x > 0.02 && p.y < 1.0) {
            // A face, for whoever comes that near.
            let e = vec2<f32>((abs(p.z) - 0.0235) / 0.0105, (p.y - 0.942) / 0.0062);
            let r = dot(e, e);
            let i = vec2<f32>((abs(p.z) - 0.0235) / 0.0050, (p.y - 0.942) / 0.0062);
            let sharp_ = clamp(fine * 60.0, 0.12, 0.9);
            own = mix(own, vec3<f32>(0.55, 0.52, 0.47), (1.0 - smoothstep(1.0 - sharp_, 1.0 + sharp_, r)) * some);
            own = mix(own, vec3<f32>(0.018, 0.014, 0.012), (1.0 - smoothstep(1.0 - sharp_, 1.0 + sharp_, dot(i, i))) * some);
            // Under the brow, beside the nose and under the lip it is darker.
            own *= 1.0 - 0.42 * (1.0 - smoothstep(0.2, 1.0, length(vec2<f32>((abs(p.z) - 0.024) / 0.022, (p.y - 0.944) / 0.016)))) * some;
            let brow = (1.0 - smoothstep(0.5, 1.0, abs(p.y - 0.958 + abs(abs(p.z) - 0.022) * 0.20) / 0.0050)) * (1.0 - smoothstep(0.7, 1.0, abs(abs(p.z) - 0.024) / 0.016));
            own *= 1.0 - 0.72 * brow * some;
            let mouth = (1.0 - smoothstep(0.4, 1.0, abs(p.y - 0.8985) / 0.0036)) * (1.0 - smoothstep(0.7, 1.0, abs(p.z) / 0.019));
            own = mix(own, own * vec3<f32>(0.50, 0.30, 0.30), mouth * some);
            own *= mix(vec3<f32>(1.0), vec3<f32>(1.12, 0.88, 0.84), (1.0 - smoothstep(0.3, 1.0, length(vec2<f32>((abs(p.z) - 0.034) / 0.018, (p.y - 0.918) / 0.016)))) * some);
        }
    } else if (what == 1 || what == 8) {
        if (near_ > 0.0) {
            let weave = sin(p.y * 900.0) * sin((p.x + p.z) * 900.0);
            own *= 1.0 + 0.10 * weave * near_;
        }
        own *= 0.88 + 0.22 * grain(vec3<f32>(p.x * 26.0, p.y * 6.0, p.z * 26.0));
        // Worn and dirty toward the hem.
        own *= mix(0.72, 1.0, smoothstep(0.05, 0.42, p.y)) * (0.90 + 0.18 * grain(p * 70.0));
        if (what == 8 && some > 0.0) {
            // Quilted in long seams.
            let a = atan2(p.z, p.x) * 11.0;
            let seam = abs(sin(a));
            own *= mix(1.0, 0.52 + 0.55 * smoothstep(0.0, 0.42, seam), some);
        }
    } else if (what == 2) {
        own *= 0.58 + 0.72 * grain(p * 46.0);
        own *= 0.88 + 0.22 * grain(p * 190.0);
        shine = 0.22;
    } else if (what == 3) {
        own *= 0.70 + 0.42 * grain(p * 58.0);
        // Scratches, and rust in the corners.
        if (near_ > 0.0) { own *= 1.0 + 0.30 * (grain(vec3<f32>(p.x * 60.0, p.y * 420.0, p.z * 60.0)) - 0.5) * near_; }
        own = mix(own, own * vec3<f32>(0.80, 0.56, 0.38), smoothstep(0.60, 0.82, grain(p * 27.0 + v.own.w * 40.0)) * 0.55);
        shine = 1.0;
    } else if (what == 4) {
        // Rings, with dark between them.
        if (near_ > 0.0) {
            let q = vec2<f32>(atan2(p.z, p.x) * 0.10 + (p.x + p.z) * 0.15, p.y) * 250.0;
            let ring = abs(sin(q.y * 1.5)) * abs(sin(q.x * 1.1 + floor(q.y * 0.4775) * 1.5708));
            own *= mix(0.86, 0.42 + 1.05 * ring, near_);
        } else {
            own *= 0.86;
        }
        own *= 0.76 + 0.40 * grain(p * 40.0);
        shine = 0.55;
    } else if (what == 5) {
        own *= 0.60 + 0.72 * grain(vec3<f32>(p.x * 110.0, p.y * 16.0, p.z * 110.0));
        shine = 0.08;
    } else if (what == 6) {
        if (some > 0.0) {
            let lock = grain(vec3<f32>(p.x * 130.0, p.y * 24.0, p.z * 130.0)) * 0.65 + grain(vec3<f32>(p.x * 330.0, p.y * 40.0, p.z * 330.0)) * 0.35;
            own *= mix(1.0, 0.45 + 1.05 * lock, some);
        }
        shine = 0.20;
    } else if (what == 7) {
        if (near_ > 0.0) {
            let a = atan2(p.z, p.x);
            own *= 1.0 + 0.45 * sin(a * 60.0) * sin(length(p.xz) * 700.0 + p.y * 500.0) * near_;
        }
        own *= 0.76 + 0.42 * grain(p * 52.0);
    } else if (what == 9) {
        own *= 0.40 + 1.10 * grain(p * vec3<f32>(150.0, 60.0, 150.0));
    }
    if (what == 14) { own *= 0.62 + 0.62 * grain(vec3<f32>(p.x * 90.0, p.y * 40.0, p.z * 90.0)); shine = 0.12; }
    // Cloth and hide give a little where the light falls on them.
    if (some > 0.0 && (what == 1 || what == 2 || what == 8)) {
        let q = vec3<f32>(p.x * 30.0, p.y * 11.0, p.z * 30.0);
        let g = grain(q);
        n = normalize(n + vec3<f32>(grain(q + vec3<f32>(0.6, 0.0, 0.0)) - g, grain(q + vec3<f32>(0.0, 0.0, 0.6)) - g, grain(q + vec3<f32>(0.0, 0.6, 0.0)) - g) * 0.45 * some);
    }
    let open = clamp(v.n.w, 0.0, 1.0);
    let sun = to_sun();
    let face = max(dot(n, sun) * 0.92 + 0.08, 0.0);
    let bright = numbers.sun.rgb * v.sun * face;
    let around = numbers.sky.rgb * (0.50 + 0.50 * n.z) * open * 1.15 + numbers.ground.rgb * (0.35 + 0.65 * (1.0 - n.z)) * (0.25 + 0.75 * open);
    let eye = to_eye();
    let away = 1.0 - max(dot(n, eye), 0.0);
    let edge = away * away * away;
    var light = own * (bright + around + v.lamp * (0.40 + 0.60 * open));
    let half_ = normalize(sun + eye);
    let gloss = pow(max(dot(n, half_), 0.0), mix(14.0, 60.0, min(shine, 1.0))) * shine;
    light += numbers.sun.rgb * v.sun * gloss * mix(vec3<f32>(0.35), own * 2.2 + 0.10, step(0.5, shine));
    if (shine > 0.5) {
        // Metal shows the sky above and the ground below.
        let back = reflect(-eye, n);
        light += own * mix(numbers.ground.rgb * 0.5, numbers.sky.rgb * 1.6 + numbers.sun.rgb * v.sun * 0.25, smoothstep(-0.25, 0.75, back.z)) * shine * 0.55;
        let nz = max(n.z * 0.4 + 0.6, 0.0);
        let nz2 = nz * nz;
        light += v.lamp * own * (nz2 * nz2) * 0.6 * shine;
    }
    light += (numbers.sun.rgb * v.sun * 0.06 + numbers.sky.rgb * 0.06) * edge * open;
    if (stuff == 12) {
        // Embers eat their way up from the hem.
        let eaten = grain(vec3<f32>(p.x * 34.0, p.y * 30.0 - door.time * 0.55, p.z * 34.0));
        let low = 1.0 - smoothstep(0.06, 0.46, p.y);
        light = light * (1.0 - 0.6 * low * eaten) + vec3<f32>(1.0, 0.17, 0.015) * smoothstep(0.80 - 0.34 * low, 1.02 - 0.34 * low, eaten) * low * 3.2;
    }
    if (stuff == 13) {
        // Signs cut into the iron, that brighten one after the other.
        let q = vec2<f32>(atan2(p.z, p.x) * 3.2, p.y * 24.0);
        let cell = floor(q);
        let f = fract(q) - 0.5;
        let a = speck(vec3<f32>(cell, 3.0)) - 0.5;
        let cut = max(smoothstep(0.13, 0.05, abs(f.x - a * 0.5)) * step(abs(f.y), 0.36), smoothstep(0.13, 0.05, abs(f.y - a * 0.7)) * step(abs(f.x), 0.30));
        light += vec3<f32>(0.08, 0.32, 1.0) * cut * some * (0.7 + 1.6 * pow(0.5 + 0.5 * sin(door.time * 1.6 - cell.y * 0.8 + cell.x), 3.0));
    }
    return vec4<f32>(as_seen(light), 1.0) * cover;
}
