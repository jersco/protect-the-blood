"""The sorcerers' tower, on 2 by 2 tiles, in three ages: a slim crooked octagonal tower thrusting up in kinked stages, a
lantern drum under a pointed spire, iron claws holding a floating blue-violet shard over the top, a ring of standing
stones with runes and iron braziers of cold flame about it, tall narrow windows glowing blue-violet, and chains that
hang lanterns from the gallery. Not taller than the hall's keep."""
import numpy as np

import gothic as G
import parts as P
import props as R
from mesh import Model, rng, unit, v, UP

PI = np.pi
APOTHEM = np.cos(PI / 8)
YAW0 = -PI / 8


class _Side:
    """A flat face of the tower at angle `a` (0 toward +x, a right angle toward +z), `dist` from its axis, with the
    same `p(u, y, out)` as `parts.Face`."""

    def __init__(self, a, dist, cx=0.0, cz=0.0):
        self.n = v(np.cos(a), 0, np.sin(a))
        self.along = v(np.sin(a), 0, -np.cos(a))
        self.mid = v(cx, 0, cz) + self.n * dist
        self.yaw = PI / 2 - a

    def p(self, u, y, out=0.0):
        return self.mid + self.along * u + UP * y + self.n * out


def _lancet(m, f, u, y, w, h, trim='rock_pale', pane='hexglass', sill=True):
    """A tall narrow pointed window aglow with cold light: dark surround, pane, dressed jambs and arch, iron saddle."""
    m.box('void', f.p(u, y + h / 2, -0.006), (w, h, 0.022), yaw=f.yaw, skip=('-z',))
    m.box(pane, f.p(u, y + h / 2, 0.006), (w * 0.88, h, 0.012), yaw=f.yaw, skip=('-z',))
    G._fill(m, pane, f, u, y + h, w * 0.9, 0.012)
    for s in (-1, 1):
        m.box(trim, f.p(u + s * (w / 2 + 0.008), y + h / 2, 0.016), (0.024, h, 0.032), yaw=f.yaw)
    G._arch(m, trim, f, u, y + h, w + 0.02, 0.02, 0.03)
    if w >= 0.13:
        m.box(trim, f.p(u, y + h * 0.56, 0.014), (0.014, h * 1.12, 0.012), yaw=f.yaw)
    m.box('iron', f.p(u, y + h * 0.5, 0.012), (w * 0.84, 0.008, 0.006), yaw=f.yaw)
    if sill:
        m.box(trim, f.p(u, y - 0.012, 0.027), (w + 0.07, 0.026, 0.054), yaw=f.yaw)


def _ring(m, mat, at, profile, sides=8, yaw=YAW0):
    """A lathed band of stone or iron about the upright at `at`: its profile (radius, height over `at`)."""
    m.lathe(mat, at, profile, sides, False, yaw)


def _section(m, mat, centre, y0, y1, r0, r1, turn=0.0, band=None, band_h=0.06):
    """One kinked stage of the tower: an eight-sided taper from r0 at y0 to r1 at y1, with a band at each end."""
    c = v(centre[0], 0, centre[1])
    yaw = YAW0 + turn
    m.lathe(mat, c + UP * y0, [(r0, 0.0), (r1, y1 - y0)], 8, False, yaw)
    if band:
        for y, r in ((y0, r0), (y1, r1)):
            _ring(m, band, c + UP * (y - band_h * 0.4),
                  [(r + 0.026, 0.0), (r + 0.03, band_h * 0.5), (r + 0.012, band_h * 0.9), (r, band_h)], yaw=yaw)


def _shard(m, at, h, r, mat='hexcore'):
    """A floating crystal shard: a faceted spindle, widest a third of the way up, a point below and above."""
    m.lathe(mat, at, [(0.0, 0.0), (r * 0.55, h * 0.14), (r, h * 0.35), (r * 0.60, h * 0.70), (0.0, h)], 6, False, 0.4)


