"""Houses, the town hall, the tower and the temple, in the looks of the three ages: wood and thatch, stone and tile,
and the grand town of pale stone and slate. A model stands with the middle of its footprint at 0, 0."""
import numpy as np

import gothic as G
import parts as P
import props as R
from mesh import Model, rng, unit, v, UP

PI = np.pi


def _cottage(m, cx, cz, wx, wz, variant, seed):
    """Age 1: daub between heavy posts under a deep thatch."""
    P.footing(m, cx, cz, wx, wz, 0.07, seed=seed)
    wall = ('daub', 'plaster_ochre', 'daub')[variant % 3]
    P.walls(m, cx, cz, wx, wz, 0.04, 0.46, wall)
    P.frame(m, cx, cz, wx, wz, 0.05, 0.46, 'timber', 0.045, 0.34, seed)
    front = P.Face('+z', cx, cz, wx, wz)
    side = P.Face('+x', cx, cz, wx, wz)
    G.door(m, front, -wx * 0.18, 0.18, 0.24, trim='timber', orders=1, iron=False)
    P.window(m, front, wx * 0.24, 0.18, 0.11, 0.13, shutters='planks_dark', sill='timber')
    P.window(m, side, 0.05, 0.18, 0.11, 0.13, shutters=None, sill='timber')
    P.banner(m, front, wx * 0.02, 0.42, 0.09, 0.22)
    roof = ('shingles', 'thatch_old', 'shingles')[variant % 3]
    P.gable_roof(m, cx, cz, wx, wz, 0.44, 0.86, roof, 'x', 0.13, 0.1, seed + 1, gable=wall, thatch=roof != 'shingles',
                 ridge='timber_dark' if roof == 'shingles' else None)
    # a steep gable toward the eye, with a loft window
    gx = cx + wx * 0.2
    P.walls(m, gx, cz + wz * 0.32, 0.36, wz * 0.38, 0.44, 0.62, wall)
    P.gable_roof(m, gx, cz + wz * 0.2, 0.36, wz * 0.62, 0.62, 0.5, roof, 'z', 0.07, 0.07, seed + 2, gable=wall,
                 thatch=roof != 'shingles', ridge='timber_dark' if roof == 'shingles' else None)
    G.lancet(m, P.Face('+z', gx, cz + wz * 0.2, 0.36, wz * 0.62), 0.0, 0.6, 0.09, 0.12, 'timber')
    P.chimney(m, (cx - wx * 0.3, 0.6, cz - wz * 0.16), 0.76, 'fieldstone_dark', 0.12)


def _townhouse(m, cx, cz, wx, wz, variant, seed):
    """Age 2: a stone ground floor, a framed upper one jutting over it, and a tiled roof."""
    P.footing(m, cx, cz, wx, wz, 0.07, seed=seed)
    P.walls(m, cx, cz, wx, wz, 0.04, 0.40, 'fieldstone')
    P.quoins(m, cx, cz, wx, wz, 0.06, 0.40, 'rock_pale', seed)
    ux, uz = wx + 0.09, wz + 0.09
    tone = ('plaster', 'plaster_white', 'plaster_rose')[variant % 3]
    for i in range(6):
        x = cx - wx / 2 + wx * (i + 0.5) / 6
        m.beam('timber_dark', v(x, 0.385, cz - uz / 2 - 0.02), v(x, 0.385, cz + uz / 2 + 0.02), 0.04)
    P.walls(m, cx, cz, ux, uz, 0.41, 0.74, tone)
    P.frame(m, cx, cz, ux, uz, 0.41, 0.74, 'timber_dark', 0.038, 0.27, seed + 2)
    front = P.Face('+z', cx, cz, wx, wz)
    side = P.Face('+x', cx, cz, wx, wz)
    upper = P.Face('+z', cx, cz, ux, uz)
    upper_side = P.Face('+x', cx, cz, ux, uz)
    G.door(m, front, -wx * 0.2, 0.18, 0.2)
    G.lancet(m, front, wx * 0.23, 0.13, 0.12, 0.13)
    G.lancet(m, side, 0.0, 0.13, 0.12, 0.13)
    for u in (-ux * 0.26, ux * 0.24):
        P.window(m, upper, u, 0.50, 0.11, 0.14, shutters='own')
    P.window(m, upper_side, uz * 0.18, 0.50, 0.11, 0.14, shutters='own')
    roof = ('tiles_dark', 'slate', 'slate')[variant % 3]
    axis = 'x' if variant != 1 else 'z'
    P.gable_roof(m, cx, cz, ux, uz, 0.73, 0.86, roof, axis, 0.09, 0.08, seed + 3, gable=tone, ridge='lead')
    if axis == 'x':
        # a tall gable over the door side
        gx = cx + ux * 0.2
        P.gable_roof(m, gx, cz + uz * 0.2, 0.42, uz * 0.62, 0.73, 0.64, roof, 'z', 0.05, 0.08, seed + 5, gable=tone, ridge='lead')
        G.lancet(m, P.Face('+z', gx, cz + uz * 0.2, 0.42, uz * 0.62), 0.0, 0.82, 0.09, 0.13, 'timber_dark')
    else:
        G.lancet(m, upper, 0.0, 0.86, 0.12, 0.17, 'timber_dark')
    # a corner turret, hung from the upper floor under its own spire
    tx, tz = cx - ux / 2, cz + uz / 2
    m.lathe('fieldstone', v(tx, 0, tz), [(0.02, 0.3), (0.13, 0.46), (0.13, 0.98)], 8, False, PI / 8)
    m.lathe('rock_pale', v(tx, 0.44, tz), [(0.13, 0), (0.15, 0.02), (0.13, 0.05)], 8, False, PI / 8)
    m.box('window', v(tx, 0.72, tz + 0.122), (0.05, 0.16, 0.012))
    G.spire(m, (tx, 0.98, tz), 0.14, 0.62, roof, 8, crockets=False, top=0.1)
    P.chimney(m, (cx - wx * 0.12, 0.95, cz - wz * 0.26), 0.76, 'fieldstone', 0.12)


