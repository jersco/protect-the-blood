"""The gloom: twelve sombre, weathered things that stand in the land and about the towns: a gibbet oak, stocks, a
roadside shrine of a hooded saint, a charnel wall, a cairn of candles, a corpse lantern on a hook, leaning headstones, a
charm tree, a plague mound, a spiked barricade, the broken end of a chapel and a heap of bones with a horned skull.
Only drawn as live shapes; every one is built about the middle of its tile, its foot on the ground."""
import numpy as np

import props as R
from mesh import Model, rng, unit, v, UP

PI = np.pi
MANY = 12


def _place(m, q, at=(0, 0, 0), yaw=0.0, tilt=(0.0, 0.0)):
    """Adds `q` to `m`, turned about the upright by `yaw`, tipped about x and z by `tilt`, and moved to `at`."""
    y, x, z = yaw, tilt[0], tilt[1]
    Ry = np.array([[np.cos(y), 0, np.sin(y)], [0, 1, 0], [-np.sin(y), 0, np.cos(y)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(x), -np.sin(x)], [0, np.sin(x), np.cos(x)]])
    Rz = np.array([[np.cos(z), -np.sin(z), 0], [np.sin(z), np.cos(z), 0], [0, 0, 1]])
    r = Rz @ Rx @ Ry
    at = np.asarray(at, np.float64)
    for mat, (verts, tris, _) in q.parts.items():
        base = 0
        for vs, ts in zip(verts, tris):
            m.add(mat, vs[:, :3] @ r.T + at, vs[:, 3:6] @ r.T, vs[:, 6:8], ts - base)
            base += len(vs)


def _limb(m, mat, pts, radii, sides=5, cap=True, wobble=0.10, seed=0):
    """A bent limb, post or root: flat rings of `sides` along `pts`, tapering by `radii`, a little out of true."""
    g = rng(seed, 71)
    pts = [np.asarray(p, np.float64) for p in pts]
    rings = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        d = unit(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)])
        side = unit(np.cross(d, v(1, 0, 0))) if abs(d[1]) > 0.9 else unit(np.cross(d, UP))
        other = unit(np.cross(d, side))
        turn = 0.35 + (i % 2) * PI / sides
        ring = []
        for k in range(sides):
            a = 2 * PI * k / sides + turn
            f = 1 + g.uniform(-wobble, wobble)
            ring.append(p + (side * np.cos(a) + other * np.sin(a)) * r * f)
        rings.append(ring)
    for i in range(len(pts) - 1):
        mid = (pts[i] + pts[i + 1]) / 2
        for k in range(sides):
            j = (k + 1) % sides
            a, b, c, d = rings[i][k], rings[i][j], rings[i + 1][j], rings[i + 1][k]
            m.poly(mat, [a, b, c, d], out=(a + b + c + d) / 4 - mid)
    if cap:
        d = unit(pts[-1] - pts[-2])
        last = rings[-1]
        tip = pts[-1] + d * radii[-1] * 0.7
        for k in range(sides):
            m.poly(mat, [last[k], last[(k + 1) % sides], tip], out=d)


def _patch(m, mat, at, right, up, w, h, out=None):
    """A flat rectangle at `at`, `w` along `right` and `h` along `up`, facing `out`."""
    at, right, up = np.asarray(at, np.float64), unit(np.asarray(right, np.float64)), unit(np.asarray(up, np.float64))
    pts = [at - right * w / 2 - up * h / 2, at + right * w / 2 - up * h / 2,
           at + right * w / 2 + up * h / 2, at - right * w / 2 + up * h / 2]
    m.poly(mat, pts, out=out if out is not None else np.cross(right, up))


def _prism(m, mat, pts, z0, z1, center=None, jitter=0.0, seed=0):
    """A plate of stone or timber: the (x, y) outline `pts`, counter-clockwise, from `z0` to `z1`."""
    g = rng(seed, 76)
    pts = [(x + g.uniform(-jitter, jitter), y + (g.uniform(-jitter, jitter) if y > 0.02 else 0.0)) for x, y in pts]
    c = center or (sum(x for x, _ in pts) / len(pts), sum(y for _, y in pts) / len(pts))
    n = len(pts)
    for z, way in ((z1, 1.0), (z0, -1.0)):
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]
            m.poly(mat, [v(c[0], c[1], z), v(a[0], a[1], z), v(b[0], b[1], z)], out=v(0, 0, way))
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        m.poly(mat, [v(a[0], a[1], z0), v(b[0], b[1], z0), v(b[0], b[1], z1), v(a[0], a[1], z1)],
               out=unit(v(b[1] - a[1], a[0] - b[0], 0)))


def _skull(m, at, r, yaw=0.0, mat='rock_pale', tears=False):
    """A small skull facing +z turned by `yaw`: a low brow, a jaw, and dark sockets; `tears` adds two pale runs."""
    at = np.asarray(at, np.float64)
    f, rt = v(np.sin(yaw), 0, np.cos(yaw)), v(np.cos(yaw), 0, -np.sin(yaw))
    m.ball(mat, at, r, r * 0.95, r * 0.92, sides=5, rings=3, yaw=yaw)
    m.box(mat, at + f * (r * 0.38) - UP * (r * 0.72), (r * 0.92, r * 0.52, r * 0.74), yaw=yaw)
    for s in (-1, 1):
        p = at + f * (r * 0.90) + rt * (s * r * 0.36) + UP * (r * 0.08)
        _patch(m, 'void', p, rt, UP, r * 0.36, r * 0.42)
        if tears:
            _limb(m, 'linen', [p - UP * (r * 0.2), p - UP * (r * 1.25) + f * (r * 0.05) - rt * (s * r * 0.1)],
                  [r * 0.1, r * 0.04], sides=4, cap=False, wobble=0.0)
    _patch(m, 'void', at + f * (r * 0.96) - UP * (r * 0.22), rt, UP, r * 0.2, r * 0.26)


def _rag(m, mat, top, face, wide, drop, seed=0, n=3, sway=0.025):
    """A torn strip of cloth hanging from `top`, `wide` across and `drop` down, both sides, ragged at its foot."""
    g = rng(seed, 72)
    top = np.asarray(top, np.float64)
    nrm = unit(np.asarray(face, np.float64))
    across = unit(np.cross(UP, nrm))
    rows = []
    for i in range(n + 1):
        t = i / n
        c = top - UP * (drop * t) + nrm * (np.sin(t * 3.2 + seed) * sway * t) + across * (g.uniform(-0.012, 0.012) * t)
        if i == n:
            a = c - across * (wide * 0.72) - UP * (g.uniform(-0.01, 0.06) * drop)
            b = c + across * (wide * 0.80) + UP * (g.uniform(0.0, 0.07) * drop)
        else:
            half = wide * (1.0 - 0.28 * t * t) / 2
            a, b = c - across * half, c + across * half
        rows.append((a, b))
    for i in range(n):
        a, b = rows[i]
        c, d = rows[i + 1]
        for out in (nrm, -nrm):
            m.poly(mat, [a, b, c, d], out=out)


def _candle(m, at, r, h, lit=False, seed=0, mat='linen', pool=True):
    """A candle stub with melted wax at its foot, and a small flame if it is lit."""
    at = np.asarray(at, np.float64)
    g = rng(seed, 73)
    m.lathe(mat, at, [(r * 1.12, 0.0), (r, h * 0.35), (r * 0.86, h * 0.78), (r * 0.7, h)], 6, False, g.uniform(0, 1))
    if pool:
        for k in range(2):
            a = g.uniform(0, 2 * PI)
            m.ball(mat, at + v(np.cos(a) * r * 1.3, 0.006, np.sin(a) * r * 1.3), r * 0.55, r * 0.26, r * 0.5,
                   sides=5, rings=3)
    if lit:
        m.cone('flame', at + UP * h, r * 0.45, r * 2.1, 4)
        m.beam('timber_dark', at + UP * (h - 0.004), at + UP * (h + 0.014), 0.004)


