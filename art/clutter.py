"""The clutter of a street: barrels, crates, a cart that waits, a lamp on its post, firewood by a bench, railings, wreckage,
leaning grave stones, a gallows and washing on a line. Drawn as live shapes only; each stands about the middle of its place, its foot on the ground."""
import numpy as np

import gloom as G
import props as R
from mesh import Model, v

MANY = 10


def barrels():
    """0: three barrels, one of them on its side, and a sack against them."""
    m = Model()
    R.barrel(m, v(-0.09, 0, -0.03), 0.075, 0.19)
    R.barrel(m, v(0.08, 0, -0.07), 0.068, 0.17)
    R.barrel(m, v(-0.02, 0.19, -0.05), 0.058, 0.14)
    R.sack(m, v(0.05, 0, 0.09), 0.062, 3)
    R.pot(m, v(-0.12, 0, 0.12), 0.042)
    return m


def crates():
    """1: crates on each other, a barrel and stones that keep them from sliding."""
    m = Model()
    R.crate(m, v(-0.08, 0, 0.0), 0.16, 0.15, 'planks')
    R.crate(m, v(0.10, 0, -0.03), 0.13, 0.55, 'planks_pale')
    R.crate(m, v(-0.06, 0.16, -0.01), 0.115, 0.7, 'planks_dark')
    R.barrel(m, v(0.08, 0, 0.13), 0.062, 0.15)
    R.stones(m, v(-0.10, 0, 0.14), 4, 0.07, 0.03, 9)
    return m


def cart():
    """2: a hand cart with sacks on it, tipped on its poles."""
    m = Model()
    R.cart(m, v(0.05, 0, 0), 0.35, 'sack', 1.35)
    R.sack(m, v(-0.22, 0, 0.20), 0.07, 6)
    return m


def lamp():
    """3: an iron lamp hung from a post."""
    m = Model()
    m.beam('timber_dark', v(0, -0.04, 0), v(0.01, 0.92, 0), 0.05)
    m.beam('timber_dark', v(0.0, 0.88, 0), v(0.24, 0.90, 0.0), 0.034)
    m.beam('timber_dark', v(0.01, 0.72, 0), v(0.13, 0.88, 0), 0.024)
    m.beam('iron', v(0.20, 0.89, 0), v(0.20, 0.82, 0), 0.012)
    m.box('iron', v(0.20, 0.815, 0), (0.10, 0.02, 0.10))
    m.box('iron', v(0.20, 0.655, 0), (0.09, 0.02, 0.09))
    m.box('flame', v(0.20, 0.735, 0), (0.055, 0.12, 0.055))
    for x in (-0.04, 0.04):
        for z in (-0.04, 0.04):
            m.beam('iron', v(0.20 + x, 0.655, z), v(0.20 + x, 0.815, z), 0.011)
    for a, r in ((0.4, 0.06), (2.4, 0.05), (4.3, 0.07)):
        m.rock('fieldstone_dark', v(np.cos(a) * 0.07, r * 0.4, np.sin(a) * 0.07), r, r * 0.7, r * 0.85, int(a * 10), 0.25, 2)
    return m


def bench():
    """4: a bench, split wood stacked behind it and two pots."""
    m = Model()
    R.woodstack(m, v(0, 0, -0.10), 5, 3, 0.0)
    R.bench(m, v(0, 0, 0.10), 0.0)
    R.pot(m, v(0.21, 0, 0.08), 0.045)
    R.pot(m, v(0.24, 0, -0.02), 0.036)
    return m


def railing():
    """5: iron railings on a low kerb, spiked, one of them gone and one bent."""
    m = Model()
    m.box('fieldstone_dark', v(0, 0.02, 0), (0.92, 0.05, 0.07), jitter=0.006, seed=4)
    for y in (0.09, 0.27):
        m.beam('iron', v(-0.44, y, 0), v(0.44, y, 0), 0.013)
    for i in range(12):
        x = -0.42 + i * 0.0764
        if i == 7:
            continue
        lean = 0.05 if i == 8 else 0.0
        m.beam('iron', v(x, 0.04, 0), v(x + lean, 0.335, lean * 0.6), 0.011)
        m.cone('iron', v(x + lean, 0.335, lean * 0.6), 0.013, 0.045, 4)
    for x in (-0.46, 0.46):
        m.box('fieldstone_dark', v(x, 0.17, 0), (0.075, 0.36, 0.075), jitter=0.008, seed=int(x * 10) + 9)
        m.cone('fieldstone', v(x, 0.35, 0), 0.055, 0.07, 4)
    return m


