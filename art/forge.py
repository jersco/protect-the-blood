"""The two workshops of iron, each on 2 by 2 tiles: the smelter, a bloomery furnace with its lean-to, and the smithy,
a narrow forge house with an open front under a porch roof. Both have three ages: rough timber and thatch, framed
stone and shingle, pale cut stone and slate."""
import numpy as np

import gothic as G
import parts as P
import props as R
from mesh import Model, rng, unit, v, UP

PI = np.pi


def _tufts(m, g, half, seed, n=20, keep=None):
    for i in range(n):
        x, z = g.uniform(-half, half), g.uniform(-half, half)
        if keep is None or keep(x, z):
            R.tuft(m, v(x, 0, z), g.uniform(0.05, 0.09), seed * 70 + i)


# -- smelter -----------------------------------------------------------------------------------------------------

# The furnace's outline by age: (radius, height), from the foot to the lip of the chimney.
_BLOOM = {
    1: [(0.57, 0.0), (0.58, 0.10), (0.55, 0.24), (0.52, 0.42), (0.48, 0.63), (0.43, 0.86), (0.38, 1.06),
        (0.30, 1.26), (0.24, 1.42), (0.22, 1.66), (0.21, 1.82), (0.25, 1.88)],
    2: [(0.57, 0.0), (0.58, 0.11), (0.55, 0.25), (0.51, 0.42), (0.47, 0.64), (0.43, 0.88), (0.38, 1.08),
        (0.30, 1.28), (0.25, 1.44), (0.23, 1.70), (0.22, 1.84), (0.26, 1.90)],
    3: [(0.56, 0.10), (0.55, 0.28), (0.52, 0.44), (0.49, 0.66), (0.45, 0.90), (0.40, 1.10),
        (0.32, 1.30), (0.26, 1.46), (0.24, 1.72), (0.23, 1.84), (0.27, 1.90)],
}


def _radius(age, y):
    prof = _BLOOM[age]
    return float(np.interp(y, [p[1] for p in prof], [p[0] for p in prof]))


def _arch_half(w, pointed):
    """The right half of an arch over an opening `w` wide, from its spring to its point: (across, up)."""
    if pointed:
        return [(-w / 2 + w * np.cos(a), w * np.sin(a)) for a in np.linspace(0, PI / 3, 6)]
    return [(w / 2 * np.cos(a), w / 2 * np.sin(a)) for a in np.linspace(0, PI / 2, 6)]


def _arched(m, mat, f, u, y0, spring, w, out, pointed=False):
    """The arched face of an opening, from its sill `y0` up to its spring and round or pointed over it."""
    half = _arch_half(w, pointed)
    right = [(u + dx, spring + dy) for dx, dy in half]
    left = [(u - dx, spring + dy) for dx, dy in half]
    ring = [(u - w / 2, y0), (u + w / 2, y0)] + right + left[::-1][1:]
    mid = (u, (y0 + spring + half[-1][1]) / 2)
    for a, b in zip(ring, ring[1:] + ring[:1]):
        m.poly(mat, [f.p(mid[0], mid[1], out), f.p(a[0], a[1], out), f.p(b[0], b[1], out)], out=f.n)


def _arch_trim(m, mat, f, u, y0, spring, w, out, thick=0.09, pointed=False):
    """Stone jambs and the arch of voussoirs about an opening."""
    half = _arch_half(w + thick * 0.6, pointed)
    for s in (-1, 1):
        m.box(mat, f.p(u + s * (w / 2 + thick * 0.55), (y0 + spring) / 2, out), (thick, spring - y0 + 0.02, thick * 1.2),
              yaw=f.yaw, jitter=0.004, seed=int(40 + s + w * 100))
        pts = [f.p(u + s * dx, spring + dy, out) for dx, dy in half]
        for a, b in zip(pts, pts[1:]):
            m.beam(mat, a, b, thick, up=f.n)
    m.box(mat, f.p(u, spring + half[-1][1] + thick * 0.16, out + 0.012), (thick * 1.15, thick * 1.05, thick * 1.25), yaw=f.yaw)


def _bands(m, fx, fz, age, levels):
    """Iron hoops about the furnace, each with rivets on the sides the eye sees."""
    for y in levels:
        r = _radius(age, y + 0.035) + 0.012
        m.lathe('iron', v(fx, y, fz), [(r - 0.02, 0.0), (r + 0.028, 0.014), (r + 0.028, 0.056), (r - 0.02, 0.07)], 14, True)
        for t in (0.2, 0.68, 1.16, 1.5):
            p = v(fx + np.cos(t) * (r + 0.036), y + 0.035, fz + np.sin(t) * (r + 0.036))
            m.box('iron', p, (0.055, 0.045, 0.04), yaw=-t + PI / 2)


