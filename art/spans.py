"""What leads over water, and the fairy rings: a tile of a bridge, a landing with a boat tied up at it, a boat, and a
ring of pale mushrooms among leaning stones. The water lies at height 0, a bridge is walked on at DECK. Made along x and
turned for the other way."""
import numpy as np

from mesh import Model, rng, v

DECK = 0.24
# How the pieces are numbered, as the game chooses them.
KINDS = ['bridge_x', 'bridge_z', 'landing_x', 'landing_z', 'boat_x', 'boat_z', 'ring']


def _boards(m, a, b, z, wide, y, seed, mat='planks'):
    g = rng(seed)
    n = max(1, int(round((b - a) / 0.105)))
    step = (b - a) / n
    for i in range(n):
        m.box(mat if g.random() < 0.72 else 'planks_dark', v(a + step * (i + 0.5), y - 0.018 + g.uniform(-0.004, 0.004), z + g.uniform(-0.012, 0.012)),
              (step * 0.93, 0.034, wide * g.uniform(0.97, 1.03)), yaw=g.uniform(-0.02, 0.02), offset=(g.random(), g.random()))


def _bridge(m):
    half = 0.33
    _boards(m, -0.5, 0.5, 0.0, half * 2, DECK, 11)
    for z in (-half * 0.72, half * 0.72):
        m.box('timber_dark', v(0, DECK - 0.075, z), (1.0, 0.075, 0.06))
    for x in (-0.25, 0.25):
        for z, s in ((-half, -1), (half, 1)):
            m.cylinder('logs', (x, -0.02, z), 0.042, DECK + 0.25, 7)
            m.beam('timber', v(x, 0.03, z * 0.96), v(x + 0.18, DECK - 0.09, z * 0.96), 0.03)
        m.beam('timber_dark', v(x, DECK - 0.13, -half - 0.05), v(x, DECK - 0.13, half + 0.05), 0.05)
    for z in (-half, half):
        m.beam('timber', v(-0.5, DECK + 0.185, z), v(0.5, DECK + 0.185, z), 0.036)
        m.beam('timber_dark', v(-0.5, DECK + 0.095, z), v(0.5, DECK + 0.095, z), 0.022)


def _boat(m, at=(0.0, 0.0), long=1.08, wide=0.40, high=0.15, seed=5):
    cx, cz = at
    n = 11
    # Rib by rib: half as wide at the gunwale, how high that is, and half as wide at the floor.
    ribs = []
    for i in range(n):
        t = 2.0 * i / (n - 1) - 1.0
        full = max(1.0 - abs(t) ** 2.6, 0.0)
        ribs.append((cx + t * long / 2, wide / 2 * full ** 0.75 + 0.008, high + 0.10 * abs(t) ** 3, wide * 0.3 * full + 0.004))
    for i in range(n - 1):
        (x0, w0, h0, f0), (x1, w1, h1, f1) = ribs[i], ribs[i + 1]
        for s in (-1, 1):
            low = (v(x0, -0.05, cz + s * f0), v(x1, -0.05, cz + s * f1))
            top = (v(x0, h0, cz + s * w0), v(x1, h1, cz + s * w1))
            inner = (v(x0, h0, cz + s * max(w0 - 0.024, 0.0)), v(x1, h1, cz + s * max(w1 - 0.024, 0.0)))
            floor = (v(x0, 0.035, cz + s * f0 * 0.9), v(x1, 0.035, cz + s * f1 * 0.9))
            out, inn = v(0, 0.35, s), v(0, 0.35, -s)
            m.poly('planks_dark', [low[0], low[1], top[1], top[0]], out=out)
            m.poly('timber_pale', [top[0], top[1], inner[1], inner[0]], out=v(0, 1, 0))
            m.poly('planks', [inner[0], inner[1], floor[1], floor[0]], out=inn)
        m.poly('planks', [v(x0, 0.035, cz - f0 * 0.9), v(x1, 0.035, cz - f1 * 0.9), v(x1, 0.035, cz + f1 * 0.9), v(x0, 0.035, cz + f0 * 0.9)], out=v(0, 1, 0))
    for t, share in ((-0.5, 0.74), (0.5, 0.74)):
        m.box('planks_pale', v(cx + t * long / 2, high - 0.035, cz), (0.075, 0.02, wide * share))
    for t in (-1, 1):
        m.beam('timber_dark', v(cx + t * long * 0.485, 0.02, cz), v(cx + t * long * 0.53, high + 0.19, cz), 0.034)
    # The oars, laid in.
    for s in (-1, 1):
        m.beam('timber_pale', v(cx - 0.30, high + 0.02, cz + s * 0.10), v(cx + 0.34, high + 0.05, cz + s * 0.15), 0.018)
        m.box('planks_pale', v(cx + 0.38, high + 0.055, cz + s * 0.153), (0.13, 0.012, 0.045))


