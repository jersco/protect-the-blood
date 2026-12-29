#include "life/light.part.wgsl"
#include "life/lamps.part.wgsl"
#include "life/numbers.part.wgsl"
#include "records.part.wgsl"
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
    if (numbers.hour.how.w < 0.5) { return vec4<f32>(v.c, 1.0) * cover; }
    if (what == 10) { return vec4<f32>(as_seen(v.c * (3.2 + 5.0 * max(dot(normalize(v.n.xyz), to_eye()), 0.0))), 1.0) * cover; }
    let p = v.own.xyz;
    let near_ = 1.0 - smoothstep(0.004, 0.012, fine);
    let some = 1.0 - smoothstep(0.012, 0.05, fine);
    let sun = to_sun();
    let eye = to_eye();
    let half_ = normalize(sun + eye);
    var own = v.c;
    var n = normalize(v.n.xyz);
    // How far light creeps round it, how much it shines and how narrowly, how much of the sky it mirrors, and its nap.
    var creeps = 0.10;
    var shine = 0.0;
    var narrow = 14.0;
    var mirrors = 0.0;
    var nap = 0.05;
    var glints = 0.0;
    if (what == 1 || what == 8) {
        // Wool and linen: dull, soft where the light ends, paler along its edge.
        let q = vec3<f32>(p.x * 27.0, p.y * 10.0, p.z * 27.0);
        let g = grain(q);
        own *= (0.66 + 0.58 * g) * (0.46 + 0.66 * smoothstep(0.25, 0.62, grain(p * 13.0 + v.own.w * 19.0)));
        // Worn thin and grey where it rubs.
        let worn = smoothstep(0.60, 0.82, grain(p * vec3<f32>(41.0, 23.0, 41.0) + v.own.w * 7.0)) * some;
        own = mix(own, vec3<f32>(dot(own, vec3<f32>(0.3, 0.55, 0.15))) * vec3<f32>(1.35, 1.25, 1.10) + 0.006, worn * 0.55);
        if (near_ > 0.0) { own *= 1.0 + 0.055 * sin(p.y * 1300.0) * sin((p.x + p.z) * 1300.0) * near_; }
        // Mended here and there with what there was.
        let k = fract(v.own.w * 61.7);
        let patch_ = max(abs(atan2(p.z, p.x) * 0.10 - (k - 0.5) * 0.44), abs(p.y - 0.30 - 0.38 * fract(k * 9.1)) * 0.85) - 0.022;
        if (what == 1 && some > 0.0 && abs(p.z) < 0.16) {
            let on = (1.0 - smoothstep(0.0, 0.003, patch_)) * step(0.52, fract(k * 5.3)) * step(p.y, 0.70);
            own = mix(own, own * mix(vec3<f32>(0.50, 0.46, 0.44), vec3<f32>(1.45, 1.35, 1.15), step(0.5, fract(k * 3.7))), on * some * 0.75);
            own *= 1.0 - 0.45 * some * (1.0 - smoothstep(0.0015, 0.0045, abs(patch_ + 0.002))) * step(0.52, fract(k * 5.3)) * step(p.y, 0.70);
        }
        // Mud climbs from the hem, in tongues.
        let mud = smoothstep(0.44, 0.06, p.y + 0.16 * (g - 0.5));
        own = mix(own, vec3<f32>(0.030, 0.023, 0.016) + own * 0.22, mud * 0.80);
        if (what == 8 && some > 0.0) {
            // Quilted in long seams, each roll of it round.
            let a = atan2(p.z, p.x) * 11.0;
            let roll = abs(sin(a));
            own *= mix(1.0, 0.46 + 0.62 * smoothstep(0.0, 0.55, roll), some);
        }
        if (some > 0.0) {
            n = normalize(n + vec3<f32>(grain(q + vec3<f32>(0.6, 0.0, 0.0)) - g, grain(q + vec3<f32>(0.0, 0.0, 0.6)) - g, grain(q + vec3<f32>(0.0, 0.6, 0.0)) - g) * 0.60 * some);
        }
        creeps = 0.26;
        nap = 0.16;
    } else if (what == 0) {
        let g = grain(p * 34.0);
        // Sooty and unwashed.
        own *= (0.62 + 0.42 * g) * (0.72 + 0.36 * smoothstep(0.25, 0.60, grain(p * 19.0 + v.own.w * 23.0)));
        creeps = 0.30;
        shine = 0.10;
        narrow = 18.0;
        let f = face_at(p);
        if (some > 0.0 && f.y > 0.86 && f.x > 0.02 && f.y < 1.0 && abs(p.z) < 0.09) {
            // A face: the eyes lie deep, and only a little of them catches the light.
            let side = abs(f.z);
            let sharp_ = clamp(fine * 60.0, 0.15, 0.9);
            let e = vec2<f32>((side - 0.0240) / 0.0092, (f.y - 0.9400) / 0.0046);
            let i = vec2<f32>((side - 0.0240) / 0.0046, (f.y - 0.9405) / 0.0050);
            own *= 1.0 - 0.58 * (1.0 - smoothstep(0.15, 1.0, length(vec2<f32>((side - 0.024) / 0.021, (f.y - 0.944) / 0.017)))) * some;
            own = mix(own, vec3<f32>(0.12, 0.10, 0.085), (1.0 - smoothstep(1.0 - sharp_, 1.0 + sharp_, dot(e, e))) * some * near_);
            own = mix(own, vec3<f32>(0.012, 0.009, 0.008), (1.0 - smoothstep(1.0 - sharp_, 1.0 + sharp_, dot(i, i))) * some);
            let brow = (1.0 - smoothstep(0.4, 1.0, abs(f.y - 0.9555 + abs(side - 0.018) * 0.24) / 0.0058)) * (1.0 - smoothstep(0.7, 1.0, abs(side - 0.024) / 0.017));
            own *= 1.0 - 0.74 * brow * some;
            let mouth = (1.0 - smoothstep(0.3, 1.0, abs(f.y - 0.8985) / 0.0034)) * (1.0 - smoothstep(0.6, 1.0, side / 0.018));
            own = mix(own, own * vec3<f32>(0.40, 0.24, 0.24), mouth * some);
            // Weathered: red over the cheekbones and the nose, hollow under them.
            own *= mix(vec3<f32>(1.0), vec3<f32>(1.10, 0.84, 0.78), (1.0 - smoothstep(0.3, 1.0, length(vec2<f32>((side - 0.030) / 0.022, (f.y - 0.922) / 0.015)))) * some);
            own *= 1.0 - 0.30 * (1.0 - smoothstep(0.2, 1.0, length(vec2<f32>((side - 0.036) / 0.016, (f.y - 0.900) / 0.018)))) * some;
        }
    } else if (what == 2) {
        // Leather: greasy where it is handled, scuffed pale, black in its creases.
        let g = grain(p * 44.0);
        own *= 0.80 + 0.26 * g;
        own = mix(own, own * 1.35 + 0.004, smoothstep(0.66, 0.90, grain(vec3<f32>(p.x * 90.0, p.y * 60.0, p.z * 90.0))) * 0.5);
        n = normalize(n + (vec3<f32>(grain(p * 44.0 + vec3<f32>(0.5, 0.0, 0.0)), grain(p * 44.0 + vec3<f32>(0.0, 0.0, 0.5)), g) - vec3<f32>(g, g, 0.5)) * 0.30 * some);
        shine = 0.12 + 0.26 * g;
        narrow = 11.0;
        nap = 0.03;
    } else if (what == 3) {
        // Black iron: flat where a hammer fell, each blow at its own slant; scratched to the bare metal, rust and soot in
        // the hollows.
        let g = grain(p * 24.0 + v.own.w * 30.0);
        let blow = floor(p * 58.0 + vec3<f32>(g, grain(p * 31.0), grain(p * 27.0 + vec3<f32>(3.0, 1.0, 2.0))) * 2.2);
        n = normalize(n + (vec3<f32>(speck(blow), speck(blow + 13.0), speck(blow + 29.0)) - 0.5) * 0.34 * some);
        own *= (0.70 + 0.50 * grain(p * 62.0)) * mix(1.0, 0.88 + 0.24 * speck(blow + 7.0), some);
        own = mix(own, vec3<f32>(0.070, 0.036, 0.021) * (0.4 + g), smoothstep(0.52, 0.86, grain(p * 21.0 + v.own.w * 11.0)) * 0.55);
        own = mix(own, vec3<f32>(0.012, 0.011, 0.011), smoothstep(0.42, 0.20, g) * 0.60);
        if (near_ > 0.0) {
            let cut = smoothstep(0.86, 0.94, grain(vec3<f32>(p.x * 40.0 + p.y * 170.0, p.y * 60.0 - p.z * 130.0, p.z * 40.0)));
            own = mix(own, vec3<f32>(0.22, 0.215, 0.21), cut * 0.55 * near_);
        }
        shine = 0.95;
        narrow = 16.0;
        mirrors = 0.42;
        nap = 0.06;
    } else if (what == 4) {
        // Mail: dark, and a thousand rings of which now this one glints and now that.
        if (near_ > 0.0) {
            let q = vec2<f32>(atan2(p.z, p.x) * 0.10 + (p.x + p.z) * 0.15, p.y) * 300.0;
            let ring = abs(sin(q.y * 1.5)) * abs(sin(q.x * 1.1 + floor(q.y * 0.4775) * 1.5708));
            own *= mix(0.80, 0.26 + 1.25 * ring, near_);
        } else {
            own *= 0.80;
        }
        own *= 0.62 + 0.55 * grain(p * 36.0);
        let cell = floor(p * mix(62.0, 150.0, near_));
        let tilt = vec3<f32>(speck(cell), speck(cell + 17.0), speck(cell + 41.0)) - 0.5;
        glints = pow(max(dot(normalize(n + tilt * 1.15), half_), 0.0), 30.0) * mix(0.55, 1.4, near_);
        shine = 0.30;
        narrow = 9.0;
        mirrors = 0.22;
    } else if (what == 5) {
        own *= 0.52 + 0.80 * grain(vec3<f32>(p.x * 110.0, p.y * 16.0, p.z * 110.0));
        shine = 0.05;
    } else if (what == 6) {
        if (some > 0.0) {
            let lock = grain(vec3<f32>(p.x * 130.0, p.y * 24.0, p.z * 130.0)) * 0.65 + grain(vec3<f32>(p.x * 330.0, p.y * 40.0, p.z * 330.0)) * 0.35;
            own *= mix(1.0, 0.36 + 1.15 * lock, some);
        }
        shine = 0.14;
        narrow = 20.0;
    } else if (what == 7) {
        if (near_ > 0.0) {
            let a = atan2(p.z, p.x);
            own *= 1.0 + 0.30 * sin(a * 44.0 + 9.0 * length(p.xz)) * near_;
        }
        own *= (0.58 + 0.50 * grain(p * 52.0)) * (0.66 + 0.50 * grain(vec3<f32>(length(p.xz) * 230.0, p.y * 190.0, 3.0)));
    } else if (what == 9) {
        own *= 0.34 + 1.20 * grain(p * vec3<f32>(150.0, 60.0, 150.0));
        nap = 0.20;
    }
    if (what == 14) { own *= 0.62 + 0.62 * grain(vec3<f32>(p.x * 90.0, p.y * 40.0, p.z * 90.0)); shine = 0.12; }
    let open = clamp(v.n.w, 0.0, 1.0);
    let face = max((dot(n, sun) + creeps) / (1.0 + creeps), 0.0) * mix(0.55, 1.0, open);
    var bright = numbers.hour.sun.rgb * v.sun * face;
    // Blood is under skin: where the light ends it goes red.
    if (what == 0) { bright *= mix(vec3<f32>(1.12, 0.84, 0.74), vec3<f32>(1.0), smoothstep(0.05, 0.55, face)); }
    var around = numbers.hour.sky.rgb * (0.42 + 0.58 * n.z) * open * 1.20 + numbers.hour.ground.rgb * (0.35 + 0.65 * (1.0 - n.z)) * (0.15 + 0.85 * open) * 0.85;
    // In a mountain's shadow people keep more of the sky than the ground does: they are told apart there too.
    around *= 1.0 + 0.55 * (1.0 - v.sun);
    let away = 1.0 - max(dot(n, eye), 0.0);
    let edge = away * away * away;
    var light = own * (bright + around + v.lamp * (0.40 + 0.60 * open)) * (1.0 - 0.55 * mirrors);
    let gloss = pow(max(dot(n, half_), 0.0), narrow) * shine + glints;
    light += numbers.hour.sun.rgb * v.sun * open * gloss * mix(vec3<f32>(0.22) + own * 0.5, own * 2.6 + 0.08, step(0.2, mirrors));
    if (mirrors > 0.0) {
        // Metal shows the sky above, the dark of the land's edge, and the ground below.
        let back = reflect(-eye, n);
        let seen = mix(numbers.hour.ground.rgb * 0.45, numbers.hour.sky.rgb * 0.35, smoothstep(-0.35, 0.02, back.z)) + (numbers.hour.sky.rgb * 1.9 + numbers.hour.sun.rgb * v.sun * 0.22) * smoothstep(0.10, 0.70, back.z);
        light += own * seen * mirrors * 1.15 * open;
        let nz = max(n.z * 0.4 + 0.6, 0.0);
        let nz2 = nz * nz;
        light += v.lamp * own * (nz2 * nz2) * 0.6 * mirrors;
    }
    light += (numbers.hour.sun.rgb * v.sun * 0.9 + numbers.hour.sky.rgb) * (own * 2.2 + 0.05) * nap * edge * open;
    // A rim of sky on the body's upper edges, so dark cloth, mail and skin are cut out of dark ground and
    // rubble: at the silhouette, and only where the shape turns up.
    let rim_up = smoothstep(0.30, 0.85, n.z) * smoothstep(0.42, 0.82, p.y);
    light += numbers.hour.sky.rgb * open * edge * rim_up * 0.65;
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