def _bellows(m, at, seed=0):
    """Great leather bellows on a timber frame, its iron nozzle toward -x."""
    q = Model()
    for sx in (-1, 1):
        for sz in (-1, 1):
            q.beam('timber_dark', v(sx * 0.17, 0, sz * 0.14), v(sx * 0.15, 0.33, sz * 0.11), 0.055)
        q.box('timber', v(0, 0.325, sx * 0.11), (0.42, 0.05, 0.06))
        q.beam('timber_dark', v(sx * 0.17, 0.06, 0.14), v(sx * 0.17, 0.06, -0.14), 0.04)
        q.beam('timber_dark', v(sx * 0.17, 0.06, -0.14), v(sx * 0.15, 0.30, -0.11), 0.04)
    q.box('planks_dark', v(0, 0.365, 0), (0.44, 0.04, 0.31))
    for sz in (-1, 1):
        q.beam('timber', v(0.20, 0.33, sz * 0.155), v(0.20, 0.60, sz * 0.155), 0.05)
    q.beam('planks_dark', v(-0.21, 0.42, 0), v(0.21, 0.635, 0), 0.32, 0.05, up=UP)
    q.beam('timber', v(0.21, 0.64, 0), v(0.40, 0.73, 0), 0.045)
    q.ball('timber_pale', v(0.41, 0.735, 0), 0.038, sides=8, rings=5)
    # the leather gathered between the boards, in two folds a side
    for sz in (-1, 1):
        for k, (xa, xb) in enumerate(((-0.21, 0.0), (0.0, 0.21))):
            ya, yb = 0.385 + (xa + 0.21) * 0.51, 0.385 + (xb + 0.21) * 0.51
            zm, xm, ym = sz * (0.245 if k == 0 else 0.22), (xa + xb) / 2, (ya + yb) / 2 + 0.015
            q.poly('leather', [v(xa, 0.385, sz * 0.13), v(xb, 0.385, sz * 0.13), v(xm, ym, zm)], out=v(0, 0.05, sz))
            q.poly('leather', [v(xb, 0.385, sz * 0.13), v(xb, yb, sz * 0.13), v(xm, ym, zm)], out=v(0, 0.1, sz))
            q.poly('leather', [v(xa, ya, sz * 0.13), v(xm, ym, zm), v(xb, yb, sz * 0.13), v(xb, yb + 0.02, sz * 0.15),
                               v(xa, ya + 0.02, sz * 0.15)], out=v(0, 0.35, sz))
    q.poly('leather', [v(-0.21, 0.385, -0.155), v(-0.21, 0.385, 0.155), v(-0.21, 0.445, 0.155), v(-0.21, 0.445, -0.155)],
           out=(-1, 0.1, 0))
    # the iron nozzle into the furnace, with a collar where it leaves the leather
    q.beam('iron', v(-0.18, 0.44, 0), v(-0.42, 0.52, 0), 0.07)
    q.beam('steel', v(-0.42, 0.52, 0), v(-0.58, 0.575, 0), 0.055)
    q.box('iron', v(-0.21, 0.44, 0), (0.05, 0.14, 0.14))
    m.merge(q, at, 0.0)


def _heap(m, at, seed, mat='rock_brown', r=0.21, h=0.15, n=18, glint=None, base='soil'):
    """A mound of ore or charcoal: a low core with broken lumps heaped over it."""
    g = rng(seed, 61)
    at = np.asarray(at, np.float64)
    m.lathe(base, at, [(r * 0.96, 0.0), (r * 0.94, 0.04), (r * 0.55, h * 0.62), (0.0, h * 0.8)], 10, True, lumpy=0.1, seed=seed)
    for i in range(n):
        t = g.uniform(0, 2 * PI)
        q = g.uniform(0.12, 1.0) ** 0.75
        rr = r * 0.88 * q
        y = 0.05 + h * 0.72 * (1 - q * q) * g.uniform(0.75, 1.08)
        size = g.uniform(0.05, 0.085) * (1 - 0.22 * q)
        side = glint if (glint and i % 4 == 0) else mat
        m.rock(side, at + v(np.cos(t) * rr, y, np.sin(t) * rr), size, size * 0.8, size * 0.9, seed * 13 + i, 0.24, 2)
    for i in range(4):
        t = g.uniform(0, 2 * PI)
        p = at + v(np.cos(t) * r * 1.12, 0.03, np.sin(t) * r * 1.12)
        m.rock(mat, p, 0.04, 0.032, 0.04, seed * 17 + i, 0.24, 2)


def _bars(m, at, yaw=0.0, n=3, layers=3):
    """A stack of iron bars cross-laid in three layers on a low pallet."""
    q = Model()
    for s in (-1, 1):
        q.box('planks_dark', v(0, 0.02, s * 0.105), (0.38, 0.04, 0.065))
    for l in range(layers):
        y = 0.07 + l * 0.05
        k = n - (1 if l == 1 else 0)
        for i in range(k):
            off = (i - (k - 1) / 2) * (0.085 if k > 2 else 0.11)
            if l % 2 == 0:
                q.box('iron' if l else 'lead', v(0, y, off), (0.44, 0.048, 0.055))
            else:
                q.box('iron', v(off, y, 0), (0.055, 0.048, 0.36))
    # two bars leaning on the stack to be carried in
    q.beam('iron', v(0.045, 0.02, 0.165), v(0.12, 0.36, 0.30), 0.05, 0.04)
    q.beam('lead', v(0.005, 0.02, 0.185), v(0.075, 0.33, 0.325), 0.048, 0.04)
    m.merge(q, at, yaw)


def _buttress(m, cx, cz, a, r, h, w=0.16, deep=0.27, mat='ashlar', trim='rock_pale', top=True):
    """A stepped gothic buttress standing out radially from a round wall at angle `a`."""
    n = v(np.cos(a), 0, np.sin(a))
    yaw = PI / 2 - a
    base = v(cx, 0, cz) + n * r
    c1 = base + n * (deep / 2 - 0.05)
    m.box(trim, c1 + UP * 0.05, (w + 0.05, 0.10, deep + 0.04), yaw=yaw, jitter=0.004, seed=int(70 + a * 20))
    m.box(mat, c1 + UP * (0.10 + h * 0.34), (w, h * 0.68, deep), yaw=yaw, skip=('-y', '-z'))
    m.box(trim, c1 + UP * (0.10 + h * 0.68 + 0.022), (w + 0.036, 0.045, deep + 0.036), yaw=yaw)
    c2 = base + n * (deep * 0.30 - 0.05)
    m.box(mat, c2 + UP * (0.10 + h * 0.68 + h * 0.17), (w * 0.82, h * 0.34, deep * 0.58), yaw=yaw, skip=('-y', '-z'))
    m.box(trim, c2 + UP * (0.10 + h * 0.85 + 0.03), (w * 0.94, 0.05, deep * 0.64), yaw=yaw)
    if top:
        G.pinnacle(m, c2 + n * (deep * 0.05) + UP * (0.10 + h * 0.85 + 0.05), w * 0.62, 0.10, 0.26, mat, trim)


