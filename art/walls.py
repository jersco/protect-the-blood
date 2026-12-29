"""The town wall, a piece to a tile: a palisade of sharpened logs, later a stone wall with a broad flagged walk on top
wide enough for two rows of soldiers, heavy buttresses and a crenellated parapet on both sides low enough to see over
from the waist; square towers at the corners and a gatehouse in the middle of each side. All of it stands twice as high
as a man or more. `along` is 'x' or 'z', the way the wall runs."""
import numpy as np

import gothic as G
import parts as P
import props as R
from mesh import Model, rng, v

PI = np.pi
# How the pieces are numbered, as the game chooses them. The elbow stands after the others in the game, whatever
# its place here: wood 10, stone 11, so that the stones above keep their numbers. The great gates follow: wood 12
# and 13, stone 14 and 15, three tiles wide with a tower at each side.
KINDS = ['straight_x', 'straight_z', 'corner', 'gate_x', 'gate_z', 'elbow', 'gatehouse_x', 'gatehouse_z']

# The height of the walk a soldier stands on, in tiles: 36 points of the map's for stone, 15 behind a palisade, and
# 29.394 points to a tile. `parapet.blood` has the same numbers.
STONE_WALK = 36.0 / 29.394
WOOD_WALK = 15.0 / 29.394
# How deep a stone wall is, and where its two rows stand either side of the middle; and where the one row of a palisade
# stands behind the middle, on its plank walk.
STONE_DEEP = 0.92
STONE_ROW = 0.16
WOOD_ROW = 0.24


def _waist(m, mat, y0, y1, low, high, skip=(), offset=(0.0, 0.0)):
    """A block from y0 to y1, its foot the rectangle `low` and its top `high`, each (x0, x1, z0, z1)."""
    (a0, a1, b0, b1), (c0, c1, d0, d1) = low, high
    faces = {
        '+z': ([(a0, y0, b1), (a1, y0, b1), (c1, y1, d1), (c0, y1, d1)], (0, 0, 1)),
        '-z': ([(a1, y0, b0), (a0, y0, b0), (c0, y1, d0), (c1, y1, d0)], (0, 0, -1)),
        '+x': ([(a1, y0, b1), (a1, y0, b0), (c1, y1, d0), (c1, y1, d1)], (1, 0, 0)),
        '-x': ([(a0, y0, b0), (a0, y0, b1), (c0, y1, d1), (c0, y1, d0)], (-1, 0, 0)),
        '+y': ([(c0, y1, d1), (c1, y1, d1), (c1, y1, d0), (c0, y1, d0)], (0, 1, 0)),
        '-y': ([(a0, y0, b0), (a1, y0, b0), (a1, y0, b1), (a0, y0, b1)], (0, -1, 0)),
    }
    for name, (pts, out) in faces.items():
        if name not in skip:
            m.poly(mat, pts, out=out, offset=offset)


def _stake(m, x, z, h, r, seed, mat='logs'):
    g = rng(seed)
    top = h * g.uniform(0.93, 1.08)
    m.cylinder(mat, (x, -0.02, z), r * g.uniform(0.9, 1.06), top, 7, top=False)
    m.cone('timber_pale', v(x, top - 0.02, z), r * 0.98, 0.09, 7)


def _palisade_run(m, a, b, h=1.0, seed=3):
    """Stakes from x=a to x=b along the x axis at z=0.10, with a plank walk behind them at WOOD_WALK, wide enough for
    one row at z=-WOOD_ROW, on posts and braces."""
    front, back = -0.11, -0.37
    face = 0.10
    r = 0.054
    n = max(1, int(round((b - a) / (r * 1.85))))
    step = (b - a) / n
    for i in range(n):
        _stake(m, a + step * (i + 0.5), face, h, step * 0.56, seed * 50 + i)
    for y in (h * 0.30, h * 0.72):
        m.beam('timber_dark', v(a, y, face - 0.06), v(b, y, face - 0.06), 0.042, 0.028)
    # the plank walk, its edge beams, and the posts and braces that carry it
    mid = (front + back) / 2
    m.box('planks', v((a + b) / 2, WOOD_WALK - 0.016, mid), (b - a, 0.03, front - back), offset=(a, 0))
    m.beam('timber_dark', v(a, WOOD_WALK - 0.045, front + 0.012), v(b, WOOD_WALK - 0.045, front + 0.012), 0.06, 0.055)
    m.beam('timber_dark', v(a, WOOD_WALK - 0.045, back + 0.022), v(b, WOOD_WALK - 0.045, back + 0.022), 0.06, 0.055)
    for x in np.arange(a + 0.125, b, 0.25):
        m.beam('timber', v(x, 0, back + 0.03), v(x, WOOD_WALK - 0.06, back + 0.03), 0.055)
        m.beam('timber_dark', v(x, 0.10, back + 0.035), v(x, WOOD_WALK - 0.085, front - 0.035), 0.034, 0.03)
    m.beam('timber_dark', v(a, 0.20, back + 0.03), v(b, 0.20, back + 0.03), 0.04, 0.035)


