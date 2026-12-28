"""The inside of the castle: each floor with its two far walls, the near ones cut down to a sill, furnished and lit by
its own hearth and candles. The footprint and the angle are those of the outside (castle.py), so that the lens over a
building shows the same building.

A room's floor is at y 0 and its middle at 0, 0. It reaches `wx` along x and `wz` along z; the far walls stand at -x and
-z. `places` say where a person is who stands at a place of the rules (`Stand` in rules/court/rooms.blood): by its name
(x, y, z, way), way 'r' facing +x and 'l' facing +z. `crowned` are the places where a king does something else than stand:
he lies in the bed ('lie') or sits in the high seat ('sit'). Nobody there may be hidden by what stands before them."""
from collections import namedtuple

import numpy as np

import castle
import gothic as G
import parts as P
import props as R
from mesh import Model, rng, unit, v, UP

PI = np.pi
HIGH = 0.84
Room = namedtuple('Room', 'name model wx wz places lamps crowned', defaults=({},))

# colour and strength of a flame's light
FIRE = (2.0, 0.92, 0.32)
CANDLE = (0.42, 0.25, 0.11)


def _ribs(m, stone, wx, wz, high, mat=None):
    """Slender shafts along the far walls and the pointed arches of a vault that spring from them."""
    trim = mat or 'trim_' + stone
    for f, wide in ((P.Face('+z', 0, -wz / 2, 0.0, 0.0), wx), (P.Face('+x', -wx / 2, 0, 0.0, 0.0), wz)):
        n = max(1, int(round(wide / 0.56)))
        bay = wide / n
        spring = high - 0.05 - (bay - 0.03) * 0.866
        for i in range(n + 1):
            u = -wide / 2 + bay * i
            u = min(max(u, -wide / 2 + 0.025), wide / 2 - 0.025)
            m.box(trim, f.p(u, spring / 2, 0.022), (0.05, spring, 0.044), yaw=f.yaw)
            m.box(trim, f.p(u, 0.03, 0.03), (0.08, 0.06, 0.06), yaw=f.yaw)
            m.box(trim, f.p(u, spring, 0.03), (0.085, 0.035, 0.062), yaw=f.yaw)
        for i in range(n):
            G._arch(m, trim, f, -wide / 2 + bay * (i + 0.5), spring, bay - 0.03, 0.03, 0.034)


def _shell(m, stone, wx, wz, floor, wall, high=HIGH, seed=1, beams=False, ribs=True):
    """A floor slab, the two far walls and a sill where the near walls were cut away."""
    g = rng(seed, 41)
    rough, trim = 'rough_' + stone, 'trim_' + stone
    t = 0.12
    m.box(rough, v(0, -0.075, 0), (wx + t * 2, 0.13, wz + t * 2))
    if floor == 'boards':
        z = -wz / 2
        i = 0
        while z < wz / 2 - 0.01:
            w = min(0.11, wz / 2 - z)
            m.box(('planks', 'planks_dark', 'planks')[i % 3], v(0, -0.008, z + w / 2), (wx, 0.016, w - 0.006),
                  offset=(g.random(), g.random()), turn=True)
            z += w
            i += 1
    else:
        m.box(floor, v(0, -0.008, 0), (wx, 0.016, wz))
    # far walls
    m.box(wall, v(-wx / 2 - t / 2, high / 2, -t / 2), (t, high, wz + t))
    m.box(wall, v(0, high / 2, -wz / 2 - t / 2), (wx, high, t))
    m.box(trim, v(-wx / 2 - t / 2, high + 0.014, -t / 2), (t + 0.02, 0.028, wz + t + 0.02))
    m.box(trim, v(0, high + 0.014, -wz / 2 - t / 2), (wx, 0.028, t + 0.02))
    # near walls, cut
    for a, b in ((v(wx / 2 + t / 2, 0.03, -wz / 2 - t), v(wx / 2 + t / 2, 0.03, wz / 2 + t)),
                 (v(-wx / 2 - t, 0.03, wz / 2 + t / 2), v(wx / 2, 0.03, wz / 2 + t / 2))):
        d = b - a
        n = int(np.linalg.norm(d) / 0.15) + 1
        for i in range(n):
            c = a + d * (i + 0.5) / n
            size = (t, 0.07, np.linalg.norm(d) / n * 0.95) if abs(d[2]) > abs(d[0]) else (np.linalg.norm(d) / n * 0.95, 0.07, t)
            m.box(rough, c, size, jitter=0.008, seed=seed + i)
    if ribs:
        _ribs(m, stone, wx, wz, high)
    if beams:
        for x in np.linspace(-wx / 2 + 0.03, wx / 2 - 0.03, max(2, int(wx / 0.55) + 1)):
            m.beam('timber_dark', v(x, 0, -wz / 2 + 0.02), v(x, high, -wz / 2 + 0.02), 0.045)
        m.beam('timber_dark', v(-wx / 2 + 0.02, high - 0.03, -wz / 2 + 0.02), v(wx / 2, high - 0.03, -wz / 2 + 0.02), 0.055)
        m.beam('timber_dark', v(-wx / 2 + 0.02, high - 0.03, -wz / 2), v(-wx / 2 + 0.02, high - 0.03, wz / 2), 0.055)


