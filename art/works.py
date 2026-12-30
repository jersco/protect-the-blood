"""The buildings of work and war: barracks, stable, archery range, market, lumber camp, quarry, mine, mill, storehouse,
the shrine and the farm's field."""
import numpy as np

import gothic as G
import parts as P
import props as R
import nature as N
from mesh import Model, rng, unit, v, UP

PI = np.pi


def _tufts(m, g, half, seed, n=20, keep=None):
    for i in range(n):
        x, z = g.uniform(-half, half), g.uniform(-half, half)
        if keep is None or keep(x, z):
            R.tuft(m, v(x, 0, z), g.uniform(0.05, 0.09), seed * 70 + i)


def barracks(age):
    """3 by 3."""
    m = Model()
    seed = 500 + age
    g = rng(seed)
    cx, cz, wx, wz = -0.18, -0.55, 2.2, 0.95
    mat = {1: 'planks_dark', 2: 'fieldstone', 3: 'limestone'}[age]
    P.footing(m, cx, cz, wx, wz, 0.13, 'fieldstone_dark' if age < 3 else 'ashlar', seed)
    P.walls(m, cx, cz, wx, wz, 0.05, 0.62, mat)
    front, side = P.Face('+z', cx, cz, wx, wz), P.Face('+x', cx, cz, wx, wz)
    if age == 1:
        P.frame(m, cx, cz, wx, wz, 0.05, 0.62, 'logs', 0.07, 0.44, seed)
    else:
        P.quoins(m, cx, cz, wx, wz, 0.1, 0.62, 'rock_pale', seed)
    trim = 'timber' if age == 1 else 'rock_pale'
    G.door(m, front, -0.5, 0.22, 0.26, trim=trim)
    for u in (-0.9, 0.0, 0.38, 0.76):
        G.lancet(m, front, u, 0.18, 0.1, 0.2, trim)
    G.lancet(m, side, 0.0, 0.18, 0.12, 0.2, trim)
    if age > 1:
        for u in (-1.06, -0.19, 0.19, 0.57):
            G.buttress(m, front, u, 0.6, 0.12, 0.09, mat)
    roof = {1: 'shingles', 2: 'tiles_dark', 3: 'slate'}[age]
    P.gable_roof(m, cx, cz, wx, wz, 0.62, 0.86, roof, 'x', 0.12, 0.07, seed + 1,
                 gable={1: 'planks', 2: 'fieldstone', 3: 'limestone'}[age], ridge='lead' if age > 1 else 'timber_dark',
                 gable_frame=age == 1)
    if age > 1:
        G.coped_gable(m, cx, cz, wx + 0.08, wz, 0.62, 0.86, 'x', mat, 'rock_pale', 0.05, 0.15)
    for u in (-0.72, 0.6):
        P.shield(m, front.p(u, 0.52, 0.03), front.n, 0.07)
    # a squat tower at the right end
    tx, tz = cx + wx / 2 + 0.02, cz + 0.02
    if age == 1:
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.beam('logs', v(tx + sx * 0.24, 0, tz + sz * 0.24), v(tx + sx * 0.22, 1.28, tz + sz * 0.22), 0.07)
        m.box('planks', v(tx, 1.0, tz), (0.56, 0.05, 0.56))
        for f in P.faces(tx, tz, 0.54, 0.54):
            m.box('planks', f.p(0, 1.1, -0.02), (0.54, 0.15, 0.03), yaw=f.yaw)
        G.spire(m, (tx, 1.28, tz), 0.38, 0.86, 'shingles', 4, 'timber_dark', flag=(0.34, 0.34, 0.2, 0.25, 0.5), crockets=False)
    else:
        P.walls(m, tx, tz, 0.55, 0.55, 0.05, 1.24, mat)
        P.quoins(m, tx, tz, 0.55, 0.55, 0.1, 1.24, 'rock_pale', seed + 2)
        m.box('rock_pale', v(tx, 1.27, tz), (0.66, 0.07, 0.66))
        for f in P.faces(tx, tz, 0.64, 0.64):
            for u in (-0.22, 0.0, 0.22):
                m.box(mat, f.p(u, 1.38, -0.045), (0.11, 0.15, 0.09), yaw=f.yaw)
        G.lancet(m, P.Face('+z', tx, tz, 0.55, 0.55), 0.0, 0.84, 0.1, 0.2)
        G.lancet(m, P.Face('+x', tx, tz, 0.55, 0.55), 0.0, 0.84, 0.1, 0.2)
        G.spire(m, (tx, 1.42, tz), 0.24, 0.9, 'slate', 8, flag=(0.34, 0.36, 0.22, 0.25, 0.5))
        P.banner(m, P.Face('+x', tx, tz, 0.55, 0.55), 0.0, 0.76, 0.2, 0.46)
    # the drill yard
    for x, z in ((-0.95, 0.55), (-0.35, 0.82)):
        m.beam('timber', v(x, 0, z), v(x, 0.42, z), 0.04)
        m.beam('timber', v(x - 0.12, 0.31, z + 0.02), v(x + 0.12, 0.33, z - 0.02), 0.028)
        m.lathe('hay', v(x, 0.17, z), [(0.04, 0), (0.07, 0.06), (0.058, 0.16), (0.02, 0.19)], 10, True, lumpy=0.1, seed=3)
        m.ball('sack', v(x, 0.43, z), 0.048, sides=9, rings=6)
    for x0, z0 in ((0.35, 0.28), (0.95, 0.5)):
        m.beam('timber_dark', v(x0 - 0.22, 0.21, z0), v(x0 + 0.22, 0.21, z0), 0.028)
        for s in (-1, 1):
            m.beam('timber_dark', v(x0 + s * 0.2, 0, z0 + 0.03), v(x0 + s * 0.2, 0.23, z0), 0.03)
        for i in range(5):
            x = x0 - 0.16 + i * 0.08
            m.beam('timber_pale', v(x, 0.0, z0 + 0.08), v(x + 0.015, 0.5, z0 - 0.02), 0.014)
            m.cone('steel', (x + 0.015, 0.49, z0 - 0.02), 0.018, 0.09, 6)
    R.barrel(m, (1.3, 0, -0.05))
    R.crate(m, (1.28, 0, 0.14), 0.12)
    P.flag(m, (-1.32, 0, 1.25), 0.82, 0.3, 0.19, 0.2, 1.4)
    R.fence(m, (-1.4, 0, 1.38), (0.1, 0, 1.38), seed=seed)
    R.fence(m, (-1.4, 0, 1.38), (-1.4, 0, 0.2), seed=seed + 1)
    R.fence(m, (0.75, 0, 1.38), (1.4, 0, 1.38), seed=seed + 2)
    _tufts(m, g, 1.45, seed)
    return m


