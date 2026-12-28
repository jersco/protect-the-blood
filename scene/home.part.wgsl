// What people do under their own roof: `kind` from 60 on, as `folk.blood` names them. x is ahead, y up, z to their right,
// in their own height. A bench is 0.27 high and a table 0.42.
fn at_home(from_: Pose, kind: i32, t: f32, seed: f32, clock: f32) -> Pose {
    var p = from_;
    let at = while_of(seed, clock);
    let w = smoothstep(0.03, 0.14, at.y) * (1.0 - smoothstep(0.78, 0.92, at.y));
    let which = dice(at.x, seed);
    let sees = mix(dice(at.x, seed + 0.7) - 0.5, dice(at.x + 1.0, seed + 0.7) - 0.5, smoothstep(0.86, 1.0, at.y));
    let breath = sin(clock * 1.7 + seed * 40.0);
    if (kind == 60) {
        // Round and round in the pot, and now and then a taste of it.
        let a = clock * 3.1 + seed * 9.0;
        let tastes = w * step(which, 0.34);
        p.lean = 0.17 - 0.12 * tastes;
        p.hips = vec3<f32>(-0.03, 0.492, 0.006 * sin(a));
        p.rh = vec3<f32>(0.200 + 0.030 * cos(a), 0.560 + 0.008 * sin(a * 2.0), 0.045 + 0.034 * sin(a));
        p.tool = normalize(vec3<f32>(0.24 - 0.10 * cos(a), -1.0, -0.10 * sin(a)));
        p.rh = mix(p.rh, vec3<f32>(0.215, 0.820, 0.050), tastes);
        p.tool = normalize(mix(p.tool, vec3<f32>(-0.62, 0.46, -0.20), tastes));
        p.lh = vec3<f32>(0.035, 0.560, -0.115);
        p.look = vec2<f32>(0.25 * sees, 0.26 - 0.30 * tastes);
    } else if (kind == 61) {
        // Long strokes before the feet, a step after every few.
        let a = clock * 3.4 + seed * 20.0;
        let s = sin(a);
        let lift = 0.05 * max(cos(a), 0.0) * step(0.0, s);
        p.lean = 0.20;
        p.turn = 0.26 * s;
        p.hips = vec3<f32>(-0.02, 0.482, 0.012 * s);
        p.rh = vec3<f32>(0.150, 0.478 + lift, 0.040 + 0.055 * s);
        p.tool = normalize(vec3<f32>(0.46, -0.92, 0.42 * s));
        p.lh = p.rh - p.tool * 0.180;
        p.rf = vec3<f32>(-0.070, 0.057, 0.070);
        p.lf = vec3<f32>(0.090, 0.057, -0.060);
        p.look = vec2<f32>(0.20 * s, 0.32);
        p.moves = 0.25;
    } else if (kind == 62) {
        // On a bench at the table.
        p.hips = vec3<f32>(-0.010, 0.318 + 0.002 * breath, 0.0);
        p.knee = 0.5;
        p.lean = 0.10 + 0.05 * sin(clock * 0.23 + seed * 40.0);
        p.turn = 0.18 * sees;
        p.rf = vec3<f32>(0.205, 0.045, 0.058);
        p.lf = vec3<f32>(0.165, 0.045, -0.050);
        p.rh = vec3<f32>(0.205, 0.462, 0.085);
        p.lh = vec3<f32>(0.195, 0.450, -0.075);
        p.look = vec2<f32>(1.7 * sees, 0.08);
        if (which < 0.34) {
            // A long draught, the head laid back.
            let up = smoothstep(0.10, 0.24, at.y) * (1.0 - smoothstep(0.52, 0.68, at.y));
            p.rh = mix(p.rh, vec3<f32>(0.105, 0.735, 0.030), up);
            p.tool = normalize(mix(vec3<f32>(0.0, 1.0, 0.0), vec3<f32>(-0.75, 0.62, -0.10), smoothstep(0.24, 0.36, at.y) * (1.0 - smoothstep(0.50, 0.58, at.y))));
            p.look = vec2<f32>(p.look.x * (1.0 - up), 0.08 - 0.34 * up);
            p.lean -= 0.08 * up;
        } else if (which < 0.62) {
            // They eat, bite by bite.
            let bite = smoothstep(0.1, 0.8, sin(clock * 1.9 + seed * 9.0)) * w;
            p.lh = mix(p.lh, vec3<f32>(0.095, 0.715, -0.025), bite);
            p.lean += 0.05 * w;
            p.look.y = 0.18 * w;
        } else if (which < 0.86) {
            // They tell something, and laugh about it.
            let says = 0.5 + 0.5 * sin(clock * 2.8 + seed * 9.0);
            p.lh = mix(p.lh, vec3<f32>(0.190, 0.560 + 0.110 * says, -0.140 - 0.040 * says), w);
            let laughs = smoothstep(0.55, 0.66, at.y) * w;
            p.lean -= (0.20 + 0.018 * sin(clock * 17.0)) * laughs;
            p.look.y -= 0.22 * laughs;
        } else {
            // The head in the hand.
            p.lean += 0.16 * w;
            p.lh = mix(p.lh, vec3<f32>(0.145, 0.640, -0.050), w);
            p.look.y = 0.22 * w;
        }
    } else if (kind == 63) {
        // Something on a board, held level before them.
        p.rh = vec3<f32>(0.175, 0.590 + 0.004 * sin(t * 2.0 * TAU), 0.112);
        p.lh = vec3<f32>(0.175, 0.590 + 0.004 * sin(t * 2.0 * TAU), -0.112);
        p.lean = -0.01;
        p.turn *= 0.15;
        p.look = vec2<f32>(0.12 * sin(clock * 0.9), 0.14);
    } else if (kind == 64) {
        // At a table: dough under the heels of both hands, or a knife that goes up and down.
        let chops = step(0.5, fract(seed * 5.3 + 0.37 * floor(clock / 9.0)));
        let a = clock * mix(4.2, 11.0, chops);
        let k = 0.5 + 0.5 * sin(a);
        p.hips = vec3<f32>(-0.045, 0.486, 0.0);
        p.lean = 0.26 + 0.05 * k * (1.0 - chops);
        p.rh = mix(vec3<f32>(0.190 + 0.065 * k, 0.486 - 0.018 * k, 0.040), vec3<f32>(0.200, 0.482 + 0.050 * k, 0.030), chops);
        p.lh = mix(vec3<f32>(0.185 + 0.065 * k, 0.486 - 0.018 * k, -0.040), vec3<f32>(0.205, 0.474, -0.065 + 0.012 * sin(clock * 0.8)), chops);
        p.look = vec2<f32>(0.7 * sees * w * step(0.7, which), 0.30);
    } else if (kind == 65) {
        // The hands held out to the fire, rubbed, held out again.
        let rub = w * step(which, 0.45);
        let q = 0.016 * sin(clock * 12.0) * rub;
        p.lean = 0.07;
        p.rh = mix(vec3<f32>(0.225, 0.640 + 0.006 * breath, 0.070), vec3<f32>(0.150 + q, 0.690, 0.014), rub);
        p.lh = mix(vec3<f32>(0.225, 0.630 + 0.006 * breath, -0.070), vec3<f32>(0.150 - q, 0.690, -0.014), rub);
        p.look = vec2<f32>(0.9 * sees * (1.0 - rub), 0.16);
    } else if (kind == 66) {
        // On their feet with a mug.
        let up = smoothstep(0.10, 0.24, at.y) * (1.0 - smoothstep(0.52, 0.68, at.y)) * step(which, 0.45);
        p.rh = mix(vec3<f32>(0.135, 0.640 + 0.004 * breath, 0.085), vec3<f32>(0.100, 0.915, 0.030), up);
        p.tool = normalize(mix(vec3<f32>(0.0, 1.0, 0.0), vec3<f32>(-0.75, 0.62, -0.10), up * smoothstep(0.26, 0.36, at.y) * (1.0 - smoothstep(0.46, 0.54, at.y))));
        let says = (0.5 + 0.5 * sin(clock * 2.7 + seed * 9.0)) * w * step(0.45, which);
        p.lh = mix(p.lh, vec3<f32>(0.150, 0.690, -0.130), says);
        p.look = vec2<f32>(1.2 * sees, -0.24 * up);
        p.lean -= 0.05 * up;
    } else if (kind == 67) {
        // A bow, once.
        let b = smoothstep(0.0, 0.32, t) * (1.0 - smoothstep(0.62, 1.0, t));
        p.lean = 0.02 + 0.74 * b;
        p.hips = vec3<f32>(-0.075 * b, 0.500 - 0.020 * b, 0.0);
        p.rh = mix(p.rh, vec3<f32>(0.090, 0.560, -0.010), smoothstep(0.0, 0.2, t));
        p.lh = mix(p.lh, vec3<f32>(-0.080, 0.520, -0.170), b);
        p.lf.x = 0.030 + 0.050 * b;
        p.look = vec2<f32>(0.0, 0.10 * b);
    } else if (kind == 68) {
        // Asleep on their back, a hand on the belly.
        p.hips = vec3<f32>(0.0, 0.500, 0.0);
        p.lean = -0.02;
        let deep = sin(clock * 1.1 + seed * 20.0);
        p.rh = vec3<f32>(0.098 + 0.007 * deep, 0.600, 0.020);
        p.lh = select(vec3<f32>(0.030, 0.480, -0.150), vec3<f32>(0.096 + 0.007 * deep, 0.560, -0.020), seed < 0.6);
        p.rf = vec3<f32>(0.0, 0.057, 0.045);
        p.lf = vec3<f32>(0.0, 0.057, -0.050);
        p.look = vec2<f32>(0.5 * (dice(floor(clock / 23.0 + seed * 9.0), seed) - 0.5), 0.0);
    } else if (kind == 69) {
        // Both arms up, and a hop.
        let a = clock * (6.0 + 2.0 * seed) + seed * 40.0;
        let hop = max(sin(a), 0.0);
        p.hips.y = 0.500 + 0.060 * hop;
        p.rf.y += 0.055 * hop;
        p.lf.y += 0.055 * hop;
        p.lean = -0.08;
        p.rh = vec3<f32>(0.040, 1.060 + 0.050 * sin(a + 0.6), 0.150);
        p.lh = vec3<f32>(0.040, 1.040 + 0.050 * sin(a + 1.4), -0.150);
        p.look = vec2<f32>(0.6 * sees, -0.24);
    } else if (kind == 73) {
        // The broom over the shoulder.
        p.rh = vec3<f32>(0.080, 0.640, 0.125);
        p.tool = normalize(vec3<f32>(-0.50, 0.86, 0.08));
    }
    return p;
}