def _candle(m, lamps, x, y, z, strength=1.0):
    m.cylinder('brass' if False else 'gilt', (x, y, z), 0.016, 0.012, 8)
    m.cylinder('linen', (x, y + 0.012, z), 0.008, 0.05, 6)
    m.cone('flame', (x, y + 0.062, z), 0.01, 0.03, 6)
    lamps.append(((x, y + 0.11, z), tuple(c * strength for c in CANDLE), 0.012))


def _hearth(m, lamps, stone, x, z, facing, wide=0.46):
    """A fireplace against a far wall. `facing` is '+x' (on the -x wall) or '+z' (on the -z wall)."""
    f = P.Face(facing, x, z, 0.0, 0.0)
    trim = 'trim_' + stone
    for s in (-1, 1):
        m.box(trim, f.p(s * wide / 2, 0.15, 0.08), (0.08, 0.3, 0.16), yaw=f.yaw)
    m.box(trim, f.p(0, 0.33, 0.09), (wide + 0.16, 0.08, 0.2), yaw=f.yaw)
    m.box('dressed_' + stone, f.p(0, 0.52, 0.06), (wide * 0.8, 0.3, 0.12), yaw=f.yaw)
    m.box('void', f.p(0, 0.15, 0.015), (wide - 0.06, 0.28, 0.02), yaw=f.yaw)
    m.box('cobble', f.p(0, 0.008, 0.17), (wide + 0.1, 0.016, 0.34), yaw=f.yaw)
    for s in (-1, 1):
        R.log(m, f.p(s * 0.13, 0.035, 0.07), f.p(-s * 0.05, 0.05, 0.14), 0.024)
    g = rng(int((x + z) * 911) + 7)
    for i in range(7):
        u = g.uniform(-0.1, 0.1)
        m.cone('flame' if i % 3 == 0 else 'fire', f.p(u, 0.045, g.uniform(0.07, 0.14)), 0.028, g.uniform(0.07, 0.16), 6)
    lamps.append((tuple(f.p(0, 0.2, 0.3)), FIRE, 0.05))


def _table(m, x, z, wx, wz, h=0.17, mat='planks'):
    m.box(mat, v(x, h, z), (wx, 0.028, wz))
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.beam('timber_dark', v(x + sx * (wx / 2 - 0.035), 0, z + sz * (wz / 2 - 0.03)),
                   v(x + sx * (wx / 2 - 0.035), h, z + sz * (wz / 2 - 0.03)), 0.03)


def _feast(m, lamps, x, z, wx, y, seed):
    g = rng(seed, 43)
    for i in range(int(wx / 0.09)):
        px = x - wx / 2 + 0.06 + i * 0.09
        pz = z + g.uniform(-0.035, 0.035)
        kind = int(g.integers(4))
        if kind == 0:
            R.pot(m, (px, y, pz), 0.026, 'copper')
        elif kind == 1:
            m.ball('sack', v(px, y + 0.018, pz), 0.032, 0.02, 0.024, sides=8, rings=5)
        elif kind == 2:
            m.cylinder('planks_pale', (px, y, pz), 0.034, 0.008, 10)
            m.ball('hide', v(px, y + 0.022, pz), 0.022, 0.016, 0.018, sides=8, rings=5)
        else:
            m.cylinder('gilt', (px, y, pz), 0.012, 0.04, 8)
    for px in (x - wx * 0.3, x + wx * 0.3):
        _candle(m, lamps, px, y, z)


def _bench(m, x, z, wx, h=0.1):
    m.box('planks_dark', v(x, h, z), (wx, 0.022, 0.085))
    for sx in (-1, 1):
        m.box('timber_dark', v(x + sx * (wx / 2 - 0.04), h / 2, z), (0.03, h, 0.075))