def stable(age):
    """3 by 3."""
    from people import horse
    m = Model()
    seed = 600 + age
    g = rng(seed)
    cx, cz, wx, wz = -0.05, -0.68, 2.35, 0.9
    wall = {1: 'planks', 2: 'fieldstone', 3: 'limestone'}[age]
    roof = {1: 'thatch', 2: 'shingles', 3: 'tiles_dark'}[age]
    P.footing(m, cx, cz - wz * 0.3, wx, wz * 0.4, 0.1, seed=seed)
    P.walls(m, cx, cz - wz * 0.34, wx, wz * 0.3, 0.03, 0.66, wall)
    for s in (-1, 1):
        P.walls(m, cx + s * (wx / 2 - 0.06), cz, 0.12, wz, 0.03, 0.66, wall)
    for i in range(4):
        x = cx - wx / 2 + wx * i / 3
        x = np.clip(x, cx - wx / 2 + 0.06, cx + wx / 2 - 0.06)
        m.beam('timber_dark', v(x, 0, cz + wz / 2 - 0.04), v(x, 0.66, cz + wz / 2 - 0.04), 0.07)
        for s in (-1, 1):
            m.beam('timber', v(x, 0.46, cz + wz / 2 - 0.04), v(x + s * 0.16, 0.64, cz + wz / 2 - 0.04), 0.035)
    m.beam('timber_dark', v(cx - wx / 2, 0.65, cz + wz / 2 - 0.04), v(cx + wx / 2, 0.65, cz + wz / 2 - 0.04), 0.075)
    for i in range(3):
        x = cx - wx / 2 + wx * (i + 0.5) / 3
        m.box('void', v(x, 0.3, cz - wz * 0.17), (0.62, 0.52, 0.02))
        m.box('planks_dark', v(x - 0.32, 0.17, cz + 0.05), (0.03, 0.3, 0.55))
        R.stones(m, (x, 0, cz), 2, 0.2, 0.05, seed + i, 'hay')
    for i, (x, turn) in enumerate(((-0.82, -1.45), (0.74, -1.75))):
        horse(m, v(x, 0, cz + 0.22), turn, 0, ('hide', 'hide_dark')[i])
    P.gable_roof(m, cx, cz, wx, wz, 0.66, 0.8, roof, 'x', 0.14, 0.09, seed + 1,
                 gable='planks_dark' if age < 3 else 'limestone', thatch=age == 1,
                 ridge='thatch_old' if age == 1 else 'timber_dark')
    # a steep loft gable for the hay, and a needle on the ridge
    P.walls(m, cx, cz + 0.2, 0.44, 0.4, 0.66, 0.86, wall if age > 1 else 'planks_dark')
    P.gable_roof(m, cx, cz + 0.1, 0.44, 0.66, 0.86, 0.5, roof, 'z', 0.07, 0.07, seed + 2, gable='planks_dark', thatch=age == 1,
                 ridge='thatch_old' if age == 1 else 'timber_dark')
    G.lancet(m, P.Face('+z', cx, cz + 0.1, 0.44, 0.66), 0.0, 0.8, 0.12, 0.16, 'timber')
    m.box('planks_dark', v(cx - 0.72, 1.5, cz), (0.18, 0.2, 0.18))
    G.spire(m, (cx - 0.72, 1.6, cz), 0.13, 0.42, 'shingles', 4, 'timber_dark', flag=(0.24, 0.32, 0.18, 0.25, 0.9), crockets=False)
    # the paddock, with a horse in it
    for a, b in (((-1.36, 0.18), (-1.36, 1.36)), ((-1.36, 1.36), (0.5, 1.36)), ((0.5, 1.36), (0.5, 0.2)), ((0.5, 0.2), (0.05, 0.2))):
        R.fence(m, (a[0], 0, a[1]), (b[0], 0, b[1]), 0.19, seed=seed + int(a[0] * 7) + 9)
    horse(m, v(-0.55, 0, 0.82), 0.5, 1, 'hide')
    m.box('planks_dark', v(-1.05, 0.06, 0.5), (0.16, 0.1, 0.46))
    m.box('glass', v(-1.05, 0.11, 0.5), (0.12, 0.01, 0.42))
    R.haystack(m, (0.98, 0, 0.35), 0.25, 0.42, seed)
    R.haystack(m, (1.22, 0, 0.72), 0.17, 0.3, seed + 1)
    R.cart(m, (0.92, 0, 1.08), 0.5, 'sack')
    R.barrel(m, (1.34, 0, -0.2), 0.07, 0.16)
    _tufts(m, g, 1.45, seed, 30)
    return m


def archery(age):
    """3 by 3."""
    m = Model()
    seed = 700 + age
    g = rng(seed)
    cx, cz, wx, wz = -0.65, -0.62, 1.2, 0.9
    wall = {1: 'planks', 2: 'plaster', 3: 'limestone'}[age]
    P.footing(m, cx, cz, wx, wz, 0.08, seed=seed)
    P.walls(m, cx, cz, wx, wz, 0.04, 0.56, wall)
    if age < 3:
        P.frame(m, cx, cz, wx, wz, 0.05, 0.56, 'timber_dark', 0.042, 0.3, seed)
    front = P.Face('+z', cx, cz, wx, wz)
    P.door(m, front, -0.2, 0.22, 0.36)
    P.window(m, front, 0.28, 0.2, 0.12, 0.14)
    P.gable_roof(m, cx, cz, wx, wz, 0.56, 0.48, {1: 'thatch', 2: 'tiles', 3: 'slate'}[age], 'x', 0.12, 0.08, seed,
                 gable=wall, thatch=age == 1)
    P.flag(m, (cx + 0.5, 0.9, cz), 0.5, 0.32, 0.2, 0.25, 0.4)
    # butts of straw with painted rings, along the far side
    for i, z in enumerate((-0.82, -0.14, 0.52)):
        x = 1.05
        for s in (-1, 1):
            m.beam('timber', v(x + 0.08, 0, z + s * 0.12), v(x, 0.42, z + s * 0.02), 0.03)
        for r, mat, off in ((0.17, 'hay', 0.0), (0.125, 'linen', 0.006), (0.08, 'own', 0.012), (0.035, 'gilt', 0.018)):
            ring = [v(x - 0.06 - off, 0.3 + np.sin(t) * r, z + np.cos(t) * r) for t in np.linspace(0, 2 * PI, 15)]
            for k in range(14):
                m.poly(mat, [v(x - 0.06 - off, 0.3, z), ring[k], ring[k + 1]], out=(-1, 0, 0))
                if off == 0:
                    m.poly('hay', [ring[k], ring[k] + v(0.07, 0, 0), ring[k + 1] + v(0.07, 0, 0), ring[k + 1]],
                           out=ring[k] - v(x - 0.06, 0.3, z))
    for i in range(3):
        x = 0.0 + i * 0.001
        z = -0.82 + i * 0.67
        m.box('planks_pale', v(-0.05, 0.012, z), (0.22, 0.02, 0.22), yaw=0.2)
        R.barrel(m, (-0.12, 0, z + 0.2), 0.042, 0.11)
        for k in range(4):
            m.beam('timber_pale', v(-0.12 + k * 0.012 - 0.02, 0.1, z + 0.2), v(-0.13 + k * 0.022 - 0.03, 0.27, z + 0.19 + k * 0.008), 0.007)
    for x0 in (-1.05, -0.62):
        m.beam('timber_dark', v(x0 - 0.17, 0.26, 0.05), v(x0 + 0.17, 0.26, 0.05), 0.025)
        for s in (-1, 1):
            m.beam('timber_dark', v(x0 + s * 0.16, 0, 0.05), v(x0 + s * 0.16, 0.29, 0.05), 0.028)
        for i in range(4):
            x = x0 - 0.12 + i * 0.08
            pts = [v(x + np.sin(t) * 0.035, 0.03 + t / PI * 0.34, 0.085) for t in np.linspace(0, PI, 6)]
            for a, b in zip(pts, pts[1:]):
                m.beam('timber', a, b, 0.012)
    R.haystack(m, (-1.08, 0, 0.88), 0.22, 0.36, seed)
    R.woodstack(m, (-0.3, 0, 1.05), 5, 3, PI / 2)
    R.fence(m, (-1.4, 0, 1.38), (1.4, 0, 1.38), seed=seed)
    R.fence(m, (1.4, 0, 1.38), (1.4, 0, -1.3), seed=seed + 1)
    _tufts(m, g, 1.4, seed, 30)
    return m


