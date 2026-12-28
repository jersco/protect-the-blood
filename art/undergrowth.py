"""What grows low and what is left of what was worked, as shapes: grass, flowers, heather and reeds blade by blade, stumps,
worked-out pits, and fish.

A blade is told from both sides, so that it is there however the land is turned. What grows is made four times, for how near
it is seen, like the trees (`woods.LEVELS`): fewer and broader blades from afar, so that a clump covers as much ground.
A blade's mark (1 to 255) says how bright it is; its colour is the land's for the season."""
import numpy as np

import hearth
from mesh import Model, rng, unit, v, UP
from woods import LEAF, marks

PI = np.pi
# By level: the share of the blades that are there, how much broader each is, and whether it bends.
BLADES = [(1.0, 1.0, True), (0.55, 1.6, False), (0.28, 2.5, False), (0.13, 4.0, False)]


def blade(m, root, tip, wide, bright, bends, g, stuff=LEAF):
    """One blade from `root` to `tip`, dark at its foot and light at its point."""
    along = tip - root
    over = v(along[0], 0, along[2])
    over = unit(over) if np.linalg.norm(over) > 1e-4 else v(1, 0, 0)
    q = g.uniform(-0.9, 0.9)
    side = unit(v(-over[2] * np.cos(q) - over[0] * np.sin(q), 0, over[0] * np.cos(q) - over[2] * np.sin(q)))
    face = unit(np.cross(side, along))
    if bends:
        # It goes up first and then leans over.
        mid = root + along * 0.52 + UP * np.linalg.norm(over * along) * 0.22
        pts, tri = [root - side * wide / 2, root + side * wide / 2, mid + side * wide * 0.40, mid - side * wide * 0.40, tip], [(0, 1, 2), (0, 2, 3), (3, 2, 4)]
        shine = [0.40, 0.40, 0.85, 0.85, 1.25]
    else:
        pts, tri, shine = [root - side * wide / 2, root + side * wide / 2, tip], [(0, 1, 2)], [0.45, 0.45, 1.20]
    pts = np.array(pts)
    lay = np.array([(np.dot(p - root, side), np.dot(p - root, unit(along))) for p in pts]) + g.uniform(0, 0.5, 2)
    for way in (1, -1):
        m.add(stuff, pts, np.tile(unit(UP * 0.85 + face * way * 0.55), (len(pts), 1)), lay, tri)
        if stuff == LEAF:
            marks(m, bright * np.array(shine))


def places(g, many, rx, ry):
    a, k = g.uniform(0, 2 * PI, many), np.sqrt(g.uniform(0, 1, many))
    return [(v(np.cos(p) * q * rx, -0.01, np.sin(p) * q * ry), q) for p, q in zip(a, k)]


def clump(seed, r, many, tall, level, broad=1.0, bright=0.74, wide=0.042, lean=0.34):
    """Blades that stand together and lean out from their middle. Gives their tips."""
    m = Model()
    g = rng(seed, 71)
    share, more, bends = BLADES[level]
    tips = []
    for at, k in places(g, many, r * broad, r)[:max(int(many * share), 4)]:
        long = tall * (1.1 - 0.45 * k) * g.uniform(0.6, 1.15)
        a = g.uniform(0, 2 * PI)
        out = at * v(1, 0, 1) / r * lean + v(np.cos(a), 0, np.sin(a)) * g.uniform(0.02, 0.30)
        tip = at + (UP + out) * long
        blade(m, at, tip, wide * more * g.uniform(0.8, 1.2), bright * g.uniform(0.72, 1.22), bends, g)
        tips.append(tip)
    return m, tips, g


# How far a clump reaches in tiles, its blades and how high they stand: a person's knee is at 0.17, their belt at 0.36.
GRASS = [(0.30, 46, 0.34), (0.21, 32, 0.29), (0.34, 46, 0.25), (0.14, 20, 0.38), (0.26, 40, 0.42)]


def grass(n, level=0):
    r, many, tall = GRASS[n]
    return clump(11 + n, r, many, tall, level)[0]


def tuft(n, level=0):
    """A few short blades in the meadow."""
    return clump(31 + n, (0.10, 0.14, 0.08)[n], (13, 17, 9)[n], (0.13, 0.11, 0.16)[n], level, wide=0.037, lean=0.6, bright=0.58)[0]


def bell(m, stuff, at, r, g, up=UP):
    """A small flower: a cup of four sides, open above."""
    turn = g.uniform(0, PI)
    ring = [at + v(np.cos(turn + k * PI / 2) * r, r * 0.55, np.sin(turn + k * PI / 2) * r) for k in range(4)]
    foot, eye = at - UP * r * 0.5, at + UP * r * 0.25
    for k in range(4):
        a, b = ring[k], ring[(k + 1) % 4]
        m.poly(stuff, [foot, a, b], out=(a + b) / 2 - at - UP * r)
        m.poly(stuff, [eye, a, b], out=UP)