def _manor(m, cx, cz, wx, wz, variant, seed):
    """Age 3: pale cut stone, tall windows, slate or dark tile with dormers."""
    P.footing(m, cx, cz, wx, wz, 0.09, 'ashlar', seed)
    P.walls(m, cx, cz, wx, wz, 0.05, 0.78, 'limestone' if variant != 1 else 'ashlar')
    P.quoins(m, cx, cz, wx, wz, 0.07, 0.78, 'ashlar' if variant != 1 else 'limestone', seed)
    for y in (0.43, 0.775):
        m.box('rock_pale', v(cx, y, cz), (wx + 0.05, 0.035, wz + 0.05))
    front = P.Face('+z', cx, cz, wx, wz)
    side = P.Face('+x', cx, cz, wx, wz)
    G.door(m, front, 0.0, 0.2, 0.2)
    for u in (-wx * 0.3, wx * 0.3):
        G.lancet(m, front, u, 0.12, 0.11, 0.18)
    for u in (-wx * 0.3, 0.0, wx * 0.3):
        G.lancet(m, front, u, 0.49, 0.1, 0.16)
    for u in (-wz * 0.22, wz * 0.22):
        G.lancet(m, side, u, 0.12, 0.11, 0.18)
        G.lancet(m, side, u, 0.49, 0.1, 0.16)
    P.banner(m, front, wx * 0.15, 0.7, 0.1, 0.3)
    roof = ('slate', 'tiles_dark', 'slate')[variant % 3]
    P.gable_roof(m, cx, cz, wx - 0.08, wz, 0.79, 0.8, roof, 'x', 0.07, 0.02, seed + 3, gable='limestone', gable_frame=False, ridge='lead')
    G.coped_gable(m, cx, cz, wx, wz, 0.79, 0.8, 'x', 'limestone', 'rock_pale', 0.05, 0.12)
    G.rose(m, side, 0.0, 1.06, 0.1)
    for sx in (-1, 1):
        G.pinnacle(m, (cx + sx * wx / 2, 0.78, cz + wz / 2), 0.09, 0.12, 0.24, 'limestone')
    # a dormer toward the eye
    P.walls(m, cx + wx * 0.05, cz + wz * 0.3, 0.2, 0.18, 0.9, 1.06, 'limestone')
    G.lancet(m, P.Face('+z', cx + wx * 0.05, cz + wz * 0.3, 0.2, 0.18), 0.0, 0.9, 0.09, 0.1, sill=False)
    P.gable_roof(m, cx + wx * 0.05, cz + wz * 0.24, 0.2, 0.32, 1.06, 0.26, roof, 'z', 0.03, 0.04, seed + 4,
                 gable='limestone', gable_frame=False, ridge='lead', barge='rock_pale')
    for x in (-0.32, 0.3):
        P.chimney(m, (cx + x * wx, 0.95, cz - wz * 0.2), 0.72, 'ashlar', 0.11)