def _stall(m, at, yaw, goods, stripe, seed):
    q = Model()
    g = rng(seed, 61)
    for x in (-0.28, 0.28):
        q.beam('timber', v(x, 0, -0.2), v(x, 0.58, -0.2), 0.035)
        q.beam('timber', v(x, 0, 0.2), v(x, 0.44, 0.2), 0.035)
    q.box('planks_pale', v(0, 0.2, 0.08), (0.62, 0.035, 0.26))
    q.box('planks', v(0, 0.1, 0.19), (0.6, 0.18, 0.02))
    n = 7
    for i in range(n):
        x0, x1 = -0.34 + i * 0.68 / n, -0.34 + (i + 1) * 0.68 / n
        mat = stripe if i % 2 == 0 else 'linen'
        q.poly(mat, [v(x0, 0.6, -0.24), v(x1, 0.6, -0.24), v(x1, 0.45, 0.28), v(x0, 0.45, 0.28)], out=(0, 1, 0.3))
        q.poly(mat, [v(x0, 0.45, 0.28), v(x1, 0.45, 0.28), v((x0 + x1) / 2, 0.385, 0.29)], out=(0, 0, 1))
    for i in range(14):
        p = v(g.uniform(-0.26, 0.26), 0.235, g.uniform(-0.01, 0.17))
        if goods == 'fruit':
            q.ball(('tiles', 'gilt', 'leaves_tuft' if False else 'copper')[i % 3], p, 0.028, sides=7, rings=5)
        elif goods == 'pots':
            R.pot(q, p - v(0, 0.015, 0), 0.028, ('tiles', 'daub')[i % 2])
        else:
            q.box(('wool', 'own', 'linen', 'leather')[i % 4], p, (0.09, 0.035, 0.05), yaw=g.uniform(-0.4, 0.4))
    m.merge(q, at, yaw)


def market(age):
    """3 by 3."""
    m = Model()
    seed = 800 + age
    g = rng(seed)
    P.paving(m, 0.0, 0.0, 1.36, 1.36, seed, 0.024)
    # the market hall: an open roof on posts
    cx, cz, wx, wz = -0.38, -0.55, 1.45, 0.82
    post = 'timber_dark' if age < 3 else 'limestone'
    for i in range(4):
        x = cx - wx / 2 + wx * i / 3
        for s in (-1, 1):
            m.beam(post, v(x, 0, cz + s * wz / 2), v(x, 0.64, cz + s * wz / 2), 0.07 if age < 3 else 0.09)
            m.box('rock_pale', v(x, 0.04, cz + s * wz / 2), (0.13, 0.08, 0.13))
        if i < 3:
            for s in (-1, 1):
                for k in (0, 1):
                    a = x + k * wx / 3
                    m.beam(post, v(a, 0.45, cz + s * wz / 2), v(a + (0.16 if k == 0 else -0.16), 0.63, cz + s * wz / 2), 0.035)
    m.box(post, v(cx, 0.67, cz), (wx + 0.1, 0.07, wz + 0.1))
    P.hip_roof(m, cx, cz, wx, wz, 0.72, 0.56, {1: 'thatch', 2: 'tiles', 3: 'slate'}[age], 0.14, seed, finial='gilt')
    for i, x in enumerate((-0.65, -0.3, 0.1)):
        R.sack(m, (x, 0.02, cz + 0.05), 0.075, i)
    R.barrel(m, (cx + 0.55, 0.02, cz), 0.09, 0.22)
    R.crate(m, (cx + 0.34, 0.02, cz - 0.15), 0.17, 0.5)
    _stall(m, (0.85, 0.02, -0.5), 0.0, 'fruit', 'own', seed)
    _stall(m, (-0.72, 0.02, 0.45), 0.25, 'pots', 'leather', seed + 1)
    _stall(m, (0.28, 0.02, 0.62), -0.15, 'cloth', 'own', seed + 2)
    R.well(m, (0.95, 0.02, 0.45), 'shingles' if age < 3 else 'slate')
    R.cart(m, (-0.55, 0.02, 1.1), 2.8, 'sack')
    for x, z, k in ((1.2, -0.05, 0), (1.05, -0.02, 1), (-1.22, -0.1, 2), (-1.2, 0.1, 3), (1.15, 1.08, 4), (0.75, 1.18, 5)):
        (R.barrel if k % 2 else R.crate)(m, (x, 0.02, z))
    P.flag(m, (-1.28, 0, -1.26), 1.0, 0.36, 0.22, 0.2, 0.3)
    return m


def lumber(age):
    """2 by 2."""
    m = Model()
    seed = 900 + age
    g = rng(seed)
    cx, cz, wx, wz = -0.36, -0.42, 0.98, 0.72
    for x in (-wx / 2, 0.0, wx / 2):
        for s in (-1, 1):
            m.beam('logs', v(cx + x, 0, cz + s * wz / 2), v(cx + x, 0.46 if s > 0 else 0.56, cz + s * wz / 2), 0.065)
    m.box('planks', v(cx, 0.24, cz - wz / 2), (wx, 0.42, 0.035))
    P.slope(m, {1: 'thatch', 2: 'shingles', 3: 'tiles_dark'}[age], v(cx - wx / 2 - 0.12, 0.44, cz + wz / 2 + 0.14),
            v(cx + wx / 2 + 0.12, 0.44, cz + wz / 2 + 0.14), v(cx - wx / 2 - 0.12, 0.72, cz - wz / 2 - 0.06),
            v(cx + wx / 2 + 0.12, 0.72, cz - wz / 2 - 0.06), seed=seed, lift=0.03, thick=0.035, ragged=0.03 if age == 1 else 0)
    R.log_pile(m, (cx, 0, cz + 0.04), 0.82, 2, 0.052, (1, 0, 0), seed)
    R.log_pile(m, (0.45, 0, -0.5), 0.66, 3, 0.056, (0, 0, 1), seed + 1)
    R.log_pile(m, (-0.52, 0, 0.62), 0.6, 2, 0.05, (1, 0, 0.12), seed + 2)
    for i, (x, z) in enumerate(((0.62, 0.34), (0.24, 0.72), (0.74, 0.74))):
        m.merge(N.stump(i), (x, 0, z))
    # a log on the saw horse, and the axe in the block
    for x in (0.0, 0.3):
        for s in (-1, 1):
            m.beam('timber_pale', v(x + 0.0, 0, 0.3 + s * 0.09), v(x, 0.17, 0.3 - s * 0.045), 0.026)
    R.log(m, v(-0.14, 0.17, 0.3), v(0.46, 0.17, 0.3), 0.05)
    m.beam('timber_pale', v(0.24, 0.1, 0.71), v(0.34, 0.27, 0.68), 0.02)
    m.box('steel', v(0.24, 0.115, 0.71), (0.075, 0.05, 0.022), yaw=0.3)
    R.woodstack(m, (0.78, 0, -0.06), 5, 3, 0.0)
    P.flag(m, (cx - wx / 2, 0.56, cz - wz / 2), 0.34, 0.26, 0.16, 0.25, 0.2)
    for i in range(80):
        m.box('timber_pale', v(g.uniform(-0.1, 0.8), 0.006, g.uniform(0.1, 0.9)), (g.uniform(0.012, 0.035), 0.008, 0.012), yaw=g.uniform(0, 3))
    _tufts(m, g, 0.95, seed, 14)
    return m