def _stone_run(m, a, b, seed=5, door=0.0):
    """A stone wall from x=a to x=b along the x axis: a battered foot, a body with stepped buttresses, a flagged walk at
    STONE_WALK wide enough for two rows, and a crenellated parapet along each side. The one toward +z is left open `door` to
    either side of the middle, where stairs come up."""
    g = rng(seed)
    mid, long = (a + b) / 2, b - a
    walk, half = STONE_WALK, STONE_DEEP / 2
    face, inner = 0.385, 0.32          # the wall's body, and where the parapets begin
    outer = inner + 0.13               # the parapets' outer faces
    # the sloped foot, the body over it, and the pale string course that carries the parapets
    _waist(m, 'fieldstone_dark', 0.0, 0.21, (a - 0.002, b + 0.002, -half, half), (a, b, -face, face), skip=('-y',))
    _waist(m, 'fieldstone', 0.20, walk - 0.05, (a, b, -face, face), (a, b, -face, face), skip=('-y',), offset=(mid * 0.7, 0))
    m.box('rock_pale', v(mid, walk - 0.04, 0), (long + 0.004, 0.036, outer * 2 + 0.01), skip=('-y',))
    # the walk: dark joints under pale flagstones in two rows, the middle of the wall between them
    m.box('cobble', v(mid, walk - 0.018, 0), (long + 0.004, 0.012, inner * 2), skip=('-y',))
    for i, x in enumerate((mid - 0.25, mid + 0.25)):
        for j, z in enumerate((-0.16, 0.16)):
            m.box('rock_pale' if (i + j) % 2 else 'rock', v(x, walk - 0.008, z), (0.474, 0.016, 0.296),
                  jitter=0.002, seed=seed * 31 + i * 2 + j, skip=('-y',))
    # a stepped buttress in the middle of each long side, from the foot up under the string course
    for s in (-1, 1):
        za, zb = sorted((s * face, s * half))
        _waist(m, 'ashlar', 0.12, 0.62, (mid - 0.14, mid + 0.14, za, zb), (mid - 0.14, mid + 0.14, za, zb),
               skip=('-y',), offset=(mid, 0.3))
        za2, zb2 = sorted((s * face, s * (half - 0.03)))
        _waist(m, 'rock_pale', 0.62, 0.71, (mid - 0.14, mid + 0.14, za, zb), (mid - 0.103, mid + 0.103, za2, zb2))
        _waist(m, 'ashlar', 0.70, walk - 0.055, (mid - 0.103, mid + 0.103, za2, zb2), (mid - 0.103, mid + 0.103, za2, zb2),
               skip=('-y',), offset=(mid, 0.6))
        # little corbels carrying the parapet out over the wall
        for dx in (-0.40, -0.25, 0.25, 0.40):
            za3, zb3 = sorted((s * (face - 0.01), s * 0.445))
            _waist(m, 'ashlar', walk - 0.095, walk - 0.05, (mid + dx - 0.035, mid + dx + 0.035, za3, zb3),
                   (mid + dx - 0.025, mid + dx + 0.025, za3, zb3))
    # the parapets: a low wall with a coping, and four merlons a tile, low enough to see over from the waist
    sill = walk + 0.10
    for s in (-1, 1):
        z = s * (inner + outer) / 2
        gap = door if s > 0 else 0.0
        for left, right in ((a, mid - gap), (mid + gap, b)) if gap else ((a, b),):
            m.box('ashlar', v((left + right) / 2, (walk - 0.03 + sill) / 2, z), (right - left, sill - walk + 0.03, outer - inner),
                  skip=('-y',), offset=(mid, 0.2))
            m.box('rock_pale', v((left + right) / 2, sill + 0.013, z), (right - left, 0.026, outer - inner + 0.02))
        for i in range(4):
            x = mid - 0.375 + i * 0.25
            if abs(x - mid) < gap:
                continue
            m.box('ashlar', v(x, sill + 0.026 + 0.07, z), (0.14, 0.14, outer - inner), jitter=0.004,
                  seed=seed * 9 + i + int(z * 100), offset=(g.random(), g.random()), skip=('-y',))
            m.box('rock_pale', v(x, sill + 0.026 + 0.14 + 0.011, z), (0.156, 0.022, outer - inner + 0.02))
    # arrow slits and their sills on both long faces, between the buttress and the ends
    for s in (-1, 1):
        for dx in (-0.27, 0.27):
            m.box('void', v(mid + dx, 0.72, s * (face + 0.004)), (0.026, 0.13, 0.01))
            m.box('rock_pale', v(mid + dx, 0.648, s * (face + 0.008)), (0.07, 0.024, 0.03))