def bloom(n, level=0):
    """Grass in flower: white, straw yellow, dusk purple."""
    m, tips, g = clump(41 + n, 0.25, 34, 0.25, level)
    many = (14, 8, 5, 3)[level]
    for tip in tips[:many]:
        bell(m, ('linen', 'hay', 'moor')[n], tip + UP * 0.012, 0.024 * (1.0, 1.3, 1.7, 2.3)[level], g)
    return m


def heather(n, level=0):
    """Low woody twigs with bells up their length, close to the ground."""
    m, tips, g = clump(51 + n, 0.29, 38, 0.17, level, bright=0.34, wide=0.021, lean=0.7)
    many = (30, 16, 9, 5)[level]
    for i in range(many):
        at, k = places(g, 1, 0.29, 0.29)[0]
        high = 0.17 * (1.05 - 0.5 * k) * g.uniform(0.55, 1.0)
        bell(m, 'moor', at * v(1.15, 0, 1.15) + UP * high, 0.027 * (1.0, 1.3, 1.7, 2.2)[level] * g.uniform(0.8, 1.2), g)
    return m


def reeds(level=0):
    """Reeds by the water, to a person's chest, some with their brown heads."""
    m, tips, g = clump(61, 0.24, 34, 0.62, level, wide=0.034, lean=0.12, bright=0.62)
    for tip in tips[:(7, 5, 3, 0)[level]]:
        foot = v(tip[0] * 0.75, 0.0, tip[2] * 0.75)
        top = v(tip[0], tip[1] + 0.05, tip[2])
        m.beam('timber_dark', top - UP * 0.10, top - UP * 0.02, 0.022 * (1.0, 1.2, 1.6, 2)[level])
        blade(m, foot, top, 0.010, 0.5, False, g)
    return m


def leaf(level=0):
    """What a tree sheds: two or three leaves that fall together."""
    m = Model()
    g = rng(66, 71)
    for at in (v(0, 0, 0), v(0.16, 0.09, -0.05), v(-0.10, 0.17, 0.12)):
        a = g.uniform(0, 2 * PI)
        d, s = v(np.cos(a), 0.35, np.sin(a)), v(-np.sin(a), 0.2, np.cos(a))
        pts = np.array([at - d * 0.05, at + s * 0.028, at + d * 0.06, at - s * 0.028])
        face = unit(np.cross(d, s))
        for way in (1, -1):
            m.add(LEAF, pts, np.tile(unit(UP * 0.4 + face * way), (4, 1)), pts[:, [0, 2]], [(0, 1, 2), (0, 2, 3)])
            marks(m, 0.62 * np.array([0.7, 1.0, 1.15, 1.0]))
    return m


def stump(n):
    """What is left of a felled tree: its butt on its roots, cut in two bites with a splinter left between, and chips."""
    m = Model()
    m.whole = True
    g = rng(91 + n, 71)
    r, high, sides = (0.105, 0.088, 0.120)[n], (0.13, 0.17, 0.10)[n], 9
    root = g.uniform(size=sides)
    turn = g.uniform(0, 2 * PI)
    rings = []
    for q, (h, wide, lobes) in enumerate(((0.0, 1.55, 0.9), (0.045, 1.14, 0.3), (1.0, 1.0, 0.06))):
        ring = []
        for k in range(sides):
            a = turn + 2 * PI * k / sides
            w = r * wide * (1 + lobes * (0.55 if k % 3 == 0 else -0.18) * (0.7 + 0.6 * root[k]))
            up = h if q < 2 else high * (1 + 0.16 * np.sin(a * 1.0 + n) + g.uniform(-0.03, 0.03))
            ring.append(v(np.cos(a) * w, up, np.sin(a) * w))
        rings.append(ring)
    for low, top in zip(rings, rings[1:]):
        for k in range(sides):
            j = (k + 1) % sides
            quad = [low[k], low[j], top[j], top[k]]
            m.poly('bark', quad, uv=[(k * 0.07, p[1]) if i in (0, 3) else (k * 0.07 + 0.07, p[1]) for i, p in enumerate(quad)], out=np.mean(quad, 0) * v(1, 0, 1) + UP * 0.02)
    crown = rings[-1]
    mid = np.mean(crown, 0) + UP * 0.006
    for k in range(sides):
        a, b = crown[k], crown[(k + 1) % sides]
        m.poly('endgrain', [mid, a, b], uv=[(0.5 + 0.46 * (p - mid)[0] / r, 0.5 + 0.46 * (p - mid)[2] / r) for p in (mid, a, b)], out=UP)
    # The splinter that tore when it fell.
    a = turn + 1.1
    d, s = v(np.cos(a), 0, np.sin(a)), v(-np.sin(a), 0, np.cos(a))
    foot = mid + d * r * 0.35
    for i in range(3):
        at = foot + s * (i - 1) * r * 0.36
        tip = at + UP * g.uniform(0.045, 0.085) + d * 0.012
        p = [at - s * r * 0.20 - d * 0.014, at + s * r * 0.20 - d * 0.014, at + d * 0.018]
        for x, y in ((0, 1), (1, 2), (2, 0)):
            m.poly('timber_pale', [p[x], p[y], tip], out=(p[x] + p[y]) / 2 - at)
    for i in range(6):
        a, d = g.uniform(0, 2 * PI), r * g.uniform(1.7, 2.7)
        m.rock('timber_pale', v(np.cos(a) * d, 0.010, np.sin(a) * d), g.uniform(0.016, 0.03), 0.008, 0.012, 70 + i, 0.3, 2)
    return m