def quarry(age):
    """2 by 2."""
    m = Model()
    seed = 1000 + age
    g = rng(seed)
    # the cut face at the back: ledges of stone
    for row, (z, h, n) in enumerate(((-0.72, 0.62, 5), (-0.5, 0.4, 4), (-0.3, 0.2, 3))):
        x = -0.85 + row * 0.12
        for i in range(n):
            w = g.uniform(0.26, 0.38)
            m.box('rock_pale' if (i + row) % 3 else 'rock', v(x + w / 2, h / 2 * g.uniform(0.85, 1.1), z + g.uniform(-0.04, 0.04)),
                  (w * 0.98, h * g.uniform(0.85, 1.1), 0.25), yaw=g.uniform(-0.12, 0.12), jitter=0.035, seed=seed + row * 9 + i)
            x += w
    for i, (x, y, z) in enumerate(((-0.62, 0.08, 0.38), (-0.4, 0.08, 0.4), (-0.51, 0.23, 0.39), (-0.66, 0.08, 0.6),
                                   (0.05, 0.08, 0.66), (0.28, 0.08, 0.62))):
        m.box('limestone', v(x, y, z), (0.2, 0.15, 0.17), yaw=g.uniform(-0.15, 0.15), jitter=0.01, seed=seed + 40 + i,
              offset=(g.random(), g.random()))
    for i, (x, z) in enumerate(((0.62, -0.28), (-0.82, -0.05), (0.7, 0.62))):
        m.rock('rock_pale', v(x, 0.05, z), 0.15, 0.12, 0.14, seed + 60 + i)
    R.stones(m, (0.1, 0, 0.1), 40, 0.7, 0.028, seed, 'rock_pale')
    # the crane: a mast, a jib, stays, and a block on its rope
    foot = v(0.3, 0, -0.1)
    for s in (-1, 1):
        m.beam('timber_dark', foot + v(s * 0.22, 0, s * 0.12), foot + v(0, 0.62, 0), 0.045)
    m.beam('timber_dark', foot + v(-0.1, 0, -0.22), foot + v(0, 0.62, 0), 0.045)
    m.beam('timber', foot, foot + v(0, 1.3, 0), 0.06)
    tip = foot + v(0.36, 1.12, 0.36)
    m.beam('timber', foot + v(-0.14, 1.04, -0.14), tip, 0.045)
    m.beam('leather', foot + v(0, 1.3, 0), tip, 0.01)
    m.beam('leather', foot + v(0, 1.3, 0), foot + v(-0.14, 1.04, -0.14), 0.01)
    m.beam('leather', tip, tip - v(0, 0.66, 0), 0.01)
    m.box('limestone', tip - v(0, 0.74, 0), (0.19, 0.15, 0.17), yaw=0.3, jitter=0.008, seed=5)
    R.wheel(m, foot + v(0.02, 0.26, 0.16), 0.19, (0, 0, 1), 'timber_pale', 8)
    P.flag(m, foot + v(0, 1.3, 0), 0.24, 0.24, 0.14, -0.8, 0.2)
    R.cart(m, (0.55, 0, 0.3), -0.5, 'stone')
    R.barrel(m, (-0.84, 0, 0.28), 0.06, 0.15)
    _tufts(m, g, 0.95, seed, 16, lambda x, z: abs(x) > 0.5 or z > 0.7)
    return m


def mine(age):
    """2 by 2."""
    m = Model()
    seed = 1100 + age
    g = rng(seed)
    for i, (x, y, z, r, h) in enumerate(((-0.2, 0.2, -0.52, 0.5, 0.55), (0.38, 0.16, -0.42, 0.34, 0.4), (-0.66, 0.12, -0.2, 0.26, 0.3),
                                         (0.1, 0.5, -0.62, 0.32, 0.3), (0.68, 0.08, -0.1, 0.2, 0.2))):
        m.rock('rock_brown' if i % 2 == 0 else 'rock', v(x, y, z), r, h, r * 0.82, seed + i, 0.24, 3)
    # the adit: timbers round a dark mouth
    ax, az = -0.08, -0.08
    m.box('void', v(ax, 0.2, az - 0.04), (0.34, 0.4, 0.1))
    for s in (-1, 1):
        m.beam('logs', v(ax + s * 0.2, 0, az + 0.03), v(ax + s * 0.18, 0.44, az + 0.02), 0.075)
    m.beam('logs', v(ax - 0.27, 0.46, az + 0.03), v(ax + 0.27, 0.46, az + 0.03), 0.085)
    P.slope(m, 'shingles', v(ax - 0.3, 0.48, az + 0.2), v(ax + 0.3, 0.48, az + 0.2), v(ax - 0.3, 0.64, az - 0.08),
            v(ax + 0.3, 0.64, az - 0.08), courses=3, lift=0.015, thick=0.018)
    for s in (-1, 1):
        m.beam('iron', v(ax + s * 0.08, 0.014, az), v(ax + s * 0.08 + 0.26, 0.014, az + 0.82), 0.018)
    for i in range(7):
        t = i / 6
        m.beam('timber_dark', v(ax - 0.13 + 0.26 * t, 0.006, az + 0.82 * t), v(ax + 0.13 + 0.26 * t, 0.006, az + 0.82 * t - 0.03), 0.03, 0.012)
    cx, cz = ax + 0.17, az + 0.54
    m.box('planks_dark', v(cx, 0.13, cz), (0.2, 0.13, 0.24), yaw=0.3)
    for s in (-1, 1):
        for k in (-1, 1):
            R.wheel(m, v(cx + s * 0.11, 0.06, cz + k * 0.08 + s * -0.03), 0.045, (1, 0, -0.3), 'iron', 4)
    for i in range(16):
        m.rock('gold' if i % 2 else 'rock_brown', v(cx + g.uniform(-0.07, 0.07), 0.2 + g.uniform(0, 0.03), cz + g.uniform(-0.08, 0.08)),
               0.03, 0.028, 0.03, seed + 30 + i, 0.3, 2)
    for i in range(34):
        r = g.uniform(0, 0.19)
        t = g.uniform(0, 2 * PI)
        m.rock('gold' if i % 3 else 'rock_brown', v(0.6 + np.cos(t) * r, 0.12 * (1 - r / 0.2), 0.45 + np.sin(t) * r), 0.038, 0.032, 0.038, seed + 80 + i, 0.3, 2)
    R.cart(m, (-0.6, 0, 0.52), 0.4, 'sack')
    R.barrel(m, (-0.78, 0, 0.16), 0.065, 0.16)
    P.flag(m, (-0.55, 0.3, -0.32), 0.62, 0.28, 0.17, 0.25, 1.1)
    _tufts(m, g, 0.95, seed, 16, lambda x, z: z > 0.0)
    return m