def _bed(m, x, z, long=0.56, wide=0.34):
    """Along x, its head to -x."""
    m.box('timber_dark', v(x, 0.06, z), (long + 0.04, 0.08, wide + 0.04))
    m.box('linen', v(x, 0.115, z), (long, 0.04, wide))
    m.box('own', v(x + long * 0.17, 0.14, z), (long * 0.66, 0.022, wide + 0.012))
    m.box('gilt', v(x - long * 0.17, 0.146, z), (0.02, 0.016, wide + 0.016))
    m.ball('canvas', v(x - long / 2 + 0.08, 0.155, z), 0.055, 0.03, wide * 0.36, sides=10, rings=6)
    for sz in (-1, 1):
        for px, h in ((x - long / 2 - 0.02, 0.36), (x + long / 2 + 0.02, 0.2)):
            m.beam('timber', v(px, 0, z + sz * (wide / 2 + 0.012)), v(px, h, z + sz * (wide / 2 + 0.012)), 0.035)
            m.ball('gilt', v(px, h + 0.012, z + sz * (wide / 2 + 0.012)), 0.022, sides=8, rings=5)
    m.box('planks_dark', v(x - long / 2 - 0.02, 0.2, z), (0.028, 0.22, wide))


def _chest(m, x, z, yaw=0.0):
    m.box('planks_dark', v(x, 0.05, z), (0.19, 0.1, 0.11), yaw=yaw)
    m.box('planks', v(x, 0.112, z), (0.2, 0.028, 0.12), yaw=yaw)
    for d in (-0.06, 0.06):
        m.box('iron', v(x + d * np.cos(yaw), 0.064, z - d * np.sin(yaw)), (0.016, 0.135, 0.125), yaw=yaw)
    m.box('gilt', v(x + 0.058 * np.sin(yaw), 0.085, z + 0.058 * np.cos(yaw)), (0.022, 0.03, 0.008), yaw=yaw)


def _tapestry(m, f, u, y, w, h):
    m.beam('timber', f.p(u - w / 2 - 0.02, y, 0.03), f.p(u + w / 2 + 0.02, y, 0.03), 0.018, up=f.n)
    m.box('own', f.p(u, y - h / 2, 0.022), (w, h, 0.012), yaw=f.yaw)
    for frac in (0.06, 0.94):
        m.box('gilt', f.p(u, y - h * frac, 0.031), (w, 0.02, 0.004), yaw=f.yaw)
    m.ball('gilt', f.p(u, y - h * 0.48, 0.032), 0.045, 0.06, 0.006, sides=12, rings=6, yaw=f.yaw)


def _rug(m, x, z, wx, wz):
    m.box('tiles_dark' if False else 'own', v(x, 0.003, z), (wx, 0.006, wz))
    m.box('gilt', v(x, 0.004, z), (wx - 0.06, 0.006, wz - 0.06))
    m.box('own', v(x, 0.005, z), (wx - 0.09, 0.006, wz - 0.09))


def _barrel_row(m, x, z, n, along):
    for i in range(n):
        R.barrel(m, (x + along[0] * i * 0.17, 0, z + along[1] * i * 0.17), 0.075, 0.18)


def _hall_floor(stone):
    """The great hall: the high seat, the long table, the fire."""
    wx, wz = 2.24, 1.18
    m, lamps = Model(), []
    _shell(m, stone, wx, wz, 'boards', 'rough_' + stone, seed=3)
    back = P.Face('+z', 0, -wz / 2, 0.0, 0.0)
    end = P.Face('+x', -wx / 2, 0, 0.0, 0.0)
    for u in (-0.28, 0.84):
        castle._arched(m, stone, back, u, 0.2, 0.2, 0.3)
    _hearth(m, lamps, stone, 0.28, -wz / 2, '+z', 0.46)
    _tapestry(m, end, -0.295, 0.62, 0.3, 0.44)
    _tapestry(m, end, 0.295, 0.62, 0.3, 0.44)
    _tapestry(m, back, -0.84, 0.62, 0.3, 0.44)
    # the high seat on its step
    m.box('planks_dark', v(-wx / 2 + 0.2, 0.025, 0.0), (0.38, 0.05, 0.7))
    sx = -wx / 2 + 0.14
    m.box('timber_dark', v(sx, 0.11, 0.0), (0.15, 0.1, 0.17))
    m.box('own', v(sx + 0.01, 0.17, 0.0), (0.13, 0.025, 0.14))
    m.box('timber_dark', v(sx - 0.07, 0.3, 0.0), (0.03, 0.36, 0.19))
    m.box('gilt', v(sx - 0.05, 0.47, 0.0), (0.02, 0.035, 0.2))
    for s in (-1, 1):
        m.box('timber', v(sx, 0.2, s * 0.095), (0.15, 0.08, 0.025))
        m.ball('gilt', v(sx + 0.08, 0.25, s * 0.095), 0.022, sides=8, rings=5)
    _rug(m, -0.1, 0.02, 1.2, 0.56)
    _table(m, 0.22, 0.05, 0.96, 0.24, 0.17)
    _feast(m, lamps, 0.22, 0.05, 0.92, 0.185, 7)
    _bench(m, 0.22, -0.17, 0.9)
    _bench(m, 0.22, 0.27, 0.9)
    for x, z in ((-wx / 2 + 0.08, -wz / 2 + 0.1), (wx / 2 - 0.1, -wz / 2 + 0.1), (-wx / 2 + 0.08, wz / 2 - 0.1)):
        m.cylinder('iron', (x, 0, z), 0.012, 0.3, 6)
        _candle(m, lamps, x, 0.3, z, 1.3)
    R.barrel(m, (wx / 2 - 0.12, 0, -0.3), 0.07, 0.17)
    places = {'Table': (-0.1, 0.0, 0.44, 'l'), 'Door': (0.92, 0.0, 0.34, 'r')}
    return Room('hall', m, wx, wz, places, lamps, {'Table': ('sit', -wx / 2 + 0.17, 0.02, 0.0)})