// What somebody does, out of the number they were told.
struct Told { kind: i32, craft: i32, arms: i32, act: i32, dead: bool }
fn told_of(told: i32) -> Told {
    var o: Told;
    // Sorcerers go and stand as those with a spear do, and cast in ways of their own, each craft in its own; the dead who
    // were raised fight as they did.
    o.craft = select(-1, (told - 25) / 3, told >= 25 && told <= 36);
    o.dead = told == 37 || told == 38;
    // Those in armour, four numbers to each kind.
    o.arms = select(-1, (told - 44) / 4, told >= 44 && told <= 59);
    o.act = (told - 44) % 4;
    o.kind = told;
    if (o.craft >= 0) { let does = (told - 25) % 3; o.kind = select(select(40 + o.craft, 15, does == 1), 5, does == 0); }
    if (o.arms == 3) { o.kind = select(select(9, 10, o.act == 2), 19, o.act == 1); }
    else if (o.arms >= 0) { o.kind = select(select(select(22, 6, o.act == 2), 15, o.act == 1), 5, o.act == 0); }
    if (o.dead) { o.kind = select(6, 15, told == 37); }
    return o;
}
fn pose_told(o: Told, t: f32, seed: f32, clock: f32) -> Pose {
    // At home they go and stand as others do.
    var kind = o.kind;
    if (kind == 63 || kind == 71 || kind == 73) { kind = 0; }
    if (kind == 72) { kind = 12; }
    var k = pose_of(kind, t, seed, clock);
    if (o.arms >= 0) { k = in_harness(k, o.arms, o.act, t, seed, clock); }
    if (o.kind >= 60 && o.kind != 71 && o.kind != 72) { k = at_home(k, o.kind, t, seed, clock); }
    return k;
}
// On the way from one thing they do to the next.
fn between(a: Pose, b: Pose, x: f32) -> Pose {
    let s = x * x * (3.0 - 2.0 * x);
    var p: Pose;
    p.hips = mix(a.hips, b.hips, s); p.knee = mix(a.knee, b.knee, s); p.lean = mix(a.lean, b.lean, s); p.turn = mix(a.turn, b.turn, s);
    p.rf = mix(a.rf, b.rf, s); p.lf = mix(a.lf, b.lf, s); p.rh = mix(a.rh, b.rh, s); p.lh = mix(a.lh, b.lh, s);
    p.tool = normalize(mix(a.tool, b.tool, s) + vec3<f32>(0.002, 0.0, 0.0));
    p.look = mix(a.look, b.look, s); p.shield = mix(a.shield, b.shield, s); p.moves = mix(a.moves, b.moves, s);
    return p;
}