def mill(age, turn=0.0):
    """2 by 2: a windmill."""
    m = Model()
    seed = 1200 + age
    g = rng(seed)
    cz = -0.15
    wall = {1: 'planks', 2: 'plaster_white', 3: 'limestone'}[age]
    m.lathe('fieldstone', v(0, 0, cz), [(0.56, 0), (0.5, 0.34), (0.47, 0.36)], 12, False)
    m.lathe(wall, v(0, 0, cz), [(0.46, 0.34), (0.34, 1.34)], 8, False, PI / 8)
    if age == 1:
        for i in range(8):
            a = PI / 8 + i * PI / 4
            m.beam('timber_dark', v(np.cos(a) * 0.465, 0.34, cz + np.sin(a) * 0.465), v(np.cos(a) * 0.345, 1.34, cz + np.sin(a) * 0.345), 0.035)
    m.lathe('timber_dark', v(0, 1.33, cz), [(0.36, 0), (0.38, 0.07)], 8, False, PI / 8)
    m.lathe({1: 'thatch', 2: 'shingles', 3: 'slate'}[age], v(0, 1.39, cz), [(0.45, 0), (0.3, 0.22), (0.0, 0.58)], 10, False, PI / 10)
    P.flag(m, v(0, 1.95, cz), 0.26, 0.24, 0.15)
    # door and windows on the two faces seen
    for yaw, y, h in ((PI / 2, 0.02, 0.3),):
        f = P.Face('+z', 0, cz, 0.6, 0.98)
        P.door(m, f, 0.0, 0.2, 0.3, step='rock_pale')
    for a, y, r in ((PI * 0.25, 0.72, 0.41), (PI * 0.5, 1.02, 0.37), (0.0, 0.62, 0.42)):
        n = v(np.cos(a), 0, np.sin(a))
        p = v(0, y, cz) + n * r
        m.box('void', p, (0.04, 0.12, 0.09), yaw=-a)
        m.box('window', p + n * 0.015, (0.02, 0.09, 0.06), yaw=-a)
        m.box('timber_dark', p - v(0, 0.07, 0) + n * 0.022, (0.04, 0.02, 0.13), yaw=-a)
    # the sails, on an axle toward the eye
    n = unit(v(0.45, 0, 1.0))
    a = unit(np.cross(UP, n))
    hub = v(0, 1.36, cz) + n * 0.5
    m.capsule('timber_dark', v(0, 1.36, cz) + n * 0.28, hub + n * 0.03, 0.045)
    for k in range(4):
        t = turn + PI / 4 + k * PI / 2
        d = a * np.cos(t) + UP * np.sin(t)
        s = a * -np.sin(t) + UP * np.cos(t)
        m.beam('timber_pale', hub, hub + d * 0.86, 0.032, up=n)
        for i in range(6):
            r = 0.2 + i * 0.128
            m.beam('timber', hub + d * r + n * 0.01, hub + d * r + s * 0.19 + n * 0.01, 0.012, up=n)
        m.beam('timber', hub + d * 0.2 + s * 0.19, hub + d * 0.85 + s * 0.19, 0.014, up=n)
        m.poly('canvas', [hub + d * 0.22 + s * 0.02, hub + d * 0.82 + s * 0.02, hub + d * 0.82 + s * 0.18, hub + d * 0.22 + s * 0.18], out=n)
    for i, (x, z) in enumerate(((0.62, 0.3), (0.74, 0.14), (0.56, 0.48), (-0.6, 0.42))):
        R.sack(m, (x, 0, z), 0.07, i)
    R.barrel(m, (-0.74, 0, 0.22))
    R.cart(m, (0.3, 0, 0.72), 0.2, 'sack')
    R.fence(m, (-0.92, 0, -0.4), (-0.92, 0, 0.9), seed=seed)
    R.fence(m, (-0.92, 0, 0.9), (-0.3, 0, 0.9), seed=seed + 1)
    _tufts(m, g, 0.95, seed, 20)
    return m


def storehouse(age):
    """2 by 2."""
    m = Model()
    seed = 1300 + age
    g = rng(seed)
    cx, cz, wx, wz = -0.14, -0.28, 1.12, 0.92
    wall = {1: 'planks', 2: 'planks_pale', 3: 'limestone'}[age]
    base = 0.14 if age < 3 else 0.05
    if age < 3:
        for x in (-wx / 2 + 0.06, 0, wx / 2 - 0.06):
            for z in (-wz / 2 + 0.06, wz / 2 - 0.06):
                m.lathe('rock_pale', v(cx + x, 0, cz + z), [(0.07, 0), (0.045, 0.1), (0.085, 0.14)], 8, False)
    else:
        P.footing(m, cx, cz, wx, wz, 0.1, 'ashlar', seed)
    P.walls(m, cx, cz, wx, wz, base, 0.66, wall)
    P.frame(m, cx, cz, wx, wz, base, 0.66, 'timber_dark', 0.048, 0.56, seed, braces=age < 3) if age < 3 else P.quoins(m, cx, cz, wx, wz, 0.1, 0.66, 'ashlar', seed)
    front, side = P.Face('+z', cx, cz, wx, wz), P.Face('+x', cx, cz, wx, wz)
    G.door(m, front, -0.08, 0.34, 0.24, trim='timber', y=base, step=None)
    m.beam('timber_dark', front.p(-0.08, base + 0.02, 0.026), front.p(-0.08, base + 0.42, 0.026), 0.02)
    m.box('planks_dark', front.p(-0.08, base / 2, 0.14), (0.46, 0.02, 0.3), yaw=0.0)
    G.lancet(m, side, 0.0, 0.3, 0.12, 0.14, 'timber')
    P.gable_roof(m, cx, cz, wx, wz, 0.66, 0.92, {1: 'thatch_old', 2: 'shingles', 3: 'slate'}[age], 'z' if age == 2 else 'x', 0.12, 0.1, seed,
                 gable=wall, thatch=age == 1, ridge={1: 'thatch_old', 2: 'timber_dark', 3: 'lead'}[age])
    if age == 2:
        G.lancet(m, front, -0.08, 0.86, 0.13, 0.18, 'timber')
    P.banner(m, side, -0.28, 0.58, 0.13, 0.3)
    for i, (x, z) in enumerate(((0.62, 0.02), (0.74, 0.2), (0.56, 0.24), (0.68, 0.42))):
        R.sack(m, (x, 0, z), 0.08 - i * 0.006, i + 2)
    R.barrel(m, (0.68, 0, -0.5), 0.09, 0.21)
    R.barrel(m, (0.68, 0, -0.28), 0.08, 0.19)
    R.crate(m, (-0.66, 0, 0.42), 0.17, 0.3)
    R.crate(m, (-0.46, 0, 0.5), 0.13, -0.2)
    R.crate(m, (-0.62, 0.17, 0.43), 0.11, 0.6)
    R.cart(m, (0.18, 0, 0.7), 0.1, 'logs')
    _tufts(m, g, 0.95, seed, 18)
    return m