def _kitchen_floor(stone):
    wx, wz = 2.24, 1.18
    m, lamps = Model(), []
    _shell(m, stone, wx, wz, 'cobble', 'rough_' + stone, seed=5)
    back = P.Face('+z', 0, -wz / 2, 0.0, 0.0)
    end = P.Face('+x', -wx / 2, 0, 0.0, 0.0)
    _hearth(m, lamps, stone, -wx / 2, -0.08, '+x', 0.56)
    # the pot over the fire
    m.beam('iron', v(-wx / 2 + 0.02, 0.26, -0.08), v(-wx / 2 + 0.2, 0.26, -0.08), 0.012)
    m.lathe('iron', v(-wx / 2 + 0.19, 0.1, -0.08), [(0.0, 0), (0.06, 0.02), (0.07, 0.07), (0.052, 0.11), (0.06, 0.125)], 10)
    _table(m, -0.34, 0.08, 0.56, 0.3, 0.17, 'planks_pale')
    g = rng(9)
    for i in range(12):
        p = v(-0.34 + g.uniform(-0.24, 0.24), 0.19, 0.08 + g.uniform(-0.11, 0.11))
        m.ball(('sack', 'hide', 'leaves_birch', 'tiles')[i % 4] if i % 4 != 2 else 'wool', p, g.uniform(0.018, 0.035),
               g.uniform(0.014, 0.024), g.uniform(0.018, 0.028), sides=8, rings=5)
    R.pot(m, (-0.14, 0.185, 0.02), 0.04, 'tiles')
    _candle(m, lamps, -0.56, 0.185, 0.1)
    # shelves of crocks on the back wall
    for y in (0.24, 0.42):
        m.box('planks', back.p(-0.3, y, 0.06), (0.7, 0.022, 0.11), yaw=back.yaw)
        for i in range(6):
            R.pot(m, tuple(back.p(-0.58 + i * 0.11, y + 0.012, 0.06)), 0.032, ('tiles', 'tiles_dark', 'copper')[i % 3])
    # hams and onions from a rail
    m.beam('timber', v(0.1, 0.58, -0.36), v(0.9, 0.58, -0.36), 0.028)
    for i, x in enumerate((0.18, 0.34, 0.5, 0.68, 0.82)):
        m.beam('sack', v(x, 0.58, -0.36), v(x, 0.5, -0.36), 0.006)
        m.ball('hide' if i % 2 == 0 else 'hay', v(x, 0.44, -0.36), 0.038 if i % 2 == 0 else 0.028, 0.07, 0.036, sides=8, rings=6)
    for i in range(5):
        R.sack(m, (0.42 + i * 0.13 + g.uniform(-0.02, 0.02), 0, -0.45 + g.uniform(-0.03, 0.03)), g.uniform(0.055, 0.07), i)
    _barrel_row(m, wx / 2 - 0.12, -0.42, 3, (0, 1))
    R.woodstack(m, (-0.86, 0, 0.42), 4, 3, 0.0)
    _candle(m, lamps, 0.72, 0.19, 0.3, 1.4)
    R.crate(m, (0.72, 0, 0.3), 0.17)
    G.door(m, back, 0.84, 0.2, 0.3, 'planks_dark', 'trim_' + stone, step=None)
    return Room('kitchen', m, wx, wz, {'Table': (-0.3, 0.0, 0.42, 'l')}, lamps)