def smelter(age):
    """2 by 2 tiles: a bloomery furnace, its tap hole and mould, bellows, a lean-to over the work, ore and charcoal."""
    m = Model()
    seed = 1600 + age
    g = rng(seed)
    fx, fz = -0.28, -0.28
    mat = {1: 'fieldstone', 2: 'fieldstone', 3: 'ashlar'}[age]
    trim = 'rock_pale' if age > 1 else 'rock'
    # --- the furnace ---
    if age == 3:
        m.lathe('ashlar', v(fx, 0, fz), [(0.62, 0.0), (0.62, 0.10), (0.56, 0.15)], 16, False)
    m.lathe(mat, v(fx, 0, fz), _BLOOM[age], 14 if age == 3 else 12, age < 3, PI / 14, lumpy=0.02 if age == 1 else 0.0, seed=seed)
    top, rtop = _BLOOM[age][-1][1], _BLOOM[age][-1][0]
    m.lathe(mat, v(fx, top - 0.03, fz), [(rtop - 0.012, 0.0), (0.0, 0.014)], 12, False)
    m.lathe('void', v(fx, top - 0.014, fz), [(min(0.14, rtop - 0.06), 0.0), (0.0, 0.025)], 12, False)
    if age == 1:
        # a rough thatched hood at the shoulder
        m.lathe('thatch', v(fx, 0, fz), [(0.50, 0.98), (0.45, 1.02), (0.36, 1.20), (0.27, 1.31)], 12, True, lumpy=0.06, seed=seed + 1)
    elif age == 2:
        # a shingled shoulder and a timber frame about the upper stack
        m.lathe('shingles', v(fx, 0, fz), [(0.52, 1.00), (0.47, 1.04), (0.38, 1.21), (0.28, 1.32)], 12, True)
        m.lathe('lead', v(fx, 1.31, fz), [(0.29, 0.0), (0.31, 0.025), (0.29, 0.05)], 12, True)
        for k in range(4):
            a = PI / 4 + k * PI / 2
            n = v(np.cos(a), 0, np.sin(a))
            m.beam('timber_dark', v(fx, 1.34, fz) + n * 0.315, v(fx, 1.88, fz) + n * 0.25, 0.05)
        for y, r in ((1.38, 0.325), (1.80, 0.265)):
            for k in range(4):
                a0, a1 = k * PI / 2, (k + 1) * PI / 2
                m.beam('timber_dark', v(fx + np.cos(a0) * r, y, fz + np.sin(a0) * r),
                       v(fx + np.cos(a1) * r, y, fz + np.sin(a1) * r), 0.05)
    else:
        # a pale string course, a slate cap and a gilt ball
        r = _radius(3, 0.88) + 0.02
        m.lathe('rock_pale', v(fx, 0.86, fz), [(r - 0.02, 0.0), (r + 0.02, 0.02), (r + 0.02, 0.055), (r - 0.02, 0.075)], 14, False)
        m.lathe('lead', v(fx, 1.88, fz), [(0.34, 0.0), (0.35, 0.03), (0.30, 0.06)], 8, False, PI / 8)
        m.lathe('slate', v(fx, 1.92, fz), [(0.33, 0.0), (0.25, 0.10), (0.13, 0.24), (0.0, 0.35)], 8, False, PI / 8)
        m.ball('gilt', v(fx, 2.28, fz), 0.035, sides=8, rings=5)
    _bands(m, fx, fz, age, {1: (0.28, 0.66, 1.14), 2: (0.28, 0.68), 3: (0.28, 0.68, 1.16)}[age])
    if age == 3:
        for a in (PI / 2 + 0.62, PI / 2 - 0.62):
            _buttress(m, fx, fz, a, 0.50, 1.02, mat='ashlar', trim='rock_pale')
    # --- the glowing mouth on +z ---
    mouth = P.Face('+z', fx, fz + 0.50, 0.0, 0.0)
    pointed = age == 3
    w, y0, spring = 0.40, 0.03, (0.16 if pointed else 0.21)
    _arched(m, 'void', mouth, 0.0, y0 - 0.01, spring, w + 0.03, 0.045, pointed)
    _arched(m, 'fire', mouth, 0.0, y0 + 0.02, spring - 0.015, w * 0.74, 0.068, pointed)
    _arch_trim(m, trim, mouth, 0.0, y0, spring, w + 0.02, 0.055, 0.09, pointed)
    m.box('rock_pale' if age > 1 else 'fieldstone_dark', mouth.p(0.0, 0.012, 0.10), (w + 0.24, 0.045, 0.2), jitter=0.006, seed=seed + 5)
    for i, (u, h, r) in enumerate(((-0.11, 0.17, 0.045), (-0.04, 0.23, 0.05), (0.04, 0.20, 0.045), (0.11, 0.16, 0.042), (0.0, 0.27, 0.048))):
        m.cone('flame' if i % 2 == 0 else 'fire', mouth.p(u, 0.07, 0.075), r, h, 6)
    # --- the tap hole on +x, its runnel and the mould in the ground ---
    tap = P.Face('+x', fx + 0.50, fz, 0.0, 0.0)
    _arched(m, 'void', tap, 0.0, 0.13, 0.225, 0.19, 0.03, pointed)
    _arched(m, 'fire', tap, 0.0, 0.15, 0.215, 0.125, 0.048, pointed)
    _arch_trim(m, trim, tap, 0.0, 0.12, 0.225, 0.18, 0.038, 0.065, pointed)
    a0 = tap.p(0.0, 0.165, 0.065)
    mx, mz = 0.47, 0.00
    a1 = v(mx - 0.10, 0.055, mz - 0.12)
    m.beam('fire', a0, a1, 0.05)
    m.beam('flame', a0 + v(0.0, 0.024, 0.0), a1 + v(-0.02, 0.022, -0.02), 0.026)
    m.cone('flame', tap.p(0.0, 0.21, 0.075), 0.032, 0.085, 6)
    myaw = 0.2
    c, sn = np.cos(myaw), np.sin(myaw)
    def mould(dx, dz, y):
        return v(mx + c * dx + sn * dz, y, mz - sn * dx + c * dz)
    m.box('fieldstone_dark', mould(0, 0, 0.022), (0.40, 0.045, 0.26), yaw=myaw, jitter=0.005, seed=seed + 7)
    for sz in (-1, 1):
        m.box(trim, mould(0, sz * 0.085, 0.055), (0.31, 0.06, 0.055), yaw=myaw, jitter=0.004, seed=seed + 8 + sz)
    for sx in (-1, 1):
        m.box(trim, mould(sx * 0.14, 0, 0.055), (0.055, 0.06, 0.14), yaw=myaw, jitter=0.004, seed=seed + 12 + sx)
    m.box('fire', mould(0, 0, 0.062), (0.24, 0.03, 0.125), yaw=myaw)
    m.box('flame', mould(0.03, 0.015, 0.074), (0.11, 0.02, 0.05), yaw=myaw)
    m.box('iron', v(mx + 0.04, 0.03, mz + 0.23), (0.24, 0.04, 0.06), yaw=myaw + 0.35)
    m.box('iron', v(mx + 0.03, 0.066, mz + 0.24), (0.23, 0.035, 0.055), yaw=myaw + 0.2)
    # --- the lean-to over the working floor, at the front right corner of the lot ---
    roof = {1: 'thatch', 2: 'shingles', 3: 'slate'}[age]
    rx0, rx1, rz0, rz1, ry0, ry1 = 0.58, 0.99, 0.52, 0.88, 0.90, 0.64
    P.slope(m, roof, v(rx1, ry1, rz0), v(rx1, ry1, rz1), v(rx0, ry0, rz0), v(rx0, ry0, rz1),
            courses=4 if age == 1 else 5, lift=0.045 if age == 1 else 0.022, thick=0.05 if age == 1 else 0.03,
            ragged=0.028 if age == 1 else 0.0, seed=seed + 2, under='timber' if age == 1 else 'timber_dark')
    beam = 'timber' if age == 1 else 'timber_dark'
    m.beam(beam, v(0.65, 0.82, rz0 - 0.01), v(0.65, 0.82, rz1 + 0.01), 0.07)
    m.beam(beam, v(0.92, 0.64, rz0 + 0.01), v(0.92, 0.64, rz1 - 0.01), 0.07)
    for k, z in enumerate((0.57, 0.83)):
        m.beam(beam, v(0.65, 0.82, z), v(0.92, 0.64, z), 0.065)
        for x, top in ((0.65, 0.79), (0.92, 0.608)):
            tag = seed + 21 + k * 3 + (1 if x > 0.8 else 0)
            if age == 1:
                m.rock('rock_pale', v(x, 0.03, z), 0.06, 0.048, 0.06, tag, 0.25, 2)
                m.beam('logs', v(x, 0.02, z), v(x, top, z), 0.08)
            elif age == 2:
                m.box('rock_pale', v(x, 0.05, z), (0.14, 0.10, 0.14), jitter=0.006, seed=tag)
                m.beam('timber_dark', v(x, 0.09, z), v(x, top, z), 0.072)
                if x > 0.8:
                    m.beam('timber_dark', v(x - 0.01, 0.40, z), v(x - 0.10, 0.61, z), 0.042)
                else:
                    m.beam('timber_dark', v(x + 0.01, 0.60, z), v(x + 0.09, 0.78, z), 0.042)
            else:
                m.box('rock_pale', v(x, 0.045, z), (0.18, 0.09, 0.18), jitter=0.004, seed=tag)
                m.box('ashlar', v(x, top / 2 + 0.045, z), (0.125, top - 0.09, 0.125), skip=('-y',))
                m.box('rock_pale', v(x, top - 0.02, z), (0.165, 0.05, 0.165))
    for z in (0.55, 0.66, 0.77, 0.87):
        m.beam(beam, v(rx1 - 0.015, ry1 + 0.01, z), v(rx0 + 0.02, ry0 - 0.005, z), 0.046)
    # --- the bellows on the +x side ---
    _bellows(m, (0.52, 0, -0.61), seed)
    # --- the second chimney, at the back right, in the pale age ---
    if age == 3:
        sx, sz = 0.86, -0.70
        m.box('ashlar', v(sx, 0.20, sz), (0.28, 0.40, 0.28))
        m.box('ashlar', v(sx, 0.95, sz), (0.22, 1.14, 0.22), skip=('-y',))
        m.box('rock_pale', v(sx, 1.055, sz), (0.28, 0.05, 0.28))
        m.box('rock_pale', v(sx, 1.545, sz), (0.30, 0.065, 0.30))
        m.box('void', v(sx, 1.582, sz), (0.15, 0.02, 0.15))
        for s in (-1, 1):
            m.cylinder('tiles_dark', (sx + s * 0.055, 1.565, sz), 0.038, 0.12, 8, top=False)
    # --- ore, charcoal, stacked bars, cart, flag ---
    _heap(m, (-0.74, 0, 0.42), seed + 30, mat='rock_brown', r=0.20, h=0.16, n=20, glint='iron')
    _heap(m, (0.02, 0, 0.36), seed + 31, mat='void', r=0.16, h=0.12, n=16, glint='furrow', base='furrow')
    _bars(m, (0.32, 0, 0.73), yaw=0.08, n=3, layers=3)
    R.cart(m, (-0.56, 0, 0.84), PI + 0.10, 'stone', 1.12)
    R.barrel(m, (0.80, 0, 0.70), 0.08, 0.19)
    R.crate(m, (0.67, 0, 0.70), 0.11, 0.3)
    P.flag(m, (-0.92, 0, 0.82), 1.10, 0.32, 0.20, 0.18, 0.5)
    R.stones(m, (-0.02, 0, 0.22), 4, 0.07, 0.026, seed + 40, 'fieldstone_dark')
    _tufts(m, g, 0.95, seed, 20, lambda x, z: (z > 0.88 or x < -0.90 or (z < -0.80 and x > 0.05)) and not (0.1 < x < 0.6 and z > 0.45))
    return m


