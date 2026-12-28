"""Trees and bushes as shapes: limbs, dark hearts of leaves, and leaves laid over them like scales, their tips standing
out. Nothing is cut out of a picture, so they are whole from every side and cost few pixels.

Leaves carry a mark (1 to 255): how bright each is, which the shader reads, together with the colour the land gives the
tree. Each is made four times, for how near it is seen (`LEVELS`)."""
import numpy as np

from mesh import Model, rng, unit, v, UP

PI = np.pi
LEAF = 'core_leaf'
# From how near it is seen: how large a spray of leaves is, how much of a lump they cover (none: only its heart is seen), the sides
# and rings of a heart, the sides of a trunk, and whether boughs and roots are there.
LEVELS = [dict(leaf=1.0, cover=1.0, heart=(7, 4), trunk=6, boughs=True), dict(leaf=1.45, cover=0.80, heart=(6, 3), trunk=5, boughs=False),
          dict(leaf=1.9, cover=0.42, heart=(6, 3), trunk=4, boughs=False), dict(leaf=0.0, cover=0.0, heart=(5, 2), trunk=3, boughs=False)]


def limb(m, pts, radii, sides=5, mat='bark'):
    """A trunk or bough through `pts`, open at both ends."""
    pts = [np.asarray(p, np.float64) for p in pts]
    grid, x, along = [], None, 0.0
    a = np.linspace(0, 2 * PI, sides + 1)
    for i, p in enumerate(pts):
        d = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
        x = unit(np.cross(d, v(0, 0, 1) if abs(d[2]) < 0.9 else v(1, 0, 0))) if x is None else unit(x - d * np.dot(x, d))
        if i:
            along += np.linalg.norm(p - pts[i - 1])
        n = np.outer(np.cos(a), x) + np.outer(np.sin(a), np.cross(x, d))
        grid.append(np.hstack([p + n * radii[i], n, np.linspace(0, 0.35, sides + 1)[:, None], np.full((sides + 1, 1), along)]))
    g = np.concatenate(grid)
    w = sides + 1
    tri = [t for i in range(len(pts) - 1) for j in range(sides) for t in ((i * w + j, i * w + j + 1, (i + 1) * w + j + 1), (i * w + j, (i + 1) * w + j + 1, (i + 1) * w + j))]
    m.add(mat, g[:, :3], g[:, 3:6], g[:, 6:8], tri)


def laid(p):
    """Where in the stuff of leaves a corner lies."""
    return np.stack([p[:, 0] + p[:, 1] * 0.5, p[:, 2] + p[:, 1] * 0.5], 1)


def marks(m, bright):
    """How bright each of the corners is that were added last."""
    m.tags[LEAF][-1] = (np.clip(np.asarray(bright, np.float64), 0.02, 1.0) * 255).astype(np.uint8)


def heart(m, c, r, seed, sides, rings, bright):
    """What is seen between the leaves."""
    g = rng(seed, 51)
    turn = g.uniform(0, 2 * PI)
    p = [v(0, 1, 0)]
    for i in range(1, rings):
        q = PI * i / rings
        for j in range(sides):
            a, s = turn + (j + 0.5 * (i % 2)) * 2 * PI / sides, g.uniform(0.86, 1.12)
            p.append(v(np.cos(a) * np.sin(q) * s, np.cos(q), np.sin(a) * np.sin(q) * s))
    p.append(v(0, -1, 0))
    p, last = np.array(p), len(p) - 1
    ring = lambda i, j: 1 + (i - 1) * sides + j % sides
    tri = [(0, ring(1, j), ring(1, j + 1)) for j in range(sides)] + [(last, ring(rings - 1, j + 1), ring(rings - 1, j)) for j in range(sides)]
    for i in range(1, rings - 1):
        for j in range(sides):
            k = j + (i % 2)
            tri += [(ring(i, j), ring(i + 1, k), ring(i, j + 1)), (ring(i, j + 1), ring(i + 1, k), ring(i + 1, k + 1))] if i % 2 == 0 else \
                [(ring(i, j), ring(i + 1, j), ring(i + 1, j + 1)), (ring(i, j), ring(i + 1, j + 1), ring(i, j + 1))]
    w = np.asarray(c, np.float64) + p * r
    n = p / np.linalg.norm(p, axis=1)[:, None]
    m.add(LEAF, w, n, laid(w), tri)
    marks(m, bright * (0.75 + 0.35 * n[:, 1]) * g.uniform(0.85, 1.15, len(p)))