def straight(age, seed=3):
    m = Model()
    if age == 1:
        _palisade_run(m, -0.5, 0.5, seed=seed)
    else:
        _stone_run(m, -0.5, 0.5, seed=seed)
    g = rng(seed, 3)
    for i in range(7):
        R.tuft(m, (g.uniform(-0.46, 0.46), 0, g.choice([-1, 1]) * g.uniform(0.47, 0.53)), g.uniform(0.05, 0.08), seed * 7 + i)
    return m


def opened():
    """A straight piece of stone whose inner side, +z, is open for stairs."""
    m = Model()
    _stone_run(m, -0.5, 0.5, seed=3, door=0.18)
    return m


def _wood_tower(m, at, w, h, seed, flag=True):
    """A square watch platform on corner posts over a boarded blockhouse, under a thatch; its floor stands `h` high
    and is `w` wide, its timber body nearly a tile across so that a palisade joins it on any side."""
    x, y, z = at
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.beam('logs', v(x + sx * (w / 2 - 0.055), 0, z + sz * (w / 2 - 0.055)),
                   v(x + sx * (w / 2 - 0.10), h + 0.42, z + sz * (w / 2 - 0.10)), 0.09)
    m.box('planks_dark', v(x, h * 0.42, z), (w - 0.07, h * 0.84, w - 0.07), skip=('-y',), turn=True)
    P.frame(m, x, z, w - 0.07, w - 0.07, 0.06, h * 0.84, 'timber_dark', 0.055, 0.32, seed, sides=('+x', '+z', '-x', '-z'))
    for d in (-1, 1):
        m.beam('timber_dark', v(x - w * 0.46, h - 0.06, z + d * w * 0.44), v(x + w * 0.46, h - 0.06, z + d * w * 0.44), 0.065)
        m.beam('timber_dark', v(x + d * w * 0.44, h - 0.06, z - w * 0.46), v(x + d * w * 0.44, h - 0.06, z + w * 0.46), 0.065)
    m.box('planks', v(x, h, z), (w, 0.05, w))
    for d, wide in ((v(0, 0, 1), (w, 0.15, 0.028)), (v(1, 0, 0), (0.028, 0.15, w)),
                    (v(0, 0, -1), (w, 0.15, 0.028)), (v(-1, 0, 0), (0.028, 0.15, w))):
        m.box('planks', v(x, h + 0.10, z) + d * (w * 0.52 - 0.014), wide, turn=True)
    G.spire(m, (x, h + 0.32, z), w * 0.40, 0.78, 'thatch', 4, 'timber_dark', flag=(0.36, 0.32, 0.20, 0.15, 1.0) if flag else None,
            crockets=False, top=0.1)