def bank(m, stuff, inner, outer, high, floor, seed, sides=17, gap=None):
    """Spoil thrown up all round a hollow: up from the ground, over a ragged crest and down to a floor. At the angle `gap` it is low,
    where people went in and out."""
    g = rng(seed, 72)
    rows = [(outer, 0.0), (outer * 0.86, 0.62), (inner * 1.12, 1.0), (inner * 0.92, 0.42), (inner * 0.78, 0.0), (0.0, 0.0)]
    wob, tall = g.uniform(0.88, 1.12, sides), g.uniform(0.65, 1.30, sides)
    pts = []
    for i, (r, h) in enumerate(rows):
        for k in range(sides):
            a = 2 * PI * k / sides
            t = tall[k]
            if gap is not None:
                off = abs((a - gap + PI) % (2 * PI) - PI)
                t *= np.clip((off - 0.25) / 0.6, 0.12, 1.0)
            q = r * wob[k] * g.uniform(0.95, 1.05)
            up = 0.0 if i == 0 else floor + h * high * t * g.uniform(0.9, 1.1)
            pts.append(v(np.cos(a) * q, up, np.sin(a) * q))
    around = 2 * PI * (inner + outer) / 2 / sides
    run = np.concatenate([[0], np.cumsum([np.hypot(b[0] - a[0], (b[1] - a[1]) * high) for a, b in zip(rows, rows[1:])])])
    for i in range(len(rows) - 1):
        for k in range(sides):
            j = (k + 1) % sides
            for tri in ((i * sides + k, i * sides + j, (i + 1) * sides + j), (i * sides + k, (i + 1) * sides + j, (i + 1) * sides + k)):
                p = [pts[q] for q in tri]
                n = np.cross(p[1] - p[0], p[2] - p[0])
                if np.linalg.norm(n) < 1e-7:
                    continue
                # The picture goes round it and up its slope; its floor has it as it lies.
                uv = [(q[0], q[2]) if i == len(rows) - 2 else ((k + (c % sides != k)) * around, run[c // sides]) for q, c in zip(p, tri)]
                m.poly(stuff(i) if callable(stuff) else stuff, p, uv=uv, out=UP)


def pit(n):
    """Ground that is worked out: 0 a quarry with the steps it was cut in, 1 a gold digging, its shaft boarded over."""
    m = Model()
    m.whole = True
    g = rng(101 + n, 72)
    if n == 0:
        bank(m, lambda i: 'soil' if i < 2 or i > 3 else 'rock', 0.40, 0.66, 0.13, 0.016, 5, gap=PI / 4)
        # The face it was cut from, in steps, round the far side.
        for row, (back, high) in enumerate(((0.43, 0.27), (0.29, 0.13))):
            for k in range(6 - row):
                a = PI * 5 / 4 + (k - (5 - row) / 2) * (0.40 + 0.10 * row)
                h = high * g.uniform(0.72, 1.12)
                m.box('rock' if (k + row) % 3 else 'fieldstone_dark', v(np.cos(a) * back, h / 2, np.sin(a) * back), (0.15, h, g.uniform(0.16, 0.21)), yaw=-a, jitter=0.018, seed=k * 7 + row, skip=('-y',))
        for i in range(12):
            a, d = g.uniform(0, 2 * PI), g.uniform(0.05, 0.60)
            q = g.uniform(0.018, 0.045)
            m.rock('rock' if i % 2 else 'rock_brown', v(np.cos(a) * d, 0.02 + (0.05 if 0.36 < d < 0.52 else 0), np.sin(a) * d), q * 1.3, q, q, 110 + i, 0.25, 2)
        hearth.bar(m, v(-0.16, 0.04, 0.26), v(0.27, 0.06, 0.02), [(np.cos(a) * 0.024, np.sin(a) * 0.024) for a in np.linspace(0, 2 * PI, 6)[:-1]], lambda t, k: 'timber_dark', 9, parts=2)
    else:
        bank(m, 'soil', 0.36, 0.64, 0.17, 0.016, 6, gap=PI / 4)
        m.poly('void', [v(-0.17, 0.022, -0.17), v(0.17, 0.022, -0.17), v(0.17, 0.022, 0.17), v(-0.17, 0.022, 0.17)], out=UP)
        six = [(np.cos(a) * 0.030, np.sin(a) * 0.030) for a in np.linspace(0, 2 * PI, 7)[:-1]]
        for s in (-1, 1):
            hearth.bar(m, v(-0.25, 0.038, s * 0.19), v(0.25, 0.040, s * 0.185), six, lambda t, k: 'logs', 11 + s, parts=2)
            hearth.bar(m, v(s * 0.19, 0.075, -0.25), v(s * 0.185, 0.078, 0.25), six, lambda t, k: 'logs', 14 + s, parts=2)
            # The two forks that held the winch.
            hearth.bar(m, v(s * 0.21, 0.0, 0.0), v(s * 0.20, 0.33, 0.01), [(p[0] * 0.8, p[1] * 0.8) for p in six], lambda t, k: 'timber_dark', 17 + s, parts=2)
        hearth.bar(m, v(-0.25, 0.32, 0.0), v(0.25, 0.30, 0.01), [(p[0] * 0.9, p[1] * 0.9) for p in six], lambda t, k: 'timber', 20, parts=3)
        for i in range(3):
            x = -0.11 + i * 0.105
            m.beam('planks_dark', v(x, 0.112, -0.22 + g.uniform(-0.03, 0.03)), v(x + 0.05, 0.112, 0.23), 0.075, 0.014)
        for i in range(8):
            a, d = g.uniform(0, 2 * PI), g.uniform(0.34, 0.60)
            q = g.uniform(0.016, 0.035)
            m.rock('rock_brown', v(np.cos(a) * d, 0.07, np.sin(a) * d), q * 1.3, q, q, 130 + i, 0.25, 2)
    return m


def fish(n):
    """A shoal at the top of the water: their backs, fins and tails stand out of it, one turning after another, and one leaps."""
    m = Model()
    m.whole = True
    g = rng(141, 71)
    # Half-breadth and height of the back along a fish, from its nose to where the tail begins.
    body = [(0.0, 0.020, 0.0), (0.22, 0.052, 0.030), (0.50, 0.068, 0.036), (0.78, 0.044, 0.022), (1.0, 0.024, 0.010)]
    for i in range(5):
        a = i * 2 * PI / 5 + g.uniform(-0.35, 0.35) + n * 0.5
        d, long = g.uniform(0.13, 0.33), g.uniform(0.19, 0.25)
        at, way = v(np.cos(a) * d, 0.0, np.sin(a) * d), v(-np.sin(a), 0, np.cos(a))
        side = v(-way[2], 0, way[0])
        leaps = i == n
        rows = []
        for t, up, wide in body:
            mid = at + way * long * (0.5 - t) + side * np.sin(n * PI / 2 + i + t * 3.0) * 0.020 * t
            mid = mid + UP * (0.10 * np.sin(PI * min(t + 0.15, 1.0)) if leaps else 0.0)
            low = mid[1] - up * 0.8 if leaps else 0.014
            rows.append([v(mid[0], low, mid[2]) - side * wide, mid + UP * up, v(mid[0], low, mid[2]) + side * wide])
        for one, two in zip(rows, rows[1:]):
            for k, out in ((0, -side), (1, side)):
                m.poly('scales', [one[k], one[k + 1], two[k + 1], two[k]], out=UP * 0.6 + out)
            if leaps:
                m.poly('linen', [one[0], one[2], two[2], two[0]], out=-UP)
        # The fin along its back, and the tail.
        top, end = rows[2][1], rows[-1][1]
        for s in (-1, 1):
            m.poly('scales', [rows[1][1], rows[3][1], top - way * 0.02 + UP * 0.038], out=side * s)
            m.poly('scales', [end - UP * 0.010, end - way * 0.062 + UP * 0.046, end - way * 0.040, end - way * 0.060 - UP * (0.030 if leaps else 0.008)], out=side * s)
    return m
