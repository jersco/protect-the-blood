"""The fire before the hall as something solid: a ring of blackened stones with charred, split logs in it, and the trunks
people sit on round it. The flames are the game's own; here is only what one could touch.

One unit is a tile, 2.63 metres; a person is 0.646 of it."""
import numpy as np

from mesh import Model, rng, unit, v, UP

PI = np.pi
# How far from the middle the stones lie, in tiles: a ring 1.6 metres across.
RING = 0.262
# How high a trunk is where one sits on it: `SEAT` in scene/doing.blood goes with it.
SEAT = 0.112


def _frame(d):
    x = unit(np.cross(d, UP if abs(d[1]) < 0.95 else v(1, 0, 0)))
    return x, np.cross(x, d)


def bar(m, a, b, shape, stuff_of, seed, parts=5, rough=0.10, ends='endgrain', thin=(1.0, 1.0), sag=0.0, smooth=False):
    """A piece of wood from `a` to `b` whose outline is `shape`, points about its middle, each length of it a little other
    than the last. `stuff_of(t, k)` names the stuff of side `k` at `t`, 0 to 1 of its length."""
    g = rng(seed, 61)
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    d = unit(b - a)
    long = np.linalg.norm(b - a)
    x, y = _frame(d)
    n = len(shape)
    rings = []
    for i in range(parts + 1):
        t = i / parts
        size = thin[0] + (thin[1] - thin[0]) * t
        mid = a + (b - a) * t - UP * sag * np.sin(PI * t) + (x * g.uniform(-1, 1) + y * g.uniform(-1, 1)) * 0.006
        rings.append([mid + (x * p[0] + y * p[1]) * size * g.uniform(1 - rough, 1 + rough) for p in shape])
    girth = np.concatenate([[0], np.cumsum([np.linalg.norm(np.subtract(shape[(k + 1) % n], shape[k])) for k in range(n)])])
    start = g.uniform(0, 1)
    for i in range(parts):
        for k in range(n):
            j = (k + 1) % n
            quad = [rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]]
            uv = [(girth[k], start + long * i / parts), (girth[k + 1], start + long * i / parts),
                  (girth[k + 1], start + long * (i + 1) / parts), (girth[k], start + long * (i + 1) / parts)]
            mid = np.mean(quad, 0)
            core = a + d * np.dot(mid - a, d) - UP * sag * np.sin(PI * (i + 0.5) / parts)
            stuff = stuff_of((i + 0.5) / parts, k)
            if stuff.startswith('timber'):
                # Its grain lies across the picture, that of bark up it.
                uv = [(q[1], q[0]) for q in uv]
            if smooth:
                nrm = np.array([unit(p - (a + d * np.dot(p - a, d) - UP * sag * np.sin(PI * (i + (h >= 2)) / parts))) for h, p in enumerate(quad)])
                m.add(stuff, np.array(quad), nrm, np.array(uv), [(0, 1, 2), (0, 2, 3)])
            else:
                m.poly(stuff, quad, uv=uv, out=mid - core)
    for ring, out in ((rings[0], -d), (rings[-1], d)):
        size = max(np.linalg.norm(np.asarray(p) - np.mean(ring, 0)) for p in ring)
        where = [(0.5 + 0.48 * np.dot(p - np.mean(ring, 0), x) / size, 0.5 + 0.48 * np.dot(p - np.mean(ring, 0), y) / size) for p in ring]
        m.poly(ends, ring, uv=where, out=out)


def split(r, wide=1.0):
    """The outline of a log that was split: two flat faces that meet at its heart, and bark round the back of it."""
    back = [(np.cos(a) * r * wide, np.sin(a) * r) for a in np.linspace(-0.25, PI + 0.25, 5)]
    return back + [(0.0, -0.55 * r)]