def corner(age, seed=8):
    m = Model()
    if age == 1:
        _wood_tower(m, (0, 0, 0), 1.05, 1.36, seed)
        return m
    w, top, half = 1.0, 2.0, 0.53
    # a battered foot and a square body, with dressed corners and two string courses
    _waist(m, 'fieldstone_dark', 0.0, 0.24, (-half, half, -half, half), (-w / 2, w / 2, -w / 2, w / 2), skip=('-y',))
    m.box('fieldstone', v(0, (0.22 + top) / 2, 0), (w, top - 0.22, w), skip=('-y',), offset=(0.3, 0.2))
    P.quoins(m, 0, 0, w, w, 0.26, top - 0.03, 'ashlar', seed)
    for y in (0.86, 1.42):
        m.box('rock_pale', v(0, y, 0), (w + 0.05, 0.045, w + 0.05))
    # corbels under a projecting gallery, and its merlons round all four sides
    for f in P.faces(0, 0, w, w):
        for u in (-0.36, -0.12, 0.12, 0.36):
            m.box('ashlar', f.p(u, top - 0.05, 0.035), (0.075, 0.10, 0.075), yaw=f.yaw, jitter=0.004, seed=int(u * 53) + 90)
    g = w + 0.10
    m.box('rock_pale', v(0, top + 0.02, 0), (g + 0.02, 0.045, g + 0.02))
    m.box('ashlar', v(0, top + 0.135, 0), (g, 0.18, g), skip=('-y',), offset=(0.4, 0.1))
    for f in P.faces(0, 0, g, g):
        for u in (-0.37, 0.0, 0.37):
            m.box('ashlar', f.p(u, top + 0.225 + 0.07, -0.06), (0.16, 0.14, 0.11), yaw=f.yaw, jitter=0.004, seed=int(u * 71) + 91)
            m.box('rock_pale', f.p(u, top + 0.225 + 0.14 + 0.011, -0.06), (0.178, 0.022, 0.13), yaw=f.yaw)
    # tall lit windows and slits on the two faces the eye sees, and a banner on each
    for f in (P.Face('+z', 0, 0, w, w), P.Face('+x', 0, 0, w, w)):
        G.lancet(m, f, 0.0, 0.82, 0.085, 0.27, 'rock_pale')
        m.box('void', f.p(0, 0.43, 0.008), (0.035, 0.15, 0.012), yaw=f.yaw)
        m.box('rock_pale', f.p(0, 0.34, 0.03), (0.085, 0.024, 0.05), yaw=f.yaw)
        P.banner(m, f, 0.0, 1.92, 0.21, 0.54)
    G.spire(m, (0, top + 0.08, 0), 0.43, 0.94, 'slate', 8, flag=(0.30, 0.34, 0.21, 0.25, 2.0))
    return m


def elbow(age, seed=21):
    """A plain corner joint as high as the wall: stakes all round a palisade corner, or a stone block with the walk
    going round it and battlements on every side, and no roof. It is the same from every side, so a turn, a meeting
    of walls and an end all look right on it."""
    m = Model()
    if age == 1:
        edge, r = 0.30, 0.054
        n = max(1, int(round((edge * 2) / (r * 1.85))))
        step = (edge * 2) / n
        for i in range(n):
            u = -edge + step * (i + 0.5)
            _stake(m, u, edge, 1.0, step * 0.56, seed * 31 + i)
            _stake(m, u, -edge, 1.0, step * 0.56, seed * 37 + i)
            _stake(m, edge, u, 1.0, step * 0.56, seed * 41 + i)
            _stake(m, -edge, u, 1.0, step * 0.56, seed * 43 + i)
        for y in (0.30, 0.72):
            for s in (-1, 1):
                m.beam('timber_dark', v(-edge, y, s * (edge - 0.06)), v(edge, y, s * (edge - 0.06)), 0.042, 0.028)
                m.beam('timber_dark', v(s * (edge - 0.06), y, -edge), v(s * (edge - 0.06), y, edge), 0.042, 0.028)
        # the plank walk across the corner, on posts at its corners
        m.box('planks', v(0, WOOD_WALK - 0.016, 0), (0.62, 0.03, 0.62), offset=(0.1, 0.2))
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.beam('timber', v(sx * 0.27, 0, sz * 0.27), v(sx * 0.27, WOOD_WALK, sz * 0.27), 0.055)
        return m
    walk, half = STONE_WALK, STONE_DEEP / 2
    face, inner, outer = 0.385, 0.32, 0.45
    _waist(m, 'fieldstone_dark', 0.0, 0.21, (-half, half, -half, half), (-face, face, -face, face), skip=('-y',))
    _waist(m, 'fieldstone', 0.20, walk - 0.05, (-face, face, -face, face), (-face, face, -face, face), skip=('-y',), offset=(0.2, 0.3))
    m.box('rock_pale', v(0, walk - 0.04, 0), (outer * 2 + 0.01, 0.036, outer * 2 + 0.01), skip=('-y',))
    m.box('cobble', v(0, walk - 0.018, 0), (inner * 2, 0.012, inner * 2), skip=('-y',))
    for i, x in enumerate((-0.16, 0.16)):
        for j, z in enumerate((-0.16, 0.16)):
            m.box('rock_pale' if (i + j) % 2 else 'rock', v(x, walk - 0.008, z), (0.296, 0.016, 0.296),
                  jitter=0.002, seed=seed * 31 + i * 2 + j, skip=('-y',))
    # stepped corner buttresses, and the battlements on all four sides
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = sx * face, sz * face
            za, zb = sorted((sz * face, sz * half))
            _waist(m, 'ashlar', 0.12, 0.62, (cx - 0.11, cx + 0.11, za, zb), (cx - 0.11, cx + 0.11, za, zb),
                   skip=('-y',), offset=(cx, 0.3))
    sill = walk + 0.10
    for s in (-1, 1):
        z = s * (inner + outer) / 2
        m.box('ashlar', v(0, (walk - 0.03 + sill) / 2, z), (outer * 2, sill - walk + 0.03, outer - inner),
              skip=('-y',), offset=(0.2, 0.2))
        m.box('rock_pale', v(0, sill + 0.013, z), (outer * 2 + 0.02, 0.026, outer - inner + 0.02))
        x = s * (inner + outer) / 2
        m.box('ashlar', v(x, (walk - 0.03 + sill) / 2, 0), (outer - inner, sill - walk + 0.03, outer * 2),
              skip=('-y',), offset=(0.2, 0.2))
        m.box('rock_pale', v(x, sill + 0.013, 0), (outer - inner + 0.02, 0.026, outer * 2 + 0.02))
        for u in (-0.25, 0.25):
            m.box('ashlar', v(u, sill + 0.026 + 0.07, z), (0.14, 0.14, outer - inner), jitter=0.004,
                  seed=seed * 9 + int(u * 100), skip=('-y',))
            m.box('rock_pale', v(u, sill + 0.026 + 0.14 + 0.011, z), (0.156, 0.022, outer - inner + 0.02))
            m.box('ashlar', v(z, sill + 0.026 + 0.07, u), (outer - inner, 0.14, 0.14), jitter=0.004,
                  seed=seed * 13 + int(u * 100), skip=('-y',))
            m.box('rock_pale', v(z, sill + 0.026 + 0.14 + 0.011, u), (outer - inner + 0.02, 0.022, 0.156))
    return m