def wreck():
    """6: what is left of a cart: a wheel, planks, a barrel burst open, and bones among it."""
    m = Model()
    R.wheel(m, v(-0.12, 0.10, -0.06), 0.105, (0.35, 0.55, 0.75), 'timber_dark')
    for i, (x, z, a, l) in enumerate(((0.05, 0.02, 0.3, 0.40), (0.10, 0.10, 0.9, 0.30), (-0.02, 0.15, -0.4, 0.34), (0.16, -0.08, 2.0, 0.28))):
        d = v(np.cos(a), 0, np.sin(a)) * l / 2
        m.beam('planks_dark' if i % 2 else 'planks', v(x, 0.018 + i * 0.014, z) - d, v(x, 0.03 + i * 0.02, z) + d, 0.018, 0.055)
    R.barrel(m, v(0.20, 0, 0.14), 0.06, 0.09, False)
    G._bone(m, v(-0.20, 0.02, 0.13), v(-0.09, 0.025, 0.18), 0.011, 3)
    G._bone(m, v(-0.16, 0.03, 0.20), v(-0.07, 0.02, 0.13), 0.010, 5)
    G._skull(m, v(-0.23, 0.04, 0.05), 0.038, 0.6)
    R.stones(m, v(0.0, 0, 0.0), 6, 0.27, 0.026, 21)
    return m


def graves():
    """7: two leaning grave stones and a wooden cross in a strip of earth."""
    m = Model()
    G._headstone(m, v(-0.16, 0, 0.0), 0.15, 0.32, 0.05, 'round', (0.10, 0.17), 0.1, 31, 'fieldstone_dark')
    G._headstone(m, v(0.06, 0, -0.05), 0.13, 0.25, 0.05, 'broken', (-0.12, -0.20), -0.1, 32, 'fieldstone')
    m.beam('timber_dark', v(0.23, -0.02, 0.05), v(0.27, 0.27, 0.03), 0.028)
    m.beam('timber_dark', v(0.17, 0.18, 0.05), v(0.34, 0.21, 0.03), 0.024)
    G._candle(m, v(-0.07, 0, 0.10), 0.014, 0.05, lit=True, seed=2)
    return m


def gallows():
    """8: a gallows on its steps, the noose empty, and a crow on the beam."""
    m = Model()
    m.box('planks_dark', v(0, 0.10, 0), (0.46, 0.035, 0.36), jitter=0.006, seed=2)
    for x in (-0.19, 0.19):
        for z in (-0.14, 0.14):
            m.beam('timber_dark', v(x, -0.02, z), v(x, 0.10, z), 0.035)
    m.box('planks', v(0.29, 0.035, 0.05), (0.12, 0.05, 0.18), jitter=0.006, seed=5)
    m.beam('timber_dark', v(-0.17, 0.10, -0.06), v(-0.155, 1.12, -0.06), 0.05)
    m.beam('timber_dark', v(-0.24, 1.09, -0.06), v(0.17, 1.11, -0.06), 0.045)
    m.beam('timber_dark', v(-0.155, 0.86, -0.06), v(0.03, 1.08, -0.06), 0.03)
    m.beam('sack', v(0.12, 1.09, -0.06), v(0.125, 0.76, -0.06), 0.012)
    ring = [v(0.125 + 0.038 * np.sin(t), 0.715 + 0.05 * np.cos(t), -0.06) for t in np.linspace(0, 2 * np.pi, 9)]
    for a, b in zip(ring, ring[1:]):
        m.beam('sack', a, b, 0.012)
    G._crow(m, v(-0.04, 1.135, -0.06), 1.0, 0.7)
    return m


def washing():
    """9: washing on a line between two poles, which the wind takes."""
    m = Model()
    for x in (-0.42, 0.42):
        m.beam('timber_dark', v(x, -0.02, 0), v(x * 0.98, 0.56, 0), 0.028)
    m.beam('leather', v(-0.41, 0.54, 0), v(0.41, 0.54, 0), 0.008)
    for i, (x, w, h) in enumerate(((-0.27, 0.16, 0.25), (-0.05, 0.20, 0.30), (0.18, 0.13, 0.20), (0.32, 0.10, 0.27))):
        G._rag(m, 'own' if i != 2 else 'linen', v(x, 0.54, 0), (0, 0, 1), w, h, 40 + i, 4, 0.03)
    return m


THINGS = (barrels, crates, cart, lamp, bench, railing, wreck, graves, gallows, washing)


def clutter(n):
    """The `n`th of them."""
    return THINGS[n]()