def _landing(m):
    z = 0.46
    _boards(m, -0.5, 0.5, z, 0.32, 0.15, 23)
    for x in (-0.36, 0.0, 0.36):
        for dz in (-0.16, 0.16):
            m.cylinder('logs', (x, -0.02, z + dz), 0.036, 0.20 if dz < 0 else 0.36, 7)
    m.box('timber_dark', v(0, 0.085, z - 0.1), (1.0, 0.06, 0.045))
    m.box('timber_dark', v(0, 0.085, z + 0.1), (1.0, 0.06, 0.045))
    # A lantern post and a coil of rope.
    m.cylinder('timber_dark', (0.36, 0.1, z + 0.16), 0.022, 0.62, 6)
    m.beam('iron', v(0.36, 0.70, z + 0.16), v(0.36, 0.70, z + 0.02), 0.016)
    m.box('iron', v(0.36, 0.63, z + 0.03), (0.06, 0.09, 0.06))
    m.lathe('sack', v(-0.18, 0.152, z + 0.03), [(0.03, 0), (0.07, 0.0), (0.075, 0.03), (0.035, 0.035)], 10)
    _boat(m, (0.05, z + 0.47), long=0.98, wide=0.36)


def _turned(m):
    out = Model()
    out.merge(m, yaw=np.pi / 2)
    return out


def _ring(m):
    g = rng(77)
    n = 27
    for i in range(n):
        a = 2 * np.pi * (i + g.uniform(-0.3, 0.3)) / n
        r = 1.02 + g.uniform(-0.07, 0.07)
        for k in range(1 + int(g.random() < 0.55)):
            x, z = np.cos(a) * r + k * g.uniform(-0.1, 0.1), np.sin(a) * r + k * g.uniform(-0.1, 0.1)
            h = g.uniform(0.07, 0.19) * (0.7 if k else 1.0)
            cap = h * g.uniform(0.42, 0.62)
            m.cylinder('linen', (x, -0.01, z), h * 0.13, h, 6, top=False, taper=0.75)
            m.lathe('plaster_white', v(x, h - cap * 0.12, z), [(cap * 0.2, -0.004), (cap, 0.0), (cap * 0.86, cap * 0.34), (cap * 0.42, cap * 0.62), (0.0, cap * 0.7)], 9)
    for i, (a, h) in enumerate(((0.35, 0.62), (1.55, 0.44), (2.75, 0.70), (3.9, 0.38), (5.2, 0.56))):
        r = 1.36 + g.uniform(-0.05, 0.08)
        x, z = np.cos(a) * r, np.sin(a) * r
        m.rock('rock_pale', (x, h * 0.42, z), 0.13 + h * 0.05, h * 0.62, 0.10 + h * 0.04, 300 + i, 0.16)
        m.rock('rock', (x + 0.13, 0.03, z + 0.08), 0.09, 0.06, 0.08, 320 + i, 0.25)


def piece(n):
    m = Model()
    kind = KINDS[n]
    {'bridge': _bridge, 'landing': _landing, 'boat': _boat, 'ring': _ring}[kind.split('_')[0]](m)
    return _turned(m) if kind.endswith('_z') else m