def _turned(piece):
    """A piece made along x, turned to run along z with its outer face to +x."""
    m = Model()
    m.merge(piece, (0, 0, 0), PI / 2)
    return m


def gate(age, seed=12):
    """Along x, the way through along z: high enough for a rider with his lance up."""
    return _gate(age, seed)


def _arch(m, face_out, z, spring, w, mat='ashlar', thick=0.055, depth=0.07, n=5):
    """A pointed arch of stone over an opening `w` wide in the plane of z, both halves."""
    for s in (-1, 1):
        pts = [v(s * (w / 2 - w * np.cos(a)), spring + w * np.sin(a), z) for a in np.linspace(0, PI / 3, n + 1)]
        for a, b in zip(pts, pts[1:]):
            m.beam(mat, a, b, thick, depth, up=(0, 0, face_out))


def _stone_gate(m, seed):
    """Two tall towers either side of a pointed gate, a crenellated gallery over it and the town's cloth."""
    tw, tx, deep = 0.336, 0.342, 0.90
    top = 2.02
    for s in (-1, 1):
        cx = s * tx
        _waist(m, 'fieldstone_dark', 0.0, 0.21, (cx - 0.195, cx + 0.195, -0.47, 0.47),
               (cx - 0.17, cx + 0.17, -deep / 2, deep / 2), skip=('-y',))
        m.box('fieldstone', v(cx, (0.19 + top) / 2, 0), (tw, top - 0.19, deep), skip=('-y',), offset=(s * 0.4, 0))
        P.quoins(m, cx, 0, tw, deep, 0.23, top - 0.04, 'ashlar', seed + s)
        m.box('rock_pale', v(cx, top + 0.02, 0), (tw + 0.05, 0.045, deep + 0.05))
        # the projecting gallery and its merlons
        gx, gz = tw + 0.08, deep + 0.08
        m.box('ashlar', v(cx, top + 0.135, 0), (gx, 0.18, gz), skip=('-y',), offset=(0.2, 0.1))
        for f in P.faces(cx, 0, gx, gz):
            us = (-0.33, 0.0, 0.33) if f.wide > 0.6 else (-0.105, 0.105)
            for u in us:
                m.box('ashlar', f.p(u, top + 0.225 + 0.07, -0.05), (0.15, 0.14, 0.10), yaw=f.yaw, jitter=0.004,
                      seed=int(u * 67) + 92)
                m.box('rock_pale', f.p(u, top + 0.225 + 0.14 + 0.011, -0.05), (0.168, 0.022, 0.12), yaw=f.yaw)
        P.hip_roof(m, cx, 0, tw, deep, top + 0.36, 0.70, 'slate', 0.05, seed + s + 3, ridge='lead', finial='iron')
        front = P.Face('+z', cx, 0, tw, deep)
        G.lancet(m, front, 0.0, 0.92, 0.085, 0.22, 'rock_pale')
        P.banner(m, front, 0.0, 1.82, 0.16, 0.56)
        if s > 0:
            G.lancet(m, P.Face('+x', cx, 0, tw, deep), 0.0, 0.98, 0.075, 0.22, 'rock_pale')
    # the gate itself: a block with a pointed passage, filled by dark behind its arched door
    gw, gd = 0.36, 0.92
    spring, ow = 0.86, 0.28
    apex = spring + ow * 0.866
    high = 1.64
    m.box('fieldstone', v(0, (apex + high) / 2, 0), (gw, high - apex, gd), skip=('-y',), offset=(0.5, 0.2))
    for s in (-1, 1):
        m.box('fieldstone', v(s * (ow / 2 + gw / 2) / 2, spring / 2, 0), (gw / 2 - ow / 2, spring, gd), skip=('-y',),
              offset=(s * 0.3, 0.1))
    # the spandrels above the arch, on both faces
    arch = [(ow / 2 - ow * np.cos(a), ow * np.sin(a)) for a in np.linspace(0, PI / 3, 6)]
    for s in (-1, 1):
        z = s * (gd / 2 + 0.002)
        for side in (-1, 1):
            corner = v(side * gw / 2, spring, z)
            rim = [corner, v(side * gw / 2, high, z), v(0, high, z), v(0, apex, z)]
            rim += [v(side * x, spring + y, z) for x, y in arch[:-1]]
            for a, b in zip(rim[1:], rim[2:]):
                m.poly('fieldstone', [corner, a, b], out=(0, 0, s), offset=(0.2, 0.3))
        _arch(m, s, s * (gd / 2 + 0.02), spring, ow)
        for side in (-1, 1):
            m.box('ashlar', v(side * (ow / 2 + 0.022), spring / 2, z + s * 0.02), (0.055, spring, 0.05), offset=(0, 0))
    # the dark tunnel, the door with its bands, and the raised portcullis
    m.box('void', v(0, (apex + 0.02) / 2, -0.11), (ow + 0.04, apex + 0.02, 0.62))
    m.box('planks', v(0, (spring - 0.01) / 2, 0.24), (ow - 0.03, spring - 0.01, 0.03), turn=True)
    m.box('void', v(0, (spring - 0.01) / 2, 0.257), (0.012, spring - 0.02, 0.008))
    for y in (0.20, 0.62):
        m.box('iron', v(0, y, 0.26), (ow - 0.05, 0.024, 0.01))
    for i in range(4):
        x = -0.075 + i * 0.05
        m.box('ashlar', v(x, 0.935, 0.255), (0.032, 0.09, 0.045), jitter=0.003, seed=40 + i)
    # the crenellated gallery and the town's flag over the gate
    m.box('rock_pale', v(0, high + 0.022, 0), (gw + 0.05, 0.045, gd + 0.05))
    for s in (-1, 1):
        for i in range(4):
            x = -0.135 + i * 0.09
            m.box('ashlar', v(x, high + 0.045 + 0.068, s * (gd / 2 - 0.07)), (0.065, 0.135, 0.11), jitter=0.003,
                  seed=seed + i + int(s * 3))
            m.box('rock_pale', v(x, high + 0.045 + 0.135 + 0.011, s * (gd / 2 - 0.07)), (0.08, 0.022, 0.13))
    P.flag(m, v(0, high + 0.08, 0), 0.52, 0.30, 0.20, 0.15, 0.5)