def shrine(age=2):
    """3 by 3: a ring of standing stones about a gilded needle, with a fire that burns through the night."""
    m = Model()
    g = rng(1400)
    m.lathe('cobble', v(0, 0, 0), [(1.3, 0.0), (1.28, 0.03), (0.0, 0.035)], 24, False)
    m.lathe('fieldstone', v(0, 0.02, 0), [(0.7, 0), (0.66, 0.1), (0.0, 0.11)], 16, False)
    m.lathe('ashlar', v(0, 0.12, 0), [(0.44, 0), (0.42, 0.09), (0.0, 0.1)], 16, False)
    m.lathe('limestone', v(0, 0.2, 0), [(0.17, 0), (0.1, 1.38)], 4, False, PI / 4)
    m.lathe('gilt', v(0, 1.58, 0), [(0.12, 0), (0.0, 0.24)], 4, False, PI / 4)
    for y in (0.5, 0.92):
        m.lathe('gilt', v(0, y, 0), [(0.16 - y * 0.035, 0), (0.158 - y * 0.035, 0.05)], 4, False, PI / 4)
    for i in range(9):
        a = i * 2 * PI / 9 + 0.35
        h = g.uniform(0.42, 0.66)
        m.box('rock' if i % 2 else 'rock_pale', v(1.05 * np.cos(a), h / 2, 1.05 * np.sin(a)), (0.19, h, 0.13), yaw=-a + PI / 2,
              jitter=0.028, seed=i + 90)
    P.flag(m, (-0.68, 0.05, 0.68), 1.25, 0.46, 0.34, 0.2, 0.8)
    for x, z in ((0.55, 0.5),):
        for k in range(3):
            a = k * 2 * PI / 3
            m.beam('iron', v(x + np.cos(a) * 0.09, 0.02, z + np.sin(a) * 0.09), v(x, 0.24, z), 0.022)
        m.lathe('iron', v(x, 0.23, z), [(0.04, 0), (0.12, 0.07), (0.13, 0.09)], 10, False)
        # Its flames are live ones: show/town/braziers.blood. The numbers they took are drawn all the same, so that all else stays.
        for k in range(9): g.random()
        m.lathe('ember', v(x, 0.30, z), [(0.11, 0.0), (0.0, 0.025)], 10, False)
    for i in range(34):
        x, z = g.uniform(-1.45, 1.45), g.uniform(-1.45, 1.45)
        if x * x + z * z > 1.5:
            R.tuft(m, v(x, 0, z), g.uniform(0.06, 0.11), 1400 + i)
    return m