def scale(m, root, tip, side, wide, n, bright, lobes, g):
    """One spray of leaves, darker at its root and its leaves toward its tip: with three `lobes` near by, else a kite."""
    d = tip - root
    at = lambda along, over: root + d * along + side * wide * over
    if lobes:
        w = g.uniform(0.85, 1.15, 4)
        spots = [(0, 0), (0.62 * w[0], -0.56), (0.60, -0.17), (1.0, 0.04 * w[1]), (0.66, 0.19), (0.54 * w[2], 0.58)]
        tri, shine = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)], [0.62, 1.02, 0.84, 1.14, 0.86, 1.02]
    else:
        spots, tri, shine = [(0, 0), (0.5, -0.5), (1, 0), (0.5, 0.5)], [(0, 1, 2), (0, 2, 3)], [0.68, 0.98, 1.10, 0.98]
    pts = np.array([at(*q) for q in spots])
    long = np.linalg.norm(d)
    lay = np.array([(o * wide, a * long) for a, o in spots]) + g.uniform(0, 0.5, 2)
    m.add(LEAF, pts, np.array([unit(n + side * o * 0.35 + d / long * 0.18 * a) for a, o in spots]), lay, tri)
    marks(m, bright * np.array(shine))


def lump(m, c, r, seed, level=0, leaf=0.17, cover=1.0, bright=0.62, middle=None):
    """A round mass of leaves about `c`, as wide and high as `r` says. It is shaded as part of what is round about `middle`."""
    g = rng(seed, 52)
    c, r = np.asarray(c, np.float64), np.asarray(r, np.float64)
    how = LEVELS[level]
    if how['cover'] == 0.0:
        heart(m, c, r * 1.08, seed, *how['heart'], bright * 0.80)
        return
    heart(m, c, r * (0.86 + 0.05 * level), seed, *how['heart'], bright * (0.55 + 0.10 * level))
    leaf, cover = leaf * how['leaf'], cover * how['cover']
    mean = (r[0] * r[1] * r[2]) ** (1 / 3)
    n = max(int(4 * PI * mean * mean * 0.86 / (leaf * leaf * 0.40) * cover), 5)
    golden = PI * (3 - 5 ** 0.5)
    for i in range(n):
        y = 1.0 - (i + 0.5) / n * 1.62
        a = i * golden + g.uniform(-0.25, 0.25)
        d = v(np.cos(a) * np.sqrt(max(1 - y * y, 0)), y, np.sin(a) * np.sqrt(max(1 - y * y, 0)))
        out = unit(d / r)
        # Leaves hang: from their root down the mass, a little aside, their tips off it.
        down = unit(-UP + out * out[1] + unit(np.cross(UP, d) + v(1e-6, 0, 0)) * g.uniform(-1.2, 1.2))
        if abs(out[1]) > 0.80:
            q = g.uniform(0, 2 * PI)
            down = unit(v(np.cos(q), 0, np.sin(q)) - out * np.dot(v(np.cos(q), 0, np.sin(q)), out))
        s = leaf * g.uniform(0.8, 1.25)
        at = c + d * r * g.uniform(0.90, 1.0)
        root, tip = at - down * s * 0.5 - out * s * 0.10, at + down * s * 0.62 + out * s * g.uniform(0.10, 0.30)
        side = unit(np.cross(out, down))
        whole = out if middle is None else unit(out * 0.65 + unit(at - middle) * 0.55)
        scale(m, root, tip, side, s * (0.94 if level == 0 else 0.72), unit(whole + g.uniform(-0.09, 0.09, 3)),
              bright * g.uniform(0.86, 1.12) * (0.84 + 0.24 * d[1]), level == 0, g)


def crown(m, heads, seed, level, leaf, bright=0.62, cover=1.0):
    middle = np.mean([p for p, _, _ in heads], axis=0) - v(0, 0.12, 0)
    for k, (p, rx, ry) in enumerate(heads):
        lump(m, p, (rx, ry, rx), seed * 13 + k, level, leaf, cover, bright, middle)


def roots(m, r, g, sides=3):
    for i in range(4):
        a = i * PI / 2 + g.uniform(-0.5, 0.5)
        d = v(np.cos(a), 0, np.sin(a))
        limb(m, [d * r * 0.4 + v(0, r * 1.5, 0), d * r * 1.7 + v(0, r * 0.35, 0), d * r * 2.9 - v(0, 0.02, 0)], [r * 0.55, r * 0.42, r * 0.10], sides)


