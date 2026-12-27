"""The small things of the land, which come and go as it is used: stumps, felled trunks and saplings, bushes with and
without their berries, reeds, stepping stones, worked-out pits, deer and fish."""
import numpy as np

import nature
import props as R
from mesh import Model, rng, unit, v, UP

PI = np.pi


def stump(n):
    """What is left of a felled tree: the butt, its chips and a little grass come back."""
    m = Model()
    seed = 2000 + n
    g = rng(seed)
    m.merge(nature.stump(n + 1), (0, 0, 0), g.uniform(0, 2 * PI), (1.25, 1.0, 1.1)[n % 3])
    for i in range(16):
        a, d = g.uniform(0, 2 * PI), g.uniform(0.09, 0.26)
        m.box('endgrain' if i % 3 else 'planks_pale', v(np.cos(a) * d, 0.006, np.sin(a) * d),
              (g.uniform(0.025, 0.05), 0.01, 0.018), yaw=g.uniform(0, PI))
    for i in range(3):
        a = g.uniform(0, 2 * PI)
        R.tuft(m, v(np.cos(a) * 0.17, 0, np.sin(a) * 0.17), g.uniform(0.06, 0.1), seed + i)
    return m


def felled(n):
    """A trunk just brought down, its crown lopped beside it."""
    m = Model()
    seed = 2100 + n
    g = rng(seed)
    a = g.uniform(-0.35, 0.35) + n * 1.9
    d = v(np.cos(a), 0, np.sin(a))
    side = v(-d[2], 0, d[0])
    R.log(m, -d * 0.45 + v(0, 0.06, 0), d * 0.3 + v(0, 0.045, 0), 0.058)
    for i in range(5):
        root = d * g.uniform(0.0, 0.3) + v(0, 0.05, 0)
        tip = root + d * g.uniform(0.08, 0.2) + side * g.uniform(-0.2, 0.2) + v(0, g.uniform(0.0, 0.1), 0)
        m.capsule('bark', root, tip, 0.016, 0.004, sides=6)
    nature._puff(m, d * 0.44 + v(0, 0.08, 0), 0.19, 0.09, 'leaves_oak' if n % 2 == 0 else 'leaves_deep', seed, 34, 0.14,
                 core=None)
    m.merge(nature.stump(n + 4), -d * 0.58 + side * 0.06, a, 0.9)
    return m


def sapling(n):
    """A young tree: 0 and 1 just come up, 2 and 3 half grown; the odd ones are firs."""
    m = Model()
    g = rng(2200 + n)
    grown = 0.3 if n < 2 else 0.55
    tree = nature.fir(2210 + n, 0.8) if n % 2 else nature.broadleaf(2210 + n, 'leaves_birch' if n == 0 else 'leaves_oak')
    m.merge(tree, (0, 0, 0), g.uniform(0, 2 * PI), grown)
    for i in range(3):
        R.tuft(m, v(g.uniform(-0.14, 0.14), 0, g.uniform(-0.14, 0.14)), g.uniform(0.05, 0.08), 2220 + i)
    return m


def berry_bush(n, picked):
    m = Model()
    seed = 2300 + n
    g = rng(seed)
    heads = []
    for i in range(4):
        r = g.uniform(0.11, 0.15)
        p = v(g.uniform(-0.13, 0.13), r * g.uniform(0.65, 0.9), g.uniform(-0.13, 0.13))
        nature._puff(m, p, r, r * 0.85, 'leaves_deep', seed * 7 + i, 20 if picked else 24, r * 0.95)
        heads.append((p, r))
    if not picked:
        for p, r in heads:
            for i in range(17):
                t, u = g.uniform(0, 2 * PI), g.uniform(-0.1, 1.0)
                d = v(np.cos(t) * np.sqrt(1 - u * u), u, np.sin(t) * np.sqrt(1 - u * u))
                m.ball('berry', p + d * v(r, r * 0.85, r) * 1.06, 0.016, sides=6, rings=4)
    R.tuft(m, v(0.2, 0, 0.12), 0.08, seed)
    R.tuft(m, v(-0.18, 0, 0.16), 0.07, seed + 1)
    return m


def boulders(n):
    """A few stones lying in the grass, for scatter."""
    m = Model()
    seed = 2400 + n
    g = rng(seed)
    for i in range((1, 3, 5)[n % 3]):
        r = g.uniform(0.11, 0.17) if i == 0 else g.uniform(0.04, 0.09)
        at = v(0, 0, 0) if i == 0 else v(g.uniform(-0.25, 0.25), 0, g.uniform(-0.25, 0.25))
        m.rock(('rock', 'rock_brown', 'rock_pale')[(n + i) % 3], at + UP * r * 0.32, r * 1.15, r * 0.75, r, seed * 9 + i, 0.3)
    for i in range(5):
        R.tuft(m, v(g.uniform(-0.22, 0.22), 0, g.uniform(-0.22, 0.22)), g.uniform(0.06, 0.1), seed + 20 + i)
    return m