# -- smithy ------------------------------------------------------------------------------------------------------

def _frustum(m, mat, cx, cz, y0, h, bottom, top, yaw=0.0):
    """A four-sided taper, as the hood of a hearth."""
    (bx, bz), (tx, tz) = bottom, top
    c, s = np.cos(yaw), np.sin(yaw)
    def at(x, y, z):
        return v(cx + c * x + s * z, y, cz - s * x + c * z)
    b = [at(-bx / 2, y0, bz / 2), at(bx / 2, y0, bz / 2), at(bx / 2, y0, -bz / 2), at(-bx / 2, y0, -bz / 2)]
    t = [at(-tx / 2, y0 + h, tz / 2), at(tx / 2, y0 + h, tz / 2), at(tx / 2, y0 + h, -tz / 2), at(-tx / 2, y0 + h, -tz / 2)]
    mid = v(cx, y0 + h / 2, cz)
    for i in range(4):
        j = (i + 1) % 4
        pts = [b[i], b[j], t[j], t[i]]
        m.poly(mat, pts, out=np.mean(pts, axis=0) - mid)
    m.poly(mat, [t[0], t[1], t[2], t[3]], out=UP)


def _hearth(m, hx, zw, age, seed):
    """A brick hearth against the house front wall `zw`, its hood climbing into a tall chimney."""
    hz = zw + 0.15
    brick = 'tiles' if age > 1 else 'fieldstone'
    trim = 'rock_pale' if age > 1 else 'rock'
    m.box('cobble', v(hx, 0.022, hz + 0.03), (0.50, 0.045, 0.42), jitter=0.006, seed=seed)
    for s in (-1, 1):
        m.box(brick, v(hx + s * 0.175, 0.21, hz), (0.11, 0.34, 0.30), jitter=0.005, seed=seed + 1 + s)
    m.box(trim, v(hx, 0.405, hz), (0.48, 0.075, 0.34))
    m.box('void', v(hx, 0.205, zw + 0.19), (0.26, 0.32, 0.18))
    m.box('fire', v(hx, 0.155, zw + 0.272), (0.21, 0.19, 0.04))
    for i, (dx, h, r) in enumerate(((-0.07, 0.15, 0.036), (0.0, 0.20, 0.042), (0.07, 0.14, 0.034), (-0.03, 0.18, 0.03))):
        m.cone('flame' if i % 2 == 0 else 'fire', v(hx + dx, 0.072, zw + 0.295), r, h, 6)
    # the hood: a brick taper strapped with iron, under the stone chimney
    y0, hh, hz_h = 0.45, 0.50, zw + 0.11
    _frustum(m, brick, hx, hz_h, y0, hh, (0.46, 0.40), (0.25, 0.25))
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.beam('iron', v(hx + sx * 0.225, y0 + 0.01, hz_h + sz * 0.195), v(hx + sx * 0.125, y0 + hh, hz_h + sz * 0.125), 0.032)
    m.box(trim, v(hx, y0 + 0.035, hz_h), (0.52, 0.06, 0.45))
    m.box(trim, v(hx, y0 + hh + 0.02, hz_h), (0.31, 0.06, 0.31))
    P.chimney(m, (hx, y0 + hh, hz_h), 0.94, 'ashlar' if age == 3 else 'fieldstone', 0.22)


