"""What older days have left standing in the open: graves, a leaning cross, a chapel's last arch, standing stones, bare
trees, a gibbet. Nobody gathers or owns them; they are there for the land to be a place where things have happened."""
import numpy as np

import nature
import parts as P
import props as R
from mesh import Model, v

PI = np.pi
MANY = 8


def _grass(m, seed, n=6, wide=0.36):
    g = nature.rng(seed, 61)
    for i in range(n):
        R.tuft(m, v(g.uniform(-wide, wide), 0, g.uniform(-wide, wide)), g.uniform(0.06, 0.12), seed * 70 + i)


def _headstone(m, x, z, w, h, lean, kind, seed):
    """A slab that leans back, round, pointed or a cross."""
    foot, top = v(x, -0.02, z), v(x + lean[0], h, z + lean[1])
    m.beam('rock', foot, top, 0.05, w)
    if kind == 0:
        m.beam('rock', top, top + v(lean[0], w * 0.32, lean[1]) * 0.9, 0.05, w * 0.62)
    elif kind == 1:
        m.beam('rock_pale', top, top + v(lean[0], h * 0.5, lean[1]) * 0.8, 0.042, w * 0.34)
        arm = foot + (top - foot) * 1.12
        m.beam('rock_pale', arm + v(0, 0, -w * 0.62), arm + v(0, 0, w * 0.62), 0.042)
    m.box('soil', v(x + 0.17, 0.008, z), (0.26, 0.03, w * 0.9), jitter=0.01, seed=seed)


def graves():
    m = Model()
    for i, (x, z, w, h, lean) in enumerate((
            (-0.3, -0.24, 0.13, 0.2, (-0.03, 0.02)), (-0.28, 0.08, 0.12, 0.17, (0.04, 0.03)), (-0.24, 0.36, 0.14, 0.15, (-0.05, -0.03)),
            (0.2, -0.3, 0.13, 0.19, (0.02, -0.04)), (0.22, 0.2, 0.12, 0.13, (-0.07, 0.02)))):
        _headstone(m, x, z, w, h, lean, i % 3, i)
    _grass(m, 5, 9, 0.44)
    return m


def cross():
    m = Model()
    for i, (r, y) in enumerate(((0.44, 0.03), (0.32, 0.09), (0.21, 0.15))):
        m.box('rock' if i else 'rock_brown', v(0, y, 0), (r, 0.065, r), jitter=0.012, seed=i)
    low, high = v(0, 0.17, 0), v(0.05, 0.82, -0.03)
    m.beam('rock_pale', low, high, 0.075, 0.09)
    mid = low + (high - low) * 0.76
    side = v(0.7071, 0, -0.7071)
    m.beam('rock_pale', mid - side * 0.18, mid + side * 0.18, 0.07, 0.08)
    ring = [mid + side * np.cos(a) * 0.115 + v(0, np.sin(a) * 0.115, 0) for a in np.linspace(0, 2 * PI, 17)]
    for a, b in zip(ring, ring[1:]):
        m.beam('rock', a, b, 0.032)
    _grass(m, 9, 7)
    return m


def arch():
    """The west door of a chapel, alone."""
    m = Model()
    f = P.Face('+z', 0, 0, 0.0, 0.0)
    for s, tall in ((-1, 0.98), (1, 0.56)):
        m.box('ashlar', f.p(s * 0.25, tall / 2, 0), (0.17, tall, 0.17), jitter=0.012, seed=3 + s)
        m.box('rock_pale', f.p(s * 0.25, 0.05, 0), (0.22, 0.1, 0.22), jitter=0.01, seed=5 + s)
        m.box('rock_pale', f.p(s * 0.25, 0.5, 0), (0.2, 0.035, 0.2))
    # its arch, whole on the one side and broken off past the point on the other
    w = 0.36
    half = [(w / 2 - w * np.cos(a), w * np.sin(a)) for a in np.linspace(0, PI / 3, 6)]
    left = [f.p(x, 0.52 + y, 0) for x, y in half]
    right = [f.p(-x, 0.52 + y, 0) for x, y in half]
    for a, b in zip(left, left[1:]):
        m.beam('rock_pale', a, b, 0.09, 0.13)
    for a, b in list(zip(right, right[1:]))[2:]:
        m.beam('rock_pale', a, b, 0.09, 0.13)
    m.box('ashlar', f.p(-0.42, 0.24, 0), (0.2, 0.48, 0.14), jitter=0.016, seed=8)
    m.box('ashlar', f.p(-0.56, 0.12, 0), (0.12, 0.24, 0.14), jitter=0.016, seed=9)
    m.box('ashlar', f.p(0.42, 0.13, 0), (0.18, 0.26, 0.14), jitter=0.016, seed=10)
    g = nature.rng(4, 62)
    for i in range(9):
        r = g.uniform(0.03, 0.07)
        m.box('ashlar', v(g.uniform(-0.1, 0.62), r * 0.6, g.uniform(0.08, 0.5)), (r * 2, r * 1.5, r * 1.6), yaw=g.uniform(0, PI), jitter=0.01, seed=i)
    _grass(m, 12, 9, 0.5)
    return m