def house(age, variant=0):
    """2 by 2 tiles. The fourth is the second turned a quarter, its front to the shaded side."""
    if variant == 3:
        turned = Model()
        turned.merge(house(age, 1), yaw=PI / 2)
        return turned
    m = Model()
    seed = 100 + age * 10 + variant
    g = rng(seed)
    cx, cz = -0.12, -0.14
    wx, wz = [(1.02, 0.74), (0.86, 0.86), (1.12, 0.7)][variant % 3]
    (_cottage if age == 1 else _townhouse if age == 2 else _manor)(m, cx, cz, wx, wz, variant, seed)
    # the yard
    if variant % 3 == 0:
        R.barrel(m, (cx + wx / 2 + 0.14, 0, cz + wz / 2 - 0.08))
        R.barrel(m, (cx + wx / 2 + 0.15, 0, cz + wz / 2 - 0.25), 0.058, 0.14)
        R.woodstack(m, (cx - 0.15, 0, cz + wz / 2 + 0.3), 6, 3, PI / 2)
        R.fence(m, (-0.88, 0, 0.1), (-0.88, 0, 0.82), seed=seed)
        R.fence(m, (-0.88, 0, 0.82), (-0.45, 0, 0.82), seed=seed + 1)
    elif variant % 3 == 1:
        R.laundry(m, (cx + wx / 2 + 0.3, 0, cz - 0.3), (cx + wx / 2 + 0.3, 0, cz + 0.36))
        R.sack(m, (cx + 0.1, 0, cz + wz / 2 + 0.14), 0.06, 3)
        R.sack(m, (cx + 0.22, 0, cz + wz / 2 + 0.12), 0.05, 4)
        R.bench(m, (cx - 0.28, 0, cz + wz / 2 + 0.11))
        R.pot(m, (cx + 0.34, 0, cz + wz / 2 + 0.1))
    else:
        R.haystack(m, (cx + wx / 2 + 0.2, 0, cz - 0.2), 0.17, 0.3, seed)
        R.crate(m, (cx + wx / 2 + 0.1, 0, cz + 0.25))
        R.log_pile(m, (cx - 0.2, 0, cz + wz / 2 + 0.27), 0.42, 2, 0.038, (1, 0, 0), seed)
        R.fence(m, (0.12, 0, 0.84), (0.86, 0, 0.84), seed=seed + 2)
    for i in range(16):
        a = g.uniform(0, 2 * PI)
        p = v(cx + np.cos(a) * (wx / 2 + 0.07) + g.uniform(-0.04, 0.04), 0,
              cz + np.sin(a) * (wz / 2 + 0.07) + g.uniform(-0.04, 0.04))
        R.tuft(m, p, g.uniform(0.05, 0.085), seed * 40 + i)
    return m


# How high the lookout of a tower stands, by age: `DECKS` in show/town/buildings.blood says the same.
DECKS = (1.74, 1.96, 2.22)