def broadleaf(seed, tall=1.0, wide=1.0, level=0, old=False):
    """A round crown on a crooked trunk. An `old` one is broad, and holds dead boughs out of its leaves."""
    m = Model()
    g = rng(seed, 42)
    how = LEVELS[level]
    h = 0.62 * tall
    lean = v(g.uniform(-0.07, 0.07), 0, g.uniform(-0.07, 0.07))
    top = v(0, h, 0) + lean
    r0 = 0.105 if old else 0.082
    bend = v(g.uniform(-0.05, 0.05), h * 0.5, g.uniform(-0.05, 0.05))
    if level < 2:
        limb(m, [v(0, -0.03, 0), v(0, 0.10, 0), bend, top], [r0 * 1.35, r0, r0 * 0.78, r0 * 0.5], how['trunk'])
    else:
        limb(m, [v(0, -0.03, 0), top], [r0 * 1.25, r0 * 0.6], how['trunk'])
    more = rng(seed, 43)
    if how['boughs']:
        roots(m, r0, more)
    heads = [(top + v(0, 0.36 * tall, 0), 0.34 * wide, 0.31 * tall)]
    n = 5 if old else 4
    for i in range(n):
        a = i * 2 * PI / n + g.uniform(-0.35, 0.35)
        r = g.uniform(0.27, 0.36) * wide
        p = top + v(np.cos(a) * r, g.uniform(0.02, 0.30) * tall, np.sin(a) * r)
        if how['boughs']:
            limb(m, [top * more.uniform(0.6, 0.9), p], [0.032, 0.012], 3)
        heads.append((p, g.uniform(0.21, 0.27) * wide, g.uniform(0.17, 0.22) * tall))
    heads.append((top + v(g.uniform(-0.08, 0.08), 0.62 * tall, g.uniform(-0.08, 0.08)), 0.21 * wide, 0.19 * tall))
    crown(m, heads, seed, level, 0.175)
    if old and level < 2:
        for i in range(4):
            a = i * PI / 2 + 0.7 + g.uniform(-0.4, 0.4)
            d = v(np.cos(a), 0, np.sin(a))
            a0 = top * g.uniform(0.62, 0.9)
            mid = a0 + d * 0.34 + v(0, 0.06, 0)
            end = a0 + d * g.uniform(0.60, 0.74) + v(0, g.uniform(0.10, 0.30), 0)
            limb(m, [a0, mid, end], [0.036, 0.024, 0.004], 3)
            if how['boughs']:
                limb(m, [mid, mid + d * 0.12 + v(-d[2] * 0.14, 0.13, d[0] * 0.14)], [0.018, 0.003], 3)
    return m


def skirt(m, y, r, peak, drop, count, bright, g, jag=0.0):
    """A whorl of boughs in one piece: a cone whose hem goes in and out."""
    turn = g.uniform(0, 2 * PI)
    hem = count * 2 if jag else count
    p, n = [v(0, peak, 0)], [v(0, 1, 0)]
    for k in range(hem):
        a = turn + k * 2 * PI / hem
        out = v(np.cos(a), 0, np.sin(a))
        s = 1.0 if not jag or k % 2 == 0 else 1.0 - jag
        p.append(out * r * s * g.uniform(0.93, 1.07) + v(0, y - drop * (1.0 if s == 1.0 else 0.35), 0))
        n.append(unit(out + UP * 0.6))
    p = np.array(p)
    m.add(LEAF, p, np.array(n), laid(p), [(0, 1 + (k + 1) % hem, 1 + k) for k in range(hem)])
    marks(m, bright * np.concatenate([[0.7], g.uniform(0.85, 1.15, hem)]))


def fir(seed, tall=1.0, level=0, ragged=0.0):
    """Whorls of drooping boughs round a straight stem."""
    m = Model()
    g = rng(seed, 43)
    how = LEVELS[level]
    height = 1.50 * tall
    limb(m, [v(0, -0.03, 0), v(0, height * (0.9 if level < 2 else 0.4), 0)], [0.068, 0.012 if level < 2 else 0.04], how['trunk'] - 1 if level < 2 else 3)
    if how['boughs']:
        roots(m, 0.055, g)
    layers = [int(7 * tall) + 2, int(5 * tall) + 2, 5, 3][level]
    for i in range(layers):
        t = i / (layers - 1)
        y = 0.27 + t * (height - (0.42 if level < 3 else 0.60))
        r = 0.43 * (1 - t * 0.84) * (g.uniform(0.92, 1.08) if level < 2 else 1.0)
        drop = 0.13 * (1 - t) + 0.07
        if level >= 2:
            skirt(m, y, r * 1.02, y + (height - 0.3) / layers * 1.3 + 0.05, drop, 6, 0.40, g, 0.30 if level == 2 else 0.0)
            continue
        skirt(m, y, r * 0.66, y + 0.20, drop * 0.4, 6, 0.20, g)
        count = (8 if t < 0.35 else 6 if t < 0.75 else 5) - level
        turn = g.uniform(0, 2 * PI)
        for row, (reach, up, wide) in enumerate(((1.0, 0.0, 0.62), (0.66, 0.055, 0.5))[:2 - level]):
            for k in range(count):
                if ragged and g.uniform() < ragged:
                    continue
                a = turn + (k + 0.5 * row) * 2 * PI / count + g.uniform(-0.14, 0.14)
                out, side = v(np.cos(a), 0, np.sin(a)), v(-np.sin(a), 0, np.cos(a))
                rr = r * reach * g.uniform(0.86, 1.14)
                root, tip = out * 0.01 + v(0, y + 0.10 + up, 0), out * rr + v(0, y - drop * g.uniform(0.7, 1.2) + up, 0)
                ridge = root * 0.42 + tip * 0.58 + v(0, 0.05 * (1 - t) + 0.014, 0)
                w = 2 * PI * rr / count * wide * 1.35
                n = unit(out * 0.75 + UP)
                l, q = ridge - side * w / 2 - v(0, 0.055, 0), ridge + side * w / 2 - v(0, 0.055, 0)
                bright = 0.44 * g.uniform(0.84, 1.16) * (0.85 + 0.3 * t)
                # Folded along its middle: the ridge runs from root to tip.
                pts = np.array([root + (ridge - (root * 0.42 + tip * 0.58)), q, tip, l])
                m.add(LEAF, pts, np.array([n, unit(n + side * 0.7), unit(n + out * 0.2), unit(n - side * 0.7)]), np.array([(0, 0), (w / 2, rr * 0.6), (0, rr), (-w / 2, rr * 0.6)]) + g.uniform(0, 0.5, 2), [(0, 1, 2), (0, 2, 3)])
                marks(m, bright * np.array([0.60, 0.95, 1.30, 0.95]))
    return m