def brand(m, a, b, r, seed, burns=0.5, reach=0.5, turn=0.0):
    """A split log in the fire: bark and grey wood at its cold end, charred toward `burns` of its length, and there cracked
    open and glowing underneath."""
    g = rng(seed, 62)
    shape = split(r)
    c, s = np.cos(turn), np.sin(turn)
    shape = [(p[0] * c - p[1] * s, p[0] * s + p[1] * c) for p in shape]
    glow = g.uniform(size=(9, len(shape)))
    _, up = _frame(unit(np.asarray(b, np.float64) - np.asarray(a, np.float64)))

    def stuff(t, k):
        off = abs(t - burns) / reach
        under = shape[k][1] + shape[(k + 1) % len(shape)][1] < 0.3 * r
        if off < 0.42 and (under or glow[int(t * 8.99), k] < 0.34):
            return 'ember'
        if off < 0.92:
            return 'char'
        return 'logs' if k < 4 else 'timber_dark'
    cold = abs(1 - burns) / reach > 0.92
    bar(m, a, b, shape, stuff, seed, parts=6, ends='char' if not cold else 'timber', thin=(0.92, 1.0))


def mound(m, stuff, r, high, seed, sides=13, rings=3, lift=0.0, uneven=0.16):
    """A low heap on the ground, highest in its middle."""
    g = rng(seed, 63)
    p, n = [v(0, lift + high, 0)], [UP]
    for i in range(1, rings + 1):
        t = i / rings
        for j in range(sides):
            a = 2 * PI * (j + 0.5 * (i % 2)) / sides
            q = r * t * g.uniform(1 - uneven, 1 + uneven)
            up = lift + high * (1 - t * t) * g.uniform(0.7, 1.3) if i < rings else 0.0
            p.append(v(np.cos(a) * q, up, np.sin(a) * q))
            n.append(unit(UP + v(np.cos(a), 0, np.sin(a)) * (0.15 + 0.5 * t)))
    tri = [(0, 1 + (j + 1) % sides, 1 + j) for j in range(sides)]
    for i in range(1, rings):
        for j in range(sides):
            k = j + (1 if i % 2 else 0)
            one, two = 1 + (i - 1) * sides + j, 1 + (i - 1) * sides + (j + 1) % sides
            low, next_ = 1 + i * sides + k % sides, 1 + i * sides + (k + 1) % sides
            tri += [(one, two, low), (two, next_, low)] if i % 2 else [(one, two, next_), (one, next_, low)]
    p = np.array(p)
    m.add(stuff, p, np.array(n), p[:, [0, 2]] * 1.0 + 0.37, tri)


def stone(m, at, size, yaw, seed):
    """A field stone of the ring, black with soot toward the fire and on its crown."""
    one = Model()
    one.rock('rock', v(0, 0, 0), *size, seed, 0.17, 3)
    c, s = np.cos(yaw), np.sin(yaw)
    inward = unit(-v(at[0], 0, at[2]))
    for _, verts, tri in one.meshes():
        for t in tri:
            q = verts[t].astype(np.float64)
            p = [v(a[0] * c + a[2] * s, a[1], a[2] * c - a[0] * s) for a in q[:, :3]]
            face = unit(np.cross(p[1] - p[0], p[2] - p[0]))
            face = -face if np.dot(face, np.mean(p, 0)) < 0 else face
            if face[1] < -0.75:
                continue
            sooty = np.dot(face, inward) + 0.35 * face[1] + 0.25 * np.sin(seed * 3.1 + face[0] * 7)
            m.poly('rock_black' if sooty > -0.10 else 'rock_brown' if seed % 3 == 0 else 'rock', [a + at for a in p], out=face)