def tower(age):
    """1 tile: a watch tower, open at the top, so that whoever keeps watch up there is seen; a fire basket at one corner
    and the flag at another."""
    m = Model()
    seed = 300 + age
    deck = DECKS[age - 1]
    if age == 1:
        foot, top = 0.39, 0.29
        at = lambda y, sx, sz: v(sx * (foot + (top - foot) * y / deck), y, sz * (foot + (top - foot) * y / deck))
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.beam('logs', at(0, sx, sz), at(deck, sx, sz), 0.075)
                m.box('rock_pale', at(0.03, sx, sz), (0.15, 0.08, 0.15), yaw=0.3 * sx, jitter=0.02, seed=seed + sx + 3 * sz)
        rungs = (0.08, 0.62, 1.16, deck - 0.05)
        for low, high in zip(rungs, rungs[1:]):
            for s in (-1, 1):
                m.beam('timber', at(low, -1, s), at(high, 1, s), 0.036)
                m.beam('timber', at(high, -1, s), at(low, 1, s), 0.036)
                m.beam('timber', at(low, s, -1), at(high, s, 1), 0.036)
                m.beam('timber', at(high, s, -1), at(low, s, 1), 0.036)
            for s in (-1, 1):
                m.beam('timber_dark', at(high, -1, s), at(high, 1, s), 0.045)
                m.beam('timber_dark', at(high, s, -1), at(high, s, 1), 0.045)
        # the ladder up the side that is looked at
        for s in (-1, 1):
            m.beam('timber_pale', v(0.06 + s * 0.06, 0, foot + 0.13), v(0.06 + s * 0.06, deck + 0.16, top + 0.05), 0.022)
        for i in range(15):
            y = 0.1 + i * (deck - 0.08) / 14
            z = foot + 0.13 + (top + 0.05 - foot - 0.13) * y / (deck + 0.16)
            m.beam('timber_pale', v(-0.01, y, z), v(0.13, y, z), 0.016)
        m.box('planks', v(0, deck, 0), (0.76, 0.05, 0.76))
        for f in P.faces(0, 0, 0.76, 0.76):
            for k in range(5):
                if f.side == '+z' and k == 2:
                    continue
                m.box('planks', f.p(-0.302 + k * 0.151, deck + 0.125, -0.02), (0.135, 0.2 + 0.02 * ((k * 7 + age) % 3), 0.026), yaw=f.yaw)
            m.beam('timber', f.p(-0.38, deck + 0.17, 0.0), f.p(0.38, deck + 0.17, 0.0), 0.026)
        for sx in (-1, 1):
            for sz in (-1, 1):
                m.beam('timber', v(sx * 0.36, deck - 0.05, sz * 0.36), v(sx * 0.36, deck + 0.29, sz * 0.36), 0.045)
        rail = deck + 0.29
    else:
        mat = 'fieldstone' if age == 2 else 'limestone'
        P.footing(m, 0, 0, 0.76, 0.76, 0.16, 'ashlar', seed)
        m.lathe(mat, v(0, 0, 0), [(0.54, 0.05), (0.49, 0.26), (0.455, deck - 0.12)], 4, False, PI / 4)
        # a course of paler stone half way, and brackets under the lookout
        m.lathe('rock_pale', v(0, 0, 0), [(0.485, deck * 0.52), (0.5, deck * 0.52 + 0.025), (0.485, deck * 0.52 + 0.05)], 4, False, PI / 4)
        for f in P.faces(0, 0, 0.65, 0.65):
            if f.side in ('+x', '+z'):
                for y in (deck * 0.36, deck * 0.72):
                    m.box('void', f.p(0, y, 0.004), (0.05, 0.17, 0.05), yaw=f.yaw)
                    m.box('rock_pale', f.p(0, y - 0.1, 0.02), (0.12, 0.03, 0.05), yaw=f.yaw)
            for u in (-0.26, -0.087, 0.087, 0.26):
                m.box('rock_pale', f.p(u, deck - 0.1, 0.05), (0.07, 0.12, 0.12), yaw=f.yaw)
        P.door(m, P.Face('+z', 0, 0, 0.72, 0.72), 0.0, 0.2, 0.33, arch=True, step='rock_pale')
        m.box('planks_dark' if age == 2 else 'ashlar', v(0, deck - 0.02, 0), (0.84, 0.06, 0.84))
        for f in P.faces(0, 0, 0.86, 0.86):
            m.box(mat, f.p(0, deck + 0.06, -0.035), (0.86, 0.11, 0.07), yaw=f.yaw)
            for u in (-0.33, -0.11, 0.11, 0.33):
                m.box(mat, f.p(u, deck + 0.17, -0.035), (0.125, 0.13, 0.075), yaw=f.yaw)
                m.box('rock_pale', f.p(u, deck + 0.243, -0.035), (0.145, 0.022, 0.095), yaw=f.yaw)
        P.banner(m, P.Face('+z', 0, 0, 0.72, 0.72), 0.0, deck * 0.93, 0.2, 0.62)
        P.banner(m, P.Face('+x', 0, 0, 0.72, 0.72), 0.0, deck * 0.93, 0.2, 0.62)
        rail = deck + 0.25
    # the fire basket, on the corner to the right, and the flag at the back
    c = v(0.36, rail, -0.36)
    m.beam('iron', c, c + UP * 0.10, 0.02)
    m.lathe('iron', c + UP * 0.09, [(0.028, 0.0), (0.062, 0.075)], 8, False)
    for i in range(5):
        a = i * 2.4
        m.cone('flame' if i % 2 else 'fire', c + UP * 0.13 + v(np.cos(a) * 0.022, 0, np.sin(a) * 0.022), 0.03, 0.11 + 0.03 * (i % 3), 6)
    P.flag(m, (-0.36, rail - 0.06, -0.36), 0.62, 0.36, 0.21, 0.25, 0.4)
    return m


