"""Makes what an army brings against a wall: a ladder, a ram under its roof, a tower on wheels and a catapult, as one shape in four
pieces that `scene/shader/person.blood` works (`worked`).

    python3 engines.py ASSETS [PICTURE]

One is two heights of a person here (3.4 m): x is ahead, y up, z to the right, the ground at 0."""
import os
import sys

import numpy as np

from folk import CLOTH, FUR, LEATHER, METAL, RAW, TOWN, WOOD, Folk
from life import V, rgb

# The pieces, a bit each in `wears`; and the bones, as scene/shader/person.blood numbers them.
LADDER, RAM, TOWER, CATAPULT = 0, 1, 2, 3
STILL, FORE, HIND, LOG, BRIDGE, ROPE, ARM, STONE = 40, 41, 42, 43, 44, 45, 46, 47
# Where the wheels turn, where the bridge hangs: scene/shader/person.blood has the same.
AXLE, LOW = .32, .115
HINGE = (.455, 1.170)
# What the arm of a catapult turns in, and the middle of the stone in its spoon as the arm stands upright.
SKEIN = (.06, .245)
LAID = (.125, .945)
OAK, PALE, OLD = rgb(104, 80, 56), rgb(146, 116, 80), rgb(74, 58, 43)
HIDES = [rgb(82, 55, 39), rgb(58, 42, 33), rgb(98, 71, 50), rgb(46, 36, 31), rgb(88, 68, 53)]
IRON = rgb(74, 74, 80)
dice = np.random.default_rng(8)


def board(f, a, b, thick, wide, piece, bone=STILL, stuff=WOOD, tone=OAK, up=(0, 1, 0), worn=True):
    """A squared timber from `a` to `b`, `thick` one way and `wide` the other, its edges sharp."""
    a, b = V(a, float), V(b, float)
    d = (b - a) / max(np.linalg.norm(b - a), 1e-9)
    u = V(up, float)
    u = u - d * np.dot(u, d)
    if np.linalg.norm(u) < .1:
        u = V([1.0, 0, 0]) - d * d[0]
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    p = V([q + u * s * thick / 2 + v * r * wide / 2 for q in (a, b) for s in (-1, 1) for r in (-1, 1)])
    t = V([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])
    k = V(tone) * (dice.uniform(.80, 1.14) if worn else 1)
    f.add(p[t.ravel()], np.arange(36).reshape(-1, 3), piece, bone, RAW, stuff, k, out=(a + b) / 2)


def hide(f, a, b, c, d, piece, tone, bone=STILL, sag=.012, dye=RAW, stuff=LEATHER, ragged=.03, toward=(0, .5, 0)):
    """A hide or cloth between four corners, `a` `b` its upper edge: it sags, and its lower edge is ragged."""
    n, m = (15, 12) if f.near else (4, 3)
    a, b, c, d = (V(q, float) for q in (a, b, c, d))
    out = np.cross(b - a, c - a)
    out /= np.linalg.norm(out)
    if np.dot(out, (a + d) / 2 - V(toward, float)) < 0:
        out = -out
    grid = np.zeros((m, n, 3))
    rough = dice.uniform(-1, 1, (m, n))
    # A skin and no board: no edge of it is straight, it hangs in slack bows between its nails, and it has its spots.
    e = dice.uniform(0, 6.283, 6)
    raw = stuff == LEATHER
    spots = np.zeros((m, n))
    for i in range(m):
        for j in range(n):
            u, w = j / (n - 1), i / (m - 1)
            low = w * (1 + ragged * rough[-1, j] * 4)
            if raw:
                low = w * (1 + ragged * (1.7 * np.sin(u * 9 + e[0]) + 1.3 * np.sin(u * 17 + e[1])) - .16 * abs(2 * u - 1) ** 5)
                u = u + (.5 - u) * .11 * (np.sin(w * 7 + e[2]) * .5 + .5) * abs(2 * u - 1)
            q = (a * (1 - u) + b * u) * (1 - low) + (c * (1 - u) + d * u) * low
            slack = np.sin(np.pi * u) * .6 + .5 * rough[i, j] * w
            if raw:
                # Folds that run down from the nails, and the belly between them.
                slack = np.sin(np.pi * u) * np.sin(np.pi * min(w * .8 + .1, 1)) * .8 + .75 * np.sin(u * 15 + 2.2 * np.sin(w * 4 + e[3])) * w + .12 * rough[i, j]
                blot = np.sin(u * 5.3 + 1.6 * np.sin(w * 4.1 + e[4]) + e[5]) + np.sin(w * 6.1 + 1.9 * np.sin(u * 3.7 + e[3]) + e[2])
                edge = min(u, 1 - u, 1 - w) * 7
                spots[i, j] = (.32 if blot > .75 else 0) - .42 * max(1 - edge, 0) - .16 * np.cos(u * 15 + 2.2 * np.sin(w * 4 + e[3])) * w
            grid[i, j] = q + out * (sag * slack)
    shade = 1 + (.06 if raw else .14) * rough + spots
    p = grid.reshape(-1, 3)
    t = V([q for i in range(m - 1) for j in range(n - 1) for o in [i * n + j] for q in ((o, o + 1, o + n), (o + 1, o + n + 1, o + n))])
    k = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    if np.sum(k @ out) < 0:
        t = t[:, ::-1]
    c = (shade[..., None] * V(tone)).reshape(-1, 3)
    f.add(p + out * .005, t, piece, bone, dye, stuff, c)
    f.add(p - out * .005, t[:, ::-1], piece, bone, dye, stuff, c * .5)