def reeds(n):
    """0 a stand of reeds, 1 cattails, 2 low rushes."""
    m = Model()
    seed = 2500 + n
    g = rng(seed)
    for i in range((9, 7, 12)[n % 3]):
        at = v(g.uniform(-0.24, 0.24), 0, g.uniform(-0.24, 0.24))
        high = g.uniform(0.2, 0.3) if n < 2 else g.uniform(0.09, 0.15)
        R.tuft(m, at, high, seed * 90 + i, 'reed' if n < 2 else 'tuft')
        if n == 1 and i < 5:
            top = at + v(g.uniform(-0.03, 0.03), high * g.uniform(1.0, 1.25), g.uniform(-0.03, 0.03))
            m.capsule('reed_dry', at, top, 0.004, 0.003, sides=5)
            m.capsule('leather', top, top + v(0, 0.06, 0), 0.014, 0.012, sides=7)
    return m


def ford(n):
    """Flat stones to step on across shallow water, running along x (0) or z (1)."""
    m = Model()
    seed = 2600 + n
    g = rng(seed)
    along, across = (v(1, 0, 0), v(0, 0, 1)) if n == 0 else (v(0, 0, 1), v(1, 0, 0))
    for i in range(6):
        at = along * (-0.45 + i * 0.18 + g.uniform(-0.02, 0.02)) + across * g.uniform(-0.09, 0.09)
        r = g.uniform(0.06, 0.09)
        m.rock('rock_pale' if i % 2 else 'rock', at + UP * 0.012, r, 0.035, r * 0.9, seed * 5 + i, 0.2)
    for i in range(26):
        at = along * g.uniform(-0.5, 0.5) + across * g.uniform(-0.3, 0.3)
        r = g.uniform(0.012, 0.028)
        m.rock('rock_brown', at, r, r * 0.4, r, seed * 11 + i, 0.3, 2)
    return m


def _heap(m, at, r, high, seed, mat='scree'):
    """A spoil heap."""
    g = rng(seed, 61)
    m.ball(mat, v(at[0], 0, at[2]), r, high, r * 0.85, sides=14, rings=9, lumpy=0.16, seed=seed)
    for i in range(int(r * 60)):
        a, d = g.uniform(0, 2 * PI), r * g.uniform(0.3, 1.15)
        s = g.uniform(0.016, 0.042)
        m.rock('rock_brown' if i % 3 else 'rock', v(at[0] + np.cos(a) * d, max(high * (1 - (d / r) ** 2), 0) * 0.8 + s * 0.3,
                                                    at[2] + np.sin(a) * d * 0.85), s, s * 0.7, s, seed * 13 + i, 0.3, 2)


def _floor(m, rx, rz, mat, seed, y=0.008):
    """Trodden bare ground, ragged."""
    g = rng(seed, 62)
    around = [(np.cos(a) * rx * g.uniform(0.85, 1.1), y, np.sin(a) * rz * g.uniform(0.85, 1.1))
              for a in np.linspace(0, 2 * PI, 30, endpoint=False)]
    for i, p in enumerate(around):
        m.poly(mat, [(0, y, 0), p, around[(i + 1) % len(around)]], out=(0, 1, 0))


def pit(n):
    """2 by 2, what is left when the ground is worked out: 0 a quarry, 1 a gold mine."""
    m = Model()
    seed = 2700 + n
    g = rng(seed)
    _floor(m, 0.86, 0.86, 'scree' if n == 0 else 'soil', seed)
    if n == 0:
        # the benches it was cut in, standing round the back
        for row, (back, high) in enumerate(((-0.74, 0.34), (-0.54, 0.17))):
            for k in range(2):
                at = -0.72 + row * 0.1
                while at < 0.66 - row * 0.2:
                    w = g.uniform(0.18, 0.34)
                    h = high * g.uniform(0.7, 1.1)
                    p = v(at + w / 2, h / 2, back + g.uniform(-0.03, 0.03)) if k == 0 else v(back + g.uniform(-0.03, 0.03), h / 2, at + w / 2)
                    m.box('rock' if g.random() < 0.6 else 'rock_pale', p, (w, h, 0.2) if k == 0 else (0.2, h, w), jitter=0.035,
                          seed=int(g.integers(1 << 30)))
                    at += w
        R.stones(m, (0.05, 0, 0.1), 46, 0.68, 0.03, seed, 'rock_pale')
        _heap(m, v(0.55, 0, 0.5), 0.26, 0.15, seed + 3)
        m.beam('timber_dark', v(-0.2, 0.03, 0.42), v(0.32, 0.03, 0.14), 0.05)
    else:
        _heap(m, v(-0.42, 0, -0.42), 0.42, 0.3, seed + 1, 'soil')
        _heap(m, v(0.46, 0, -0.5), 0.3, 0.2, seed + 2)
        _heap(m, v(0.5, 0, 0.48), 0.24, 0.13, seed + 3)
        # the shaft, boarded over
        m.box('void', v(-0.02, 0.016, 0.06), (0.4, 0.012, 0.4), yaw=0.2)
        for s in (-1, 1):
            m.beam('logs', v(-0.25, 0.035, 0.06 + s * 0.23), v(0.23, 0.035, 0.06 + s * 0.2), 0.05)
        for i in range(3):
            x = -0.15 + i * 0.13
            m.beam('planks_dark', v(x, 0.065, -0.2 + g.uniform(-0.03, 0.03)), v(x + 0.04, 0.065, 0.34), 0.07, 0.016)
        m.box('planks_dark', v(-0.45, 0.09, 0.34), (0.2, 0.12, 0.24), yaw=1.1)
        for s in (-1, 1):
            R.wheel(m, v(-0.45 + s * 0.12, 0.05, 0.34 - s * 0.05), 0.045, (1, 0, -0.4), 'iron', 4)
    for i in range(9):
        a = g.uniform(0, 2 * PI)
        R.tuft(m, v(np.cos(a) * 0.8, 0, np.sin(a) * 0.8), g.uniform(0.06, 0.11), seed + 30 + i)
    return m