def temple(age):
    """3 by 3 tiles: a nave with a tall tower and spire."""
    m = Model()
    seed = 400 + age
    g = rng(seed)
    mat = {1: 'planks', 2: 'ashlar', 3: 'limestone'}[age]
    roof = {1: 'shingles', 2: 'slate', 3: 'slate'}[age]
    cx, cz = 0.22, -0.15
    wx, wz = 1.55, 0.95
    P.footing(m, cx, cz, wx, wz, 0.12, 'fieldstone_dark', seed)
    P.walls(m, cx, cz, wx, wz, 0.05, 0.86, mat)
    front = P.Face('+z', cx, cz, wx, wz)
    side = P.Face('+x', cx, cz, wx, wz)
    for u in (-0.42, 0.02, 0.46):
        P.window(m, front, u, 0.30, 0.13, 0.34, 'rock_pale', None, 'rock_pale')
        m.box('rock_pale', front.p(u + 0.22, 0.34, 0.045), (0.09, 0.66, 0.11), yaw=front.yaw)
        m.box(roof, front.p(u + 0.22, 0.69, 0.05), (0.11, 0.04, 0.13), yaw=front.yaw)
    P.door(m, side, 0.0, 0.3, 0.44, arch=True, trim='rock_pale')
    P.window(m, side, 0.0, 0.66, 0.16, 0.16, 'rock_pale', None, 'rock_pale')
    P.gable_roof(m, cx, cz, wx, wz, 0.86, 0.66, roof, 'x', 0.1, 0.06, seed, gable=mat, gable_frame=age == 1,
                 ridge='lead', barge='rock_pale' if age > 1 else 'timber_dark')
    tx, tz = cx - wx / 2 - 0.2, cz
    P.footing(m, tx, tz, 0.66, 0.66, 0.16, 'ashlar', seed + 1)
    P.walls(m, tx, tz, 0.62, 0.62, 0.05, 1.82, mat)
    if age > 1:
        P.quoins(m, tx, tz, 0.62, 0.62, 0.18, 1.82, 'rock_pale', seed)
    for y in (0.9, 1.45, 1.84):
        m.box('rock_pale' if age > 1 else 'timber_dark', v(tx, y, tz), (0.69, 0.05, 0.69))
    for f in P.faces(tx, tz, 0.62, 0.62, ('+x', '+z')):
        for u in (-0.1, 0.1):
            P.window(m, f, u, 1.52, 0.09, 0.22, 'rock_pale', None, 'rock_pale', cross=False)
    P.window(m, P.Face('+z', tx, tz, 0.62, 0.62), 0.0, 1.04, 0.14, 0.24, 'rock_pale', None, 'rock_pale')
    P.banner(m, P.Face('+z', tx, tz, 0.62, 0.62), 0.0, 0.84, 0.18, 0.5)
    m.lathe(roof, v(tx, 1.86, tz), [(0.5, 0), (0.33, 0.16), (0.0, 1.05 if age > 1 else 0.6)], 4, False, PI / 4)
    m.cylinder('gilt', (tx, 2.86 if age > 1 else 2.42, tz), 0.012, 0.18, 6)
    m.ball('gilt', v(tx, 3.06 if age > 1 else 2.62, tz), 0.045, sides=10, rings=6)
    for i in range(5):
        x = 0.95 - i * 0.26
        m.box('rock_pale', v(x, 0.08, 0.9 + g.uniform(-0.05, 0.05)), (0.1, 0.16, 0.035), yaw=g.uniform(-0.2, 0.2), jitter=0.012, seed=i)
    R.fence(m, (-1.3, 0, 1.3), (1.3, 0, 1.3), seed=seed)
    R.fence(m, (1.3, 0, 1.3), (1.3, 0, 0.55), seed=seed + 1)
    for i in range(22):
        R.tuft(m, v(g.uniform(-1.3, 1.3), 0, g.uniform(0.55, 1.25)), g.uniform(0.05, 0.09), seed * 30 + i)
    return m