def _anvil(m, at, yaw=0.2, scale=1.0):
    """An iron anvil on a block of wood: the flat face, the step, the waist and the horn toward +x."""
    q = Model()
    q.box('planks_dark', v(0, 0.11, 0), (0.21, 0.22, 0.21))
    for sx in (-1, 1):
        q.box('timber', v(sx * 0.105, 0.19, 0), (0.035, 0.05, 0.23))
    q.box('iron', v(0, 0.236, 0), (0.20, 0.036, 0.14))
    q.box('iron', v(0, 0.29, 0), (0.10, 0.075, 0.08))
    q.box('iron', v(-0.015, 0.348, 0), (0.21, 0.052, 0.12))
    q.box('steel', v(-0.02, 0.376, 0), (0.19, 0.016, 0.095))
    a, b, c, d = v(0.085, 0.374, 0.055), v(0.085, 0.374, -0.055), v(0.085, 0.322, -0.055), v(0.085, 0.322, 0.055)
    tip = v(0.245, 0.352, 0)
    for p, r in ((a, b), (b, c), (c, d), (d, a)):
        q.poly('iron', [p, r, tip], out=(p + r) / 2 - v(0.085, 0.348, 0))
    q.box('iron', v(-0.135, 0.365, 0), (0.06, 0.026, 0.095))
    m.merge(q, at, yaw, scale)