def _gate(age, seed):
    m = Model()
    if age == 1:
        for s in (-1, 1):
            for x in (0.40, 0.47):
                _stake(m, s * x, 0.10, 0.78, 0.062, seed + int(x * 10) + s)
            m.beam('logs', v(s * 0.27, 0, 0.04), v(s * 0.27, 1.0, 0.04), 0.09)
        m.beam('timber_dark', v(-0.36, 0.78, 0.04), v(0.36, 0.78, 0.04), 0.085)
        P.gable_roof(m, 0, 0.02, 0.68, 0.52, 1.04, 0.30, 'thatch', 'x', 0.1, 0.06, seed, gable='planks', thatch=True)
        m.box('planks', v(0, 0.88, 0.10), (0.54, 0.18, 0.10), turn=True)
        for s in (-1, 1):
            m.box('planks_dark', v(s * 0.088, 0.35, 0.11), (0.172, 0.70, 0.04), turn=True)
            for y in (0.17, 0.52):
                m.box('iron', v(s * 0.088, y, 0.134), (0.16, 0.022, 0.008))
        P.banner(m, P.Face('+z', 0, 0.34, 0.56, 0.1), 0.0, 1.0, 0.15, 0.24)
        return m
    _stone_gate(m, seed)
    return m


def _gate_arch(m, s):
    """A shallow pointed arch ring on one face of the gate passage, springing at 0.95 tiles to a crown at 1.30."""
    z = s * 0.48
    pts = []
    for i in range(9):
        a = PI - i * PI / 8
        pts.append(v(0.78 * np.cos(a), 0.95 + 0.35 * np.sin(a), z))
    for a, b in zip(pts, pts[1:]):
        m.beam('ashlar', a, b, 0.10, 0.07, up=(0, 0, s))