def wheel(f, x, z, r, piece, bone, thick=.030):
    n = 18 if f.near else 9
    ring = [(x + np.cos(a) * r * .84, LOW + np.sin(a) * r * .84, z) for a in np.linspace(0, 2 * np.pi, n + 1)]
    # Three planks and a rim: no spokes on what has to bear this.
    side = np.sign(z)
    for k in (-1, 0, 1):
        half = np.sqrt(max(1 - (k * .62) ** 2 * .75, .1)) * r * .86
        board(f, (x - half, LOW + k * r * .52, z), (x + half, LOW + k * r * .52, z), r * .50, thick * .8, piece, bone, tone=OLD * 1.15)
    f.tube([(*q, r * .16, thick * .62) for q in ring], 5 if f.near else 4, piece, bone, RAW, WOOD, OLD, dense=1, shut=(False, False), front=(0, 0, 1))
    if f.near:
        for k in (-1, 1):
            board(f, (x + k * r * .34, LOW - r * .7, z + side * thick * .55), (x + k * r * .34, LOW + r * .7, z + side * thick * .55), .022, .014, piece, bone, METAL, IRON, up=(1, 0, 0))
    f.rod((x, LOW, z - thick * 1.4), (x, LOW, z + thick * 1.4), r * .20, piece, bone, RAW, METAL, IRON * .8, sides=8)


def ladder(f):
    long, wide = 1.56, .105
    for z in (1, -1):
        rows = [(.006 * np.sin(k * 1.3 + z), long * k / 6, z * (wide - .012 * k / 6) + .004 * np.sin(k * 2.1), .021, .017) for k in range(7)]
        f.tube(rows, 6, LADDER, STILL, RAW, WOOD, PALE * .92, dense=1)
        if f.near:
            # Iron hooks at its head.
            f.tube([(0, long - .05, z * .094, .011, .011), (.02, long + .02, z * .094, .011, .011), (.075, long + .035, z * .094, .010, .010), (.105, long - .02, z * .094, .006, .006)], 5, LADDER, STILL, RAW, METAL, IRON)
    n = 15
    for k in range(n):
        if not f.near and k % 2:
            continue
        y = .055 + (long - .11) * k / (n - 1)
        f.rod((0, y, -wide - .022), (0, y + .004 * (k % 3 - 1), wide + .022), .0125 if f.near else .016, LADDER, STILL, RAW, WOOD, PALE * (.86 + .1 * (k % 2)), sides=5)
        if f.near and k % 2 == 0:
            for z in (1, -1):
                f.orb((0, y, z * wide), (.026, .017, .024), LADDER, STILL, RAW, CLOTH, sides=6, rows=4, tone=rgb(120, 104, 78))