def _trough(m, at, yaw=0.0):
    q = Model()
    w, d, h, t = 0.38, 0.22, 0.17, 0.045
    q.box('planks_dark', v(0, t / 2, 0), (w, t, d))
    for s in (-1, 1):
        q.box('planks', v(0, h / 2, s * (d / 2 - t / 2)), (w, h, t))
        q.box('planks_dark', v(s * (w / 2 - t / 2), h / 2, 0), (t, h, d))
        q.box('iron', v(0, h * 0.74, s * (d / 2 + 0.004)), (w + 0.016, 0.032, 0.024))
        q.box('timber', v(s * (w / 2 - 0.07), h / 2 - 0.03, 0), (0.055, h - 0.06, d + 0.05))
    q.box('glass', v(0, h * 0.72, 0), (w - t * 2, 0.024, d - t * 2))
    m.merge(q, at, yaw)


def _disc(m, mat, at, r, axis, thick, sides=14, rim=None):
    """A solid wheel or grindstone with its face toward `axis`."""
    at, axis = np.asarray(at, np.float64), unit(np.asarray(axis, np.float64))
    a = unit(np.cross(axis, UP))
    b = np.cross(axis, a)
    ring = [a * np.cos(t) + b * np.sin(t) for t in np.linspace(0, 2 * PI, sides + 1)]
    front = [at + axis * thick / 2 + q * r for q in ring]
    back = [p - axis * thick for p in front]
    for i in range(sides):
        m.poly(mat, [at + axis * thick / 2, front[i], front[i + 1]], out=axis)
        m.poly(mat, [at - axis * thick / 2, back[i + 1], back[i]], out=-axis)
        m.poly(rim or mat, [front[i], front[i + 1], back[i + 1], back[i]], out=ring[i] + ring[i + 1])


def _grindstone(m, at, yaw=0.6, r=0.145):
    """A round grindstone on a trestle, its face turned toward the eye, with a trough beneath and a crank to turn it."""
    q = Model()
    c = v(0, 0.32, 0)
    for sx in (-1, 1):
        for sz in (-1, 1):
            q.beam('timber_dark', v(sx * 0.16, 0, sz * 0.11), v(sx * 0.13, 0.27, sz * 0.075), 0.055)
    for s in (-1, 1):
        q.box('timber_dark', v(0, 0.27, s * 0.075), (0.39, 0.06, 0.062))
    q.box('planks_dark', v(0, 0.045, 0), (0.34, 0.09, 0.24))
    q.box('glass', v(0, 0.093, 0), (0.27, 0.02, 0.18))
    _disc(q, 'fieldstone', c, r, (0, 0, 1), 0.085, 16, rim='rock_pale')
    _disc(q, 'rock_pale', c + v(0, 0, 0.048), 0.04, (0, 0, 1), 0.03, 10)
    q.capsule('iron', c - v(0, 0, 0.16), c + v(0, 0, 0.20), 0.028)
    arm = c + v(0, 0, 0.195)
    q.beam('iron', arm, arm + v(-0.03, 0.14, 0.04), 0.036)
    q.beam('timber', arm + v(-0.03, 0.14, 0.04), arm + v(0.08, 0.15, 0.06), 0.042)
    m.merge(q, at, yaw)


def _shield_wall(m, x, y, z, mat, r=0.10):
    """A round shield hung on the wall facing +z, on two crossed battens."""
    for t in (-0.72, 0.72):
        m.beam('timber_dark', v(x - np.cos(t) * r * 0.94, y - np.sin(t) * r * 0.94, z + 0.045),
               v(x + np.cos(t) * r * 0.94, y + np.sin(t) * r * 0.94, z + 0.045), 0.038, 0.024)
    P.shield(m, v(x, y, z + 0.03), (0, 0, 1), r, mat=mat, rim='iron')