def _cellar_floor(stone):
    wx, wz = 2.24, 1.18
    m, lamps = Model(), []
    _shell(m, stone, wx, wz, 'soil', 'rough_' + stone, high=0.56, seed=7)
    # vault ribs
    for x in (-0.56, 0.2):
        m.box('dressed_' + stone, v(x, 0.25, -wz / 2 + 0.07), (0.15, 0.5, 0.14))
        for i in range(6):
            a0, a1 = PI / 2 * i / 6, PI / 2 * (i + 1) / 6
            m.beam('dressed_' + stone, v(x, 0.36 + np.sin(a0) * 0.14, -wz / 2 + 0.1 + (1 - np.cos(a0)) * 0.3),
                   v(x, 0.36 + np.sin(a1) * 0.14, -wz / 2 + 0.1 + (1 - np.cos(a1)) * 0.3), 0.08)
    _barrel_row(m, -0.42, -0.42, 4, (1, 0))
    for i in range(3):
        a = v(0.36 + i * 0.22, 0.09, -0.54)
        m.capsule('planks', a, a + v(0, 0, 0.24), 0.085, 0.085, sides=10)
        for d in (0.02, 0.22):
            m.lathe('iron', a + v(0, -0.09, d), [(0.02, 0), (0.02, 0.0)], 8, False)
    _barrel_row(m, -wx / 2 + 0.12, -0.36, 3, (0, 1))
    # the treasury chests and the grain
    for i, (x, z, yaw) in enumerate(((0.86, -0.28, PI / 2), (0.86, 0.0, PI / 2), (0.62, -0.18, 0.3))):
        _chest(m, x, z, yaw)
    g = rng(17)
    for i in range(40):
        m.ball('gilt', v(0.72 + g.normal(0, 0.05), 0.008 + abs(g.normal(0, 0.008)), 0.14 + g.normal(0, 0.05)),
               0.014, 0.006, 0.014, sides=7, rings=4)
    for i in range(6):
        R.sack(m, (-0.72 + (i % 3) * 0.13, 0, 0.18 + (i // 3) * 0.13), 0.065, i + 9)
    R.crate(m, (0.02, 0, 0.36), 0.16)
    R.crate(m, (0.2, 0, 0.42), 0.13)
    # a ladder up
    for s in (-1, 1):
        m.beam('timber', v(0.3 + s * 0.06, 0, -0.14), v(0.3 + s * 0.06, 0.5, -0.34), 0.022)
    for i in range(6):
        t = (i + 0.7) / 7
        m.beam('timber_pale', v(0.24, 0.5 * t, -0.14 - 0.2 * t), v(0.36, 0.5 * t, -0.14 - 0.2 * t), 0.016)
    for x, z in ((-wx / 2 + 0.06, 0.1), (0.2, -wz / 2 + 0.17)):
        m.box('iron', v(x, 0.3, z), (0.03, 0.02, 0.03))
        _candle(m, lamps, x, 0.31, z, 1.9)
    return Room('cellar', m, wx, wz, {'Floor': (0.5, 0.0, 0.34, 'l')}, lamps)


def _chamber_floor(stone):
    """The king's room, high in the tower."""
    wx, wz = 1.6, 1.18
    m, lamps = Model(), []
    _shell(m, stone, wx, wz, 'boards', 'dressed_' + stone, seed=9)
    back = P.Face('+z', 0, -wz / 2, 0.0, 0.0)
    end = P.Face('+x', -wx / 2, 0, 0.0, 0.0)
    castle._arched(m, stone, back, 0.0, 0.2, 0.2, 0.3)
    _tapestry(m, back, -0.53, 0.66, 0.34, 0.4)
    G.door(m, back, 0.53, 0.2, 0.3, 'planks_dark', 'trim_' + stone, step=None)
    _hearth(m, lamps, stone, -wx / 2, 0.29, '+x', 0.36)
    _bed(m, -0.46, -0.3, 0.6, 0.36)
    _rug(m, 0.12, 0.16, 0.8, 0.5)
    _chest(m, 0.12, -0.45, 0.0)
    _table(m, 0.62, 0.42, 0.18, 0.18, 0.15, 'planks_dark')
    R.pot(m, (0.58, 0.165, 0.39), 0.03, 'copper')
    _candle(m, lamps, 0.66, 0.165, 0.46)
    for x, z in ((0.28, -0.5), (-0.72, -0.02)):
        m.cylinder('iron', (x, 0, z), 0.012, 0.32, 6)
        _candle(m, lamps, x, 0.32, z, 1.1)
    places = {'Bed': (-0.36, 0.0, 0.06, 'r'), 'Door': (0.6, 0.0, -0.22, 'l'), 'Floor': (0.1, 0.0, 0.34, 'l')}
    return Room('chamber', m, wx, wz, places, lamps, {'Bed': ('lie', -0.2, 0.17, -0.3)})


def _gate_floor(stone):
    """Behind the great door: the iron grating hauled up, spears in their rack, a fire basket."""
    wx, wz = 1.68, 1.18
    m, lamps = Model(), []
    _shell(m, stone, wx, wz, 'cobble', 'rough_' + stone, seed=11)
    back = P.Face('+z', 0, -wz / 2, 0.0, 0.0)
    end = P.Face('+x', -wx / 2, 0, 0.0, 0.0)
    G.door(m, back, 0.0, 0.36, 0.24, 'planks_dark', 'trim_' + stone, orders=3, step=None)
    # the grating, hauled up in front of the arch
    for u in np.linspace(-0.2, 0.2, 7):
        m.beam('iron', back.p(u, 0.5, 0.1), back.p(u, 0.82, 0.1), 0.014)
        m.cone('iron', back.p(u, 0.5, 0.1), 0.012, -0.04, 5)
    for y in (0.56, 0.66, 0.76):
        m.beam('iron', back.p(-0.23, y, 0.1), back.p(0.23, y, 0.1), 0.014)
    # spears and shields
    for x in np.linspace(-0.68, -0.4, 5):
        m.beam('timber_pale', back.p(x, 0.0, 0.12), back.p(x + 0.02, 0.6, 0.05), 0.013)
        m.capsule('steel', back.p(x + 0.02, 0.6, 0.05), back.p(x + 0.022, 0.67, 0.045), 0.016, 0.001)
    m.beam('timber', back.p(-0.74, 0.3, 0.1), back.p(-0.34, 0.3, 0.1), 0.026)
    for u in (-0.3, 0.3):
        P.shield(m, end.p(u, 0.42, 0.04), (1, 0, 0), 0.1)
        for s in (-1, 1):
            m.beam('steel', end.p(u - s * 0.13, 0.26, 0.03), end.p(u + s * 0.13, 0.6, 0.03), 0.014)
    # the fire basket
    for a in np.linspace(0, 2 * PI, 7)[:-1]:
        m.beam('iron', v(-0.6 + np.cos(a) * 0.05, 0.0, -0.02 + np.sin(a) * 0.05), v(-0.6 + np.cos(a) * 0.085, 0.24, -0.02 + np.sin(a) * 0.085), 0.013)
    g = rng(23)
    for i in range(9):
        m.cone('flame' if i % 3 == 0 else 'fire', v(-0.6 + g.uniform(-0.05, 0.05), 0.17, -0.02 + g.uniform(-0.05, 0.05)), 0.03, g.uniform(0.09, 0.19), 6)
    lamps.append(((-0.6, 0.36, -0.02), tuple(c * 0.8 for c in FIRE), 0.05))
    m.box('iron', back.p(0.42, 0.42, 0.04), (0.03, 0.02, 0.06), yaw=back.yaw)
    _candle(m, lamps, 0.42, 0.43, -wz / 2 + 0.07, 2.2)
    R.barrel(m, (0.7, 0, -0.42), 0.075, 0.18)
    R.crate(m, (0.68, 0, -0.18), 0.15)
    places = {'Door': (0.24, 0.0, -0.22, 'l'), 'Floor': (-0.16, 0.0, 0.36, 'r')}
    return Room('gate', m, wx, wz, places, lamps)


def _stair_floor(stone):
    """The winding stair in its shaft."""
    wx, wz = 1.12, 1.12
    m, lamps = Model(), []
    _shell(m, stone, wx, wz, 'cobble', 'rough_' + stone, seed=13)
    c = v(-0.12, 0, -0.12)
    trim = 'trim_' + stone
    m.cylinder(trim, tuple(c), 0.055, 0.84, 10)
    steps = 13
    for i in range(steps):
        a0, a1 = PI * 0.42 - i * 0.36, PI * 0.42 - (i + 1.12) * 0.36
        y = 0.055 * (i + 1)
        if y > 0.8:
            break
        r = 0.4
        p = [c + v(0, y, 0), c + v(np.cos(a0) * r, y, np.sin(a0) * r), c + v(np.cos(a1) * r, y, np.sin(a1) * r)]
        m.poly(trim, p, out=UP)
        low = [q - UP * 0.055 for q in p]
        m.poly('dressed_' + stone, [low[1], low[2], p[2], p[1]], out=v(np.cos(a0), 0, np.sin(a0)))
        m.poly('dressed_' + stone, [low[0], low[1], p[1], p[0]], out=v(-np.sin(a0), 0, np.cos(a0)))
    end = P.Face('+x', -wx / 2, 0, 0.0, 0.0)
    G.lancet(m, end, 0.28, 0.24, 0.12, 0.24, trim)
    for x, z in ((0.44, -wz / 2 + 0.06), (-wx / 2 + 0.06, 0.46)):
        m.box('iron', v(x, 0.4, z), (0.03, 0.02, 0.05))
        _candle(m, lamps, x, 0.41, z, 2.4)
    return Room('stair', m, wx, wz, {'Stair': (0.3, 0.0, 0.32, 'l')}, lamps)


def _guard_floor(stone):
    """The guard room: bunks along the wall, arms on it, dice on the table."""
    wx, wz = 1.68, 1.18
    m, lamps = Model(), []
    _shell(m, stone, wx, wz, 'boards', 'rough_' + stone, seed=15)
    back = P.Face('+z', 0, -wz / 2, 0.0, 0.0)
    end = P.Face('+x', -wx / 2, 0, 0.0, 0.0)
    castle._arched(m, stone, back, 0.56, 0.22, 0.17, 0.28)
    # two bunks, one over the other
    for y in (0.08, 0.36):
        m.box('timber_dark', v(-0.4, y, -0.42), (0.62, 0.035, 0.28))
        m.box('canvas', v(-0.4, y + 0.035, -0.42), (0.58, 0.035, 0.24))
        m.box('wool_dark', v(-0.31, y + 0.056, -0.42), (0.38, 0.018, 0.25))
        m.ball('canvas', v(-0.63, y + 0.065, -0.42), 0.05, 0.024, 0.09, sides=8, rings=5)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.beam('timber', v(-0.4 + sx * 0.32, 0, -0.42 + sz * 0.145), v(-0.4 + sx * 0.32, 0.62, -0.42 + sz * 0.145), 0.032)
    # swords and shields on the end wall
    for u in (-0.05, 0.3):
        P.shield(m, end.p(u, 0.42, 0.04), (1, 0, 0), 0.095)
        for s in (-1, 1):
            m.beam('steel', end.p(u - s * 0.13, 0.27, 0.03), end.p(u + s * 0.13, 0.58, 0.03), 0.014)
    # helmets on a shelf
    m.box('planks', back.p(0.1, 0.36, 0.06), (0.32, 0.022, 0.12), yaw=back.yaw)
    for u in (0.0, 0.12, 0.23):
        m.ball('steel', back.p(u, 0.395, 0.06), 0.042, 0.038, 0.042, sides=10, rings=7)
    _table(m, 0.36, -0.12, 0.36, 0.26, 0.17, 'planks')
    for i, (x, z) in enumerate(((0.3, -0.15), (0.34, -0.1))):
        m.box('linen', v(x, 0.192, z), (0.018, 0.018, 0.018), yaw=0.4 + i)
    R.pot(m, (0.46, 0.185, -0.17), 0.028, 'copper')
    _candle(m, lamps, 0.4, 0.185, -0.04, 2.2)
    _bench(m, 0.36, -0.33, 0.34)
    m.box('iron', back.p(-0.04, 0.5, 0.04), (0.03, 0.02, 0.05), yaw=back.yaw)
    _candle(m, lamps, -0.02, 0.51, -wz / 2 + 0.06, 1.8)
    R.barrel(m, (0.74, 0, -0.44), 0.07, 0.17)
    _chest(m, -0.7, 0.3, PI / 2)
    places = {'Floor': (-0.12, 0.0, 0.3, 'l'), 'Door': (0.66, 0.0, 0.34, 'r')}
    return Room('guards', m, wx, wz, places, lamps)


def _cottage(m, lamps, wx, wz, seed, high=0.6, loft=False):
    """The shell of a poor house: boards, daub, crooked timbers; under the roof its rafters."""
    _shell(m, 'lime', wx, wz, 'boards', 'daub', high=high, seed=seed, beams=True, ribs=False)
    if loft:
        for z in np.linspace(-wz / 2 + 0.05, wz / 2 - 0.05, 4):
            m.beam('timber_dark', v(-wx / 2, high, z), v(-wx / 2 + 0.34, high + 0.34, z), 0.035)
        for x in np.linspace(-wx / 2 + 0.05, wx / 2 - 0.05, 4):
            m.beam('timber_dark', v(x, high, -wz / 2), v(x, high + 0.3, -wz / 2 + 0.0), 0.035)


def _straw_bed(m, x, z, long=0.54, wide=0.28):
    m.box('timber_dark', v(x, 0.045, z), (long + 0.04, 0.06, wide + 0.04))
    m.box('hay', v(x, 0.09, z), (long, 0.045, wide))
    m.box('wool_dark', v(x + long * 0.16, 0.118, z), (long * 0.66, 0.02, wide + 0.012))
    m.ball('sack', v(x - long / 2 + 0.07, 0.13, z), 0.05, 0.028, wide * 0.36, sides=8, rings=5)


def _room_floor():
    """The one room of a house where everybody lives."""
    wx, wz = 1.5, 1.12
    m, lamps = Model(), []
    _cottage(m, lamps, wx, wz, 21)
    back = P.Face('+z', 0, -wz / 2, 0.0, 0.0)
    _hearth(m, lamps, 'lime', -wx / 2, -0.1, '+x', 0.4)
    G.door(m, back, 0.46, 0.2, 0.22, 'planks_dark', 'timber', orders=1, step=None)
    P.window(m, back, -0.28, 0.24, 0.14, 0.15, 'timber', None, 'timber')
    _table(m, 0.02, 0.02, 0.42, 0.24, 0.16, 'planks')
    R.pot(m, (-0.08, 0.175, 0.0), 0.03, 'tiles')
    _candle(m, lamps, 0.1, 0.175, 0.03, 1.3)
    _bench(m, 0.02, -0.2, 0.4)
    R.barrel(m, (0.1, 0, -0.46), 0.065, 0.16)
    for i in range(3):
        R.sack(m, (-0.02 - i * 0.12, 0, -0.45), 0.055, i + 3)
    R.woodstack(m, (-0.6, 0, 0.42), 3, 3, 0.0)
    places = {'Door': (0.54, 0.0, -0.2, 'l'), 'Table': (0.1, 0.0, 0.36, 'l')}
    return Room('room', m, wx, wz, places, lamps)


def _loft_floor():
    """Under the roof of a house: a bed of straw and the ladder down."""
    wx, wz = 1.5, 1.12
    m, lamps = Model(), []
    _cottage(m, lamps, wx, wz, 23, high=0.42, loft=True)
    _straw_bed(m, -0.38, -0.3)
    _chest(m, 0.1, -0.44, 0.0)
    # the hatch, and the ladder that comes up through it
    m.box('void', v(0.46, 0.004, -0.2), (0.3, 0.008, 0.3))
    for s in (-1, 1):
        m.box('timber', v(0.46, 0.012, -0.2 + s * 0.16), (0.34, 0.024, 0.03))
        m.box('timber', v(0.46 + s * 0.16, 0.012, -0.2), (0.03, 0.024, 0.34))
        m.beam('timber_pale', v(0.46 + s * 0.06, 0.0, -0.16), v(0.46 + s * 0.06, 0.34, -0.3), 0.02)
    for i in range(3):
        m.beam('timber_pale', v(0.4, 0.09 + i * 0.09, -0.195 - i * 0.037), v(0.52, 0.09 + i * 0.09, -0.195 - i * 0.037), 0.015)
    R.haystack(m, (-0.52, 0, 0.36), 0.13, 0.16)
    R.crate(m, (0.62, 0, 0.36), 0.14)
    _candle(m, lamps, 0.62, 0.155, 0.36, 2.2)
    m.cylinder('timber', (-0.02, 0, -0.28), 0.03, 0.1, 8)
    _candle(m, lamps, -0.02, 0.1, -0.28, 1.8)
    places = {'Bed': (-0.24, 0.0, 0.04, 'r'), 'Stair': (0.3, 0.0, 0.22, 'l')}
    return Room('loft', m, wx, wz, places, lamps, {'Bed': ('lie', -0.12, 0.14, -0.3)})


def _hut_floor():
    """A workhouse of one room, where somebody may sleep behind the tools."""
    wx, wz = 1.62, 1.12
    m, lamps = Model(), []
    _cottage(m, lamps, wx, wz, 25)
    back = P.Face('+z', 0, -wz / 2, 0.0, 0.0)
    end = P.Face('+x', -wx / 2, 0, 0.0, 0.0)
    G.door(m, back, 0.52, 0.22, 0.22, 'planks_dark', 'timber', orders=1, step=None)
    _straw_bed(m, -0.46, -0.34)
    for i, u in enumerate((-0.02, 0.12, 0.26)):
        m.beam('timber_pale', end.p(u, 0.12, 0.04), end.p(u, 0.46, 0.04), 0.014)
        m.box('iron', end.p(u, 0.47, 0.04), (0.08, 0.035, 0.016) if i % 2 else (0.05, 0.07, 0.014), yaw=end.yaw)
    _table(m, 0.06, -0.38, 0.44, 0.2, 0.18, 'planks_dark')
    _candle(m, lamps, 0.18, 0.195, -0.38, 2.2)
    R.pot(m, (0.0, 0.195, -0.36), 0.03, 'tiles_dark')
    _barrel_row(m, -0.68, 0.24, 2, (0, 1))
    for i in range(3):
        R.sack(m, (0.68, 0, -0.1 + i * 0.13), 0.058, i + 5)
    m.box('iron', back.p(-0.24, 0.42, 0.04), (0.03, 0.02, 0.05), yaw=back.yaw)
    _candle(m, lamps, -0.24, 0.43, -wz / 2 + 0.06, 1.8)
    places = {'Door': (0.5, 0.0, -0.22, 'l'), 'Bed': (-0.3, 0.0, 0.02, 'r'), 'Floor': (0.2, 0.0, 0.32, 'l')}
    return Room('hut', m, wx, wz, places, lamps, {'Bed': ('lie', -0.2, 0.13, -0.34)})


def rooms(stone='lime'):
    """Every room there is, as rules/court/rooms.blood names them; `hut` is the one room of a workhouse."""
    return [_gate_floor(stone), _hall_floor(stone), _kitchen_floor(stone), _stair_floor(stone), _guard_floor(stone),
            _chamber_floor(stone), _cellar_floor(stone), _room_floor(), _loft_floor(), _hut_floor()]