def ram(f):
    long, eave, ridge, wide = .80, .515, .815, .375
    for x in (AXLE + .20, -AXLE - .20):
        for z in (1, -1):
            wheel(f, x, z * (wide + .015), LOW, RAM, FORE if x > 0 else HIND)
        board(f, (x, LOW, -wide), (x, LOW, wide), .05, .05, RAM, tone=OLD)
    for z in (1, -1):
        board(f, (-long, .175, z * .325), (long, .175, z * .325), .07, .06, RAM, tone=OAK)
        board(f, (-long, eave, z * .345), (long, eave, z * .345), .045, .045, RAM, tone=OAK)
        # The rail its crew push against.
        for x in (-.72, -.24, .24, .72):
            board(f, (x, .175, z * .325), (x, eave, z * .345), .05, .05, RAM, tone=OAK, up=(1, 0, 0))
            board(f, (x, eave - .02, z * .36), (x, ridge, 0), .045, .045, RAM, tone=OAK, up=(1, 0, 0))
        for a, b in ((-.72, -.24), (.24, .72)):
            board(f, (a, .19, z * .33), (b, eave - .01, z * .345), .035, .030, RAM, tone=OLD * 1.1)
    for x in (-.72, -.24, .24, .72):
        board(f, (x, .175, -.325), (x, .175, .325), .05, .05, RAM, tone=OLD)
        board(f, (x, .62, -.23), (x, .62, .23), .035, .035, RAM, tone=OLD)
    board(f, (-long - .06, ridge, 0), (long + .06, ridge, 0), .06, .05, RAM, tone=OAK)
    # Planks under the hides, seen where these end.
    for z in (1, -1):
        n = 5 if f.near else 2
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            t = (t0 + t1) / 2
            y, w = ridge + (eave - .035 - ridge) * t, z * .385 * t
            board(f, (-long - .02 * (k % 2), y + .024, w), (long + .03 * (k % 3), y + .024, w), .018, .47 / n * 1.03, RAM, tone=OAK * .9, up=(0, .8, z * .62))
        # Raw hides over the roof, one over the edge of the next, against fire.
        m = 5
        for k in range(m):
            x0 = -long - .05 + (2 * long + .06) * k / m
            x1 = x0 + (2 * long + .06) / m + .07
            low = eave - .075 - .03 * ((k * 7 + (z > 0)) % 3)
            over = .012 * (k % 2)
            hide(f, (x0, ridge + .052 + over, z * .012), (x1, ridge + .052 + over, z * .012), (x0, low, z * (.425 + over)), (x1, low, z * (.425 + over)), RAM, HIDES[(k * 2 + (z > 0)) % 5], toward=(0, .3, 0))
    # Its colours, and shields hung along the ridge's end.
    hide(f, (long + .075, ridge + .01, -.17), (long + .075, ridge + .01, .17), (long + .10, .50, -.15), (long + .10, .50, .15), RAM, V([1.0, 1, 1]) * .9, dye=TOWN, stuff=CLOTH, toward=(0, .5, 0), sag=.02)
    # The log, slung on ropes, with an iron ram's head.
    y = .350
    f.tube([(-.86, y, 0, .052, .052), (-.80, y, 0, .066, .066), (.0, y + .004, 0, .070, .070), (.86, y, 0, .066, .066)], 10, RAM, LOG, RAW, WOOD, lambda p, s: V(OAK) * 1.15 * (1 + .10 * np.sin(p[:, 0] * 23 + p[:, 2] * 60))[:, None], dense=2)
    for x in (-.55, .0, .50, .74):
        f.tube([(x - .022, y, 0, .077, .077), (x + .022, y, 0, .077, .077)], 10, RAM, LOG, RAW, METAL, IRON * .9, dense=1)
    f.tube([(.82, y, 0, .086, .080), (.92, y + .004, 0, .098, .086), (1.00, y - .012, 0, .080, .066), (1.07, y - .040, 0, .050, .046), (1.10, y - .050, 0, .036, .036)], 10, RAM, LOG, RAW, METAL, IRON * 1.25)
    for z in (1, -1):
        c = [(.92 + .085 * np.cos(a) - .03, y + .050 + .085 * np.sin(a), z * (.070 + .030 * k / 6)) for k, a in enumerate(np.linspace(1.9, -3.2, 8))]
        f.tube([(*q, .026 * (1 - .10 * k), .026 * (1 - .10 * k)) for k, q in enumerate(c)], 6, RAM, LOG, RAW, METAL, IRON * 1.1, dense=1)
    for x in (-.48, .48):
        for z in (1, -1):
            f.tube([(x, y + .02, z * .062, .010, .010), (x, .60, z * .050, .010, .010), (x, ridge - .03, z * .030, .010, .010)], 5, RAM, ROPE, RAW, CLOTH, rgb(150, 128, 92), dense=1)