def _claws(m, axis, apex, orb_h, r_c, orb_r, n=4, yaw0=0.0, thick=0.034):
    """Iron claws standing on a collar at the spire's tip, bowing out and closing on the lower half of the floating
    shard, whose point rises free over them: the shard's foot floats 0.10 above the apex."""
    y_orb = apex + orb_h / 2 + 0.10
    r_out = orb_r + 0.095
    prof = [(r_c, apex - 0.115), (r_out * 0.96, y_orb - 0.30), (r_out, y_orb - orb_h * 0.14 - 0.03),
            (orb_r + 0.022, y_orb - orb_h * 0.06)]
    for k in range(n):
        a = yaw0 + 2 * PI * k / n
        d = v(np.cos(a), 0, np.sin(a))
        pts = [v(axis[0], 0, axis[1]) + d * r + UP * y for r, y in prof]
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            m.beam('iron', p, q, thick * (1.2 if i == 0 else 0.9))
        m.ball('iron', pts[-1], thick * 0.95, sides=6, rings=4)
    _ring(m, 'iron', v(axis[0], apex - 0.17, axis[1]),
          [(r_c + 0.025, 0.0), (r_c + 0.03, 0.045), (r_c * 0.8, 0.075), (r_c * 0.5, 0.07)], yaw=PI / 8)


