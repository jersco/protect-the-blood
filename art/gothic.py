"""The gothic pieces: pointed windows and doors, rose windows, stepped buttresses with their pinnacles, flying arches,
spires with crockets, iron crosses. What makes a building read as gothic from far is its outline, so these reach up."""
import numpy as np

import parts as P
from mesh import unit, v, UP

PI = np.pi
# How much higher every spire is than it is drawn below: they are needles.
NEEDLE = 1.32


def _pointed(w, n=5):
    """The left half of a pointed arch over an opening `w` wide, from its spring to its point: (across, up)."""
    return [(w / 2 - w * np.cos(a), w * np.sin(a)) for a in np.linspace(0, PI / 3, n)]


def _arch(m, mat, f, u, y, w, out, thick):
    for s in (1, -1):
        ring = [f.p(u + s * x, y + up, out) for x, up in _pointed(w)]
        for a, b in zip(ring, ring[1:]):
            m.beam(mat, a, b, thick, up=f.n)


def _fill(m, mat, f, u, y, w, out):
    ring = _pointed(w)
    ring = [f.p(u + x, y + up, out) for x, up in ring] + [f.p(u - x, y + up, out) for x, up in ring[-2::-1]]
    for a, b in zip(ring, ring[1:]):
        m.poly(mat, [f.p(u, y, out), a, b], out=f.n)


def lancet(m, f, u, y, w=0.1, h=0.2, trim='rock_pale', sill=True, lights=None):
    """A tall pointed window, `h` to where its arch springs. From 0.14 wide it has two lights and a mullion."""
    m.box('void', f.p(u, y + h / 2, -0.006), (w, h, 0.022), yaw=f.yaw, skip=('-z',))
    m.box('window', f.p(u, y + h / 2, 0.008), (w * 0.88, h, 0.008), yaw=f.yaw, skip=('-z',))
    _fill(m, 'window', f, u, y + h, w * 0.9, 0.012)
    for s in (-1, 1):
        m.box(trim, f.p(u + s * (w / 2 + 0.008), y + h / 2, 0.018), (0.026, h, 0.034), yaw=f.yaw)
    _arch(m, trim, f, u, y + h, w + 0.02, 0.022, 0.03)
    if (lights or (2 if w >= 0.14 else 1)) > 1:
        m.box(trim, f.p(u, y + h * 0.56, 0.016), (0.014, h * 1.12, 0.012), yaw=f.yaw)
        for s in (-1, 1):
            _arch(m, trim, f, u + s * w * 0.235, y + h * 0.92, w * 0.42, 0.016, 0.011)
    m.box('iron', f.p(u, y + h * 0.5, 0.014), (w * 0.86, 0.008, 0.005), yaw=f.yaw)
    if sill:
        m.box(trim, f.p(u, y - 0.012, 0.028), (w + 0.07, 0.026, 0.054), yaw=f.yaw)


def rose(m, f, u, y, r, trim='rock_pale'):
    """A round window with its spokes of stone."""
    ring = [f.p(u + np.cos(t) * r, y + np.sin(t) * r, 0.012) for t in np.linspace(0, 2 * PI, 17)]
    out = [f.p(u + np.cos(t) * (r + 0.012), y + np.sin(t) * (r + 0.012), 0.022) for t in np.linspace(0, 2 * PI, 17)]
    for i in range(16):
        m.poly('window', [f.p(u, y, 0.012), ring[i], ring[i + 1]], out=f.n)
        m.beam(trim, out[i], out[i + 1], 0.034, up=f.n)
    for i in range(8):
        t = i * PI / 4
        m.beam(trim, f.p(u + np.cos(t) * r * 0.26, y + np.sin(t) * r * 0.26, 0.017), f.p(u + np.cos(t) * r, y + np.sin(t) * r, 0.017), 0.012, up=f.n)
    for i in range(8):
        a, b = i * PI / 4, (i + 1) * PI / 4
        m.beam(trim, f.p(u + np.cos(a) * r * 0.28, y + np.sin(a) * r * 0.28, 0.018), f.p(u + np.cos(b) * r * 0.28, y + np.sin(b) * r * 0.28, 0.018), 0.012, up=f.n)