def tower(f):
    top, floor, half, side = 1.62, 1.150, .415, .400
    lean = .055
    at = lambda y: half - lean * y / top
    deep = lambda y: side - lean * y / top
    for x in (AXLE - .02, -AXLE + .02):
        for z in (1, -1):
            wheel(f, x, z * (side + .035), LOW * 1.12, TOWER, FORE if x > 0 else HIND, .042)
        board(f, (x, LOW, -side), (x, LOW, side), .06, .06, TOWER, tone=OLD)
    # Sills, corner posts, and floors.
    for z in (1, -1):
        board(f, (-half - .06, .185, z * side), (half + .06, .185, z * side), .085, .080, TOWER, tone=OAK)
        for x in (1, -1):
            board(f, (x * half, .15, z * side), (x * at(top), top, z * deep(top)), .066, .066, TOWER, tone=OAK, up=(1, 0, 0))
    for x in (1, -1):
        board(f, (x * half, .185, -side - .04), (x * half, .185, side + .04), .085, .080, TOWER, tone=OAK)
    for y in (.55, .87, floor, top - .16):
        for z in (1, -1):
            board(f, (-at(y) - .03, y, z * deep(y)), (at(y) + .03, y, z * deep(y)), .050, .050, TOWER, tone=OAK)
        for x in (1, -1):
            board(f, (x * at(y), y, -deep(y) - .03), (x * at(y), y, deep(y) + .03), .050, .050, TOWER, tone=OAK)
    n = 6 if f.near else 2
    for y in (.56, .88, floor + .01):
        for k in range(n):
            z = -deep(y) + (k + .5) * 2 * deep(y) / n
            board(f, (-at(y), y, z), (at(y), y, z), .022, 2 * deep(y) / n * .95, TOWER, tone=PALE * .8)
    # Cross-braces on both sides and behind.
    bays = [(.21, .55), (.55, .87), (.87, floor)]
    for z in (1, -1):
        for a, b in bays:
            board(f, (-at(a), a, z * deep(a)), (at(b), b, z * deep(b)), .036, .034, TOWER, tone=OLD * 1.1)
            if f.near:
                board(f, (at(a), a, z * (deep(a) + .012)), (-at(b), b, z * (deep(b) + .012)), .036, .030, TOWER, tone=OLD * 1.1)
    # Clad in front, and half way back on its sides, in planks behind hides.
    m = 8 if f.near else 3
    for k in range(m):
        z = -deep(.6) + (k + .5) * 2 * deep(.6) / m
        board(f, (half + .02, .16, z * 1.06), (at(floor) + .02, floor - .02, z * .96), .026, 2 * deep(.6) / m * .97, TOWER, tone=OAK, up=(1, 0, 0))
    for k in range(3):
        for j in range(2):
            y1, y0 = floor + .01 - .31 * k + .02 * j, floor - .36 - .31 * k - .03 * ((k + j) % 2)
            z0, z1 = (-.44 + .42 * j, .02 + .42 * j)
            x = at(max(y0, .1)) + .045 + .008 * j
            hide(f, (at(y1) + .040 + .008 * j, y1, z0 * .96), (at(y1) + .040 + .008 * j, y1, z1 * .96), (x, max(y0, .10), z0), (x, max(y0, .10), z1), TOWER, HIDES[(k * 2 + j) % 5], toward=(0, .6, 0))
    for z in (1, -1):
        for k in range(3):
            y1, y0 = floor + .03 - .32 * k, floor - .33 - .32 * k - .02 * k % 2
            hide(f, (-.10 + .05 * (k % 2), y1, z * (deep(y1) + .034)), (at(y1) + .05, y1, z * (deep(y1) + .034)), (-.06 - .06 * (k % 2), max(y0, .12), z * (deep(y0) + .045)), (at(max(y0, .1)) + .055, max(y0, .12), z * (deep(max(y0, .1)) + .045)), TOWER, HIDES[(k + 2 + (z > 0)) % 5], toward=(0, .6, 0))
    # The walls of its uppermost floor, notched like a town's.
    for z in (1, -1):
        for k in range(6 if f.near else 3):
            q = 6 if f.near else 3
            x = -at(1.4) + (k + .5) * 2 * at(1.4) / q
            high = top + (.10 if k % 2 == 0 else -.02)
            board(f, (x, floor, z * (deep(1.4) + .03)), (x, high, z * (deep(top) + .03)), .024, 2 * at(1.4) / q * .96, TOWER, tone=OAK * 1.05, up=(0, 0, 1))
    for k in range(5 if f.near else 2):
        q = 5 if f.near else 2
        z = -deep(1.4) + (k + .5) * 2 * deep(1.4) / q
        board(f, (-at(1.4) - .02, top - .32, z), (-at(top) - .02, top + (.10 if k % 2 == 0 else -.02), z), .024, 2 * deep(1.4) / q * .96, TOWER, tone=OAK * 1.05, up=(1, 0, 0))
    # The ladder up inside, at its back.
    for z in (-.09, .09):
        board(f, (-half - .10, .10, z), (-at(floor) + .05, floor + .16, z), .026, .026, TOWER, tone=PALE)
    for k in range(9 if f.near else 5):
        t = (k + .5) / (9 if f.near else 5)
        x, y = -half - .10 + (half + .10 - at(floor) + .05) * t, .10 + (floor + .06) * t
        board(f, (x, y, -.10), (x, y, .10), .020, .020, TOWER, tone=PALE)
    # The bridge, upright until it falls: planks on two beams, with teeth of iron, held by chains.
    x, y = HINGE
    long = .64
    for z in (-.24, .24):
        board(f, (x, y, z), (x, y + long, z), .045, .045, TOWER, BRIDGE, tone=OAK, up=(1, 0, 0))
        f.tube([(x, y + long - .02, z, .018, .018), (x + .02, y + long + .05, z, .015, .015), (x + .075, y + long + .06, z, .006, .006)], 5, TOWER, BRIDGE, RAW, METAL, IRON)
    b = 9 if f.near else 3
    for k in range(b):
        h = y + (k + .5) * long / b
        board(f, (x + .030, h, -.315 - .01 * (k % 3)), (x + .030, h, .315 + .01 * (k % 2)), .024, long / b * .95, TOWER, BRIDGE, tone=PALE * .85, up=(1, 0, 0))
    # A pole with their colours.
    f.rod((-at(top), top - .1, -deep(top)), (-at(top), 1.97, -deep(top)), .014, TOWER, STILL, RAW, WOOD, OLD)
    hide(f, (-at(top) + .005, 1.955, -deep(top)), (-at(top) + .005, 1.70, -deep(top)), (-at(top) - .34, 1.92, -deep(top) + .03), (-at(top) - .30, 1.73, -deep(top) + .03), TOWER, V([1.0, 1, 1]) * .95, dye=TOWN, stuff=CLOTH, toward=(-.6, 1.8, -2), sag=.03)