def _crow(m, at, size=1.0, yaw=0.0, mat='void'):
    """A raven perched at `at`, facing along +z turned by `yaw`, its tail behind it."""
    at = np.asarray(at, np.float64)
    f, rt = v(np.sin(yaw), 0, np.cos(yaw)), v(np.cos(yaw), 0, -np.sin(yaw))
    s = size
    body = at + UP * (0.045 * s)
    m.ball(mat, body, 0.034 * s, 0.052 * s, 0.042 * s, sides=5, rings=4, yaw=yaw)
    m.ball(mat, body + f * (0.036 * s) + UP * (0.048 * s), 0.023 * s, 0.026 * s, 0.025 * s, sides=5, rings=3)
    beak = body + f * (0.058 * s) + UP * (0.044 * s)
    _limb(m, mat, [beak, beak + f * (0.048 * s) - UP * (0.01 * s)], [0.011 * s, 0.001], sides=4, cap=False)
    tail = body - f * (0.026 * s)
    _limb(m, mat, [tail, tail - f * (0.068 * s) + UP * (0.012 * s)], [0.019 * s, 0.009 * s], sides=4)
    for side in (-1, 1):
        _limb(m, mat, [body + rt * (side * 0.03 * s) - UP * (0.02 * s), at + rt * (side * 0.012 * s) + UP * (0.004 * s)],
              [0.007 * s, 0.006 * s], sides=4, cap=False)
        _patch(m, mat, body + rt * (side * 0.032 * s) - f * (0.008 * s) + UP * (0.004 * s), f, UP,
               0.05 * s, 0.036 * s, out=rt * side + UP * 0.2)


def _band(m, mat, at, axis, ry, rz, width=0.02, sides=6):
    """A narrow band or cord round a body lying along `axis`."""
    at, a = np.asarray(at, np.float64), unit(np.asarray(axis, np.float64))
    x = unit(np.cross(a, UP)) if abs(a[1]) < 0.9 else v(1, 0, 0)
    y = unit(np.cross(a, x))
    rings = []
    for s in (-0.5, 0.5):
        rings.append([at + a * (s * width) + x * (np.cos(2 * PI * k / sides) * ry) + y * (np.sin(2 * PI * k / sides) * rz)
                      for k in range(sides)])
    for k in range(sides):
        j = (k + 1) % sides
        a0, b0, c0, d0 = rings[0][k], rings[0][j], rings[1][j], rings[1][k]
        m.poly(mat, [a0, b0, c0, d0], out=(a0 + b0 + c0 + d0) / 4 - at)


def oak_gibbet():
    """1: a dead oak leaning over the road, an iron gibbet cage hung from one bough and a crow in the crown."""
    m = Model()
    trunk = [v(0.03, -0.04, 0.0), v(-0.04, 0.20, -0.02), v(0.03, 0.44, 0.015), v(0.14, 0.66, 0.02),
             v(0.22, 0.86, 0.0), v(0.28, 1.0, -0.02)]
    _limb(m, 'bark', trunk, [0.135, 0.098, 0.078, 0.062, 0.048, 0.034], sides=7, seed=1, cap=False, wobble=0.15)
    for i, a in enumerate((0.3, 1.35, 2.5, 3.8, 5.0)):
        d = v(np.cos(a), 0, np.sin(a))
        _limb(m, 'bark', [v(0.03 + d[0] * 0.04, 0.16, d[2] * 0.04), v(0.03 + d[0] * 0.15, 0.03, d[2] * 0.15),
                          v(0.03 + d[0] * 0.28 - 0.03, -0.03, d[2] * 0.28)], [0.064, 0.05, 0.022], sides=4,
              seed=10 + i, cap=False, wobble=0.18)
    # the gibbet bough reaching far out toward the eye, and a broken bough to the other side
    _limb(m, 'bark', [v(0.17, 0.74, 0.02), v(0.30, 0.86, 0.06), v(0.43, 0.89, 0.08), v(0.51, 0.85, 0.07)],
          [0.056, 0.044, 0.032, 0.018], sides=5, seed=2)
    _limb(m, 'bark', [v(0.0, 0.68, 0.0), v(-0.13, 0.80, -0.03), v(-0.21, 0.88, -0.04), v(-0.25, 0.96, -0.02)],
          [0.048, 0.034, 0.023, 0.007], sides=5, seed=3)
    for i, (pts, rad) in enumerate((
            ([v(0.25, 0.92, 0.0), v(0.21, 1.08, 0.02), v(0.29, 1.22, 0.04)], [0.034, 0.022, 0.007]),
            ([v(0.23, 0.97, -0.01), v(0.09, 1.08, -0.05), v(0.02, 1.18, -0.07)], [0.026, 0.017, 0.006]),
            ([v(0.46, 0.87, 0.07), v(0.55, 0.95, 0.09), v(0.58, 1.05, 0.08)], [0.02, 0.012, 0.005]),
            ([v(0.32, 0.86, 0.06), v(0.35, 0.76, 0.10), v(0.32, 0.67, 0.125)], [0.022, 0.013, 0.004]),
            ([v(0.05, 0.52, 0.02), v(-0.05, 0.63, 0.07), v(-0.08, 0.76, 0.08)], [0.03, 0.019, 0.005]))):
        _limb(m, 'bark', pts, rad, sides=4, seed=20 + i)
    # a chain link and the open iron cage, slightly askew
    hx, hz = 0.50, 0.072
    c = v(hx, 0.0, hz)
    for k in range(2):
        y = 0.86 - k * 0.03
        m.beam('lead', v(hx + (0.011 if k % 2 == 0 else -0.008), y, hz), v(hx + (-0.011 if k % 2 == 0 else 0.008), y - 0.044, hz),
               0.014)
    m.lathe('lead', c + UP * 0.555, [(0.078, 0.0), (0.062, 0.014), (0.0, 0.016)], 7, False, 0.4)
    for y, r in ((0.80, 0.094), (0.69, 0.106), (0.575, 0.086)):
        m.lathe('lead', c + UP * y, [(r, 0.0), (r * 1.03, 0.007), (r, 0.014)], 7, False, 0.4)
    m.lathe('lead', c + UP * 0.80, [(0.022, 0.0), (0.06, 0.016), (0.094, 0.04)], 7, False, 0.4)
    for k in range(6):
        a = 2 * PI * k / 6 + 0.3
        d = v(np.cos(a), 0, np.sin(a))
        _limb(m, 'lead', [c + d * 0.06 + UP * 0.835, c + d * 0.092 + UP * 0.80, c + d * 0.106 + UP * 0.69,
                          c + d * 0.086 + UP * 0.575, c + d * 0.07 + UP * 0.568],
              [0.008, 0.009, 0.01, 0.01, 0.008], sides=4, seed=40 + k, cap=False)
    _skull(m, c + v(0.0, 0.66, 0.0), 0.046, yaw=0.5, mat='plaster_white')
    _crow(m, v(0.285, 1.215, 0.045), 1.2, yaw=0.7)
    R.stones(m, v(0.03, 0, 0.02), 5, 0.28, 0.05, 51, 'rock_brown')
    return m


def stocks():
    """2: two leaning posts and hinged planks with three iron neck hoops and a slot for the hands at either end."""
    m = Model()
    for s, lean in ((-1, 0.035), (1, -0.03)):
        x = s * 0.235
        _limb(m, 'timber_dark', [v(x, -0.04, 0.0), v(x + lean * 0.4, 0.20, 0.006), v(x + lean, 0.43 + (0.02 if s > 0 else 0.0), 0.0)],
              [0.045, 0.038, 0.032], sides=5, seed=10 + s, wobble=0.12)
        m.box('rock_brown', v(x + lean * 0.3, 0.03, 0.01), (0.14, 0.06, 0.12), yaw=0.25 * s, jitter=0.014, seed=5 + s)
    # lower board bolted to the posts, and the upper half hinged open a little
    m.beam('planks_dark', v(-0.285, 0.275, 0.045), v(0.285, 0.262, 0.04), 0.042, 0.078)
    m.beam('planks_dark', v(-0.285, 0.348, 0.055), v(0.285, 0.365, 0.05), 0.036, 0.064)
    for x, y, yw in ((-0.235, 0.31, 0.03), (0.235, 0.305, -0.02)):
        m.box('lead', v(x, y, 0.062), (0.044, 0.15, 0.02), yaw=yw)
        m.box('lead', v(x, y - 0.055, 0.07), (0.05, 0.03, 0.02), yaw=yw)
    m.box('lead', v(-0.11, 0.338, 0.074), (0.032, 0.06, 0.016), yaw=0.05)
    m.box('lead', v(0.135, 0.352, 0.072), (0.032, 0.06, 0.016), yaw=-0.04)
    # three iron neck hoops over the upper board, and the dark half-rounds of the neck holes below them
    for i, x in enumerate((-0.165, -0.008, 0.15)):
        c = v(x, 0.392, 0.074)
        _limb(m, 'lead', [c + v(-0.062, 0.002, 0.0), c + v(-0.056, 0.066, 0.002), c + v(0.0, 0.104, 0.002),
                          c + v(0.056, 0.066, 0.002), c + v(0.062, 0.002, 0.0)],
              [0.013, 0.012, 0.013, 0.012, 0.012], sides=4, seed=30 + i, cap=False)
        m.box('void', c + v(0, 0.05, -0.006), (0.072, 0.052, 0.014), skip=('-z',))
    for s in (-1, 1):
        m.box('void', v(s * 0.252, 0.283, 0.069), (0.066, 0.032, 0.014), yaw=0.06 * s)
    return m