def birch(seed, tall=1.0, level=0):
    m = Model()
    g = rng(seed, 44)
    how = LEVELS[level]
    top = v(g.uniform(-0.09, 0.09), 1.12 * tall, g.uniform(-0.09, 0.09))
    if level < 2:
        limb(m, [v(0, -0.03, 0), top * 0.3 + v(0.02, 0, -0.02), top * 0.65, top], [0.052, 0.040, 0.028, 0.010], how['trunk'] - 1, 'rock')
    else:
        limb(m, [v(0, -0.03, 0), top * 0.8], [0.052, 0.024], how['trunk'], 'rock')
    heads = []
    for i in range(5):
        t = i / 4
        a = i * 2.4 + g.uniform(-0.3, 0.3)
        r = 0.20 * (1 - 0.5 * abs(t - 0.4))
        p = v(np.cos(a) * r, 0.62 * tall + t * 0.66 * tall, np.sin(a) * r) + top * t * 0.3 * v(1, 0, 1)
        if how['boughs']:
            limb(m, [top * (0.42 + t * 0.4), p], [0.014, 0.004], 3, 'rock')
        heads.append((p, 0.165, 0.17))
    heads.append((top + v(0, 0.12, 0), 0.13, 0.19))
    crown(m, heads, seed, level, 0.145, 0.80, 0.9)
    return m


def poplar(seed, level=0):
    m = Model()
    g = rng(seed, 45)
    how = LEVELS[level]
    limb(m, [v(0, -0.03, 0), v(0, 0.5, 0)], [0.07, 0.04], how['trunk'] - (level < 2))
    if how['boughs']:
        roots(m, 0.058, rng(seed, 46))
    heads = []
    for i in range(4):
        t = i / 3
        heads.append((v(g.uniform(-0.03, 0.03), 0.45 + t * 1.04, g.uniform(-0.03, 0.03)), 0.235 * np.sin(PI * (0.22 + 0.62 * t)), 0.265))
    crown(m, heads, seed, level, 0.165, 0.56)
    return m


def bush(seed, r=0.17, level=0, berries=False):
    m = Model()
    g = rng(seed, 47)
    for i in range(4 if berries else 3):
        a = i * 2.2 + g.uniform(-0.4, 0.4)
        p = v(np.cos(a) * r * 0.75, r * g.uniform(0.40, 0.70), np.sin(a) * r * 0.75)
        q = r * g.uniform(0.66, 0.9)
        lump(m, p, (q, q * 0.80, q), seed * 23 + i, level, 0.115, 1.0, 0.60)
        if berries and level < 2:
            for k in range(7):
                d = unit(v(g.uniform(-1, 1), g.uniform(-0.1, 1.0), g.uniform(-1, 1)))
                m.ball('berry', p + d * v(q, q * 0.8, q) * 1.03, 0.026, sides=4 - level // 2, rings=3)
    return m


# Every tree the land can show, in the order of the sheet.
KINDS = [lambda n: broadleaf(11, level=n), lambda n: fir(12, level=n), lambda n: birch(13, level=n),
         lambda n: broadleaf(14, 1.14, 0.94, n), lambda n: fir(15, 1.2, n), lambda n: poplar(16, n),
         lambda n: broadleaf(17, 0.86, 1.14, n, True), lambda n: fir(18, 0.85, n, 0.16), lambda n: broadleaf(19, 0.9, 1.06, n),
         lambda n: birch(20, 0.84, n)]


def tree(n, level=0):
    return KINDS[n % len(KINDS)](level)