def _wattle(m, a, b, seed, h=0.28, step=0.46):
    """A low woven fence: stakes with four rods woven between each pair."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    g = rng(seed, 51)
    d = b - a
    length = np.linalg.norm(d)
    d = d / max(length, 1e-6)
    side = v(-d[2], 0.0, d[0])
    n = max(1, int(round(length / step)))
    tops = []
    for i in range(n + 1):
        p = a + d * (length * i / n) + side * g.uniform(-0.008, 0.008)
        tall = h * g.uniform(0.92, 1.10)
        m.beam('timber', p, p + v(g.uniform(-0.012, 0.012), tall, g.uniform(-0.012, 0.012)), 0.032)
        tops.append(tall)
    for i in range(n):
        p = a + d * (length * i / n)
        q = a + d * (length * (i + 1) / n)
        for k, frac in enumerate((0.24, 0.47, 0.70, 0.92)):
            off = 0.016 if (i + k) % 2 == 0 else -0.016
            lift = min(tops[i], tops[i + 1]) * frac
            m.beam('timber_pale', p + UP * lift + side * off + d * 0.02, q + UP * lift - side * off - d * 0.02, 0.014, 0.02)


def _gate(m, hinge, along, width=0.44, h=0.27):
    """A small hurdle gate swung open on its hinge post."""
    hinge = np.asarray(hinge, np.float64)
    d = unit(np.asarray(along, np.float64))
    side = v(-d[2], 0.0, d[0])
    for p in (hinge, hinge + d * width):
        m.beam('timber_pale', p, p + UP * h, 0.026)
    for frac in (0.24, 0.52, 0.80):
        m.beam('timber_pale', hinge + UP * h * frac + side * 0.018, hinge + d * width + UP * h * (frac + 0.02) - side * 0.018, 0.016, 0.022)
    m.beam('timber', hinge + d * 0.03 + UP * 0.06, hinge + d * (width - 0.03) + UP * (h - 0.05), 0.013, 0.018)


def _soil(m):
    """The whole lot ploughed: a closed sheet of dark earth with furrows and a skirt into the ground."""
    h = 1.475
    nx, nz = 24, 4
    def at(i, j):
        x, z = -h + 2 * h * i / nx, -h + 2 * h * j / nz
        turn = np.pi * i + 0.55 * np.sin(z * 1.25 + i * 0.33)
        rise = 0.048 + 0.004 * np.sin(z * 2.1 + i * 0.7)
        return v(x, 0.032 + rise * (0.5 + 0.5 * np.cos(turn)), z)
    pts = [[at(i, j) for j in range(nz + 1)] for i in range(nx + 1)]
    for i in range(nx):
        for j in range(nz):
            # The slope turned from the sun is the darker furrow, the one toward it the lighter ridge.
            m.poly('furrow' if i % 2 == 0 else 'soil', [pts[i][j], pts[i + 1][j], pts[i + 1][j + 1], pts[i][j + 1]], out=(0, 1, 0))
    low = -0.15
    def skirt(p, q, out):
        m.poly('soil', [p, q, v(q[0], low, q[2]), v(p[0], low, p[2])], out=out)
    for i in range(nx):
        skirt(pts[i][0], pts[i + 1][0], (0, 0, -1))
        skirt(pts[i + 1][nz], pts[i][nz], (0, 0, 1))
    for j in range(nz):
        skirt(pts[nx][j + 1], pts[nx][j], (1, 0, 0))
        skirt(pts[0][j], pts[0][j + 1], (-1, 0, 0))


# The foot of a crop row, and its low dark inside: five faces across, six corners.
HEDGE_BASE = 0.066
HEDGE_X = (-1.0, -0.62, -0.22, 0.22, 0.62, 1.0)
HEDGE_Y = (0.0, 0.62, 0.96, 0.96, 0.62, 0.0)


def _row_beds():
    """The eight long rows of a farm, across the four ploughed strips."""
    rows = []
    for x0, x1 in ((-1.42, -1.07), (-0.93, -0.07), (0.07, 0.93), (1.07, 1.42)):
        if x1 - x0 > 0.55:
            for off in (0.16, 0.42, 0.68):
                c = x0 + off
                rows.append((c - 0.09, c + 0.09))
        else:
            c = (x0 + x1) / 2
            rows.append((c - 0.12, c + 0.12))
    return rows


def _row_wave(z, seed):
    return 0.62 * np.sin(z * 2.3 + seed * 1.7) + 0.38 * np.sin(z * 5.7 - seed * 0.9)


def _hedge(m, x0, x1, z0, z1, top, bump, mat, seed, nz=6):
    """One long low row: five faces across, six segments along it, smooth normals and a little uneven height."""
    mid, half = (x0 + x1) / 2, (x1 - x0) / 2
    grid = []
    for j in range(nz + 1):
        z = z0 + (z1 - z0) * j / nz
        high = top + bump * _row_wave(z, seed)
        grid.append([v(mid + half * u, HEDGE_BASE + (high - HEDGE_BASE) * f, z) for u, f in zip(HEDGE_X, HEDGE_Y)])
    pos, nrm, uv, tri = [], [], [], []
    for j in range(nz + 1):
        for i in range(len(HEDGE_X)):
            p = grid[j][i]
            i0, i1 = max(i - 1, 0), min(i + 1, len(HEDGE_X) - 1)
            j0, j1 = max(j - 1, 0), min(j + 1, nz)
            ti = grid[j][i1] - grid[j][i0]
            tj = grid[j1][i] - grid[j0][i]
            n = unit(np.cross(tj, ti))
            pos.append(p); nrm.append(n)
            uv.append((0.10 + 0.05 * i, 0.10 + 0.05 * j / nz))
    cols = len(HEDGE_X)
    for j in range(nz):
        for i in range(cols - 1):
            a = j * cols + i
            b, c, d = a + 1, (j + 1) * cols + i + 1, (j + 1) * cols + i
            tri.extend(((a, d, c), (a, c, b)))
    m.add(mat, np.array(pos), np.array(nrm), np.array(uv), np.array(tri, np.int64))
    for j, out in ((0, (0, 0, -1)), (nz, (0, 0, 1))):
        centre = v(mid, HEDGE_BASE, grid[j][0][2])
        for i in range(cols - 1):
            m.poly(mat, [centre, grid[j][i], grid[j][i + 1]], out=out)


def _crop_beds(m, rows, z0, z1, top, bump, mat, seed):
    for k, (x0, x1) in enumerate(rows):
        _hedge(m, x0, x1, z0, z1, HEDGE_BASE + 0.80 * (top - HEDGE_BASE), bump * 0.80, mat, seed + k)


def _furrows(m, rows, z0, z1):
    """A dark furrow in the gap between each two rows of a bed."""
    for (ax0, ax1), (bx0, bx1) in zip(rows, rows[1:]):
        if 0.02 < bx0 - ax1 < 0.11:
            m.poly('furrow', [v(ax1, 0.087, z0), v(bx0, 0.087, z0), v(bx0, 0.087, z1), v(ax1, 0.087, z1)], out=(0, 1, 0))


def _standing(m, rows, z0, z1, top, bump, mat, seed, g):
    """Dense standing stalks: five lines across each row, each an upright diamond of two triangles, seen from both
    sides. The middle line is tallest, the lines either side lean out more and get shorter, so a row's outline is round."""
    across = (-0.78, -0.38, 0.0, 0.38, 0.78)
    leans = (-25.0, -12.0, 0.0, 12.0, 25.0)
    shorter = (0.78, 0.91, 1.0, 0.91, 0.78)
    counts = [int(g.integers(34, 45)) for _ in range(len(rows) * len(across))]
    while sum(counts) > 1750:
        i = int(g.integers(0, len(counts)))
        if counts[i] > 34:
            counts[i] -= 1
    base_dir = unit(v(1.0, 0.0, -1.0))  # across a stalk, facing the camera's usual +x +z side
    cam = unit(v(1.0, 0.0, 1.0))
    at = 0
    for k, (x0, x1) in enumerate(rows):
        mid, half = (x0 + x1) / 2, (x1 - x0) / 2
        for li, u in enumerate(across):
            n = counts[at]; at += 1
            spacing = (z1 - z0) / n
            for t in range(n):
                z = z0 + (t + 0.5 + g.uniform(-0.5, 0.5)) * spacing
                x = mid + half * u + g.uniform(-0.15, 0.15) * (x1 - x0)
                high = top + bump * _row_wave(z, seed + k)
                h = (high - HEDGE_BASE) * shorter[li] * g.uniform(0.88, 1.12)
                yaw = g.uniform(-np.radians(35.0), np.radians(35.0))
                c, s = np.cos(yaw), np.sin(yaw)
                d = v(c * base_dir[0] + s * base_dir[2], 0.0, -s * base_dir[0] + c * base_dir[2])
                extra = np.tan(np.radians(g.uniform(0.0, 8.0))) * h
                a = g.uniform(0.0, 2.0 * PI)
                lean = v(np.tan(np.radians(leans[li])) * h + np.cos(a) * extra, 0.0, np.sin(a) * extra)
                foot = v(x, HEDGE_BASE, z)
                axis72 = foot + lean * 0.72 + UP * (h * 0.72)
                tip = foot + lean + UP * h
                halfw = g.uniform(0.010, 0.014)
                pos = np.array([foot, axis72 - d * halfw, axis72 + d * halfw, tip])
                side = unit(np.cross(d, UP))
                if np.dot(side, cam) < 0.0:
                    side = -side
                pos = np.concatenate([pos, pos])
                nrm = np.concatenate([np.tile(unit(UP * 0.72 + side * 0.35), (4, 1)),
                                      np.tile(unit(UP * 0.72 - side * 0.35), (4, 1))])
                uv = np.array([(0.5, 0.0), (0.5, 0.72), (0.5, 0.72), (0.5, 1.0)] * 2)
                tri = np.array([(0, 1, 3), (0, 3, 2), (4, 5, 7), (4, 7, 6)], np.int64)
                m.tag = int(g.integers(1, 256))
                m.add(mat, pos, nrm, uv, tri)
    m.tag = 0