def shrine():
    """3: a gabled roadside shrine: a worn hooded saint in the niche, wax run over the sill and one candle burning."""
    m = Model()
    q = Model()
    q.box('rock_brown', v(0, 0.04, 0.02), (0.48, 0.08, 0.40), yaw=0.03, jitter=0.016, seed=1)
    q.box('rock_pale', v(0, 0.115, 0.0), (0.40, 0.07, 0.31), yaw=-0.02, jitter=0.012, seed=2)
    q.box('fieldstone_dark', v(0, 0.20, -0.085), (0.36, 0.14, 0.12), yaw=0.02, jitter=0.012, seed=13)
    q.box('fieldstone_dark', v(0, 0.41, -0.09), (0.35, 0.34, 0.10), yaw=-0.015, jitter=0.014, seed=3)
    for s in (-1, 1):
        q.box('ashlar', v(s * 0.145, 0.34, 0.02), (0.08, 0.42, 0.19), yaw=s * 0.025, jitter=0.012, seed=4 + s)
        q.box('rock_pale', v(s * 0.15, 0.145, 0.07), (0.095, 0.06, 0.22), yaw=s * 0.02, jitter=0.007, seed=6 + s)
    q.box('void', v(0, 0.365, -0.03), (0.225, 0.40, 0.012))
    # gabled cap of two stone slabs over a gable, a pale ridge and a small plain cross on the peak
    q.poly('ashlar', [v(-0.205, 0.515, 0.105), v(0.205, 0.515, 0.105), v(0, 0.725, 0.105)], out=v(0, 0, 1))
    for s in (-1, 1):
        q.beam('fieldstone', v(s * 0.27, 0.49, -0.005), v(0.0, 0.75, -0.005), 0.26, 0.07)
    q.beam('rock_pale', v(0.0, 0.75, -0.135), v(0.0, 0.75, 0.125), 0.055, 0.04)
    q.beam('rock_pale', v(0.0, 0.745, -0.005), v(0.014, 0.935, -0.005), 0.058)
    q.beam('rock_pale', v(-0.082, 0.855, -0.005), v(0.09, 0.863, -0.005), 0.054)
    q.ball('rock_pale', v(0.006, 0.765, 0.03), 0.038, sides=6, rings=4)
    # the hooded figure: dark stone robe, pale cowl bowed, a deep dark hollow for the face and weeping pale runs
    q.lathe('rock', v(0, 0.155, 0.035), [(0.095, 0.0), (0.086, 0.05), (0.068, 0.12), (0.054, 0.19), (0.036, 0.228)], 7, True, 0.2,
            lumpy=0.07, seed=3)
    q.lathe('plaster', v(0, 0.335, 0.04), [(0.08, 0.0), (0.066, 0.045), (0.042, 0.08)], 6, False, 0.3)
    q.ball('plaster_white', v(0, 0.428, 0.052), 0.056, 0.066, 0.06, sides=6, rings=4, lumpy=0.06, seed=5)
    _limb(q, 'plaster_white', [v(0, 0.47, 0.035), v(0.005, 0.495, 0.075), v(0, 0.462, 0.115)], [0.038, 0.026, 0.008], sides=4, seed=9)
    _patch(q, 'void', v(0, 0.416, 0.112), v(1, 0, 0.28), v(0.05, 1, 0), 0.062, 0.072)
    for s in (-1, 1):
        _limb(q, 'linen', [v(s * 0.019, 0.402, 0.114), v(s * 0.024, 0.372, 0.118), v(s * 0.027, 0.325, 0.122)],
              [0.008, 0.006, 0.003], sides=4, cap=False, wobble=0.0)
        q.beam('plaster_white', v(s * 0.06, 0.335, 0.085), v(s * 0.012, 0.30, 0.115), 0.034, 0.036)
    # the sill, wax run over it, melted stubs and one candle burning tall on the right
    q.box('rock_pale', v(0, 0.158, 0.10), (0.38, 0.044, 0.18), yaw=0.02, jitter=0.008, seed=8)
    for i, (x, z) in enumerate(((-0.09, 0.165), (-0.045, 0.175), (0.01, 0.168), (0.062, 0.178), (0.10, 0.165))):
        top = v(x, 0.181, z)
        d = 0.045 + 0.03 * (i % 3)
        a, b = top + v(-0.026, 0, 0), top + v(0.024, 0, 0)
        c, d2 = top + v(-0.017, -d, 0.018), top + v(0.016, -d * 0.72, 0.018)
        for out in (v(0, 0.35, 0.94), v(0, 0.35, -0.94)):
            q.poly('linen', [a, b, c, d2], out=out)
        q.ball('linen', top + v(0, 0.0, -0.005), 0.03, 0.016, 0.026, sides=5, rings=3)
    _candle(q, v(-0.115, 0.18, 0.105), 0.024, 0.055, False, 1)
    _candle(q, v(-0.055, 0.18, 0.115), 0.02, 0.034, False, 3, pool=False)
    _candle(q, v(0.132, 0.18, 0.11), 0.022, 0.115, True, 2, pool=False)
    _place(m, q, at=(0.0, 0.0, 0.0), tilt=(0.03, 0.02))
    # a chipped block and stones at the foot
    m.box('ashlar', v(0.22, 0.035, 0.16), (0.09, 0.07, 0.08), yaw=0.5, jitter=0.012, seed=11)
    R.stones(m, v(0.0, 0, 0.12), 5, 0.29, 0.042, 61, 'rock_brown')
    return m


def charnel():
    """4: a low stone charnel wall whose front is a lattice of skulls and bones behind an iron grille."""
    m = Model()
    m.box('void', v(0.0, 0.33, 0.0), (0.67, 0.44, 0.03))
    m.box('fieldstone', v(0.0, 0.36, -0.085), (0.72, 0.50, 0.11), jitter=0.016, seed=9)
    m.box('fieldstone_dark', v(0.0, 0.055, 0.02), (0.94, 0.11, 0.32), jitter=0.02, seed=1)
    for s in (-1, 1):
        _limb(m, 'fieldstone_dark', [v(s * 0.425, 0.0, 0.02), v(s * 0.42, 0.28, 0.015), v(s * 0.41, 0.53, 0.01)],
              [0.10, 0.092, 0.086], sides=4, wobble=0.07, seed=2 + s, cap=False)
        m.box('rock_pale', v(s * 0.41, 0.54, 0.01), (0.25, 0.06, 0.25), yaw=s * 0.05, jitter=0.014, seed=4 + s)
    m.box('fieldstone_dark', v(0.0, 0.60, 0.01), (0.80, 0.10, 0.29), jitter=0.016, seed=6)
    m.beam('fieldstone', v(-0.45, 0.665, -0.01), v(0.0, 0.79, -0.01), 0.31, 0.07)
    m.beam('fieldstone', v(0.45, 0.665, -0.01), v(0.0, 0.79, -0.01), 0.31, 0.07)
    m.beam('rock_pale', v(0.0, 0.785, -0.13), v(0.0, 0.785, 0.12), 0.055, 0.04)
    m.beam('rock_pale', v(0.0, 0.78, -0.01), v(0.012, 0.955, -0.01), 0.055)
    m.beam('rock_pale', v(-0.078, 0.885, -0.01), v(0.09, 0.892, -0.01), 0.05)
    g = rng(37, 74)
    rows = ((0.185, (-0.232, -0.116, 0.0, 0.116, 0.232)), (0.295, (-0.176, -0.058, 0.062, 0.18)),
            (0.40, (-0.118, 0.004, 0.122)))
    for y, xs in rows:
        for x in xs:
            _skull(m, v(x + g.uniform(-0.008, 0.008), y + g.uniform(-0.006, 0.006), 0.082 + g.uniform(-0.006, 0.006)),
                   0.05, yaw=g.uniform(-0.12, 0.12), mat='rock_pale')
    # long bones laid across the rows and heaped at the foot, and one rib arching out
    for i, (a, b) in enumerate(((v(-0.24, 0.245, 0.108), v(0.02, 0.262, 0.108)),
                                (v(0.055, 0.252, 0.11), v(0.29, 0.232, 0.106)),
                                (v(-0.21, 0.352, 0.112), v(0.02, 0.368, 0.11)),
                                (v(-0.3, 0.135, 0.16), v(-0.09, 0.115, 0.17)),
                                (v(0.16, 0.105, 0.17), v(0.36, 0.13, 0.16)),
                                (v(-0.05, 0.13, 0.175), v(0.07, 0.145, 0.172)))):
        _bone(m, a, b, 0.013 + 0.003 * (i % 2), 100 + i)
    _limb(m, 'linen', [v(0.05, 0.42, 0.11), v(0.085, 0.40, 0.155), v(0.11, 0.33, 0.165), v(0.1, 0.27, 0.14)],
          [0.011, 0.012, 0.011, 0.008], sides=4, seed=9)
    # the iron grille: five bowed bars with spear points between two bands and a lock plate
    for i, x in enumerate((-0.255, -0.128, 0.0, 0.128, 0.255)):
        top = 0.535 - 0.015 * (i % 2)
        _limb(m, 'lead', [v(x, 0.105, 0.16), v(x * 1.02, 0.32, 0.178), v(x, top, 0.165)], [0.013, 0.014, 0.012],
              sides=4, seed=20 + i, cap=False)
        _limb(m, 'lead', [v(x, top, 0.165), v(x, top + 0.055, 0.162), v(x, top + 0.095, 0.158)], [0.02, 0.011, 0.002],
              sides=4, seed=30 + i, cap=False)
    for y, z in ((0.215, 0.168), (0.445, 0.172)):
        m.beam('lead', v(-0.315, y, z), v(0.315, y + 0.004, z), 0.022, 0.02)
    m.box('lead', v(0.0, 0.315, 0.185), (0.085, 0.11, 0.028), jitter=0.004, seed=3)
    m.box('void', v(0.0, 0.305, 0.2), (0.018, 0.032, 0.012), skip=('-z',))
    m.box('lead', v(0.0, 0.33, 0.2), (0.034, 0.034, 0.012), yaw=PI / 4)
    R.stones(m, v(0.0, 0, 0.17), 7, 0.38, 0.036, 71, 'rock_brown')
    return m