def stones():
    m = Model()
    for i, (x, z, r, h, lean) in enumerate(((-0.3, -0.12, 0.1, 0.66, 0.05), (0.06, -0.3, 0.09, 0.52, -0.05), (0.3, 0.06, 0.11, 0.6, 0.03),
                                            (-0.12, 0.32, 0.09, 0.4, -0.08), (0.34, 0.4, 0.08, 0.1, 0.0))):
        m.rock('rock' if i % 2 else 'rock_brown', v(x + lean, h * 0.42, z), r, h * 0.6, r * 0.75, 31 + i, 0.16)
    _grass(m, 14, 9, 0.46)
    return m


def bare(seed, tall):
    m = Model()
    m.merge(nature.dead_tree(seed), scale=tall)
    _grass(m, seed + 20, 5, 0.26)
    return m


def gibbet():
    """A post by the wayside with an empty cage, and a lantern somebody still lights."""
    m = Model()
    m.beam('timber_dark', v(-0.12, -0.02, 0.12), v(-0.1, 1.0, 0.1), 0.055)
    m.beam('timber_dark', v(-0.14, 0.95, 0.14), v(0.24, 0.98, -0.24), 0.045)
    m.beam('timber_dark', v(-0.1, 0.7, 0.1), v(0.07, 0.95, -0.07), 0.034)
    c = v(0.2, 0, -0.2)
    m.beam('iron', c + v(0, 0.96, 0), c + v(0, 0.84, 0), 0.012)
    for y, r in ((0.8, 0.045), (0.66, 0.072), (0.48, 0.066)):
        ring = [c + v(np.cos(a) * r, y, np.sin(a) * r) for a in np.linspace(0, 2 * PI, 11)]
        for a, b in zip(ring, ring[1:]):
            m.beam('iron', a, b, 0.012)
    for a in np.linspace(0, 2 * PI, 7)[:-1]:
        d = v(np.cos(a), 0, np.sin(a))
        m.beam('iron', c + d * 0.015 + v(0, 0.85, 0), c + d * 0.072 + v(0, 0.66, 0), 0.011)
        m.beam('iron', c + d * 0.072 + v(0, 0.66, 0), c + d * 0.066 + v(0, 0.48, 0), 0.011)
    R.stones(m, v(-0.1, 0, 0.1), 6, 0.14, 0.04, 3)
    _grass(m, 17, 6, 0.3)
    return m


def fallen():
    """The corner of a wall and the stump of a pillar."""
    m = Model()
    for i, (x, z, wx, wz, h) in enumerate(((-0.3, -0.3, 0.2, 0.14, 0.5), (-0.12, -0.3, 0.18, 0.14, 0.32), (0.06, -0.3, 0.18, 0.14, 0.16),
                                           (-0.33, -0.13, 0.14, 0.2, 0.36), (-0.33, 0.07, 0.14, 0.2, 0.2))):
        m.box('ashlar', v(x, h / 2, z), (wx, h, wz), jitter=0.016, seed=i)
    m.cylinder('rock_pale', (0.24, 0.0, 0.16), 0.11, 0.06, 10)
    m.cylinder('rock_pale', (0.24, 0.06, 0.16), 0.08, 0.3, 10)
    m.capsule('rock_pale', v(-0.02, 0.07, 0.42), v(0.26, 0.07, 0.5), 0.075, 0.075, sides=10)
    g = nature.rng(6, 63)
    for i in range(6):
        r = g.uniform(0.03, 0.06)
        m.box('ashlar', v(g.uniform(-0.2, 0.3), r * 0.6, g.uniform(-0.15, 0.3)), (r * 2, r * 1.4, r * 1.6), yaw=g.uniform(0, PI), jitter=0.01, seed=20 + i)
    _grass(m, 19, 9, 0.48)
    return m


def relic(n):
    return [graves, cross, arch, stones, lambda: bare(3, 1.5), gibbet, fallen, lambda: bare(8, 1.25)][n]()