def door(m, f, u, w=0.24, h=0.3, mat='planks_dark', trim='rock_pale', y=0.0, orders=2, step='rock_pale', iron=True):
    """A pointed door in a frame of `orders` arches, one behind the other."""
    m.box('void', f.p(u, y + h / 2, -0.01), (w, h, 0.03), yaw=f.yaw, skip=('-z',))
    m.box(mat, f.p(u, y + h / 2, 0.008), (w * 0.94, h, 0.018), yaw=f.yaw, skip=('-z',))
    _fill(m, mat, f, u, y + h, w * 0.96, 0.014)
    for k in range(orders):
        wide = w + 0.024 + k * 0.062
        out = 0.02 + k * 0.018
        for s in (-1, 1):
            m.box(trim, f.p(u + s * wide / 2, y + h / 2, out), (0.034, h, 0.036), yaw=f.yaw)
        _arch(m, trim, f, u, y + h, wide, out, 0.036)
    m.box('void', f.p(u, y + h * 0.62, 0.02), (0.01, h * 1.2, 0.004), yaw=f.yaw)
    if iron:
        for frac in (0.24, 0.72):
            m.box('iron', f.p(u, y + h * frac, 0.022), (w * 0.86, 0.016, 0.006), yaw=f.yaw)
    if step:
        m.box(step, f.p(u, y + 0.014, 0.07), (w * 1.7, 0.028, 0.12), yaw=f.yaw, jitter=0.006, seed=5)


def cross(m, at, h=0.14, mat='iron', yaw=PI / 4):
    """An iron cross on a point, turned so that the eye sees it whole."""
    at = np.asarray(at, np.float64)
    a = v(np.cos(yaw), 0, -np.sin(yaw))
    m.beam(mat, at - UP * 0.03, at + UP * h, 0.017)
    m.beam(mat, at + UP * h * 0.62 - a * h * 0.34, at + UP * h * 0.62 + a * h * 0.34, 0.017)


def spire(m, at, r, h, mat='slate', sides=8, trim='lead', flag=None, crockets=True, top=0.15):
    """A steep pointed roof that bells out at its foot, knobbed along its edges, under a cross or a flag."""
    at = np.asarray(at, np.float64)
    h = h * NEEDLE
    turn = PI / sides
    prof = [(r * 1.2, 0.0), (r * 0.94, h * 0.07), (r * 0.56, h * 0.36), (0.0, h)]
    m.lathe(mat, at, prof, sides, False, turn)
    m.lathe('timber_dark', at - UP * 0.004, [(r * 1.2, 0), (r * 0.8, 0.0)], sides, False, turn)
    for i in range(sides):
        t = turn + i * 2 * PI / sides
        n = v(np.cos(t), 0, np.sin(t))
        pts = [at + n * a + UP * b for a, b in prof]
        for a, b in zip(pts, pts[1:]):
            m.beam(trim, a + n * 0.004, b + n * 0.004, 0.018)
        if crockets and n[0] + n[2] > -0.6:
            for k in (0.2, 0.34, 0.48, 0.62, 0.76):
                # along the outline between the two rings it lies between
                rad = np.interp(k, [0.07, 0.36, 1.0], [r * 0.94, r * 0.56, 0.0])
                m.ball(trim, at + n * (rad + 0.012) + UP * h * k, 0.017, sides=6, rings=4)
    tip = at + UP * h
    if flag:
        P.flag(m, tip - UP * 0.04, *flag)
    else:
        m.ball('gilt', tip + UP * 0.01, 0.024, sides=8, rings=5)
        cross(m, tip + UP * 0.03, top)


def pinnacle(m, at, w=0.1, h=0.16, cap=0.24, mat='ashlar', trim='rock_pale'):
    """A little tower with a point, as it stands on a buttress or a corner."""
    x, y, z = at
    m.box(mat, v(x, y + h / 2, z), (w, h, w), skip=('-y',))
    m.box(trim, v(x, y + h, z), (w * 1.3, 0.026, w * 1.3))
    m.lathe(trim, v(x, y + h + 0.012, z), [(w * 0.72, 0), (0.0, cap)], 4, False, PI / 4)
    for k in (0.3, 0.58):
        for sx, sz in ((1, 1), (1, -1), (-1, 1)):
            q = w * 0.5 * (1 - k)
            m.ball(trim, v(x + sx * q, y + h + 0.012 + cap * k, z + sz * q), 0.013, sides=5, rings=4)
    m.ball(trim, v(x, y + h + cap + 0.014, z), 0.02, sides=7, rings=5)