def _bone(m, a, b, r, seed):
    """A long bone with knobs at its ends, from `a` to `b`."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    d = unit(b - a)
    _limb(m, 'linen', [a, (a + b) / 2 + v(0, r * 0.28, 0), b], [r * 1.05, r * 0.85, r * 1.05], sides=4, seed=seed, cap=False,
          wobble=0.08)
    for p in (a, b):
        m.ball('linen', p, r * 1.55, r * 1.45, r * 1.5, sides=4, rings=3)


def cairn():
    """5: a leaning cairn of field stones with a ledge of melted candles, wax run down its side."""
    m = Model()
    g = rng(41, 74)
    stones = (
        (-0.16, 0.075, 0.055, 0.165, 0.125, 0.145, 'fieldstone_dark', 3), (0.06, 0.07, 0.095, 0.15, 0.115, 0.135, 'rock_brown', 3),
        (0.205, 0.055, -0.03, 0.115, 0.085, 0.12, 'fieldstone', 2), (-0.03, 0.06, -0.135, 0.145, 0.10, 0.11, 'fieldstone_dark', 2),
        (-0.125, 0.195, 0.075, 0.135, 0.11, 0.12, 'rock_pale', 3), (0.085, 0.185, 0.055, 0.125, 0.10, 0.11, 'rock_brown', 2),
        (0.0, 0.19, -0.10, 0.10, 0.08, 0.09, 'fieldstone', 2), (-0.045, 0.305, 0.03, 0.11, 0.09, 0.095, 'rock', 2),
        (0.075, 0.30, -0.05, 0.075, 0.06, 0.08, 'fieldstone_dark', 2), (-0.015, 0.40, 0.0, 0.075, 0.062, 0.07, 'rock_pale', 2))
    for i, (x, y, z, rx, ry, rz, mat, fac) in enumerate(stones):
        m.rock(mat, v(x + g.uniform(-0.012, 0.012), y, z + g.uniform(-0.012, 0.012)), rx, ry, rz, 80 + i, 0.24, fac)
    R.stones(m, v(0.0, 0, 0.0), 6, 0.33, 0.042, 91, 'rock_brown')
    # the ledge of wax on the right shoulder, its candles burned low and one tall one still alight
    m.lathe('linen', v(0.14, 0.252, 0.06), [(0.078, 0.0), (0.092, 0.014), (0.062, 0.028), (0.0, 0.03)], 7, False, 0.3)
    _candle(m, v(0.108, 0.283, 0.085), 0.027, 0.125, True, 1)
    _candle(m, v(0.168, 0.283, 0.04), 0.024, 0.072, False, 2)
    _candle(m, v(0.196, 0.278, 0.095), 0.021, 0.042, False, 3, pool=False)
    _candle(m, v(0.118, 0.283, 0.012), 0.025, 0.086, False, 4)
    # wax running in narrow tongues off the front and right of the ledge, down the stones
    for i, (top, wide, drop, face) in enumerate(((v(0.178, 0.268, 0.142), 0.042, 0.2, (0.35, 0.15, 0.9)),
                                                  (v(0.125, 0.278, 0.155), 0.05, 0.25, (0.3, 0.15, 0.94)),
                                                  (v(0.078, 0.27, 0.148), 0.036, 0.17, (0.3, 0.15, 0.94)),
                                                  (v(0.228, 0.262, 0.085), 0.036, 0.13, (0.88, 0.12, 0.45)))):
        _rag(m, 'linen', top, face, wide, drop, seed=i, n=3, sway=0.008)
    return m


def _lantern(q):
    """The hanging corpse lantern, its ring at the origin and its pan below: iron crown, pale panes, iron pan."""
    q.beam('lead', v(0, 0.02, 0), v(0, -0.02, 0), 0.014)
    q.lathe('lead', v(0, 0.0, 0), [(0.014, 0.0), (0.075, -0.04), (0.088, -0.055), (0.062, -0.068)], 4, False, PI / 4)
    q.lathe('flame', v(0, -0.06, 0), [(0.055, 0.0), (0.052, -0.135)], 4, False, PI / 4)
    for k in range(4):
        a = PI / 4 + k * PI / 2
        d = v(np.cos(a), 0, np.sin(a))
        _limb(q, 'lead', [v(0, -0.055, 0) + d * 0.062, v(0, -0.14, 0) + d * 0.06, v(0, -0.20, 0) + d * 0.045],
              [0.010, 0.010, 0.011], sides=4, cap=False, wobble=0.0)
    q.lathe('lead', v(0, -0.196, 0), [(0.066, 0.0), (0.058, -0.016), (0.03, -0.03), (0.0, -0.034)], 4, False, PI / 4)
    q.cone('lead', v(0, -0.235, 0), 0.022, 0.045, 4)
    q.ball('lead', v(0, -0.285, 0), 0.018, sides=5, rings=3)


def lantern():
    """6: a crooked hook post with a pale corpse lantern hung from a chain over the wayside."""
    m = Model()
    _limb(m, 'timber_dark', [v(0.02, -0.04, -0.02), v(-0.015, 0.24, 0.0), v(0.03, 0.46, 0.015), v(0.0, 0.70, 0.0),
                             v(0.04, 0.84, 0.0)], [0.044, 0.036, 0.03, 0.026, 0.022], sides=5, seed=7, wobble=0.15, cap=False)
    arm = [v(0.035, 0.82, 0.0), v(0.07, 0.905, 0.035), v(0.16, 0.945, 0.07), v(0.26, 0.925, 0.09),
           v(0.315, 0.88, 0.095), v(0.31, 0.835, 0.095), v(0.28, 0.828, 0.093)]
    _limb(m, 'lead', arm, [0.017, 0.016, 0.015, 0.014, 0.013, 0.012, 0.009], sides=4, seed=8, wobble=0.06)
    m.beam('lead', v(0.02, 0.665, 0.0), v(0.14, 0.925, 0.06), 0.014)
    hx, hz = 0.29, 0.094
    for k in range(3):
        y = 0.823 - k * 0.045
        m.beam('lead', v(hx + (0.008 if k % 2 == 0 else -0.008), y, hz), v(hx + (-0.008 if k % 2 == 0 else 0.008), y - 0.05, hz),
               0.012)
    q = Model()
    _lantern(q)
    _place(m, q, at=(hx, 0.67, hz), tilt=(0.09, -0.07))
    for i, (a, r) in enumerate(((0.4, 0.075), (2.2, 0.062), (4.0, 0.08), (5.4, 0.05))):
        m.rock('fieldstone_dark' if i % 2 else 'rock_brown', v(np.cos(a) * 0.08, r * 0.45, np.sin(a) * 0.08), r, r * 0.7,
               r * 0.85, 60 + i, 0.25, 2)
    return m


def _headstone(m, at, w, h, thick, top, tilt, yaw, seed, mat='rock'):
    """One leaning stone: a worn slab whose top is round, pointed, broken or a plain cross, its foot in the earth."""
    q = Model()
    g = rng(seed, 75)
    if top == 'point':
        pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h * 0.72), (w * 0.08, h), (-w / 2, h * 0.72)]
    elif top == 'round':
        pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h * 0.78), (w * 0.34, h * 0.96), (0, h), (-w * 0.34, h * 0.96),
               (-w / 2, h * 0.78)]
    elif top == 'broken':
        pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h * 0.72), (w * 0.1, h), (-w * 0.3, h * 0.62), (-w / 2, h * 0.84)]
    elif top == 'cross':
        pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h * 0.44), (-w / 2, h * 0.44)]
    else:
        pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
    pts = [(x + g.uniform(-0.01, 0.01), y + (g.uniform(-0.008, 0.008) if y > 0.02 else 0.0)) for x, y in pts]
    c = (g.uniform(-0.01, 0.01), h * 0.35)
    t = thick / 2
    for z, way in ((t, 1.0), (-t, -1.0)):
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            q.poly(mat, [v(c[0], c[1], z), v(a[0], a[1], z), v(b[0], b[1], z)], out=v(0, 0, way))
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        q.poly(mat, [v(a[0], a[1], -t), v(b[0], b[1], -t), v(b[0], b[1], t), v(a[0], a[1], t)],
               out=unit(v(b[1] - a[1], a[0] - b[0], 0)))
    if top == 'cross':
        q.beam(mat, v(0.0, h * 0.34, 0.0), v(0.014, h * 1.02, 0.0), thick * 0.86, w * 0.34)
        q.beam(mat, v(-w * 0.62, h * 0.76, 0.0), v(w * 0.62, h * 0.775, 0.0), thick * 0.82, w * 0.28)
        q.ball(mat, v(0.01, h * 0.77, thick * 0.36), w * 0.17, w * 0.17, thick * 0.45, sides=5, rings=3)
        q.box('rock_pale', v(0, 0.055, 0.0), (w * 1.3, 0.11, thick * 2.2), jitter=0.01, seed=seed + 3)
    q.box('soil', v(0.0, 0.015, 0.0), (w * 1.35, 0.045, thick * 2.4), jitter=0.012, seed=seed)
    _place(m, q, at=at, yaw=yaw, tilt=tilt)


def graves():
    """7: five leaning headstones about a sunk grave slab carved with a skull."""
    m = Model()
    # the slab, askew and half sunk, a skull carved in relief on it and crossbones under
    q = Model()
    q.box('fieldstone', v(0, 0.025, 0), (0.44, 0.062, 0.27), jitter=0.014, seed=3)
    q.box('rock', v(0, 0.06, 0), (0.35, 0.014, 0.19), jitter=0.007, seed=4)
    q.ball('plaster_white', v(-0.055, 0.086, 0.005), 0.066, 0.034, 0.075, sides=6, rings=4, lumpy=0.05, seed=6)
    for s in (-1, 1):
        p = v(-0.055 + s * 0.027, 0.118, 0.022)
        _patch(q, 'void', p, v(1, 0, 0.25), v(0, 0.35, 0.94), 0.028, 0.034)
    _patch(q, 'void', v(-0.055, 0.1, 0.06), v(1, 0, 0), v(0, 0.45, 0.9), 0.016, 0.024)
    for k in (-1, 1):
        q.beam('plaster_white', v(-0.055 + k * 0.035, 0.09, 0.045), v(-0.055 + k * 0.04, 0.09, 0.066), 0.008, 0.018)
    for k in (-1, 1):
        q.beam('plaster_white', v(0.075 - k * 0.06, 0.078, 0.01 + k * 0.035), v(0.075 + k * 0.06, 0.078, 0.01 - k * 0.035), 0.02, 0.012)
    _place(m, q, at=(0.015, 0.0, 0.025), yaw=0.18, tilt=(0.015, -0.03))
    _headstone(m, v(-0.235, 0.0, -0.14), 0.155, 0.38, 0.055, 'point', (-0.09, 0.20), 0.1, 11, 'fieldstone')
    _headstone(m, v(0.215, 0.0, -0.18), 0.14, 0.31, 0.05, 'round', (-0.16, -0.15), -0.12, 12, 'rock_pale')
    _headstone(m, v(-0.3, 0.0, 0.10), 0.13, 0.36, 0.05, 'cross', (0.09, 0.24), 0.12, 13, 'fieldstone')
    _headstone(m, v(0.29, 0.0, 0.14), 0.14, 0.26, 0.055, 'broken', (0.17, -0.27), -0.25, 14, 'fieldstone_dark')
    _headstone(m, v(-0.03, 0.0, 0.285), 0.12, 0.24, 0.045, 'point', (0.2, 0.07), 0.08, 15, 'rock_pale')
    # a few chips of stone at their feet
    R.stones(m, v(0.0, 0, 0.02), 5, 0.35, 0.036, 77, 'rock_pale')
    return m


def _charm_bits(m):
    """Hanging things for the charm tree: red rags, nailed and tied bones, a skull and the wrapped effigy."""
    rags = (
        (v(-0.285, 0.94, 0.04), (0.45, 0.15, 0.88), 0.085, 0.33),
        (v(-0.295, 0.555, 0.10), (0.55, 0.1, 0.83), 0.075, 0.27),
        (v(0.325, 1.04, 0.13), (0.5, 0.12, 0.86), 0.075, 0.29),
        (v(0.38, 0.87, 0.035), (0.6, 0.1, 0.8), 0.062, 0.22))
    for i, (top, face, wide, drop) in enumerate(rags):
        _rag(m, 'tiles', top, face, wide, drop, seed=10 + i, n=3, sway=0.03)
    # bones tied at the left fork and nailed across the trunk, their cords showing
    _bone(m, v(-0.05, 0.555, 0.075), v(-0.14, 0.635, 0.085), 0.014, 201)
    m.beam('leather', v(-0.12, 0.60, 0.045), v(-0.095, 0.655, 0.05), 0.008)
    _bone(m, v(-0.12, 0.56, 0.07), v(-0.065, 0.69, 0.075), 0.012, 202)
    _bone(m, v(-0.075, 0.33, 0.072), v(0.075, 0.315, 0.074), 0.014, 203)
    m.beam('leather', v(0.0, 0.285, 0.05), v(0.0, 0.345, 0.082), 0.03, 0.01)
    _bone(m, v(0.14, 0.60, 0.075), v(0.23, 0.535, 0.07), 0.013, 204)
    m.beam('leather', v(0.2, 0.555, 0.045), v(0.185, 0.60, 0.065), 0.008)
    _bone(m, v(0.29, 0.86, 0.115), v(0.265, 0.77, 0.12), 0.011, 205)
    m.beam('leather', v(0.345, 0.85, 0.05), v(0.305, 0.83, 0.07), 0.007)
    # a little skull strung under the middle twig, facing the way
    m.beam('leather', v(0.052, 0.755, 0.10), v(0.03, 0.63, 0.115), 0.007)
    _skull(m, v(0.028, 0.59, 0.118), 0.048, yaw=0.15, mat='plaster_white')
    # the effigy: a straw-and-cloth figure hung by the neck of its rope, arms awry and a red sash
    m.beam('leather', v(0.115, 0.60, 0.055), v(0.19, 0.535, 0.105), 0.009)
    q = Model()
    q.ball('sack', v(0.0, -0.028, 0.0), 0.04, 0.042, 0.04, sides=6, rings=4, lumpy=0.08, seed=2)
    q.lathe('linen', v(0.0, -0.06, 0.0), [(0.032, 0.0), (0.06, -0.09), (0.056, -0.2), (0.038, -0.28), (0.016, -0.315)], 6, True,
            0.3, lumpy=0.1, seed=4)
    q.beam('tiles', v(-0.055, -0.095, 0.042), v(0.057, -0.14, 0.047), 0.032, 0.03)
    for s in (-1, 1):
        _limb(q, 'linen', [v(s * 0.05, -0.09, 0.0), v(s * 0.135, -0.105, 0.02), v(s * 0.18, -0.165, 0.03)],
              [0.021, 0.017, 0.01], sides=4, seed=7 + s)
    _limb(q, 'wool_dark', [v(-0.026, -0.29, 0.0), v(-0.032, -0.35, 0.01)], [0.019, 0.012], sides=4, seed=8)
    _limb(q, 'wool_dark', [v(0.03, -0.30, 0.0), v(0.042, -0.34, -0.01)], [0.019, 0.012], sides=4, seed=9)
    _place(m, q, at=(0.19, 0.535, 0.105), yaw=0.25, tilt=(0.14, -0.12))


def charm():
    """8: a forked bare tree hung with nailed bones, red rags and a wrapped effigy on a rope."""
    m = Model()
    _limb(m, 'bark', [v(0.0, -0.04, 0.0), v(-0.02, 0.22, 0.02), v(0.02, 0.42, 0.0)], [0.078, 0.062, 0.052], sides=6, seed=1,
          cap=False, wobble=0.13)
    for i, a in enumerate((0.5, 2.1, 3.6, 5.2)):
        d = v(np.cos(a), 0, np.sin(a))
        _limb(m, 'bark', [v(0, 0.12, 0) + d * 0.03, v(0, 0.02, 0) + d * 0.14, v(0, -0.02, 0) + d * 0.235],
              [0.04, 0.03, 0.014], sides=4, seed=10 + i, cap=False)
    _limb(m, 'bark', [v(0.01, 0.40, 0.0), v(-0.12, 0.52, 0.03), v(-0.245, 0.66, 0.05), v(-0.31, 0.82, 0.04),
                      v(-0.29, 0.955, 0.03)], [0.046, 0.038, 0.03, 0.02, 0.008], sides=5, seed=2)
    _limb(m, 'bark', [v(0.03, 0.40, 0.0), v(0.13, 0.58, 0.04), v(0.20, 0.76, 0.07), v(0.25, 0.93, 0.09),
                      v(0.23, 1.065, 0.08)], [0.044, 0.036, 0.028, 0.017, 0.007], sides=5, seed=3)
    for i, (pts, rad) in enumerate((
            ([v(-0.12, 0.52, 0.03), v(-0.20, 0.50, 0.09), v(-0.30, 0.555, 0.11)], [0.024, 0.016, 0.006]),
            ([v(-0.245, 0.66, 0.05), v(-0.35, 0.68, 0.0), v(-0.40, 0.76, -0.02)], [0.02, 0.013, 0.005]),
            ([v(0.13, 0.58, 0.04), v(0.06, 0.68, 0.10), v(0.02, 0.80, 0.12)], [0.026, 0.016, 0.006]),
            ([v(0.20, 0.76, 0.07), v(0.32, 0.78, 0.05), v(0.38, 0.87, 0.03)], [0.022, 0.014, 0.005]),
            ([v(0.25, 0.93, 0.09), v(0.31, 0.99, 0.13), v(0.33, 1.07, 0.13)], [0.014, 0.009, 0.004]))):
        _limb(m, 'bark', pts, rad, sides=4, seed=20 + i)
    _charm_bits(m)
    R.stones(m, v(0.0, 0, 0.0), 5, 0.25, 0.04, 67, 'rock_brown')
    return m


def plague():
    """9: a raw earth mound with a rough timber cross, a spade stuck in it and three stitched shrouds in a row."""
    m = Model()
    m.ball('furrow', v(-0.02, 0.0, 0.03), 0.44, 0.125, 0.27, sides=10, rings=5, lumpy=0.11, seed=5)
    m.ball('soil', v(-0.34, 0.0, -0.01), 0.17, 0.10, 0.19, sides=7, rings=4, lumpy=0.12, seed=6)
    m.ball('furrow', v(0.30, 0.0, 0.05), 0.15, 0.075, 0.15, sides=7, rings=4, lumpy=0.12, seed=7)
    R.stones(m, v(0.0, 0.01, 0.0), 5, 0.38, 0.038, 87, 'soil')
    R.stones(m, v(0.0, 0.01, 0.0), 4, 0.35, 0.04, 88, 'rock_brown')
    # the three shrouded bodies, stitched and bound with cords, laid side by side on the mound
    for i, (x, z, yw, long, y) in enumerate(((-0.045, -0.085, 0.1, 0.175, 0.15), (0.02, 0.035, -0.06, 0.18, 0.165),
                                             (-0.03, 0.15, 0.14, 0.17, 0.14))):
        c = v(x, y, z)
        m.ball('linen', c, long, 0.056, 0.06, sides=7, rings=4, lumpy=0.12, seed=20 + i, yaw=yw)
        m.ball('linen', c + v(-long * 0.98, 0.004, 0.0), 0.044, 0.05, 0.055, sides=5, rings=3, yaw=yw)
        for k in (-0.36, 0.24):
            _band(m, 'leather', c + v(k * long, 0.0, 0.0), (1, 0, 0.05), 0.058, 0.063, width=0.024, sides=6)
        _band(m, 'wool_dark', c + v(-long * 0.88, 0.004, 0.0), (1, 0, 0.05), 0.038, 0.042, width=0.016, sides=6)
    # a rough timber cross at the head, leaning, lashed with cord
    q = Model()
    _limb(q, 'planks_dark', [v(0, -0.05, 0), v(0.006, 0.2, 0.004), v(0.0, 0.62, 0.0)], [0.034, 0.03, 0.027], sides=4, seed=2,
          cap=False, wobble=0.1)
    q.beam('planks_dark', v(-0.17, 0.415, 0.0), v(0.175, 0.445, 0.006), 0.06, 0.052)
    q.beam('leather', v(-0.06, 0.395, 0.034), v(0.06, 0.455, 0.034), 0.072, 0.016)
    q.beam('leather', v(-0.05, 0.46, 0.034), v(0.055, 0.40, 0.034), 0.072, 0.016)
    _place(m, q, at=(-0.31, 0.07, -0.015), yaw=0.18, tilt=(-0.09, -0.11))
    # the spade, its blade in the earth and its handle leaning out over the foot of the mound
    q = Model()
    _limb(q, 'timber_pale', [v(0, 0.06, 0), v(0.01, 0.32, 0.008), v(0.02, 0.52, 0.0)], [0.017, 0.015, 0.015], sides=4, seed=4,
          cap=False)
    q.beam('timber_pale', v(-0.05, 0.52, 0.0), v(0.09, 0.52, 0.0), 0.03, 0.026)
    _prism(q, 'lead', [(-0.065, 0.1), (0.065, 0.1), (0.078, 0.0), (0.0, -0.118), (-0.078, 0.0)], -0.008, 0.008, jitter=0.004, seed=7)
    q.beam('timber_dark', v(0.0, 0.085, 0.0), v(0.005, 0.17, 0.0), 0.05, 0.038)
    _place(m, q, at=(0.285, 0.085, 0.085), yaw=-0.4, tilt=(-0.34, -0.28))
    return m


def barricade():
    """10: a spiked log barricade leaning toward the way, its trestles and stakes wound with thorn briars."""
    m = Model()
    # two crossed trestles of sharpened stakes
    for x0 in (-0.30, 0.29):
        for s in (-1, 1):
            foot, top = v(x0 + s * 0.14, -0.04, 0.0), v(x0 - s * 0.105, 0.405, 0.02)
            _limb(m, 'timber_dark', [foot, (foot + top) / 2 + v(s * 0.012, 0, 0.01), top], [0.036, 0.032, 0.024], sides=4,
                  seed=int(10 + x0 * 10) + s, wobble=0.1, cap=False)
            d = unit(top - foot)
            _limb(m, 'lead', [top, top + d * 0.06], [0.021, 0.002], sides=4, seed=5 + s, wobble=0.0)
    # the heavy log across their crotches
    _limb(m, 'logs', [v(-0.46, 0.185, 0.0), v(-0.14, 0.205, 0.005), v(0.2, 0.192, 0.0), v(0.46, 0.215, 0.004)],
          [0.062, 0.058, 0.054, 0.046], sides=6, seed=3, wobble=0.1)
    # stakes thrust out and up toward the way, five along the log, with iron points
    for i, (x, up, out) in enumerate(((-0.35, 0.35, 0.15), (-0.17, 0.4, 0.17), (0.0, 0.34, 0.18), (0.17, 0.41, 0.16),
                                      (0.34, 0.37, 0.15))):
        a, b = v(x, 0.15, -0.05), v(x + 0.012 * (i - 2), up, out)
        _limb(m, 'timber_pale', [a, b], [0.03, 0.021], sides=4, seed=30 + i, wobble=0.08, cap=False)
        d = unit(b - a)
        _limb(m, 'lead', [b, b + d * 0.065], [0.019, 0.002], sides=4, seed=40 + i, wobble=0.0)
    # briars: thorny branches sprawled across the front and over the log, with dry hips
    thorns = (
        ([v(-0.42, 0.05, 0.16), v(-0.25, 0.12, 0.21), v(-0.06, 0.09, 0.19), v(0.12, 0.16, 0.215), v(0.3, 0.1, 0.18)],
         [0.014, 0.012, 0.011, 0.01, 0.005]),
        ([v(-0.32, 0.07, 0.12), v(-0.18, 0.24, 0.13), v(-0.04, 0.3, 0.15), v(0.1, 0.27, 0.17), v(0.2, 0.33, 0.13)],
         [0.012, 0.011, 0.01, 0.008, 0.004]),
        ([v(0.38, 0.04, 0.12), v(0.26, 0.1, 0.2), v(0.14, 0.18, 0.16), v(0.02, 0.2, 0.2), v(-0.1, 0.26, 0.16)],
         [0.013, 0.011, 0.01, 0.008, 0.004]),
        ([v(-0.4, 0.03, 0.05), v(-0.28, 0.06, 0.16), v(-0.14, 0.04, 0.14), v(0.0, 0.06, 0.19)],
         [0.012, 0.011, 0.009, 0.004]),
        ([v(0.22, 0.05, 0.1), v(0.3, 0.2, 0.14), v(0.34, 0.28, 0.1), v(0.3, 0.36, 0.06)],
         [0.011, 0.01, 0.008, 0.004]))
    for i, (pts, rad) in enumerate(thorns):
        _limb(m, 'timber_dark', pts, rad, sides=4, seed=50 + i, wobble=0.22)
        for k in range(2):
            p = pts[1 + (i + k) % (len(pts) - 2)] + v(0.02 * (k * 2 - 1), 0.025, 0.025)
            _limb(m, 'timber_dark', [p, p + v(0.055 * (1 if k else -1), 0.05, 0.03)], [0.009, 0.001], sides=3, seed=60 + i * 2 + k)
    g = rng(47, 74)
    for i, (x, y, z) in enumerate(((-0.3, 0.13, 0.21), (-0.08, 0.1, 0.2), (0.1, 0.17, 0.22), (0.29, 0.11, 0.185),
                                   (0.02, 0.22, 0.2))):
        m.ball('tiles', v(x, y, z), 0.02, 0.02, 0.018, sides=4, rings=3)
    R.stones(m, v(0.0, 0, 0.0), 5, 0.36, 0.04, 97, 'rock_brown')
    return m


def chapel():
    """11: the broken end of a small gothic chapel: a gable wall with a pointed window and tracery, a fallen pinnacle."""
    m = Model()
    # wall: left pier and sill, the jagged right pier, and the gable over them
    _prism(m, 'ashlar', [(-0.46, 0), (-0.22, 0), (-0.22, 0.86), (-0.46, 0.86)], -0.10, 0.10, jitter=0.008, seed=1)
    _prism(m, 'ashlar', [(-0.22, 0), (0.16, 0), (0.16, 0.19), (-0.22, 0.19)], -0.10, 0.10, jitter=0.006, seed=2)
    _prism(m, 'fieldstone_dark', [(0.16, 0), (0.48, 0), (0.48, 0.31), (0.40, 0.39), (0.365, 0.58), (0.285, 0.52),
                                  (0.25, 0.76), (0.185, 0.7), (0.16, 0.88)], -0.10, 0.10, center=(0.27, 0.36), jitter=0.008, seed=3)
    _prism(m, 'ashlar', [(-0.22, 0.86), (0.16, 0.86), (0.16, 0.93), (0.04, 1.0), (-0.14, 1.16), (-0.46, 0.86)],
           -0.10, 0.10, center=(-0.16, 0.92), jitter=0.006, seed=4)
    # pale dressed stones up the left corner, plinth, the gable coping and its cross
    for i, y in enumerate((0.12, 0.32, 0.52, 0.72)):
        m.box('rock_pale', v(-0.455 + 0.025 * (i % 2), y, 0.085), (0.13, 0.14, 0.055), jitter=0.008, seed=20 + i)
    m.box('rock_pale', v(-0.34, 0.05, 0.03), (0.26, 0.10, 0.28), jitter=0.012, seed=5)
    m.beam('rock_pale', v(-0.515, 0.815, -0.01), v(-0.125, 1.19, -0.01), 0.27, 0.085)
    m.beam('rock_pale', v(-0.15, 1.155, -0.01), v(0.08, 0.975, -0.01), 0.27, 0.075)
    m.beam('rock_pale', v(-0.14, 1.15, -0.01), v(-0.125, 1.32, -0.01), 0.058)
    m.beam('rock_pale', v(-0.225, 1.26, -0.01), v(-0.045, 1.245, -0.01), 0.052)
    # a slim buttress against the left corner, with its own little gabled cap
    m.box('rock_pale', v(-0.43, 0.24, 0.145), (0.13, 0.48, 0.09), yaw=0.03, jitter=0.01, seed=21)
    _prism(m, 'rock_pale', [(-0.50, 0.48), (-0.36, 0.48), (-0.43, 0.60)], 0.09, 0.19, jitter=0.006, seed=22)
    # the pointed window: dark opening, stone jambs, arch, mullion and tracery, a few panes left in one light
    wx, half, sill, spring = -0.035, 0.18, 0.185, 0.47
    ring = [(half - 2 * half * np.cos(a), 2 * half * np.sin(a)) for a in np.linspace(0, PI / 3, 6)]
    arch = [(wx + x, spring + up) for x, up in ring] + [(wx - x, spring + up) for x, up in ring[-2::-1]]
    outline = [(wx - half, sill), (wx + half, sill)] + arch
    for i in range(len(outline)):
        a, b = outline[i], outline[(i + 1) % len(outline)]
        m.poly('void', [v(wx, sill + 0.14, 0.102), v(a[0], a[1], 0.102), v(b[0], b[1], 0.102)], out=v(0, 0, 1))
    for s in (-1, 1):
        m.box('rock_pale', v(wx + s * (half + 0.024), (sill + spring) / 2 + 0.03, 0.113), (0.05, spring - sill + 0.08, 0.052),
              jitter=0.006, seed=6 + s)
        # the arch on the broken right side stops short of the apex; the left one is whole
        mine = ring if s < 0 else ring[:4]
        _limb(m, 'rock_pale', [(wx + s * x, spring + up, 0.118) for x, up in mine], [0.028] * len(mine), sides=4, seed=10 + s,
              cap=False)
        if s < 0:
            _limb(m, 'rock_pale', [(wx + s * 0.03, 0.465, 0.12), (wx + s * 0.065, 0.535, 0.12), (wx + s * 0.11, 0.578, 0.12),
                                   (wx + s * 0.16, 0.545, 0.12)], [0.015, 0.016, 0.016, 0.014], sides=4, seed=14 + s, cap=False)
            # an oculus lobe over the springing of the light
            _limb(m, 'rock_pale', [(wx + s * 0.03, 0.575, 0.12), (wx + s * 0.05, 0.625, 0.12), (wx + s * 0.032, 0.665, 0.12),
                                   (wx + s * 0.012, 0.645, 0.12)], [0.014] * 4, sides=4, seed=18 + s, cap=False)
    m.beam('rock_pale', v(wx, sill, 0.125), v(wx, 0.57, 0.122), 0.032, 0.036)
    m.box('rock_pale', v(wx, sill - 0.018, 0.12), (0.50, 0.048, 0.08), jitter=0.006, seed=8)
    m.ball('rock_pale', v(wx, 0.70, 0.118), 0.032, 0.038, 0.024, sides=6, rings=4)
    for tri in (((wx - 0.155, 0.235), (wx - 0.06, 0.215), (wx - 0.13, 0.39)),
                ((wx - 0.065, 0.235), (wx - 0.025, 0.41), (wx - 0.03, 0.23)),
                ((wx - 0.145, 0.43), (wx - 0.065, 0.45), (wx - 0.11, 0.515))):
        m.poly('glass', [v(x, y, 0.108) for x, y in tri], out=v(0, 0, 1))
    # chips and fallen stones at the broken right corner and about the foot
    for i, (x, y, z, sx, sy, sz) in enumerate(((0.32, 0.055, 0.15, 0.11, 0.075, 0.09), (0.21, 0.04, 0.2, 0.09, 0.06, 0.075),
                                                (0.41, 0.11, 0.12, 0.08, 0.09, 0.07), (-0.34, 0.045, 0.22, 0.08, 0.055, 0.07))):
        m.box('fieldstone_dark' if i == 2 else 'rock_pale', v(x, y, z), (sx, sy, sz), yaw=0.4 * i, jitter=0.014, seed=30 + i)
    m.box('soil', v(0.0, 0.012, 0.16), (0.92, 0.035, 0.18), jitter=0.02, seed=33)
    # the fallen pinnacle lying on the ground before the wall
    q = Model()
    q.lathe('rock_pale', v(0, 0, 0), [(0.085, 0.0), (0.078, 0.035), (0.058, 0.08), (0.054, 0.22), (0.082, 0.25), (0.08, 0.28),
                                      (0.055, 0.3), (0.0, 0.52)], 4, False, PI / 4)
    for k in range(4):
        a = k * PI / 2
        d = v(np.cos(a), 0, np.sin(a))
        q.ball('rock_pale', d * 0.047 + UP * 0.36, 0.02, sides=5, rings=3)
        q.ball('rock_pale', d * 0.038 + UP * 0.45, 0.017, sides=5, rings=3)
    q.ball('rock_pale', v(0, 0.535, 0), 0.024, sides=6, rings=4)
    _place(m, q, at=(0.30, 0.10, 0.20), yaw=0.35, tilt=(0.50, 1.28))
    R.stones(m, v(0.0, 0, 0.04), 6, 0.4, 0.038, 43, 'rock_brown')
    return m


def lair():
    """12: a heap of bones before a dark hollow, a great horned skull on top and two ravens watching."""
    m = Model()
    # the dark hollow behind the heap, walled by low boulders
    m.box('void', v(-0.02, 0.17, -0.12), (0.40, 0.32, 0.06))
    m.rock('fieldstone_dark', v(-0.27, 0.13, -0.19), 0.19, 0.17, 0.14, 71, 0.26, 3)
    m.rock('fieldstone_dark', v(0.24, 0.12, -0.20), 0.17, 0.16, 0.13, 72, 0.26, 2)
    m.rock('fieldstone_dark', v(0.0, 0.28, -0.23), 0.19, 0.14, 0.11, 73, 0.26, 2)
    m.ball('furrow', v(0.0, 0.0, 0.05), 0.38, 0.105, 0.31, sides=9, rings=4, lumpy=0.12, seed=3)
    R.stones(m, v(0.0, 0.01, 0.06), 6, 0.36, 0.036, 95, 'soil')
    # bones heaped on the mound, ends poking out round the heap, ribs arching up, two small skulls
    g = rng(53, 74)
    for i, (ax, ay, az, bx, by, bz, r) in enumerate((
            (-0.3, 0.11, 0.1, -0.06, 0.18, 0.24, 0.017), (0.06, 0.17, 0.26, 0.36, 0.11, 0.16, 0.016),
            (-0.34, 0.14, -0.08, -0.06, 0.21, 0.02, 0.017), (0.1, 0.2, -0.04, 0.37, 0.15, -0.13, 0.015),
            (-0.27, 0.2, 0.17, 0.0, 0.17, 0.32, 0.016), (0.1, 0.16, 0.15, 0.27, 0.24, 0.25, 0.015),
            (-0.16, 0.23, 0.23, 0.11, 0.26, 0.2, 0.014), (-0.23, 0.24, -0.1, 0.05, 0.28, -0.11, 0.015),
            (-0.12, 0.18, 0.3, 0.08, 0.14, 0.34, 0.014), (0.22, 0.2, 0.08, 0.36, 0.12, 0.02, 0.013))):
        _bone(m, v(ax + g.uniform(-0.01, 0.01), ay, az), v(bx + g.uniform(-0.01, 0.01), by, bz), r, 300 + i)
    for i, pts in enumerate(([v(-0.04, 0.22, 0.02), v(-0.13, 0.34, 0.06), v(-0.23, 0.34, 0.12), v(-0.3, 0.27, 0.18)],
                             [v(0.0, 0.23, 0.01), v(0.07, 0.37, 0.03), v(0.16, 0.36, 0.04), v(0.23, 0.27, 0.03)],
                             [v(0.02, 0.22, 0.05), v(0.03, 0.35, 0.11), v(0.0, 0.39, 0.18), v(-0.06, 0.31, 0.24)],
                             [v(-0.02, 0.21, 0.03), v(-0.08, 0.32, -0.04), v(-0.16, 0.3, -0.1), v(-0.22, 0.22, -0.14)])):
        _limb(m, 'linen', pts, [0.022, 0.019, 0.015, 0.008], sides=4, seed=320 + i, cap=False)
    _skull(m, v(-0.27, 0.2, 0.2), 0.048, yaw=0.5, mat='plaster_white')
    _skull(m, v(0.31, 0.17, 0.16), 0.045, yaw=-0.45, mat='rock_pale')
    # the great horned skull at the front of the heap
    c = v(0.0, 0.36, 0.13)
    yaw = 0.32
    f, rt = v(np.sin(yaw), 0, np.cos(yaw)), v(np.cos(yaw), 0, -np.sin(yaw))
    m.ball('rock_pale', c, 0.128, 0.115, 0.122, sides=8, rings=5, lumpy=0.06, seed=7, yaw=yaw)
    _limb(m, 'rock_pale', [c + f * 0.06 - UP * 0.025, c + f * 0.145 - UP * 0.045, c + f * 0.205 - UP * 0.062],
          [0.084, 0.064, 0.04], sides=5, seed=8, cap=True, wobble=0.06)
    _limb(m, 'rock_pale', [c + f * 0.03 - UP * 0.09, c + f * 0.13 - UP * 0.118, c + f * 0.19 - UP * 0.11],
          [0.046, 0.033, 0.022], sides=4, seed=9, wobble=0.06)
    for s in (-1, 1):
        e = c + f * 0.105 + rt * (s * 0.062) + UP * 0.008
        m.box('void', e, (0.064, 0.056, 0.055), yaw=yaw + s * 0.5)
        _limb(m, 'plaster_white', [c + f * 0.168 - UP * 0.066 + rt * (s * 0.03), c + f * 0.168 - UP * 0.125 + rt * (s * 0.032)],
              [0.014, 0.002], sides=4, seed=11 + s, wobble=0.0)
        # the two great horns, sweeping out, up and curling forward
        horn = [c + rt * (s * 0.09) + UP * 0.065 - f * 0.02,
                c + rt * (s * 0.2) + UP * 0.08 - f * 0.045,
                c + rt * (s * 0.285) + UP * 0.165 - f * 0.04,
                c + rt * (s * 0.305) + UP * 0.28 + f * 0.0,
                c + rt * (s * 0.25) + UP * 0.365 + f * 0.06]
        _limb(m, 'leather', horn, [0.058, 0.05, 0.038, 0.024, 0.008], sides=5, seed=12 + s, wobble=0.08)
    _patch(m, 'void', c + f * 0.203 - UP * 0.045, rt, UP, 0.03, 0.04, out=f)
    # two ravens: one above the skull, one perched on the boulder to the right
    _crow(m, v(-0.045, 0.475, 0.155), 1.25, yaw=0.5)
    _crow(m, v(0.25, 0.295, -0.14), 1.2, yaw=-1.25)
    return m


THINGS = (oak_gibbet, stocks, shrine, charnel, cairn, lantern, graves, charm, plague, barricade, chapel, lair)


def gloom(n):
    """The `n`th of the twelve."""
    return THINGS[int(n) % MANY]()


def bloodstream():
    """Two thin streams of blood from the mourner's eyes down his robe into the pool, in the basin's own place:
    the eyes as `art/sculpt.film` made them, turned as the basin is turned there."""
    m = Model()
    for a, b, c in (((0.152, 1.00, 0.088), (0.19, 0.76, 0.14), (0.26, 0.16, 0.26)),
                    ((0.088, 1.00, 0.152), (0.14, 0.76, 0.19), (0.26, 0.16, 0.26))):
        m.capsule('blood', v(*a), v(*b), 0.013, 0.010)
        m.capsule('blood', v(*b), v(*c), 0.010, 0.007)
    return m