# the ways an animal faces, in the order of the table: toward +tx, +ty, -tx, -ty
FACING = (0.0, -PI / 2, PI, PI / 2)
DEER = ('standing', 'grazing', 'walking')


def deer(pose, facing):
    q = Model()
    graze, walk = DEER[pose] == 'grazing', DEER[pose] == 'walking'
    q.capsule('deer', v(-0.11, 0.245, 0), v(0.08, 0.25, 0), 0.068, 0.075, sides=12)
    q.ball('linen', v(-0.17, 0.262, 0), 0.026, 0.032, 0.032)
    for i, x in enumerate((-0.11, 0.085)):
        for s in (-1, 1):
            step = 0.05 * s * (1 if i == 0 else -1) if walk else 0.0
            knee = v(x + step * 0.4, 0.125, s * 0.043)
            q.capsule('deer', v(x, 0.215, s * 0.038), knee, 0.026, 0.012)
            q.capsule('deer_dark', knee, v(x + step, 0.006, s * 0.047), 0.011, 0.008)
    neck = v(0.12, 0.27, 0)
    head = v(0.235, 0.09, 0) if graze else v(0.185, 0.395, 0)
    q.capsule('deer', neck, head + (v(-0.035, 0.035, 0) if graze else v(-0.02, -0.02, 0)), 0.042, 0.024)
    tip = head + (v(0.045, -0.05, 0) if graze else v(0.07, -0.022, 0))
    q.capsule('deer', head, tip, 0.032, 0.015)
    q.ball('deer_dark', tip, 0.014)
    for s in (-1, 1):
        q.capsule('deer', head + v(-0.012, 0.022, s * 0.022), head + v(-0.04, 0.062, s * 0.055), 0.013, 0.004)
        # the stag's antlers
        root = head + v(-0.005, 0.028, s * 0.016)
        mid = root + v(-0.03, 0.07, s * 0.045)
        end = mid + v(0.012, 0.065, s * 0.02)
        q.capsule('antler', root, mid, 0.008, 0.007, sides=5)
        q.capsule('antler', mid, end, 0.007, 0.003, sides=5)
        q.capsule('antler', root + (mid - root) * 0.55, root + v(0.035, 0.07, s * 0.03), 0.006, 0.002, sides=5)
        q.capsule('antler', mid, mid + v(-0.045, 0.035, s * 0.018), 0.006, 0.002, sides=5)
    m = Model()
    m.merge(q, (0, 0, 0), FACING[facing])
    return m


def fish(step):
    """A shoal seen under the water, in four steps: the backs turn and a ring spreads."""
    m = Model()
    g = rng(2800)
    for i in range(5):
        a0, d = i * 2 * PI / 5 + g.uniform(-0.4, 0.4), g.uniform(0.09, 0.24)
        a = a0 + step * 0.16
        at = v(np.cos(a) * d, 0.006, np.sin(a) * d)
        way = v(-np.sin(a), 0, np.cos(a))
        side = v(-way[2], 0, way[0])
        wag = np.sin(step * PI / 2 + i) * 0.014
        nose, mid, tail = at + way * 0.05, at, at - way * 0.045 + side * wag
        fin = tail - way * 0.03 + side * wag
        for s in (-1, 1):
            m.poly('fish', [nose, mid + side * s * 0.019, tail], out=(0, 1, 0))
        m.poly('fish', [tail, fin + side * 0.018, fin - side * 0.018], out=(0, 1, 0))
    centre = v(*((0.07, 0.004, -0.04), (-0.06, 0.004, 0.08))[step // 2 % 2])
    r = 0.05 + (step % 2) * 0.05 + step // 2 * 0.012
    angles = np.linspace(0, 2 * PI, 22)
    for k, (a, b) in enumerate(zip(angles[:-1], angles[1:])):
        if k % 7 == 3:
            continue
        p = [centre + v(np.cos(q) * rr, 0, np.sin(q) * rr) for q, rr in ((a, r), (b, r), (b, r + 0.009), (a, r + 0.009))]
        m.poly('linen', p, out=(0, 1, 0))
    return m