def buttress(m, f, u, h, deep=0.16, w=0.12, mat='ashlar', trim='rock_pale', point=True):
    """A stepped prop against a wall, with a pinnacle on its outer half."""
    m.box(mat, f.p(u, h * 0.32, deep / 2), (w, h * 0.64, deep), yaw=f.yaw, skip=('-y', '-z'))
    m.box(trim, f.p(u, h * 0.64 + 0.012, deep / 2), (w + 0.02, 0.03, deep + 0.022), yaw=f.yaw)
    m.box(mat, f.p(u, h * 0.82, deep * 0.3), (w * 0.86, h * 0.36, deep * 0.6), yaw=f.yaw, skip=('-y', '-z'))
    # the sloped shoulder
    a, b = f.p(u - w * 0.46, h, 0.0), f.p(u + w * 0.46, h, 0.0)
    c, d = f.p(u + w * 0.46, h - 0.07, deep * 0.62), f.p(u - w * 0.46, h - 0.07, deep * 0.62)
    m.poly(trim, [a + UP * 0.05, b + UP * 0.05, c + UP * 0.05, d + UP * 0.05], out=UP)
    m.poly(trim, [d + UP * 0.05, c + UP * 0.05, c, d], out=f.n)
    if point:
        p = f.p(u, h * 0.64 + 0.02, deep - w * 0.34)
        pinnacle(m, p, w * 0.62, h * 0.24, 0.2, mat, trim)


def flying(m, f, u, y, reach, high, w=0.07, mat='ashlar', trim='rock_pale', pier=0.15):
    """An arch that leaps from a pier standing `reach` out to the wall at `y`."""
    n = 7
    m.box(mat, f.p(u, high / 2, reach), (pier, high, pier), yaw=f.yaw, skip=('-y',))
    m.box(trim, f.p(u, high * 0.5, reach), (pier + 0.03, 0.03, pier + 0.03), yaw=f.yaw)
    pinnacle(m, f.p(u, high, reach), pier * 0.8, 0.1, 0.32, mat, trim)
    foot, top = f.p(u, high - 0.05, reach), f.p(u, y, 0.0)
    pts = []
    for i in range(n + 1):
        t = i / n
        # a quarter of an arch: it leaves the pier upright and meets the wall level
        pts.append(f.p(u, foot[1] + (y - foot[1]) * np.sin(t * PI / 2), reach * np.cos(t * PI / 2)))
    for a, b in zip(pts, pts[1:]):
        m.beam(mat, a, b, w, up=f.along)
    m.beam(trim, foot + UP * 0.06, top + UP * 0.1, w * 1.1, 0.04)
    m.beam(mat, foot + UP * 0.03, top + UP * 0.05, w * 0.8, 0.06)


def coped_gable(m, cx, cz, wx, wz, eave, rise, axis='x', mat='ashlar', trim='rock_pale', over=0.05, crown=0.13, ends=(-1, 1)):
    """A gable wall that stands up past its roof, with a coping of stone, kneelers at its feet and a cross at its top."""
    a, side = (v(1, 0, 0), v(0, 0, 1)) if axis == 'x' else (v(0, 0, 1), v(1, 0, 0))
    long, half = (wx, wz / 2) if axis == 'x' else (wz, wx / 2)
    for s in ends:
        base = v(cx, 0, cz) + a * (s * long / 2)
        top = base + UP * (eave + rise + over)
        for t in (-1, 1):
            foot = base + side * (t * (half + 0.03)) + UP * (eave - 0.02 + over)
            m.beam(mat, foot - UP * 0.03, top - UP * 0.03, 0.09, 0.08)
            m.beam(trim, foot + UP * 0.02, top + UP * 0.02, 0.115, 0.03)
            # knobs climbing the coping
            for k in np.linspace(0.16, 0.86, 5):
                m.ball(trim, foot + (top - foot) * k + UP * 0.05, 0.021, sides=6, rings=4)
            m.box(trim, foot - UP * 0.02, (0.13, 0.1, 0.13))
        m.poly(mat, [base + a * s * 0.02 - side * half + UP * eave, base + a * s * 0.02 + side * half + UP * eave,
                     base + a * s * 0.02 + UP * (eave + rise + over)], out=a * s)
        if crown:
            cross(m, top + UP * 0.03, crown, 'iron')