def _rack(m, x0, x1, zw, seed=0):
    """A rack of timber against the wall `zw`: two spears leaning into it and two swords hung on the rail."""
    z = zw + 0.075
    for x in (x0, x1):
        m.box('rock_pale', v(x, 0.04, z + 0.02), (0.11, 0.08, 0.12), jitter=0.004, seed=seed)
        m.beam('timber_dark', v(x, 0.08, z + 0.02), v(x, 0.54, z), 0.062)
    m.beam('timber', v(x0 - 0.04, 0.15, z), v(x1 + 0.04, 0.15, z), 0.055)
    m.beam('timber', v(x0 - 0.04, 0.45, z), v(x1 + 0.04, 0.45, z), 0.055)
    # spears: feet to the wall, tips leaning out toward the eye
    for i, x in enumerate((x0 + 0.085, x1 - 0.085)):
        foot = v(x, 0.0, z - 0.02)
        top = v(x + (0.025 if i == 0 else -0.025), 0.54, z + 0.21)
        m.beam('timber_pale', foot, top, 0.032)
        d = unit(top - foot)
        m.capsule('steel', top, top + d * 0.105, 0.026, 0.011)
        m.box('iron', top - d * 0.012, (0.046, 0.032, 0.046), yaw=0.2)
    # swords hung from the top rail
    for x in ((x0 * 2 + x1) / 3 + 0.005, (x0 + x1 * 2) / 3 - 0.005):
        zz = z + 0.085
        m.box('iron', v(x, 0.418, zz), (0.15, 0.036, 0.045))
        m.beam('leather', v(x, 0.43, zz - 0.004), v(x, 0.505, zz - 0.014), 0.036)
        m.ball('gilt', v(x, 0.522, zz - 0.016), 0.03, sides=8, rings=5)
        m.box('steel', v(x, 0.295, zz), (0.05, 0.21, 0.028))
        m.poly('steel', [v(x - 0.025, 0.19, zz + 0.014), v(x + 0.025, 0.19, zz + 0.014), v(x, 0.15, zz + 0.014)],
               out=(0, 0, 1))


def _sign(m, px, pz, y=0.695, reach=0.25):
    """A bracket on a post at (px, pz) reaching +x, with a board hung from it and an anvil on it."""
    z = pz + 0.03
    m.beam('timber_dark', v(px, y, z), v(px + reach, y, z), 0.055)
    m.beam('timber_dark', v(px, y - 0.21, z), v(px + reach * 0.60, y - 0.02, z), 0.042)
    m.ball('gilt', v(px + reach + 0.012, y, z), 0.034, sides=8, rings=5)
    cx = px + reach * 0.63
    for s in (-1, 1):
        m.beam('iron', v(cx + s * 0.08, y - 0.02, z), v(cx + s * 0.08, y - 0.125, z), 0.026)
    cy = y - 0.225
    m.box('planks_pale', v(cx, cy, z), (0.24, 0.20, 0.045))
    for yy in (cy + 0.088, cy - 0.088):
        m.box('timber_dark', v(cx, yy, z), (0.275, 0.036, 0.058))
    for s in (-1, 1):
        m.box('timber_dark', v(cx + s * 0.119, cy, z), (0.036, 0.19, 0.058))
    zf = z + 0.033
    m.box('iron', v(cx + 0.005, cy - 0.012, zf), (0.12, 0.05, 0.03))
    m.box('iron', v(cx - 0.028, cy + 0.028, zf), (0.052, 0.042, 0.03))
    m.box('iron', v(cx + 0.078, cy - 0.005, zf), (0.052, 0.028, 0.03))
    m.box('iron', v(cx + 0.005, cy - 0.052, zf), (0.086, 0.035, 0.03))


