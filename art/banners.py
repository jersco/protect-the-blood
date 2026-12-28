"""The banner that is carried beside the first of a company, as something solid: a pole of three metres with a point on it, the
cloth of the town hung from a bar across it, and sewn on both sides of that a sign of who they are.

One unit is a tile, 2.63 metres. The cloth hangs across the way the eye looks when the land is not turned."""
import numpy as np

import hearth
from mesh import Model, unit, v, UP

PI = np.pi
SIGNS = ('spear', 'bow', 'horse')
HIGH = 1.14
# Half as wide as the cloth is, where it hangs from, how long its two tails are and how far up between them it is cut.
HALF, TOP, LONG, FORK = 0.165, 1.03, 0.50, 0.085
# Which way it hangs, and which way it looks.
ALONG, LOOKS = unit(v(1, 0, -1)), unit(v(1, 0, 1))
# The one who bears it has the pole at their side.
AT = ALONG * 0.115
# How wide the dark edge of the sign is.
EDGE = 0.013


def _on(u, down, off=0.0):
    """A place on the cloth: `u` from -1 to 1 across it, `down` from its bar, `off` before it. It hangs in folds that open downward."""
    fold = np.sin(u * 5.2 + 0.8) * 0.020 * min(down / LONG + 0.25, 1.0)
    return AT + ALONG * u * HALF + UP * (TOP - down) + LOOKS * (0.022 + fold + off)


def _foot(u):
    """How far down the cloth reaches there: in two tails."""
    return LONG - FORK * (1 - abs(u))


def _both(m, stuff, pts, off):
    """A face on either side of the cloth; `pts` are (u, down)."""
    for side in (1, -1):
        places = [_on(u, d, side * off) for u, d in pts]
        m.poly(stuff, places, uv=[(u * HALF, d) for u, d in pts], out=LOOKS * side)


def _stroke(m, pts, wide):
    """A line sewn on, through points in tiles from the middle of the sign."""
    pts = [np.asarray(p, np.float64) for p in pts]
    for a, b in zip(pts, pts[1:]):
        d = unit(b - a)
        s = np.array([-d[1], d[0]]) * wide / 2
        a, b = a - d * wide * 0.12, b + d * wide * 0.12
        _patch(m, [a + s, b + s, b - s, a - s])


def _patch(m, pts):
    """A pale piece with a dark edge, which is seen on cloth of any colour."""
    pts = np.asarray(pts, np.float64)
    out = pts - pts.mean(0)
    far = np.linalg.norm(out, axis=1)[:, None]
    for stuff, places, off in (('edge', pts + out / far * EDGE, 0.010), ('sewn', pts, 0.016)):
        _both(m, stuff, [(p[0] / HALF, 0.205 - p[1]) for p in places], off)


def _sign(m, kind):
    if kind == 'spear':
        for s in (-1, 1):
            _stroke(m, [(-s * 0.080, -0.100), (-s * 0.010, -0.012), (s * 0.058, 0.074)], 0.021)
            _patch(m, [(s * 0.100, 0.127), (s * 0.090, 0.066), (s * 0.058, 0.074), (s * 0.044, 0.103)])
    elif kind == 'bow':
        arc = [(-0.050 + 0.120 * np.cos(t), 0.132 * np.sin(t)) for t in np.linspace(-1.15, 1.15, 8)]
        _stroke(m, arc, 0.024)
        _stroke(m, [arc[0], (-0.062, 0.0), arc[-1]], 0.011)
        _stroke(m, [(-0.095, 0.0), (0.0, 0.0), (0.075, 0.0)], 0.016)
        _patch(m, [(0.125, 0.0), (0.066, 0.034), (0.066, -0.034)])
    else:
        _stroke(m, [(0.078 * np.cos(t), 0.012 + 0.090 * np.sin(t)) for t in np.linspace(-0.32 * PI, 1.32 * PI, 11)], 0.040)


def banner(n):
    m = Model()
    m.whole = True
    g = [(np.cos(a), np.sin(a)) for a in np.linspace(0, 2 * PI, 7)[:-1]]
    round_ = lambda r: [(x * r, y * r) for x, y in g]
    hearth.bar(m, AT - UP * 0.05, AT + UP * HIGH, round_(0.0135), lambda t, k: 'timber_dark', 7 + n, parts=4, rough=0.06, thin=(1.15, 0.85))
    # The point, four-sided, over a collar.
    m.lathe('gilt', AT + UP * (HIGH - 0.030), [(0.020, 0.0), (0.024, 0.014), (0.016, 0.030)], sides=6)
    m.lathe('steel', AT + UP * HIGH, [(0.010, 0.0), (0.030, 0.040), (0.0, 0.135)], sides=4, smooth=False)
    bar_at = AT + UP * (TOP + 0.008) + LOOKS * 0.020
    hearth.bar(m, bar_at - ALONG * (HALF + 0.026), bar_at + ALONG * (HALF + 0.026), round_(0.0105), lambda t, k: 'timber_dark', 17 + n, parts=2, rough=0.05)
    for s in (-1, 1):
        m.ball('gilt', bar_at + ALONG * s * (HALF + 0.034), 0.018, sides=6, rings=4)
    across, downs = np.linspace(-1, 1, 9), np.linspace(0, 1, 6)
    for i in range(8):
        for j in range(5):
            a, b = across[i], across[i + 1]
            _both(m, 'own', [(a, downs[j] * _foot(a)), (b, downs[j] * _foot(b)), (b, downs[j + 1] * _foot(b)), (a, downs[j + 1] * _foot(a))], 0.001)
    # A gold hem at its sides and foot.
    for i in range(8):
        a, b = across[i], across[i + 1]
        _both(m, 'hem', [(a, _foot(a) - 0.020), (b, _foot(b) - 0.020), (b, _foot(b)), (a, _foot(a))], 0.008)
    for s in (-1, 1):
        for j in range(5):
            _both(m, 'hem', [(s, downs[j] * LONG), (s * 0.90, downs[j] * LONG), (s * 0.90, downs[j + 1] * LONG - (0.018 if j == 4 else 0)), (s, downs[j + 1] * LONG)], 0.007)
    _sign(m, SIGNS[n])
    return m