def catapult(f):
    long, wide, high = .66, .30, .66
    for x in (AXLE + .20, -AXLE - .20):
        for z in (1, -1):
            wheel(f, x, z * (wide + .060), LOW * 1.08, CATAPULT, FORE if x > 0 else HIND, .036)
        board(f, (x, LOW, -wide - .05), (x, LOW, wide + .05), .055, .055, CATAPULT, tone=OLD)
    # Two heavy sills and what ties them.
    for z in (1, -1):
        board(f, (-long, .215, z * wide), (long, .215, z * wide), .120, .085, CATAPULT, tone=OAK)
        # The frame the arm strikes against, held from behind and before.
        board(f, (.16, .20, z * wide), (.16, high + .06, z * wide), .080, .075, CATAPULT, tone=OAK, up=(1, 0, 0))
        board(f, (-.46, .25, z * wide), (.13, high - .06, z * wide), .055, .050, CATAPULT, tone=OLD * 1.15)
        board(f, (.54, .25, z * wide), (.19, high - .10, z * wide), .050, .050, CATAPULT, tone=OLD * 1.15)
        # The skein's washers, of iron on oak.
        f.rod((SKEIN[0], SKEIN[1], z * (wide + .035)), (SKEIN[0], SKEIN[1], z * (wide + .075)), .098, CATAPULT, STILL, RAW, WOOD, OLD, sides=10 if f.near else 6)
        f.rod((SKEIN[0], SKEIN[1], z * (wide + .070)), (SKEIN[0], SKEIN[1], z * (wide + .088)), .070, CATAPULT, STILL, RAW, METAL, IRON, sides=8 if f.near else 5)
        if f.near:
            for x in (.16, -.40, .50):
                board(f, (x, .165, z * (wide + .048)), (x, .270, z * (wide + .048)), .045, .012, CATAPULT, STILL, METAL, IRON, up=(1, 0, 0))
    for x in (-long + .05, -.30, long - .05):
        board(f, (x, .205, -wide), (x, .205, wide), .075, .085, CATAPULT, tone=OAK)
    # The beam it strikes, with a sack of straw bound over it.
    board(f, (.16, high, -wide - .05), (.16, high, wide + .05), .085, .095, CATAPULT, tone=OAK)
    f.tube([(.118, high + .004, z, .052 * (1 - .35 * abs(z) / .20), .062 * (1 - .35 * abs(z) / .20)) for z in np.linspace(-.20, .20, 7)], 8 if f.near else 5, CATAPULT, STILL, RAW, LEATHER, HIDES[2], dense=1, front=(1, 0, 0))
    for z in ((-.13, 0, .13) if f.near else ()):
        f.tube([(.118 + .064 * np.cos(a), high + .066 * np.sin(a), z, .009, .009) for a in np.linspace(0, 6.283, 9)], 4, CATAPULT, STILL, RAW, CLOTH, rgb(150, 128, 92), dense=1, front=(0, 0, 1))
    # The skein: sinew twisted between the sills.
    for k in range(5 if f.near else 1):
        a = k * 1.2566
        r = .034 if f.near else 0
        f.tube([(SKEIN[0] + r * np.cos(a + z * 5), SKEIN[1] + r * np.sin(a + z * 5), z, .030 if f.near else .062, .030 if f.near else .062) for z in np.linspace(-wide, wide, 9 if f.near else 2)], 5, CATAPULT, STILL, RAW, CLOTH, rgb(158, 136, 100) * (.82 + .09 * (k % 3)), dense=1, front=(1, 0, 0))
    # The windlass at its back, with rope on it and a spoke through each end.
    f.rod((-.56, .315, -wide - .10), (-.56, .315, wide + .10), .034, CATAPULT, STILL, RAW, WOOD, PALE * .9, sides=8 if f.near else 5)
    f.tube([(-.56, .315, z, .052, .052) for z in np.linspace(-.12, .12, 4)], 8 if f.near else 5, CATAPULT, STILL, RAW, CLOTH, rgb(150, 128, 92), dense=1, front=(1, 0, 0))
    for z in (1, -1):
        board(f, (-.56, .21, z * wide), (-.56, .37, z * wide), .090, .060, CATAPULT, tone=OLD, up=(1, 0, 0))
        for a in (.5, .5 + np.pi / 2):
            d = V([np.cos(a), np.sin(a), 0]) * .165
            f.rod(tuple(V([-.56, .315, z * (wide + .075)]) - d), tuple(V([-.56, .315, z * (wide + .075)]) + d), .013, CATAPULT, STILL, RAW, WOOD, PALE, sides=5)
    # Stones to throw, on a floor of planks before the frame.
    for k in range(3):
        board(f, (.27 + .11 * k, .262, -wide + .03), (.27 + .11 * k, .262, wide - .03), .022, .10, CATAPULT, tone=OAK * .9)
    for x, y, z, r in ((.33, .335, -.16, .072), (.35, .330, .03, .066), (.32, .335, .18, .074), (.47, .330, -.07, .064), (.46, .330, .12, .068), (.38, .435, -.05, .066)):
        f.orb((x, y, z), (r, r * .90, r * 1.05), CATAPULT, STILL, RAW, CLOTH, sides=8 if f.near else 5, rows=6 if f.near else 3, tone=rgb(116, 111, 104) * dice.uniform(.80, 1.10))
    # The arm, upright: two spars bound into one, and a spoon at its end that looks ahead.
    x, y = SKEIN
    top = LAID[1] + .02
    f.tube([(x, y - .10, 0, .040, .050), (x, y, 0, .050, .056), (x, y + .34, 0, .040, .042), (x, top - .06, 0, .030, .036)], 7 if f.near else 4, CATAPULT, ARM, RAW, WOOD, OAK * 1.2, dense=1, front=(1, 0, 0))
    for h in ((.13, .24, .40, .54) if f.near else (.24,)):
        f.tube([(x, y + h - .018, 0, .052, .054), (x, y + h + .018, 0, .051, .053)], 7 if f.near else 4, CATAPULT, ARM, RAW, CLOTH, rgb(150, 128, 92), dense=1, front=(1, 0, 0))
    f.orb((x + .010, LAID[1], 0), (.036, .112, .105), CATAPULT, ARM, RAW, WOOD, sides=9 if f.near else 5, rows=6 if f.near else 4, tone=OLD * 1.1)
    f.tube([(x + .034 + .010 * np.cos(2 * a), LAID[1] + .100 * np.cos(a), .094 * np.sin(a), .017, .017) for a in np.linspace(0, 6.283, 13 if f.near else 7)], 5 if f.near else 3, CATAPULT, ARM, RAW, METAL, IRON, dense=1, front=(1, 0, 0))
    f.orb((LAID[0], LAID[1], 0), (.076, .080, .078), CATAPULT, STONE, RAW, CLOTH, sides=9 if f.near else 5, rows=6 if f.near else 4, tone=rgb(122, 117, 109))
    # Whose it is.
    f.rod((.16, high, -wide - .01), (.16, high + .36, -wide - .01), .011, CATAPULT, STILL, RAW, WOOD, OLD, sides=5)
    hide(f, (.155, high + .35, -wide - .01), (.155, high + .15, -wide - .01), (-.12, high + .31, -wide + .02), (-.09, high + .18, -wide + .02), CATAPULT, V([1.0, 1, 1]) * .95, dye=TOWN, stuff=CLOTH, toward=(0, .8, -2), sag=.025)