def smithy(age):
    """2 by 2 tiles: a narrow forge house on the back half, its open front under a porch roof on posts."""
    m = Model()
    seed = 1700 + age
    g = rng(seed)
    cx, cz, wx, wz = 0.0, -0.55, 1.68, 0.62
    zw = cz + wz / 2                      # the house front wall, facing the porch
    top = 0.90                            # the house's wall plate
    rise = 0.64 if age != 2 else 0.66
    wall = {1: 'planks', 2: 'plaster', 3: 'limestone'}[age]
    roof = {1: 'thatch_old', 2: 'shingles', 3: 'slate'}[age]
    base = 0.12 if age == 1 else 0.05
    # --- the house on the back half ---
    if age == 1:
        for x in (-wx / 2 + 0.07, 0.0, wx / 2 - 0.07):
            for z in (-wz / 2 + 0.07, wz / 2 - 0.07):
                m.lathe('rock_pale', v(cx + x, 0, cz + z), [(0.08, 0), (0.05, 0.10), (0.095, 0.15)], 8, False)
        P.walls(m, cx, cz, wx, wz, base, top, wall)
        P.frame(m, cx, cz, wx, wz, base, top, 'timber_dark', 0.055, 0.30, seed, braces=True)
        P.gable_roof(m, cx, cz, wx, wz, top, rise, roof, 'x', 0.03, 0.09, seed + 1, gable=wall, thatch=True,
                     ridge='thatch_old', barge='timber_dark')
    elif age == 2:
        P.footing(m, cx, cz, wx, wz, 0.10, 'fieldstone_dark', seed)
        P.walls(m, cx, cz, wx, wz, base, top, wall)
        P.frame(m, cx, cz, wx, wz, base, top, 'timber_dark', 0.05, 0.28, seed, braces=True)
        P.gable_roof(m, cx, cz, wx, wz, top, rise, roof, 'z', 0.10, 0.08, seed + 1, gable=wall, ridge='timber_dark',
                     thatch=False)
    else:
        P.footing(m, cx, cz, wx, wz, 0.12, 'ashlar', seed)
        P.walls(m, cx, cz, wx, wz, base, top, wall)
        P.quoins(m, cx, cz, wx, wz, 0.08, top, 'rock_pale', seed)
        P.gable_roof(m, cx, cz, wx, wz, top, rise, roof, 'x', 0.03, 0.06, seed + 1, gable=wall, gable_frame=False,
                     ridge='lead', barge='rock_pale')
        G.coped_gable(m, cx, cz, wx, wz, top, rise, 'x', 'limestone', 'rock_pale', 0.05, 0.12)
    side = P.Face('+x', cx, cz, wx, wz)
    # the loft lights: in the gable toward +x, or the gable toward the eye, and a small pointed gable in the pale age
    if age == 2:
        G.lancet(m, P.Face('+z', cx, zw, 0.0, 0.0), 0.0, 0.99, 0.16, 0.20, 'timber_dark')
    elif age == 3:
        G.lancet(m, side, 0.0, 0.99, 0.11, 0.10, 'rock_pale', sill=False)
        dx, dz = 0.10, cz + 0.36 * wz
        P.walls(m, dx, dz, 0.32, 0.24, 0.93, 1.16, 'limestone')
        G.lancet(m, P.Face('+z', dx, dz, 0.32, 0.24), 0.0, 0.955, 0.10, 0.11, 'rock_pale')
        P.gable_roof(m, dx, dz - 0.06, 0.32, 0.40, 1.16, 0.30, 'slate', 'z', 0.04, 0.04, seed + 4, gable='limestone',
                     gable_frame=False, ridge='lead', barge='rock_pale')
    else:
        P.window(m, side, 0.0, 0.99, 0.12, 0.13, trim='timber', shutters=None, sill='timber')
    if age == 3:
        G.lancet(m, side, 0.15, 0.34, 0.13, 0.22, 'rock_pale')
    else:
        P.window(m, side, 0.15, 0.34, 0.13, 0.17, trim='timber_dark', shutters='own' if age == 2 else 'planks_dark', sill='timber')
    P.banner(m, side, -0.10, 0.68, 0.16, 0.38)
    # --- the porch roof: a deep eave from just under the house roof, on four posts ---
    px0, px1 = -0.95, 0.95
    pz_hi, py_hi = zw + 0.02, 0.84
    pz_lo, py_lo = 0.14, 0.75
    pmat = {1: 'thatch', 2: 'shingles', 3: 'slate'}[age]
    P.slope(m, pmat, v(px0, py_lo, pz_lo), v(px1, py_lo, pz_lo), v(px0, py_hi, pz_hi), v(px1, py_hi, pz_hi),
            courses=3 if age == 1 else 4, lift=0.045 if age == 1 else 0.022, thick=0.055 if age == 1 else 0.03,
            ragged=0.03 if age == 1 else 0.0, seed=seed + 2, under='timber' if age == 1 else 'timber_dark')
    m.beam('timber' if age == 1 else 'timber_dark', v(px0 + 0.02, py_hi + 0.01, pz_hi), v(px1 - 0.02, py_hi + 0.01, pz_hi), 0.075)
    post_x = (-0.88, 0.0, 0.88)
    pw = 0.085
    plate_y = 0.70
    m.beam('timber' if age == 1 else 'timber_dark', v(px0 + 0.02, plate_y, pw), v(px1 - 0.02, plate_y, pw), 0.075)
    for k, x in enumerate(post_x):
        if age == 1:
            m.rock('rock_pale', v(x, 0.03, pw), 0.065, 0.05, 0.065, seed + 30 + k, 0.25, 2)
            m.beam('logs', v(x, 0.02, pw), v(x, plate_y, pw), 0.085)
        elif age == 2:
            m.box('rock_pale', v(x, 0.05, pw), (0.15, 0.10, 0.15), jitter=0.006, seed=seed + 30 + k)
            m.beam('timber_dark', v(x, 0.09, pw), v(x, plate_y, pw), 0.08)
            for s in ((-1, 1) if k == 1 else ((1,) if k == 0 else (-1,))):
                m.beam('timber_dark', v(x + s * 0.18, plate_y - 0.015, pw), v(x + s * 0.015, plate_y - 0.20, pw), 0.044)
        else:
            m.box('rock_pale', v(x, 0.05, pw), (0.20, 0.10, 0.20), jitter=0.004, seed=seed + 30 + k)
            m.box('ashlar', v(x, 0.39, pw), (0.135, 0.58, 0.135), skip=('-y',))
            m.box('rock_pale', v(x, plate_y - 0.02, pw), (0.19, 0.06, 0.19))
            for s in ((-1, 1) if k == 1 else ((1,) if k == 0 else (-1,))):
                m.box('ashlar', v(x + s * 0.075, plate_y - 0.12, pw + 0.02), (0.11, 0.075, 0.10))
    for x in (-0.80, -0.44, -0.08, 0.28, 0.64):
        m.beam('timber' if age == 1 else 'timber_dark', v(x, py_lo - 0.01, pz_lo - 0.02), v(x, py_hi - 0.02, pz_hi - 0.02), 0.05)
    # --- under the porch: hearth, anvil, trough, grindstone, rack, shields, sign ---
    _hearth(m, -0.60, zw, age, seed + 10)
    _anvil(m, (-0.15, 0, 0.30), 0.16, 0.95)
    _trough(m, (0.24, 0, 0.50), 0.04)
    _grindstone(m, (0.61, 0, 0.42), 0.68)
    R.barrel(m, (0.53, 0, 0.70), 0.075, 0.17)
    _rack(m, 0.46, 0.82, zw, seed + 20)
    _shield_wall(m, -0.13, 0.35, zw + 0.012, 'own', 0.10)
    _shield_wall(m, 0.14, 0.35, zw + 0.012, 'own', 0.10)
    _sign(m, 0.88, pw, 0.70, 0.34)
    P.flag(m, (-0.93, 0, 0.80), 1.14, 0.34, 0.21, 0.25, 0.5)
    R.stones(m, (-0.44, 0, 0.46), 4, 0.10, 0.026, seed + 50, 'fieldstone_dark')
    _tufts(m, g, 0.95, seed, 20, lambda x, z: (z > 0.86 or abs(x) > 0.90) and not (x < -0.80 and z > 0.60))
    return m