def gatehouse(age, seed=31):
    """The great gate along x, the way through along z: two towers three tiles apart in all, an arch 1.56 tiles
    wide with 1.30 tiles (38 points) clear under its crown, and a battlemented walk over it between the towers.
    In wood, log towers with a roofed plank bridge over the passage. The doors and portcullis are separate
    shapes (`gate_leaf`, `portcullis`), hung by the game."""
    m = Model()
    if age == 1:
        for s in (-1, 1):
            _wood_tower(m, (s * 1.14, 0, 0), 0.84, 1.62, seed + s)
        # the roofed bridge: a plank floor at 1.42 tiles on posts at the passage sides, rails, and a thatch roof
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.beam('logs', v(sx * 0.68, 0, sz * 0.36), v(sx * 0.68, 1.42, sz * 0.36), 0.09)
        m.box('planks', v(0, 1.42, 0), (1.72, 0.05, 0.88), offset=(0.3, 0.1))
        for s in (-1, 1):
            m.box('timber_dark', v(0, 1.36, s * 0.40), (1.72, 0.07, 0.06))
            m.box('planks', v(0, 1.66, s * 0.42), (1.72, 0.34, 0.035), turn=True)
            for u in (-0.72, -0.24, 0.24, 0.72):
                m.beam('timber_dark', v(u, 1.42, s * 0.40), v(u, 1.84, s * 0.40), 0.05)
        P.gable_roof(m, 0, 0, 2.62, 1.0, 1.88, 0.44, 'thatch', 'x', 0.08, 0.06, seed, gable='planks', thatch=True)
        return m
    tw, tx, deep, top = 0.80, 1.18, 0.92, 2.08
    for s in (-1, 1):
        cx = s * tx
        _waist(m, 'fieldstone_dark', 0.0, 0.24, (cx - 0.44, cx + 0.44, -0.47, 0.47),
               (cx - tw / 2, cx + tw / 2, -deep / 2, deep / 2), skip=('-y',))
        m.box('fieldstone', v(cx, (0.22 + top) / 2, 0), (tw, top - 0.22, deep), skip=('-y',), offset=(s * 0.4, 0.2))
        P.quoins(m, cx, 0, tw, deep, 0.26, top - 0.03, 'ashlar', seed + s)
        for y in (0.90, 1.52):
            m.box('rock_pale', v(cx, y, 0), (tw + 0.05, 0.045, deep + 0.05))
        # corbels, a projecting gallery with merlons, and a slate hip roof over it
        for f in P.faces(cx, 0, tw, deep):
            for u in (-0.27, 0.0, 0.27):
                m.box('ashlar', f.p(u, top - 0.05, 0.035), (0.075, 0.10, 0.075), yaw=f.yaw, jitter=0.004, seed=int(u * 53) + 90)
        g = tw + 0.10
        m.box('rock_pale', v(cx, top + 0.02, 0), (g + 0.02, 0.045, deep + 0.10))
        m.box('ashlar', v(cx, top + 0.135, 0), (g, 0.18, deep + 0.10), skip=('-y',), offset=(0.4, 0.1))
        for f in P.faces(cx, 0, g, deep + 0.10):
            us = (-0.27, 0.0, 0.27) if f.wide > 0.6 else (-0.18, 0.18)
            for u in us:
                m.box('ashlar', f.p(u, top + 0.225 + 0.07, -0.06), (0.16, 0.14, 0.11), yaw=f.yaw, jitter=0.004, seed=int(u * 71) + 91)
                m.box('rock_pale', f.p(u, top + 0.225 + 0.14 + 0.011, -0.06), (0.178, 0.022, 0.13), yaw=f.yaw)
        P.hip_roof(m, cx, 0, tw, deep, top + 0.30, 0.60, 'slate', 0.05, seed + s + 3, ridge='lead', finial='iron')
        front = P.Face('+z', cx, 0, tw, deep)
        G.lancet(m, front, 0.0, 1.05, 0.085, 0.24, 'rock_pale')
        m.box('void', front.p(0, 0.48, 0.008), (0.035, 0.15, 0.012), yaw=front.yaw)
        P.banner(m, front, 0.0, 1.95, 0.18, 0.5)
        if s > 0:
            G.lancet(m, P.Face('+x', cx, 0, tw, deep), 0.0, 1.1, 0.075, 0.22, 'rock_pale')
    # the bridge over the arch: its walk at 1.77 tiles (52 points), battlements on both faces
    bw, walk, y0 = 2 * tx, 1.77, 1.30
    m.box('fieldstone', v(0, (y0 + walk) / 2, 0), (bw, walk - y0, deep), skip=('-y',), offset=(0.5, 0.25))
    m.box('rock_pale', v(0, walk - 0.04, 0), (bw + 0.04, 0.036, deep + 0.10), skip=('-y',))
    m.box('cobble', v(0, walk - 0.018, 0), (bw - 0.7, 0.012, 0.64), skip=('-y',))
    for i, x in enumerate((-0.42, 0.42)):
        for j, z in enumerate((-0.16, 0.16)):
            m.box('rock_pale' if (i + j) % 2 else 'rock', v(x, walk - 0.008, z), (0.8, 0.016, 0.296),
                  jitter=0.002, seed=seed * 31 + i * 2 + j, skip=('-y',))
    sill = walk + 0.10
    for s in (-1, 1):
        z = s * 0.385
        m.box('ashlar', v(0, (walk - 0.03 + sill) / 2, z), (bw - 0.6, sill - walk + 0.03, 0.13), skip=('-y',), offset=(0.2, 0.2))
        m.box('rock_pale', v(0, sill + 0.013, z), (bw - 0.58, 0.026, 0.15))
        for u in (-0.62, -0.21, 0.21, 0.62):
            m.box('ashlar', v(u, sill + 0.026 + 0.07, z), (0.14, 0.14, 0.13), jitter=0.004, seed=seed * 9 + int(u * 100), skip=('-y',))
            m.box('rock_pale', v(u, sill + 0.026 + 0.14 + 0.011, z), (0.156, 0.022, 0.15))
    # arch rings on both faces, and the dark groove the portcullis rises into
    for s in (-1, 1):
        _gate_arch(m, s)
        m.box('void', v(0, 1.16, s * (deep / 2 + 0.004)), (1.52, 0.30, 0.02))
    return m