def engines(f):
    global dice
    dice = np.random.default_rng(8)
    ladder(f)
    ram(f)
    tower(f)
    catapult(f)


def picture(path, near=True):
    """Each as it stands, for whoever makes them."""
    from PIL import Image
    import solid
    f = Folk(near)
    engines(f)
    out, t = f.packed()
    piece = out['b'][:, 3]
    tiles = []
    for which in (LADDER, RAM, TOWER, CATAPULT):
        for a in (.75, 2.5, -.6):
            on = piece == which
            on[:4] = False
            k = t.astype(int)
            k = k[on[k].all(1)]
            p, n, c = out['p'][:, :3] / 16384.0, out['n'][:, :3] / 127.0, out['c'][:, :3] / 127.5
            c = np.where((out['d'][:, 0] == TOWN)[:, None], c * V([.56, .15, .16]), c)
            d = V([np.cos(a) * .866, .5, np.sin(a) * .866])
            deep, who, at = solid.seen(p, k, d, 330)
            sun = V([d[0] * .7 - d[2] * .6, .8, d[2] * .7 + d[0] * .6])
            sun /= np.linalg.norm(sun)
            l = np.maximum(n @ sun, 0) * .95 + .34
            col = (c * l[:, None])[k].mean(1)
            im = np.full(who.shape + (3,), .42)
            im[who >= 0] = col[who[who >= 0]]
            im = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
            box = Image.new('RGB', (680, 760), (107, 107, 107))
            box.paste(im, ((680 - im.width) // 2, max(0, 750 - im.height)))
            tiles.append(box)
    sheet = Image.new('RGB', (680 * 3, 760 * 4))
    for i, im in enumerate(tiles):
        sheet.paste(im, (i % 3 * 680, i // 3 * 760))
    sheet.save(path)


def main():
    folder = os.path.join(sys.argv[1], 'folk')
    for near in (True, False):
        f = Folk(near)
        engines(f)
        out, t = f.packed()
        for name in ([0, 1] if near else [2]):
            out.tofile(os.path.join(folder, f'engine.{name}.v'))
            t[:2].tofile(os.path.join(folder, f'engine.{name}.s.i'))
            t[2:].tofile(os.path.join(folder, f'engine.{name}.i'))
        print('engine', 'near' if near else 'far', len(out), len(t))
    if len(sys.argv) > 2:
        picture(sys.argv[2])


if __name__ == '__main__':
    main()