def hearth():
    m = Model()
    m.whole = True
    g = rng(71)
    mound(m, 'ash', 0.275, 0.030, 3)
    # What has raked out of it lies about the stones.
    for i in range(9):
        a, d = g.uniform(0, 2 * PI), g.uniform(0.36, 0.47)
        m.rock('char' if i % 3 else 'ash', v(np.cos(a) * d, 0.004, np.sin(a) * d), g.uniform(0.012, 0.026), 0.012, g.uniform(0.010, 0.018), 500 + i, 0.3, 2)
    many = 13
    for i in range(many):
        wide = g.uniform(0.80, 1.22)
        a = 2 * PI * i / many + g.uniform(-0.06, 0.06)
        far = RING + 0.046 + g.uniform(-0.012, 0.016)
        size = (0.052 * g.uniform(0.85, 1.2), 0.064 * g.uniform(0.70, 1.30), 0.072 * wide)
        stone(m, v(np.cos(a) * far, size[1] * 0.42, np.sin(a) * far), size, -a, 20 + i)
    # The bed of embers, and coals in it.
    mound(m, 'ember', 0.175, 0.034, 5, sides=11, rings=2, lift=0.012, uneven=0.2)
    for i in range(13):
        a, d = g.uniform(0, 2 * PI), 0.21 * np.sqrt(g.uniform(0.05, 1))
        r = g.uniform(0.014, 0.028)
        m.rock('ember' if i % 3 else 'char', v(np.cos(a) * d, 0.040, np.sin(a) * d), r * 1.3, r * 0.9, r, 40 + i, 0.25, 2)
    # Two lie on the coals, two across them, and three lean together over the middle.
    brand(m, v(-0.215, 0.066, -0.095), v(0.200, 0.060, -0.060), 0.046, 1, 0.52, 0.50)
    brand(m, v(-0.170, 0.062, 0.090), v(0.225, 0.070, 0.075), 0.050, 2, 0.45, 0.46, 0.4)
    brand(m, v(-0.085, 0.126, -0.215), v(-0.050, 0.132, 0.225), 0.043, 3, 0.50, 0.46, -0.3)
    brand(m, v(0.085, 0.140, -0.185), v(0.110, 0.122, 0.235), 0.040, 4, 0.42, 0.48, 0.2)
    brand(m, v(0.255, 0.058, 0.195), v(-0.045, 0.285, -0.030), 0.036, 5, 0.66, 0.50, 0.5)
    brand(m, v(-0.265, 0.055, 0.150), v(0.030, 0.300, -0.010), 0.034, 6, 0.70, 0.52, -0.6)
    brand(m, v(0.020, 0.052, -0.300), v(0.000, 0.275, 0.045), 0.038, 7, 0.68, 0.50, 0.1)
    return m


def bench(n):
    """A trunk to sit on, 2.4 metres long, lying along x: hewn flat above, propped so that it does not roll."""
    m = Model()
    m.whole = True
    g = rng(81 + n)
    r = (0.070, 0.064)[n % 2]
    half = (0.46, 0.43)[n % 2]
    turns = np.linspace(0, 2 * PI, 10)[:-1] + PI / 2 + PI / 9
    top = r * 0.74
    # Its upper side is where the axe went along it.
    shape = [(np.cos(a) * r, min(np.sin(a) * r, top)) for a in turns]
    flat = lambda k: shape[k][1] > top - 1e-6 and shape[(k + 1) % len(shape)][1] > top - 1e-6
    bar(m, v(-half, SEAT - top, 0.010), v(half, SEAT - top - 0.004, -0.008), shape, lambda t, k: 'timber' if flat(k) else 'logs', 81 + n, parts=6, rough=0.07, thin=(1.06, 0.92))
    # The stubs of boughs that were lopped.
    for i in range(3):
        x = g.uniform(-0.8, 0.8) * half
        side = 1 if i % 2 else -1
        root = v(x, SEAT - top + 0.010, side * r * 0.8)
        hexa = [(np.cos(a) * 0.016, np.sin(a) * 0.016) for a in np.linspace(0, 2 * PI, 6)[:-1]]
        bar(m, root, root + v(g.uniform(-0.03, 0.03), 0.018, side * g.uniform(0.030, 0.050)), hexa, lambda t, k: 'logs', 90 + i, parts=1, thin=(1.2, 0.8))
    # Stones that hold it.
    for x, side in ((-0.6, 1), (-0.55, -1), (0.62, 1), (0.58, -1)):
        q = g.uniform(0.024, 0.036)
        m.rock('rock_brown' if side > 0 else 'rock', v(x * half, q * 0.4, side * (r + q * 0.35)), q * 1.2, q, q, 95 + int(x * 10) + side, 0.22, 2)
    return m