def _chain(m, a, b, sag=0.12, n=7, r=0.015):
    """An iron chain from `a` to `b`, hanging in a curve `sag` below the straight line between them."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    mid = (a + b) / 2 - UP * sag
    pts = [(1 - t) ** 2 * a + 2 * t * (1 - t) * mid + t * t * b for t in np.linspace(0, 1, n + 1)]
    for i, (p, q) in enumerate(zip(pts, pts[1:])):
        m.beam('iron', p, q, r * (1.45 if i % 2 else 1.0))


def _lantern(m, at, h=0.17, r=0.055):
    """An iron lantern with a glowing pane, hung by its ring from `at`."""
    at = np.asarray(at, np.float64)
    m.beam('iron', at, at - UP * 0.055, 0.016)
    top = at - UP * 0.06
    m.box('hexglass', top - UP * (h / 2 + 0.01), (r * 1.7, h, r * 1.7), turn=True)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.beam('iron', top - UP * 0.005 + v(sx * r, 0, sz * r), top - UP * (h + 0.02) + v(sx * r, 0, sz * r), 0.017)
    m.lathe('iron', top, [(r * 1.65, 0.0), (0.012, 0.07)], 4, False, PI / 4)
    m.box('iron', top - UP * (h + 0.03), (r * 2.3, 0.022, r * 2.3), turn=True)
    m.cone('iron', top - UP * (h + 0.075), r * 0.5, 0.05, 4)


def _brazier(m, at, s=1.0):
    """An iron tripod brazier with cold blue-violet flames."""
    at = v(at[0], 0, at[1])
    for a in (0.3, 0.3 + 2 * PI / 3, 0.3 + 4 * PI / 3):
        m.beam('iron', at + v(np.cos(a) * 0.15 * s, 0, np.sin(a) * 0.15 * s),
               at + v(np.cos(a) * 0.065 * s, 0.36 * s, np.sin(a) * 0.065 * s), 0.024 * s)
    m.lathe('iron', at + UP * 0.33 * s,
            [(0.05 * s, 0.0), (0.11 * s, 0.055 * s), (0.155 * s, 0.125 * s), (0.14 * s, 0.14 * s)], 8, False)
    for k in range(3):
        a = k * 2 * PI / 3 + 0.5
        m.cone('hexfire', at + UP * (0.455 * s) + v(np.cos(a) * 0.05 * s, 0, np.sin(a) * 0.05 * s),
               0.052 * s, (0.20 - 0.02 * k) * s, 6)
    m.cone('hexcore', at + UP * 0.46 * s, 0.045 * s, 0.25 * s, 6)


def _menhir(m, a, dist, h, w, seed, mat='fieldstone_dark', rune=None):
    """A standing stone of the ring at angle `a`, `dist` from the middle: a rough hewn five-sided monolith, leaning a
    little, with a glowing rune cut into its outward face if given."""
    g = rng(seed, 57)
    cx, cz = np.cos(a) * dist, np.sin(a) * dist
    turn = g.uniform(0, PI)
    lean = v(g.uniform(-0.05, 0.05), 0, g.uniform(-0.04, 0.04))
    n = 5
    ang = turn + np.arange(n) * 2 * PI / n
    wob = g.uniform(0.84, 1.1, n)
    taper = g.uniform(0.66, 0.84, n)
    low = [v(cx + np.cos(t) * w * wob[i], -0.04, cz + np.sin(t) * w * wob[i] * 0.78) for i, t in enumerate(ang)]
    high = [v(cx + np.cos(t) * w * wob[i] * taper[i] + lean[0], h * 0.82, cz + np.sin(t) * w * wob[i] * taper[i] * 0.78 + lean[2])
            for i, t in enumerate(ang)]
    crown = v(cx + lean[0] * 1.5 + g.uniform(-0.05, 0.05), h, cz + lean[2] * 1.5 + g.uniform(-0.03, 0.03))
    radial = v(np.cos(a), 0, np.sin(a))
    facing = None
    for i in range(n):
        j = (i + 1) % n
        out = (low[i] + low[j] + high[j] + high[i]) / 4 - v(cx, h * 0.42, cz)
        m.poly(mat, [low[i], low[j], high[j], high[i]], out=out)
        m.poly(mat, [high[i], high[j], crown], out=out + UP * 0.25)
        side = unit(v(out[0], 0, out[2]))
        if facing is None or float(side @ radial) > facing[0]:
            facing = (float(side @ radial), side, (low[i] + low[j]) * 0.20 + (high[i] + high[j]) * 0.30 + UP * h * 0.10)
    if rune:
        _, side, at = facing
        p = at + side * 0.022
        m.box(rune, p, (0.036, 0.14, 0.034), yaw=PI / 2 - np.arctan2(side[2], side[0]))
        m.box(rune, p, (0.10, 0.032, 0.034), yaw=PI / 2 - np.arctan2(side[2], side[0]))


def _door(m, a, dist, y, w=0.22, h=0.34, trim='rock_pale'):
    """A pointed door in a tower face, with steps down to the paving."""
    f = _Side(a, dist)
    G.door(m, f, 0.0, w, h, 'planks_dark', trim, y=y, orders=3, step=None)
    for s in (-1, 1):
        m.box(trim, f.p(s * (w / 2 + 0.085), y - 0.075, 0.035), (w / 2 + 0.10, 0.03, 0.075), yaw=f.yaw)
    n = f.n
    for k, (deep, high) in enumerate(((0.30, y - 0.065), (0.13, y - 0.135))):
        m.box('rock_pale' if k == 0 else 'ashlar', v(0, 0, 0) + n * (dist + deep / 2) + UP * high / 2,
              (w + 0.34 - k * 0.12, high, deep))


def _steps(m, radii, heights, mats, yaw=YAW0):
    """Two octagonal steps about the middle, lowest and widest first."""
    y = 0.0
    for (r, h, mat) in zip(radii, heights, mats):
        _ring(m, mat, v(0, y, 0), [(r, 0.0), (r * 0.97, h), (0.0, h)], yaw=yaw)
        y += h


def _yard(m, seed, r=0.94):
    """A round paved yard with a ragged edge, a few loose setts about its rim and tufts of grass in the joints."""
    g = rng(seed, 59)
    n = 40
    edge = []
    for i in range(n):
        a = 2 * PI * i / n
        wob = 1.0 + 0.035 * np.sin(a * 3 + seed) + 0.02 * np.sin(a * 7 + seed * 2)
        rr = r * wob * (0.94 + 0.06 * (abs(np.cos(a)) ** 4 + abs(np.sin(a)) ** 4) ** 0.25)
        edge.append((np.cos(a) * rr, np.sin(a) * rr))
    for i in range(n):
        px, pz = edge[i]
        qx, qz = edge[(i + 1) % n]
        m.poly('cobble', [(0.0, 0.034, 0.0), (px, 0.034, pz), (qx, 0.034, qz)], out=UP)
    for i in range(26):
        a = 2 * PI * (i + g.uniform(-0.3, 0.3)) / 26
        out = g.uniform(0.92, 1.02)
        size = g.uniform(0.04, 0.075)
        mat = 'fieldstone_dark' if i % 3 else ('rock_brown' if g.random() < 0.5 else 'soil')
        m.rock(mat, (np.cos(a) * r * out, 0.03, np.sin(a) * r * out), size, size * 0.3, size,
               int(g.integers(1 << 30)), 0.25, 2)
    for i in range(12):
        a = 2 * PI * (i + g.uniform(-0.4, 0.4)) / 12
        R.tuft(m, (np.cos(a) * r * g.uniform(0.97, 1.03), 0.0, np.sin(a) * r * g.uniform(0.97, 1.03)),
               g.uniform(0.05, 0.085), seed * 41 + i)


PLANS = {
    1: dict(radii=(0.60, 0.46), step_h=(0.12, 0.10), step_mats=('fieldstone_dark', 'fieldstone'),
            stage_a=(0.20, 1.00, 0.44, 0.40), stage_b=(0.97, 1.74, 0.36, 0.325), stage_c=(1.71, 2.34, 0.29, 0.25),
            drum=(2.32, 2.60, 0.28, 0.27), roof=(2.58, 0.31, 0.84), turn_a=0.0, turn_b=0.10, turn_c=0.22, turn_d=0.30,
            shifts=((0.0, 0.0), (0.065, -0.03), (0.145, -0.065), (0.17, -0.075)),
            body=('fieldstone_dark', 'plaster', 'plaster'), bands=('ashlar', 'timber_dark', 'timber_dark'),
            roof_mat='thatch_old', trim='ashlar', trim2='rock_pale', frame=True,
            orb_h=0.46, orb_r=0.115, claws=3, small_shards=0, r_c=0.105,
            stones=((0.30, 0.44), (2.25, 0.38), (3.40, 0.42), (4.35, 0.40), (5.35, 0.46)),
            stone_mat='rock', stone_runes=None, braziers=((0.92, 0.60), (2.22, 0.60)),
            lanterns=((1.20, 0.66, 0.52), (1.94, 0.66, 0.56)), windows='small'),
    2: dict(radii=(0.64, 0.50), step_h=(0.13, 0.11), step_mats=('fieldstone_dark', 'fieldstone'),
            stage_a=(0.22, 1.08, 0.47, 0.43), stage_b=(1.05, 1.88, 0.39, 0.355), stage_c=(1.85, 2.56, 0.32, 0.28),
            drum=(2.54, 2.86, 0.35, 0.34), roof=(2.84, 0.355, 0.98), turn_a=0.0, turn_b=0.10, turn_c=0.22, turn_d=0.30,
            shifts=((0.0, 0.0), (0.07, -0.035), (0.155, -0.075), (0.18, -0.085)),
            body=('fieldstone_dark', 'fieldstone', 'fieldstone'), bands=('rock_pale', 'ashlar', 'ashlar'),
            roof_mat='slate', trim='ashlar', trim2='rock_pale', frame=False,
            orb_h=0.54, orb_r=0.14, claws=4, small_shards=1, r_c=0.125,
            stones=((0.25, 0.66), (0.95, 0.60), (2.18, 0.70), (3.15, 0.58), (4.10, 0.66), (5.30, 0.62)),
            stone_mat='fieldstone_dark', stone_runes='hexglass', braziers=((0.92, 0.60), (2.22, 0.60), (0.40, 0.64)),
            lanterns=((1.02, 0.66, 0.56), (1.40, 0.64, 0.52), (1.90, 0.68, 0.60)), windows='tall'),
    3: dict(radii=(0.66, 0.52), step_h=(0.14, 0.12), step_mats=('fieldstone_dark', 'ashlar'),
            stage_a=(0.24, 1.10, 0.49, 0.45), stage_b=(1.07, 1.94, 0.41, 0.37), stage_c=(1.91, 2.66, 0.335, 0.29),
            drum=(2.64, 3.00, 0.37, 0.36), roof=(2.98, 0.375, 1.02), turn_a=0.0, turn_b=0.10, turn_c=0.22, turn_d=0.30,
            shifts=((0.0, 0.0), (0.075, -0.035), (0.17, -0.08), (0.20, -0.09)),
            body=('ashlar', 'ashlar', 'ashlar'), bands=('rock_pale', 'lead', 'lead'),
            roof_mat='slate', trim='limestone', trim2='rock_pale', frame=False,
            orb_h=0.58, orb_r=0.165, claws=4, small_shards=2, r_c=0.135,
            stones=((0.10, 0.72), (0.95, 0.64), (2.16, 0.76), (3.12, 0.64), (4.05, 0.74), (5.25, 0.68), (5.92, 0.56)),
            stone_mat='fieldstone_dark', stone_runes='hexglass', braziers=((0.92, 0.60), (2.22, 0.60), (0.40, 0.64), (2.90, 0.63)),
            lanterns=((1.00, 0.66, 0.58), (1.42, 0.64, 0.54), (1.92, 0.68, 0.62), (0.46, 0.66, 0.56)), windows='tall'),
}


def sanctum(age):
    """The sorcerers' tower of one age."""
    p = PLANS[age]
    m = Model()
    _yard(m, 900 + age)
    _steps(m, p['radii'], p['step_h'], p['step_mats'])
    top_step = sum(p['step_h'])
    sa, sb, sc = p['stage_a'], p['stage_b'], p['stage_c']
    drum, roof = p['drum'], p['roof']
    sa_c, sb_c, sc_c, sd_c = p['shifts']
    turns = (p['turn_a'], p['turn_b'], p['turn_c'], p['turn_d'])
    # the three kinked stages of the tower
    _section(m, p['body'][0], sa_c, sa[0], sa[1], sa[2], sa[3], turns[0], p['bands'][0])
    _section(m, p['body'][1], sb_c, sb[0], sb[1], sb[2], sb[3], turns[1], p['bands'][1])
    _section(m, p['body'][2], sc_c, sc[0], sc[1], sc[2], sc[3], turns[2], p['bands'][2])
    if p['frame']:
        # timber posts up the corners of the two upper stages, a rail between them and braces
        for (st, c, turn) in ((sb, sb_c, turns[1]), (sc, sc_c, turns[2])):
            y0, y1, r0, r1 = st
            for k in range(8):
                a = YAW0 + turn + k * PI / 4
                d = v(np.cos(a), 0, np.sin(a))
                m.beam('timber_dark', v(c[0], y0, c[1]) + d * (r0 + 0.006), v(c[0], y1, c[1]) + d * (r1 + 0.006), 0.05)
            ym = (y0 + y1) / 2
            rm = (r0 + r1) / 2 + 0.008
            _ring(m, 'timber_dark', v(c[0], ym, c[1]), [(rm, 0.0), (rm + 0.02, 0.028), (rm, 0.056)], yaw=YAW0 + turn)
    # the lantern drum: a flared corbel course, the drum, and a band under the spire
    dc = sd_c
    if age == 1:
        _ring(m, 'timber_dark', v(dc[0], sc[1] - 0.02, dc[1]), [(sc[3] + 0.005, 0.0), (drum[2] + 0.02, 0.14)], yaw=YAW0 + turns[2])
        _ring(m, p['body'][2], v(dc[0], drum[0], dc[1]), [(drum[2] + 0.02, 0.0), (drum[3] + 0.005, drum[1] - drum[0])], yaw=YAW0 + turns[3])
        _ring(m, 'timber_dark', v(dc[0], drum[1] - 0.03, dc[1]), [(drum[3] + 0.05, 0.0), (drum[3] + 0.055, 0.03), (drum[3] + 0.03, 0.055)], yaw=YAW0 + turns[3])
    else:
        _ring(m, p['trim'], v(dc[0], sc[1] - 0.04, dc[1]),
              [(sc[3] + 0.005, 0.0), (sc[3] + 0.035, 0.07), (drum[2] + 0.015, 0.17)], yaw=YAW0 + turns[2])
        _ring(m, p['trim2'], v(dc[0], sc[1] + 0.115, dc[1]),
              [(drum[2] + 0.022, 0.0), (drum[2] + 0.03, 0.03), (drum[2] + 0.005, 0.06)], yaw=YAW0 + turns[3])
        _ring(m, p['body'][2], v(dc[0], drum[0], dc[1]), [(drum[2], 0.0), (drum[3], drum[1] - drum[0])], yaw=YAW0 + turns[3])
        _ring(m, p['trim2'], v(dc[0], drum[1] - 0.06, dc[1]),
              [(drum[3] + 0.012, 0.0), (drum[3] + 0.03, 0.025), (drum[3] + 0.035, 0.055), (drum[3] + 0.02, 0.08)], yaw=YAW0 + turns[3])
        # small pinnacles or iron spikes at the corners of the drum, against the spire
        for k in range(4):
            a = turns[3] + k * PI / 2
            d = v(np.cos(a), 0, np.sin(a))
            base = v(dc[0], drum[1] - 0.03, dc[1]) + d * (drum[3] * 0.96)
            if age >= 3:
                G.pinnacle(m, base, 0.085, 0.16, 0.34, 'limestone', 'rock_pale')
            else:
                m.beam('iron', base, base + UP * 0.24, 0.028)
                m.ball('iron', base + UP * 0.25, 0.032, sides=6, rings=4)
    # the pointed spire
    axis = v(dc[0], roof[0], dc[1])
    r_s, h_s = roof[1], roof[2]
    prof = [(r_s * 1.20, 0.0), (r_s * 0.94, h_s * 0.09), (r_s * 0.62, h_s * 0.36), (0.0, h_s)]
    m.lathe(p['roof_mat'], axis, prof, 8, False, PI / 8)
    _ring(m, 'lead' if age > 1 else 'timber_dark', axis - UP * 0.035,
          [(r_s * 1.10, 0.0), (r_s * 1.24, 0.035), (r_s * 1.20, 0.07)], yaw=PI / 8)
    for i in range(8):
        t = PI / 8 + i * 2 * PI / 8
        n = v(np.cos(t), 0, np.sin(t))
        pts = [axis + n * a + UP * b for a, b in prof]
        for a, b in zip(pts, pts[1:]):
            m.beam('lead' if age > 1 else 'timber_dark', a + n * 0.004, b + n * 0.004, 0.022)
        if age >= 2 and n[0] + n[2] > -0.5:
            for k in (0.22, 0.42, 0.62):
                rad = np.interp(k, [0.09, 0.36, 1.0], [r_s * 0.94, r_s * 0.62, 0.0])
                m.ball('lead', axis + n * (rad + 0.014) + UP * h_s * k, 0.022, sides=5, rings=4)
    apex = roof[0] + h_s
    # iron claws, the floating shard and smaller splinters about it
    _claws(m, (dc[0], dc[1]), apex, p['orb_h'], p['r_c'], p['orb_r'], p['claws'], yaw0=0.2)
    y_orb = apex + p['orb_h'] / 2 + 0.10
    _shard(m, v(dc[0], y_orb - p['orb_h'] / 2, dc[1]), p['orb_h'], p['orb_r'], 'hexcore')
    for k in range(p['small_shards']):
        a = 0.8 + k * 2.4
        rr = p['orb_r'] + 0.19
        _shard(m, v(dc[0] + np.cos(a) * rr, y_orb - 0.04 + k * 0.15, dc[1] + np.sin(a) * rr), p['orb_h'] * 0.36,
               p['orb_r'] * 0.42, 'hexglass')
    # the door on the +z face, with steps down to the paving
    door_a = PI / 2 + turns[0]
    door_dist = APOTHEM * (sa[2] + (sa[3] - sa[2]) * (top_step + 0.18 - sa[0]) / (sa[1] - sa[0]))
    _door(m, door_a, door_dist, top_step + 0.005, 0.22 if age < 3 else 0.24, 0.36 if age < 3 else 0.40,
          p['trim2'] if age > 1 else 'ashlar')
    f_d = _Side(door_a, door_dist)
    for k, (deep, high) in enumerate(((0.34, top_step * 0.70), (0.20, top_step * 0.36))):
        m.box('rock_pale' if k == 0 else 'ashlar', f_d.p(0, high / 2, deep / 2 + 0.03), (0.42 - k * 0.05, high, deep))
    # the town's cloth hung on iron rods from the two faces either side of the door
    for k0 in (0, 1):
        y = 0.86
        dist = APOTHEM * (sa[2] + (sa[3] - sa[2]) * (y - sa[0]) / (sa[1] - sa[0]))
        P.banner(m, _Side(turns[0] + k0 * PI / 4, dist), 0.0, y, 0.13, 0.40, mat='own', rod='iron')
    # tall narrow glowing windows on the faces the eye sees
    wkind = p['windows']
    for (st, c, turn, k0, w, h, yf) in (
            (sb, sb_c, turns[1], 0, 0.07 if wkind == 'small' else 0.08, 0.20 if wkind == 'small' else 0.36, 0.36),
            (sb, sb_c, turns[1], 1, 0.075 if wkind == 'small' else 0.092, 0.22 if wkind == 'small' else 0.40, 0.34),
            (sb, sb_c, turns[1], 2, 0.07 if wkind == 'small' else 0.08, 0.20 if wkind == 'small' else 0.36, 0.36),
            (sc, sc_c, turns[2], 0, 0.065 if wkind == 'small' else 0.075, 0.18 if wkind == 'small' else 0.34, 0.34),
            (sc, sc_c, turns[2], 1, 0.07 if wkind == 'small' else 0.085, 0.20 if wkind == 'small' else 0.36, 0.34),
            (sc, sc_c, turns[2], 2, 0.065 if wkind == 'small' else 0.075, 0.18 if wkind == 'small' else 0.34, 0.34)):
        y0, y1, r0, r1 = st
        y = y0 + (y1 - y0) * yf
        dist = APOTHEM * (r0 + (r1 - r0) * (y - y0) / (y1 - y0)) + 0.012
        _lancet(m, _Side(turn + k0 * PI / 4, dist, c[0], c[1]), 0.0, y, w, h, p['trim2'] if age > 1 else 'timber_pale')
    # the drum's openings, tall and narrow on its three visible faces
    for k0 in (0, 1, 2):
        dist = APOTHEM * (drum[2] + drum[3]) / 2 + 0.012
        _lancet(m, _Side(turns[3] + k0 * PI / 4, dist, dc[0], dc[1]), 0.0, drum[0] + 0.065, 0.11, 0.155,
                p['trim2'] if age > 1 else 'timber_pale', sill=False)
    # the ring of standing stones with runes, and the iron braziers of cold flame
    for i, (a, h) in enumerate(p['stones']):
        _menhir(m, a, 0.85 if age > 1 else 0.83, h if age > 1 else h * 0.85, 0.155 if age > 1 else 0.135, 700 + age * 20 + i,
                'fieldstone_dark' if age > 1 else p['stone_mat'], p['stone_runes'] if age > 1 or (age == 1 and i % 2 == 0) else None)
    for i, (a, dist) in enumerate(p['braziers']):
        _brazier(m, (np.cos(a) * dist, np.sin(a) * dist), 1.0 if age > 1 else 0.86)
    # chains down from the gallery, each ending in a hanging lantern
    for i, (a, r_l, drop) in enumerate(p['lanterns']):
        anchor = v(dc[0] + np.cos(a) * (drum[2] + 0.02), drum[0] + 0.10, dc[1] + np.sin(a) * (drum[2] + 0.02))
        at = v(np.cos(a) * r_l, anchor[1] - drop, np.sin(a) * r_l)
        _chain(m, anchor, at, sag=0.10 if i % 2 == 0 else 0.14, n=7)
        _lantern(m, at, 0.19, 0.06)
    return m