def _sprout_tufts(m, rows, z0, z1, top, bump, mat, seed, g):
    """Three lines across each sprouting row of small two-triangle tufts, twenty a line."""
    across = (-0.55, 0.0, 0.55)
    leans = (-12.0, 0.0, 12.0)
    shorter = (0.92, 1.0, 0.92)
    base_dir = unit(v(1.0, 0.0, -1.0))
    cam = unit(v(1.0, 0.0, 1.0))
    for k, (x0, x1) in enumerate(rows):
        mid, half = (x0 + x1) / 2, (x1 - x0) / 2
        for li, u in enumerate(across):
            for t in range(20):
                z = z0 + (t + 0.5 + g.uniform(-0.5, 0.5)) * ((z1 - z0) / 20.0)
                x = mid + half * u + g.uniform(-0.08, 0.08) * (x1 - x0)
                high = top + bump * _row_wave(z, seed + k)
                h = (high - HEDGE_BASE) * shorter[li] * g.uniform(0.94, 1.12)
                yaw = g.uniform(-np.radians(35.0), np.radians(35.0))
                c, s = np.cos(yaw), np.sin(yaw)
                d = v(c * base_dir[0] + s * base_dir[2], 0.0, -s * base_dir[0] + c * base_dir[2])
                lean = v(np.tan(np.radians(leans[li])) * h, 0.0, 0.0)
                foot = v(x, HEDGE_BASE, z)
                halfw = g.uniform(0.014, 0.019)
                pos = np.array([foot - d * halfw, foot + d * halfw, foot + lean + UP * h])
                side = unit(np.cross(d, UP))
                if np.dot(side, cam) < 0.0:
                    side = -side
                pos = np.concatenate([pos, pos])
                nrm = np.concatenate([np.tile(unit(UP * 0.78 + side * 0.28), (3, 1)),
                                      np.tile(unit(UP * 0.78 - side * 0.28), (3, 1))])
                uv = np.array([(0.5, 0.0), (0.5, 0.0), (0.5, 1.0)] * 2)
                tri = np.array([(0, 1, 2), (3, 4, 5)], np.int64)
                m.tag = int(g.integers(1, 256))
                m.add(mat, pos, nrm, uv, tri)
    m.tag = 0


def _sheaf(m, at, seed, h=0.31):
    """A sheaf of wheat stood on its cut ends and tied about the waist."""
    at = np.asarray(at, np.float64)
    k = h / 0.31
    prof = [(0.11, 0.0), (0.078, 0.24), (0.045, 0.50), (0.062, 0.66), (0.090, 0.84), (0.0, 1.0)]
    m.tag = 190
    before = len(m.parts['wheat'][0])
    m.lathe('wheat', at, [(r * k, y * h) for r, y in prof], 9, True, seed * 0.7, lumpy=0.08, seed=seed)
    # The grain shader wants how high up the stalk a corner is in the second texture place.
    chunks = m.parts['wheat'][0][before:]
    ys = np.concatenate([c[:, 1] for c in chunks])
    lo, hi = float(ys.min()), float(ys.max())
    for c in chunks:
        c[:, 7] = (c[:, 1] - lo) / max(hi - lo, 1e-6)
    m.tag = 0
    m.lathe('leather', at + UP * h * 0.50, [(0.052 * k, 0.0), (0.054 * k, 0.024 * k)], 9, True, seed * 0.7)


def _scarecrow(m, at, seed=0):
    """A post with a straw-stuffed coat, a sack head and a straw hat."""
    at = np.asarray(at, np.float64)
    g = rng(seed, 52)
    m.beam('timber_pale', at, at + UP * 0.50, 0.032)
    m.beam('timber_pale', at + v(-0.24, 0.40, 0), at + v(0.24, 0.39, 0), 0.026)
    m.lathe('wool_dark', at + UP * 0.19, [(0.105, 0.0), (0.095, 0.10), (0.070, 0.19), (0.028, 0.25)], 8, True, 0.2, lumpy=0.06, seed=seed)
    for s in (-1, 1):
        m.lathe('wool_dark', at + v(s * 0.22, 0.33, 0), [(0.055, 0.0), (0.060, 0.07), (0.015, 0.12)], 6, True)
        m.cone('hay', at + v(s * 0.275, 0.385, 0), 0.034, 0.065, 6)
    m.lathe('hay', at + UP * 0.43, [(0.060, 0.0), (0.095, 0.03), (0.035, 0.06)], 8, True, 0.3, lumpy=0.1, seed=seed + 1)
    m.ball('sack', at + UP * 0.50 + v(g.uniform(-0.008, 0.008), 0, g.uniform(-0.008, 0.008)), 0.062, 0.068, 0.062, 8, 5)
    m.lathe('hay', at + UP * 0.545, [(0.145, 0.0), (0.110, 0.018), (0.0, 0.026)], 8, False)
    m.lathe('hay', at + UP * 0.560, [(0.080, 0.0), (0.055, 0.065), (0.0, 0.085)], 8, False)


def farm(stage):
    """3 by 3: the whole lot ploughed, three narrow paths along z, low blocks of grain, a low wattle fence, a scarecrow
    and, when ripe, sheaves. Stage 0 ploughed, 1 sprouting, 2 green, 3 ripe."""
    m = Model()
    seed = 1500 + stage
    g = rng(1500)
    _soil(m)
    z0, z1 = -1.42, 1.42
    rows = _row_beds()
    if stage > 0:
        _furrows(m, rows, z0, z1)
    if stage == 3:
        top, bump = 0.205, 0.0164
        _crop_beds(m, rows, z0, z1, top, bump, 'wheat', seed)
        _standing(m, rows, z0, z1, top, bump, 'wheat', seed, g)
    elif stage == 2:
        top, bump = 0.165, 0.0132
        _crop_beds(m, rows, z0, z1, top, bump, 'wheat_green', seed)
        _standing(m, rows, z0, z1, top, bump, 'wheat_green', seed, g)
    elif stage == 1:
        top, bump = 0.108, 0.0086
        _crop_beds(m, rows, z0, z1, top, bump, 'sprouts', seed)
        _sprout_tufts(m, rows, z0, z1, top, bump, 'sprouts', seed, g)
    else:
        for i in range(14):
            x = g.uniform(-1.25, 1.25)
            if min(abs(x + 1), abs(x), abs(x - 1)) < 0.11:
                x += 0.22 if x >= 0 else -0.22
            z = g.uniform(-1.25, 1.25)
            r = g.uniform(0.020, 0.036)
            m.rock('soil' if i % 3 else 'furrow', v(x, 0.060 + r * 0.3, z), r, r * 0.55, r, seed * 31 + i, 0.25, 2)
    h = 1.45
    runs = [
        ((-h, h), (-0.97, h)), ((-0.64, h), (-0.24, h)), ((0.24, h), (h, h)),
        ((h, -h), (h, 0.20)), ((h, 0.58), (h, h)),
        ((-h, -h), (-0.66, -h)), ((-0.28, -h), (h, -h)),
        ((-h, -h), (-h, -0.80)), ((-h, -0.42), (-h, h)),
    ]
    for i, (a, b) in enumerate(runs):
        _wattle(m, v(a[0], 0.015, a[1]), v(b[0], 0.015, b[1]), seed + i * 7)
    _gate(m, v(-0.22, 0.015, h - 0.035), v(0.62, 0, -0.78))
    _scarecrow(m, v(1.0, 0.015, 0.42), seed)
    if stage == 3:
        for i, (x, z) in enumerate(((0.0, 0.72), (1.0, -0.42), (-1.0, 0.86))):
            _sheaf(m, (x, 0.015, z), seed + i, 0.33 + 0.025 * (i % 2))
    return m