def gate_leaf():
    """One leaf of the great doors: five planks with beams and iron bands, hinged at its left edge (x=0) and
    0.78 tiles wide, so that two hung a tile apart meet in the middle of the arch."""
    m = Model()
    for i in range(5):
        m.box('planks', v(0.078 + i * 0.156, 0.59, 0), (0.148, 1.18, 0.05), turn=True, offset=(i * 0.13, 0.05))
    for y in (0.22, 0.59, 0.96):
        m.box('timber_dark', v(0.39, y, 0.038), (0.78, 0.09, 0.035))
    for y in (0.30, 0.88):
        m.box('iron', v(0.39, y, 0.058), (0.78, 0.04, 0.014))
    for y in (0.30, 0.59, 0.88):
        for x in (0.12, 0.39, 0.66):
            m.box('iron', v(x, y, 0.062), (0.035, 0.035, 0.016))
    m.box('iron', v(0.70, 0.59, 0.07), (0.05, 0.16, 0.03))
    return m


def portcullis():
    """The iron-toothed grid that drops in the arch: 1.5 tiles wide, hung from its top beam, foot at its teeth."""
    m = Model()
    for i in range(9):
        x = -0.72 + i * 0.18
        m.box('iron', v(x, 0.72, 0), (0.045, 1.32, 0.045))
        m.box('iron', v(x, 0.03, 0), (0.05, 0.10, 0.05))
    for y in (0.30, 0.68, 1.06):
        m.box('iron', v(0, y, 0.02), (1.5, 0.055, 0.04))
    m.box('timber_dark', v(0, 1.40, 0), (1.58, 0.09, 0.07))
    return m


def piece(age, n):
    """Piece `n` of `KINDS`."""
    kind = KINDS[n]
    if kind == 'straight_x':
        return straight(age, 3)
    if kind == 'straight_z':
        return _turned(straight(age, 5))
    if kind == 'corner':
        return corner(age)
    if kind == 'gate_x':
        return gate(age)
    if kind == 'gate_z':
        return _turned(gate(age, 17))
    if kind == 'gatehouse_x':
        return gatehouse(age)
    if kind == 'gatehouse_z':
        return _turned(gatehouse(age, 41))
    return elbow(age)
