"""The six buildings of store and craft, drawn as shapes: the orchard and the market on 3 by 3 tiles, the pig yard,
the bakery, the granary and the armoury on 2 by 2. Each has three ages: rough timber and thatch, framed stone and
shingle, pale cut stone and slate, as the other buildings of the town have."""
import numpy as np

import gothic as G
import parts as P
import props as R
from mesh import Model, rng, unit, v, UP

PI = np.pi


def _rock(m, p, size, seed, mat='rock_brown'):
    m.rock(mat, v(p[0], p[1], p[2]), size, size * 0.6, size * 0.9, seed, 0.25, 2)


def _spike(m, mat, a, b, r):
    """A four-sided point from a wider foot at `a` to a tip at `b`."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    d = unit(b - a)
    x = unit(np.cross(d, v(0, 0, 1)) if abs(d[2]) < 0.9 else np.cross(d, v(1, 0, 0)))
    y = np.cross(d, x)
    ring = [a + (x * np.cos(t) + y * np.sin(t)) * r for t in (0, PI / 2, PI, 3 * PI / 2)]
    for i in range(4):
        m.poly(mat, [ring[i], ring[(i + 1) % 4], b], out=(ring[i] + ring[(i + 1) % 4]) / 2 - a)
    m.poly(mat, ring[::-1], out=-d)


def _ladder(m, foot, top, side, wide=0.17, rungs=6, mat='timber_pale'):
    """Two rails and rungs from `foot` to `top`, the rails held `wide` apart along `side`."""
    foot, top, side = np.asarray(foot, np.float64), np.asarray(top, np.float64), unit(np.asarray(side, np.float64))
    for s in (-0.5, 0.5):
        m.beam(mat, foot + side * wide * s, top + side * wide * s, 0.026)
    for i in range(rungs):
        t = (i + 0.5) / rungs
        p = foot + (top - foot) * t
        m.beam(mat, p - side * wide * 0.5, p + side * wide * 0.5, 0.019)


def _gate(m, post, along, width, h=0.27, mat='timber_pale'):
    """A hurdle gate standing open on its post, hinged at `post`."""
    post, d = np.asarray(post, np.float64), unit(np.asarray(along, np.float64))
    side = v(-d[2], 0.0, d[0])
    for p in (post, post + d * width):
        m.beam('timber', p, p + UP * h, 0.036)
    for frac in (0.24, 0.52, 0.80):
        m.beam(mat, post + UP * h * frac + side * 0.018, post + d * width + UP * h * (frac + 0.02) - side * 0.018, 0.017, 0.024)
    m.beam('timber', post + d * 0.03 + UP * 0.05, post + d * (width - 0.03) + UP * (h - 0.04), 0.014, 0.018)


def _fence(m, a, b, style, seed, h=0.25, gap=0.38):
    """A low fence from `a` to `b`: rough posts and rails, woven rods, or a drystone wall."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    d = b - a
    length = np.linalg.norm(d)
    if length < 1e-4:
        return
    d = d / length
    side = v(-d[2], 0.0, d[0])
    yaw = -np.arctan2(d[2], d[0])
    g = rng(seed, 81)
    n = max(1, int(round(length / gap)))
    if style == 'stone':
        for i in range(n):
            p = a + d * (length * (i + 0.5) / n)
            w = length / n * 1.02
            m.box('fieldstone' if i % 2 else 'fieldstone_dark', p + UP * (h * 0.45), (w, h * 0.9, 0.085), yaw=yaw, jitter=0.006, seed=seed * 13 + i)
            m.box('rock' if i % 2 else 'rock_pale', p + UP * (h * 0.95), (w * 1.01, 0.035, 0.115), yaw=yaw, jitter=0.004, seed=seed * 17 + i)
        return
    post = 'timber' if style == 'rough' else 'timber_dark'
    for i in range(n + 1):
        p = a + d * (length * i / n) + v(g.uniform(-0.008, 0.008), 0, g.uniform(-0.008, 0.008))
        tall = h * g.uniform(0.92, 1.12)
        m.beam(post, p, p + v(g.uniform(-0.012, 0.012), tall, g.uniform(-0.012, 0.012)), 0.036)
    rails = (0.42, 0.80) if style == 'rough' else (0.30, 0.54, 0.80)
    for i in range(n):
        p = a + d * (length * i / n)
        q = a + d * (length * (i + 1) / n)
        for k, frac in enumerate(rails):
            off = side * (0.02 if style != 'rough' and (i + k) % 2 == 0 else -0.02 if style != 'rough' else 0.0)
            m.beam('timber_pale', p + UP * (h * frac + 0.012 * ((i + k) % 2)) + off + d * 0.015,
                   q + UP * (h * frac - 0.008 * ((i + k) % 2)) + off - d * 0.015, 0.017, 0.025)


def _muck(m, cx, cz, rx, rz, seed):
    """A muddy yard: a low sheet of dark earth with wetter patches and a shallow puddle."""
    g = rng(seed, 82)
    n = 26
    around = []
    for i in range(n):
        a = 2 * PI * i / n
        wob = 1.0 + 0.10 * np.sin(a * 3 + seed) + 0.055 * np.sin(a * 7 + seed * 1.7)
        around.append((cx + np.cos(a) * rx * wob, cz + np.sin(a) * rz * wob))
    for i in range(n):
        px, pz = around[i]
        qx, qz = around[(i + 1) % n]
        m.poly('soil' if i % 3 else 'furrow', [(cx, 0.024, cz), (px, 0.022, pz), (qx, 0.022, qz)], out=UP)
    for k in range(3):
        ax, az = cx + g.uniform(-0.35, 0.35) * rx, cz + g.uniform(-0.3, 0.3) * rz
        rr = g.uniform(0.14, 0.22)
        ring = [(ax + np.cos(2 * PI * i / 8 + k) * rr, cz + (az - cz) + np.sin(2 * PI * i / 8 + k) * rr * 0.6) for i in range(8)]
        for i in range(8):
            p, q = ring[i], ring[(i + 1) % 8]
            m.poly('furrow' if k % 2 else 'soil', [(ax, 0.03, az), (p[0], 0.028, p[1]), (q[0], 0.028, q[1])], out=UP)
    px, pz = cx + rx * 0.28, cz + rz * 0.34
    ring = [(px + np.cos(2 * PI * i / 9) * 0.19, pz + np.sin(2 * PI * i / 9) * 0.11) for i in range(9)]
    for i in range(9):
        p, q = ring[i], ring[(i + 1) % 9]
        m.poly('glass', [(px, 0.036, pz), (p[0], 0.035, p[1]), (q[0], 0.035, q[1])], out=UP)
    for i in range(9):
        a = g.uniform(0, 2 * PI)
        p = v(cx + np.cos(a) * rx * g.uniform(0.9, 1.06), 0.01, cz + np.sin(a) * rz * g.uniform(0.9, 1.06))
        size = g.uniform(0.035, 0.06)
        _rock(m, p + UP * size * 0.4, size, seed * 19 + i, 'rock_brown' if i % 2 else 'soil')


def _paving(m, cx, cz, rx, rz, seed):
    """A paved square of cobbles with a ragged rim and a few loose setts in it."""
    g = rng(seed, 83)
    n = 44
    pts = []
    for i in range(n):
        a = 2 * PI * i / n
        c, s = np.cos(a), np.sin(a)
        r = 1.0 / (abs(c) ** 4 + abs(s) ** 4) ** 0.25
        wob = 1.0 + 0.035 * np.sin(a * 4 + seed) + 0.018 * np.sin(a * 7 + seed * 2)
        pts.append((cx + c * r * rx * wob, cz + s * r * rz * wob))
    for i in range(n):
        px, pz = pts[i]
        qx, qz = pts[(i + 1) % n]
        m.poly('cobble', [(cx, 0.02, cz), (px, 0.022, pz), (qx, 0.022, qz)], out=UP)
    for i in range(32):
        a = 2 * PI * i / 32 + g.uniform(-0.07, 0.07)
        c, s = np.cos(a), np.sin(a)
        r = 1.0 / (abs(c) ** 4 + abs(s) ** 4) ** 0.25
        k = g.uniform(0.97, 1.08)
        size = g.uniform(0.045, 0.08)
        m.rock('cobble' if i % 3 else 'soil', v(cx + c * r * rx * k, 0.018, cz + s * r * rz * k), size, size * 0.42, size, seed * 7 + i, 0.25, 3)
    for i in range(18):
        a = g.uniform(0, 2 * PI)
        rr = np.sqrt(g.uniform(0.04, 0.8))
        c, s = np.cos(a), np.sin(a)
        size = g.uniform(0.04, 0.07)
        m.rock('cobble' if i % 4 else 'rock_brown', v(cx + c * rr * rx * 0.92, 0.02, cz + s * rr * rz * 0.92), size, size * 0.4, size, seed * 11 + i, 0.25, 3)


def _basket(m, at, seed, full=True):
    """A low wicker basket, heaped with apples when `full`."""
    g = rng(seed, 84)
    at = np.asarray(at, np.float64)
    m.lathe('sack', at, [(0.055, 0.0), (0.085, 0.035), (0.10, 0.085), (0.108, 0.115), (0.09, 0.115), (0.0, 0.06)], 8, False, PI / 8)
    m.lathe('timber', at + UP * 0.105, [(0.101, 0.0), (0.113, 0.012), (0.111, 0.032), (0.098, 0.026)], 8, False, PI / 8)
    if full:
        for i in range(7):
            a = 2 * PI * i / 7 + g.uniform(-0.3, 0.3)
            rr = 0.055 if i else 0.0
            p = at + v(np.cos(a) * rr, 0.115 + (0.035 if i == 0 else g.uniform(0.005, 0.02)), np.sin(a) * rr)
            m.ball('berry', p, 0.041, sides=6, rings=3)


def _apple_tree(m, at, seed, size=1.0):
    """A low, wide, gnarled apple tree, its dark crown dotted with red apples."""
    g = rng(seed, 85)
    base = v(at[0], 0.0, at[2])
    lean = v(g.uniform(-0.07, 0.07), 0, g.uniform(-0.07, 0.07))
    mid = base + v(lean[0] * 0.35, 0.17 * size, lean[2] * 0.35)
    top = base + v(lean[0], 0.33 * size, lean[2])
    m.beam('bark', base - UP * 0.03, mid, 0.12 * size)
    m.beam('bark', mid, top, 0.088 * size)
    for k in range(3):
        a = k * 2 * PI / 3 + g.uniform(0, 1.0)
        m.beam('bark', base - UP * 0.02, base + v(np.cos(a) * 0.115 * size, 0.04 * size, np.sin(a) * 0.115 * size), 0.052 * size)
    blobs = [(top + v(0, 0.17 * size, 0), 0.32 * size, 0.225 * size)]
    for k in range(2):
        a = k * PI + g.uniform(-0.5, 0.5) + 0.35
        p = top + v(np.cos(a) * 0.22 * size, 0.075 * size + g.uniform(-0.02, 0.03) * size, np.sin(a) * 0.22 * size)
        m.beam('bark', mid + (top - mid) * 0.45, p + v(np.cos(a) * 0.03, 0.04 * size, np.sin(a) * 0.03), 0.047 * size)
        blobs.append((p, 0.225 * size, 0.165 * size))
    for k, (c, rx, ry) in enumerate(blobs):
        m.ball('core_leaf', c, rx, ry, rx, sides=6, rings=3, lumpy=0.17, seed=seed * 17 + k)
    for k, (c, rx, ry) in enumerate(blobs):
        for j in range(4 if k == 0 else 3):
            a = g.uniform(0, 2 * PI)
            up = g.uniform(0.12, 0.9)
            h = np.sqrt(max(1.0 - up * up, 0.0))
            d = v(np.cos(a) * h, up, np.sin(a) * h)
            p = c + d * v(rx * 0.94, ry * 0.96, rx * 0.94)
            m.ball('berry', p, 0.036 * size, sides=6, rings=3)
    m.lathe('soil', base, [(0.30 * size, 0.0), (0.27 * size, 0.012), (0.0, 0.022)], 8, False)


# -- orchard -----------------------------------------------------------------------------------------------------

def orchard(age):
    """3 by 3 tiles: nine gnarled apple trees in rows inside a low fence, with an open gate, baskets and a ladder."""
    m = Model()
    seed = 2100 + age
    style = {1: 'rough', 2: 'woven', 3: 'stone'}[age]
    h = 0.25 if age < 3 else 0.20
    e = 1.36
    # the fence, open on the front left, with a gate standing open
    gate0, gate1 = -0.76, -0.14
    _fence(m, (-e, 0, -e), (e, 0, -e), style, seed + 1, h)
    _fence(m, (e, 0, -e), (e, 0, e), style, seed + 2, h)
    _fence(m, (-e, 0, -e), (-e, 0, e), style, seed + 3, h)
    _fence(m, (-e, 0, e), (gate0, 0, e), style, seed + 4, h)
    _fence(m, (gate1, 0, e), (e, 0, e), style, seed + 5, h)
    for x in (gate0, gate1):
        m.beam('timber' if age < 3 else 'timber_dark', v(x, 0, e), v(x, 0.31, e), 0.065 if age < 3 else 0.075)
        m.rock('rock_pale', v(x, 0.04, e), 0.072, 0.05, 0.072, seed + int(x * 10), 0.25, 2)
    _gate(m, v(gate0 + 0.03, 0, e - 0.02), (0.42, 0.0, -0.90), 0.46, 0.27, 'timber_pale' if age < 3 else 'timber')
    # nine trees in three rows, the path from the gate passing between the left and middle columns
    rows, cols = (-0.86, -0.08, 0.72), (-0.86, 0.0, 0.86)
    k = 0
    for rz in rows:
        for cx in cols:
            k += 1
            pos = (cx, 0, rz + 0.025 * ((k * 5) % 3 - 1))
            big = 1.0 + 0.05 * (age - 1)
            _apple_tree(m, pos, seed * 3 + k, big * (0.94 + 0.08 * ((k * 7) % 5) / 4))
    # baskets clear of the gate, a ladder against the tree on the right
    _basket(m, (0.40, 0, 1.13), seed + 10)
    _basket(m, (0.60, 0, 1.08), seed + 11)
    _ladder(m, (1.04, 0.0, 0.26), (0.90, 0.60, -0.04), (0.86, 0.0, 0.51), 0.18, 6, 'timber_pale')
    # a few fallen apples under the trees and stones at the gate
    g = rng(seed, 86)
    for i in range(9):
        x, z = g.uniform(-1.15, 1.15), g.uniform(-1.15, 1.15)
        if not (0.1 < x < 0.5 and z > 0.1):
            m.ball('berry', v(x, 0.045, z), 0.036, sides=6, rings=3)
    R.stones(m, (0.0, 0, 1.24), 4, 0.18, 0.045, seed + 20, 'rock')
    return m


# -- pig yard ----------------------------------------------------------------------------------------------------

def _pig(m, at, yaw, pose, seed):
    """A plump pig: standing, walking or lying, its snout toward +z before the turn."""
    q = Model()
    if pose == 'lie':
        q.ball('skin', v(0, 0.115, -0.01), 0.155, 0.108, 0.22, sides=9, rings=5, lumpy=0.05, seed=seed)
        hx, hy, hz = 0.015, 0.145, 0.225
    else:
        q.ball('skin', v(0, 0.205, 0), 0.15, 0.135, 0.225, sides=9, rings=5, lumpy=0.05, seed=seed)
        hx, hy, hz = 0.0, 0.255, 0.235
        for sx in (-1, 1):
            for sz in (-1, 1):
                q.box('skin', v(sx * 0.085, 0.075, sz * 0.125), (0.058, 0.14, 0.06))
                q.box('leather', v(sx * 0.085, 0.02, sz * 0.14), (0.066, 0.04, 0.078))
    q.ball('skin', v(hx, hy, hz), 0.10, 0.095, 0.105, sides=8, rings=5, lumpy=0.04, seed=seed + 1)
    q.ball('leather', v(hx, hy - 0.02, hz + 0.095), 0.058, 0.05, 0.045, sides=7, rings=4)
    for sx in (-1, 1):
        q.ball('leather', v(hx + sx * 0.078, hy + 0.08, hz - 0.02), 0.044, 0.058, 0.022, sides=6, rings=3)
        q.ball('void', v(hx + sx * 0.048, hy + 0.035, hz + 0.086), 0.015, sides=5, rings=3)
    q.capsule('skin', v(0, 0.245 if pose != 'lie' else 0.15, -0.21), v(0.04, 0.29 if pose != 'lie' else 0.185, -0.255), 0.02, 0.014, sides=5)
    m.merge(q, at, yaw)


def piggery(age):
    """2 by 2 tiles: a low sty at the back, its muddy pen fenced with planks, a trough and three pigs."""
    m = Model()
    seed = 2200 + age
    g = rng(seed, 87)
    cx, cz, wx, wz = 0.02, -0.58, 1.26, 0.54
    eave = {1: 0.42, 2: 0.43, 3: 0.43}[age]
    rise = 0.26
    wall = {1: 'planks', 2: 'plaster', 3: 'limestone'}[age]
    roof = {1: 'thatch', 2: 'shingles', 3: 'slate'}[age]
    base = 0.10 if age == 1 else 0.04
    if age == 1:
        for x in (-wx / 2 + 0.07, 0.0, wx / 2 - 0.07):
            for z in (-wz / 2 + 0.07, wz / 2 - 0.07):
                m.lathe('rock_pale', v(cx + x, 0, cz + z), [(0.075, 0), (0.048, 0.09), (0.088, 0.13)], 7, False)
        P.walls(m, cx, cz, wx, wz, base, eave, wall)
        P.frame(m, cx, cz, wx, wz, base, eave, 'timber_dark', 0.048, 0.34, seed, braces=True)
        P.gable_roof(m, cx, cz, wx, wz, eave, rise, roof, 'x', 0.06, 0.09, seed + 1, gable=wall, thatch=True,
                     ridge='thatch_old', barge='timber_dark')
    elif age == 2:
        P.footing(m, cx, cz, wx, wz, 0.10, 'fieldstone_dark', seed)
        P.walls(m, cx, cz, wx, wz, base, eave, wall)
        P.frame(m, cx, cz, wx, wz, base, eave, 'timber_dark', 0.045, 0.30, seed, braces=True)
        P.gable_roof(m, cx, cz, wx, wz, eave, rise, roof, 'x', 0.06, 0.08, seed + 1, gable=wall, ridge='timber_dark')
    else:
        P.footing(m, cx, cz, wx, wz, 0.10, 'ashlar', seed)
        P.walls(m, cx, cz, wx, wz, base, eave, wall)
        P.quoins(m, cx, cz, wx, wz, 0.06, eave, 'rock_pale', seed)
        P.gable_roof(m, cx, cz, wx, wz, eave, rise, roof, 'x', 0.04, 0.06, seed + 1, gable=wall, gable_frame=False,
                     ridge='lead', barge='rock_pale')
    front = P.Face('+z', cx, cz, wx, wz)
    # the sty's open doorway on the left, a small barred slot on the right
    P.door(m, front, -0.25, 0.31, 0.29, mat='planks_dark', trim='timber' if age == 1 else 'rock_pale', y=base,
           arch=age > 1, step=None, iron=False)
    m.box('void', front.p(-0.25, base + 0.17, -0.004), (0.29, 0.25, 0.035), yaw=front.yaw)
    P.window(m, front, 0.34, 0.17, 0.12, 0.11, trim='timber_dark' if age < 3 else 'rock_pale', shutters=None, sill=None, cross=age > 1)
    # the muddy pen
    _muck(m, 0.0, 0.34, 0.88, 0.62, seed + 3)
    # plank fence round the pen, open at the front middle for the gate
    gap0, gap1 = -0.05, 0.42
    _fence(m, (-0.94, 0, -0.22), (-0.94, 0, 0.88), 'rough', seed + 4, 0.26, 0.33)
    _fence(m, (0.94, 0, -0.22), (0.94, 0, 0.88), 'rough', seed + 5, 0.26, 0.33)
    _fence(m, (-0.94, 0, 0.88), (gap0, 0, 0.88), 'rough', seed + 6, 0.26, 0.33)
    _fence(m, (gap1, 0, 0.88), (0.94, 0, 0.88), 'rough', seed + 7, 0.26, 0.33)
    for x in (gap0, gap1):
        m.beam('timber_dark', v(x, 0, 0.88), v(x, 0.34, 0.88), 0.07)
    _gate(m, v(gap0 + 0.03, 0, 0.87), (0.42, 0.0, -0.90), 0.40, 0.28, 'planks_pale')
    # trough, hay and three pigs: one at the trough, one wandering and one lying by the sty door
    _trough(m, (-0.53, 0, 0.36), 0.08)
    R.haystack(m, (0.70, 0, 0.74), 0.15, 0.19, seed + 8)
    _pig(m, (-0.12, 0, 0.40), 0.72, 'stand', seed + 30)
    _pig(m, (0.52, 0, 0.40), 2.35, 'walk', seed + 31)
    _pig(m, (-0.08, 0, -0.06), 0.35, 'lie', seed + 32)
    # a bucket by the fence and stones in the mud
    m.lathe('planks', v(-0.64, 0, 0.10), [(0.062, 0), (0.078, 0.115), (0.068, 0.115), (0.052, 0.02)], 8, False, PI / 8)
    m.lathe('iron', v(-0.64, 0.082, 0.10), [(0.081, 0), (0.081, 0.02)], 8, False)
    for i in range(6):
        a = g.uniform(0, 2 * PI)
        _rock(m, v(np.cos(a) * 0.86, 0.03, 0.35 + np.sin(a) * 0.5), g.uniform(0.04, 0.07), seed * 7 + i, 'rock_brown')
    return m


def _trough(m, at, yaw=0.0):
    """A water trough on timber trestles."""
    q = Model()
    w, d, h, t = 0.36, 0.20, 0.16, 0.04
    q.box('planks_dark', v(0, t / 2, 0), (w, t, d))
    for s in (-1, 1):
        q.box('planks', v(0, h / 2, s * (d / 2 - t / 2)), (w, h, t))
        q.box('planks_dark', v(s * (w / 2 - t / 2), h / 2, 0), (t, h, d))
        q.box('iron', v(0, h * 0.74, s * (d / 2 + 0.004)), (w + 0.016, 0.03, 0.024))
        q.box('timber', v(s * (w / 2 - 0.07), h / 2 - 0.025, 0), (0.05, h - 0.05, d + 0.05))
    q.box('glass', v(0, h * 0.72, 0), (w - t * 2, 0.024, d - t * 2))
    m.merge(q, at, yaw)


# -- bakery ------------------------------------------------------------------------------------------------------

def _loaf(m, at, yaw, mat='gilt', s=1.0):
    q = Model()
    q.ball(mat, v(0, 0.035 * s, 0), 0.062 * s, 0.038 * s, 0.042 * s, sides=6, rings=4)
    q.beam('leather', v(-0.035 * s, 0.068 * s, 0), v(0.035 * s, 0.068 * s, 0), 0.012 * s, 0.018 * s, up=UP)
    m.merge(q, at, yaw)


def _sails(m, hub, n, radius, turn=0.35):
    """Four timber sails on a hub, in the plane facing `n`, with pale cloth."""
    n = unit(np.asarray(n, np.float64))
    a = unit(np.cross(UP, n))
    for k in range(4):
        t = turn + k * PI / 2
        d = a * np.cos(t) + UP * np.sin(t)
        s = -a * np.sin(t) + UP * np.cos(t)
        m.beam('timber_dark', hub, hub + d * radius, 0.036, up=n)
        for i in range(5):
            r = radius * (0.36 + 0.145 * i)
            m.beam('timber', hub + d * r + n * 0.012, hub + d * r + s * 0.36 * radius + n * 0.012, 0.013, up=n)
        m.beam('timber', hub + d * 0.38 * radius + s * 0.36 * radius, hub + d * radius * 0.95 + s * 0.36 * radius, 0.015, up=n)
        m.poly('linen', [hub + d * 0.38 * radius + s * 0.04 * radius, hub + d * radius * 0.93 + s * 0.04 * radius,
                         hub + d * radius * 0.93 + s * 0.35 * radius, hub + d * 0.38 * radius + s * 0.35 * radius], out=n)
    m.ball('iron', hub + n * 0.02, 0.055, 0.055, 0.05, sides=8, rings=4)


def bakery(age):
    """2 by 2 tiles: a windmill tower joined to a low bakehouse with a domed oven, chimney, bread and flour sacks."""
    m = Model()
    seed = 2300 + age
    # --- the mill tower, back left ---
    tx, tz, r0, r1, top = -0.47, -0.45, 0.32, 0.21, 1.24
    base_mat = {1: 'fieldstone', 2: 'fieldstone', 3: 'ashlar'}[age]
    body = {1: 'planks', 2: 'plaster_white', 3: 'limestone'}[age]
    m.lathe(base_mat, v(tx, 0, tz), [(r0 + 0.05, 0.0), (r0 + 0.03, 0.10), (r0, 0.14)], 10, False)
    m.lathe(body, v(tx, 0, tz), [(r0, 0.14), (r1, top)], 10, False)
    if age == 1:
        for i in range(10):
            a = PI / 10 + i * PI / 5
            m.beam('timber_dark', v(tx + np.cos(a) * (r0 + 0.006), 0.14, tz + np.sin(a) * (r0 + 0.006)),
                   v(tx + np.cos(a) * (r1 + 0.006), top, tz + np.sin(a) * (r1 + 0.006)), 0.032)
        for y, rr in ((0.45, 0.285), (0.85, 0.243)):
            m.lathe('timber_dark', v(tx, y, tz), [(rr, 0.0), (rr + 0.024, 0.022), (rr + 0.024, 0.052), (rr, 0.074)], 10, True)
    elif age == 2:
        P.frame(m, tx, tz, r1 * 1.36, r1 * 1.36, 0.78, top, 'timber_dark', 0.042, 0.22, seed, braces=False, sides=('+x', '+z'))
        m.lathe('timber_dark', v(tx, 0.76, tz), [(0.255, 0.0), (0.28, 0.03), (0.28, 0.07), (0.25, 0.09)], 10, True)
    else:
        m.lathe('rock_pale', v(tx, 0.72, tz), [(0.236, 0.0), (0.258, 0.025), (0.258, 0.06), (0.234, 0.085)], 10, False)
    m.lathe('timber_dark', v(tx, top - 0.02, tz), [(r1 + 0.025, 0.0), (r1 + 0.04, 0.065), (r1, 0.10)], 10, False)
    cap = {1: 'thatch', 2: 'shingles', 3: 'slate'}[age]
    if age == 1:
        m.lathe(cap, v(tx, top + 0.06, tz), [(0.35, 0.0), (0.25, 0.22), (0.11, 0.44), (0.0, 0.56)], 10, True, lumpy=0.04, seed=seed)
    else:
        m.lathe(cap, v(tx, top + 0.06, tz), [(0.34, 0.0), (0.24, 0.22), (0.105, 0.44), (0.0, 0.55)], 10, False)
        if age == 3:
            m.lathe('lead', v(tx, top + 0.61, tz), [(0.035, 0.0), (0.028, 0.09), (0.0, 0.17)], 6, False)
    P.flag(m, v(tx, top + 0.66, tz), 0.20, 0.20, 0.13, 0.0, 0.4)
    # door and windows on the tower
    f = P.Face('+z', tx, tz, r1 * 1.6, r1 * 1.6)
    P.door(m, f, 0.0, 0.19, 0.28, mat='planks_dark', trim='timber' if age == 1 else 'rock_pale', y=0.14, arch=age > 1, step=None)
    m.box('void', f.p(0.0, 0.14 + 0.16, 0.002), (0.19, 0.24, 0.03), yaw=f.yaw)
    P.window(m, f, 0.0, 0.70, 0.10, 0.12, trim='timber_dark' if age < 3 else 'rock_pale', shutters='own' if age == 2 else 'planks_dark' if age == 1 else None, sill='rock_pale' if age > 1 else 'timber')
    # --- the four sails, facing the eye, kept close within the tiles ---
    n = unit(v(0.30, 0.0, 0.95))
    hub = v(tx, 0.96, tz) + n * 0.265
    m.capsule('timber_dark', v(tx, 0.96, tz) + n * 0.05, hub + n * 0.01, 0.05, 0.038, sides=7)
    _sails(m, hub, n, 0.58, 0.42 + 0.35 * (age - 1))
    # --- the bakehouse, front right ---
    bx, bz, wx, wz = 0.43, -0.43, 0.88, 0.74
    eave = 0.55
    wall = {1: 'planks', 2: 'plaster_ochre', 3: 'limestone'}[age]
    roof = {1: 'thatch_old', 2: 'shingles', 3: 'slate'}[age]
    base = 0.10 if age == 1 else 0.045
    if age == 1:
        for x in (-wx / 2 + 0.07, wx / 2 - 0.07):
            for z in (-wz / 2 + 0.07, wz / 2 - 0.07):
                m.lathe('rock_pale', v(bx + x, 0, bz + z), [(0.075, 0), (0.048, 0.09), (0.088, 0.13)], 7, False)
        P.walls(m, bx, bz, wx, wz, base, eave, wall)
        P.frame(m, bx, bz, wx, wz, base, eave, 'timber_dark', 0.046, 0.30, seed + 5, braces=True)
        P.gable_roof(m, bx, bz, wx, wz, eave, 0.36, roof, 'x', 0.09, 0.09, seed + 2, gable=wall, thatch=True,
                     ridge='thatch_old', barge='timber_dark')
    elif age == 2:
        P.footing(m, bx, bz, wx, wz, 0.09, 'fieldstone_dark', seed)
        P.walls(m, bx, bz, wx, wz, base, eave, wall)
        P.frame(m, bx, bz, wx, wz, base, eave, 'timber_dark', 0.044, 0.28, seed + 5, braces=True)
        P.gable_roof(m, bx, bz, wx, wz, eave, 0.36, roof, 'x', 0.09, 0.08, seed + 2, gable=wall, ridge='timber_dark')
    else:
        P.footing(m, bx, bz, wx, wz, 0.10, 'ashlar', seed)
        P.walls(m, bx, bz, wx, wz, base, eave, wall)
        P.quoins(m, bx, bz, wx, wz, 0.06, eave, 'rock_pale', seed)
        P.gable_roof(m, bx, bz, wx, wz, eave, 0.36, roof, 'x', 0.06, 0.06, seed + 2, gable=wall, gable_frame=False,
                     ridge='lead', barge='rock_pale')
    front = P.Face('+z', bx, bz, wx, wz)
    side = P.Face('+x', bx, bz, wx, wz)
    P.door(m, front, 0.04, 0.20, 0.32, mat='planks_dark', trim='timber' if age == 1 else 'rock_pale', y=base, arch=age > 1,
           step='rock_pale')
    P.window(m, side, 0.02, 0.26, 0.11, 0.12, trim='timber_dark' if age < 3 else 'rock_pale',
             shutters='own' if age == 2 else 'planks_dark' if age == 1 else None, sill='rock_pale' if age > 1 else 'timber')
    # the domed oven jutting out before the bakehouse, its mouth glowing, a chimney over it
    ox, oz = 0.10, 0.02
    dome = 'fieldstone' if age < 3 else 'ashlar'
    trim = 'rock_pale' if age > 1 else 'rock'
    m.lathe(dome, v(ox, 0, oz), [(0.245, 0.0), (0.25, 0.06), (0.235, 0.20), (0.18, 0.32), (0.09, 0.40), (0.0, 0.42)], 10, False, PI / 10, lumpy=0.015 if age == 1 else 0.0, seed=seed)
    m.lathe(trim, v(ox, 0.0, oz), [(0.27, 0.0), (0.27, 0.055), (0.25, 0.07)], 10, False, PI / 10)
    of = P.Face('+z', ox, oz, 0.30, 0.24)
    m.poly('void', [of.p(-0.115, 0.075, 0.115), of.p(0.115, 0.075, 0.115), of.p(0.115, 0.21, 0.115), of.p(0.0, 0.27, 0.115), of.p(-0.115, 0.21, 0.115)], out=of.n)
    m.poly('fire', [of.p(-0.075, 0.095, 0.12), of.p(0.075, 0.095, 0.12), of.p(0.075, 0.19, 0.12), of.p(0.0, 0.23, 0.12), of.p(-0.075, 0.19, 0.12)], out=of.n)
    for s in (-1, 1):
        m.beam(trim, of.p(s * 0.125, 0.065, 0.135), of.p(s * 0.11, 0.215, 0.135), 0.05)
        m.beam(trim, of.p(s * 0.115, 0.215, 0.135), of.p(0.0, 0.29, 0.135), 0.048)
    m.box(trim, of.p(0.0, 0.045, 0.15), (0.34, 0.05, 0.16), jitter=0.005, seed=seed + 4)
    P.chimney(m, (ox, 0.34, oz - 0.08), 0.82, 'fieldstone_dark' if age < 3 else 'ashlar', 0.17)
    # flour sacks by the door, bread on a trestle table left of the oven
    for i, (sx, sz) in enumerate(((0.66, 0.22), (0.78, 0.24), (0.71, 0.35), (0.84, 0.36))):
        R.sack(m, (sx, 0, sz), 0.074 - 0.008 * (i == 2), seed + 11 + i)
    R.barrel(m, (0.68, 0, 0.50), 0.085, 0.20)
    tx2, tz2, tyaw = -0.36, 0.48, -0.14
    q = Model()
    q.box('planks_pale', v(0, 0.20, 0), (0.36, 0.035, 0.21))
    for sx in (-1, 1):
        for sz in (-1, 1):
            q.box('timber', v(sx * 0.15, 0.10, sz * 0.08), (0.032, 0.20, 0.032))
    for i, (dx, dz, m2) in enumerate(((-0.10, -0.03, 'gilt'), (0.02, 0.02, 'gilt'), (0.11, -0.04, 'hay'), (-0.03, -0.05, 'leather'), (0.08, 0.055, 'gilt'))):
        q.ball(m2, v(dx, 0.258, dz), 0.062, 0.036, 0.045, sides=6, rings=4)
    m.merge(q, (tx2, 0, tz2), tyaw)
    _loaf(m, (-0.52, 0.24, 0.58), 0.5, 'gilt', 0.9)
    # a peel leaning on the wall by the door
    m.beam('timber', v(0.80, 0.02, 0.20), v(0.73, 0.50, 0.09), 0.022)
    m.box('planks_pale', v(0.73, 0.53, 0.085), (0.10, 0.13, 0.022), yaw=0.0)
    # stones and a little woodpile at the other side
    R.woodstack(m, (-0.86, 0, 0.60), 5, 3, PI / 2)
    R.stones(m, (0.52, 0, 0.64), 4, 0.12, 0.03, seed + 20, 'fieldstone_dark')
    return m


# -- granary -----------------------------------------------------------------------------------------------------

def _staddle(m, at, seed, age):
    """A mushroom-shaped staddle stone that keeps the granary off the damp and the rats."""
    mat = 'rock_pale' if age > 1 else 'rock'
    base = 'fieldstone_dark' if age > 1 else 'fieldstone'
    m.lathe(base, at, [(0.085, 0.0), (0.075, 0.03)], 7, False)
    m.lathe(mat, at, [(0.055, 0.03), (0.046, 0.14), (0.10, 0.155), (0.108, 0.20), (0.075, 0.235), (0.0, 0.245)], 7, False)


def granary(age):
    """2 by 2 tiles: a tall timber granary raised on staddle stones, with a steep roof, ladder, sacks and barrels."""
    m = Model()
    seed = 2400 + age
    cx, cz, wx, wz = -0.04, -0.22, 0.94, 0.80
    floor = 0.235
    eave = 0.95
    rise = 0.56
    wall = {1: 'planks', 2: 'plaster', 3: 'limestone'}[age]
    roof = {1: 'thatch_old', 2: 'shingles', 3: 'slate'}[age]
    base = floor
    # the staddle stones and the sill beams across them
    k = 0
    for x in (-wx / 2 + 0.13, 0.0, wx / 2 - 0.13):
        for z in (-wz / 2 + 0.12, wz / 2 - 0.12):
            k += 1
            _staddle(m, v(cx + x, 0, cz + z), seed + k, age)
    for s in (-1, 1):
        m.beam('timber_dark', v(cx - wx / 2 - 0.02, floor - 0.055, cz + s * (wz / 2 - 0.12)), v(cx + wx / 2 + 0.02, floor - 0.055, cz + s * (wz / 2 - 0.12)), 0.085)
        m.beam('timber_dark', v(cx + s * (wx / 2 - 0.13), floor - 0.055, cz - wz / 2 - 0.02), v(cx + s * (wx / 2 - 0.13), floor - 0.055, cz + wz / 2 + 0.02), 0.085)
    # the body
    if age == 1:
        P.walls(m, cx, cz, wx, wz, base, eave, wall)
        P.frame(m, cx, cz, wx, wz, base, eave, 'timber_dark', 0.052, 0.31, seed, braces=True)
        P.gable_roof(m, cx, cz, wx, wz, eave, rise, roof, 'x', 0.13, 0.10, seed + 1, gable=wall, thatch=True,
                     ridge='thatch_old', barge='timber_dark')
    elif age == 2:
        P.walls(m, cx, cz, wx, wz, base, eave, wall)
        P.frame(m, cx, cz, wx, wz, base, eave, 'timber_dark', 0.048, 0.28, seed, braces=True)
        P.gable_roof(m, cx, cz, wx, wz, eave, rise, roof, 'x', 0.11, 0.09, seed + 1, gable=wall, ridge='timber_dark')
    else:
        P.walls(m, cx, cz, wx, wz, base, eave, wall)
        P.quoins(m, cx, cz, wx, wz, base, eave, 'rock_pale', seed)
        m.box('rock_pale', v(cx, base + 0.02, cz), (wx + 0.04, 0.055, wz + 0.04))
        m.box('rock_pale', v(cx, eave - 0.02, cz), (wx + 0.05, 0.065, wz + 0.05))
        P.gable_roof(m, cx, cz, wx, wz, eave, rise, roof, 'x', 0.07, 0.07, seed + 1, gable=wall, gable_frame=False,
                     ridge='lead', barge='rock_pale')
        G.coped_gable(m, cx, cz, wx, wz, eave, rise, 'x', 'limestone', 'rock_pale', 0.05, 0.11)
    front = P.Face('+z', cx, cz, wx, wz)
    side = P.Face('+x', cx, cz, wx, wz)
    # the hatch in the front wall and a small vent in the gable or side
    if age == 1:
        P.door(m, front, 0.10, 0.24, 0.34, mat='planks_dark', trim='timber', y=base + 0.04, step=None)
        P.window(m, side, 0.0, base + 0.22, 0.10, 0.13, trim='timber', shutters=None, sill='timber')
    elif age == 2:
        P.door(m, front, 0.10, 0.23, 0.33, mat='planks_dark', trim='timber_dark', y=base + 0.04, arch=True, step='rock_pale')
        G.lancet(m, side, 0.0, base + 0.20, 0.10, 0.16, 'timber_dark')
    else:
        G.door(m, front, 0.10, 0.22, 0.32, mat='planks_dark', trim='rock_pale', y=base + 0.04, orders=1, step='rock_pale')
        G.lancet(m, side, 0.0, base + 0.18, 0.10, 0.16, 'rock_pale')
    # the ladder up to the hatch, its foot right of the door
    fz = cz + wz / 2 + 0.015
    _ladder(m, (cx + 0.10, 0.0, fz + 0.62), (cx + 0.10, base + 0.38, fz + 0.02), (1.0, 0.0, 0.0), 0.19, 7, 'timber_pale' if age < 3 else 'timber')
    # under the floor: sacks, barrels and a crate
    for i, (x, z, r, sd) in enumerate(((-0.29, 0.06, 0.078, 1), (-0.17, 0.03, 0.07, 2), (0.18, 0.02, 0.074, 3))):
        R.sack(m, (x, 0, z), r, seed + 20 + sd)
    R.barrel(m, (0.34, 0, 0.04), 0.085, 0.19)
    R.barrel(m, (0.35, 0, -0.20), 0.08, 0.18)
    R.crate(m, (-0.36, 0, -0.22), 0.15, 0.35)
    R.crate(m, (-0.36, 0.15, -0.22), 0.11, 0.1)
    # a handcart of sacks beside the granary, and stones
    R.cart(m, (0.74, 0, 0.44), 0.25, 'sack', 1.0)
    R.stones(m, (0.26, 0, 0.66), 5, 0.14, 0.035, seed + 30, 'fieldstone_dark')
    R.barrel(m, (0.72, 0, -0.50), 0.085, 0.20)
    return m


# -- market ------------------------------------------------------------------------------------------------------

def _stall(m, at, yaw, goods, seed, age):
    """A market stall under a striped awning in the town's colour, its counter laden with `goods`."""
    q = Model()
    g = rng(seed, 88)
    for x in (-0.31, 0.31):
        for z, top in ((-0.21, 0.67), (0.21, 0.53)):
            if age == 3:
                q.box('ashlar', v(x, top / 2, z), (0.085, top, 0.085), skip=('-y',))
                q.box('rock_pale', v(x, 0.035, z), (0.13, 0.07, 0.13))
            else:
                q.beam('timber' if age == 1 else 'timber_dark', v(x, 0, z), v(x, top, z), 0.04)
                if age == 2:
                    q.box('rock_pale', v(x, 0.035, z), (0.12, 0.07, 0.12))
    q.box('planks_pale' if age < 3 else 'rock_pale', v(0, 0.24, 0.07), (0.66, 0.038, 0.29))
    q.box('planks', v(0, 0.115, 0.20), (0.64, 0.22, 0.024))
    for x in (-0.25, 0.25):
        q.box('planks_dark', v(x, 0.12, 0.14), (0.035, 0.22, 0.035))
    n = 7
    for i in range(n):
        x0, x1 = -0.36 + i * 0.72 / n, -0.36 + (i + 1) * 0.72 / n
        mat = 'own' if i % 2 == 0 else 'linen'
        q.poly(mat, [v(x0, 0.68, -0.26), v(x1, 0.68, -0.26), v(x1, 0.53, 0.29), v(x0, 0.53, 0.29)], out=(0, 1, 0.3))
        q.poly(mat, [v(x0, 0.53, 0.29), v(x1, 0.53, 0.29), v((x0 + x1) / 2, 0.485, 0.30)], out=(0, 0, 1))
    q.beam('timber_dark' if age < 3 else 'rock_pale', v(-0.35, 0.675, -0.26), v(0.35, 0.675, -0.26), 0.036)
    q.beam('timber_dark' if age < 3 else 'rock_pale', v(-0.35, 0.525, 0.295), v(0.35, 0.525, 0.295), 0.032)
    for i in range(13):
        p = v(g.uniform(-0.27, 0.27), 0.268, g.uniform(-0.04, 0.17))
        if goods == 'fruit':
            if i % 3 == 0:
                q.ball('berry', p, 0.036, sides=6, rings=3)
            elif i % 3 == 1:
                q.ball('gilt', p, 0.034, sides=6, rings=3)
            else:
                q.ball('core_leaf', p, 0.038, sides=6, rings=3)
        elif goods == 'bread':
            q.ball(('gilt', 'hay', 'leather')[i % 3], p + v(0, -0.01, 0), 0.052, 0.032, 0.038, sides=6, rings=3)
        elif goods == 'pots':
            R.pot(q, p - v(0, 0.018, 0), 0.03, ('tiles', 'daub', 'tiles_dark')[i % 3])
        else:
            q.box(('wool', 'linen', 'leather', 'own')[i % 4], p + v(0, -0.01, 0), (0.09, 0.04, 0.06), yaw=g.uniform(-0.4, 0.4))
    m.merge(q, at, yaw)


def _market_cross(m, cx, cz, age):
    """A stepped stone base with a tall cross on it; timber in the first age, carved stone after."""
    base = {1: 'fieldstone', 2: 'fieldstone', 3: 'ashlar'}[age]
    trim = {1: 'rock', 2: 'rock_pale', 3: 'rock_pale'}[age]
    m.lathe(trim, v(cx, 0, cz), [(0.50, 0.0), (0.50, 0.045), (0.45, 0.06)], 8, False, PI / 8)
    m.lathe(base, v(cx, 0.06, cz), [(0.38, 0.0), (0.38, 0.075), (0.34, 0.09)], 8, False, PI / 8)
    m.lathe(trim, v(cx, 0.15, cz), [(0.27, 0.0), (0.27, 0.075), (0.23, 0.09)], 8, False, PI / 8)
    if age == 1:
        m.lathe('timber_dark', v(cx, 0.23, cz), [(0.09, 0.0), (0.075, 0.66), (0.06, 0.94)], 8, False, PI / 8)
        m.beam('timber', v(cx - 0.27, 0.88, cz), v(cx + 0.27, 0.88, cz), 0.068)
        m.beam('timber', v(cx, 1.00, cz), v(cx, 1.24, cz), 0.062)
        m.beam('leather', v(cx - 0.09, 0.88, cz + 0.035), v(cx + 0.09, 0.88, cz + 0.035), 0.034)
    else:
        m.lathe(base, v(cx, 0.23, cz), [(0.125, 0.0), (0.11, 0.09), (0.085, 0.18), (0.08, 0.72), (0.115, 0.80), (0.105, 0.85)], 8, False, PI / 8)
        m.lathe(trim, v(cx, 0.88, cz), [(0.11, 0.0), (0.14, 0.035), (0.11, 0.08)], 8, False, PI / 8)
        m.beam(trim, v(cx - 0.27, 1.05, cz), v(cx + 0.27, 1.05, cz), 0.095)
        m.beam(trim, v(cx, 0.96, cz), v(cx, 1.36, cz), 0.095)
        m.box(trim, v(cx, 1.045, cz), (0.12, 0.12, 0.125))
        if age == 3:
            m.ball('gilt', v(cx, 1.40, cz), 0.05, sides=7, rings=4)
            m.beam('iron', v(cx - 0.05, 1.05, cz + 0.064), v(cx + 0.05, 1.05, cz + 0.064), 0.02)
        else:
            m.ball('rock_pale', v(cx, 1.38, cz), 0.055, sides=7, rings=4)
    for s in (-1, 1):
        for a in range(4):
            t = PI / 4 + a * PI / 2
            m.box(trim if s > 0 else base, v(cx + np.cos(t) * 0.445, 0.05 if s > 0 else 0.125, cz + np.sin(t) * 0.445), (0.13, 0.055, 0.10), yaw=-t + PI / 2, jitter=0.004, seed=age * 10 + a + s)
    return m


def market(age):
    """3 by 3 tiles: an open paved square with four striped stalls about a market cross, crates and barrels."""
    m = Model()
    seed = 2500 + age
    _paving(m, 0.0, 0.0, 1.32, 1.32, seed)
    y = 0.02
    # four stalls, two along the back and two at the front corners, leaving the middle open
    _stall(m, (-0.68, y, -0.70), 0.0, 'fruit', seed + 1, age)
    _stall(m, (0.68, y, -0.70), 0.0, 'bread', seed + 2, age)
    _stall(m, (-0.78, y, 0.66), 0.12, 'pottery', seed + 3, age)
    _stall(m, (0.78, y, 0.66), -0.12, 'cloth', seed + 4, age)
    _market_cross(m, 0.0, 0.0, age)
    # goods about the square: crates, barrels and sacks
    for i, (x, z, yaw, s) in enumerate(((1.17, -0.08, 0.2, 0.18), (-1.17, -0.10, 0.5, 0.17), (1.02, 1.12, 0.1, 0.14), (-1.02, 1.10, 0.4, 0.15))):
        R.crate(m, (x, y, z), s, yaw)
    R.crate(m, (1.16, y + 0.18, -0.10), 0.12, 0.6)
    for i, (x, z, r, h) in enumerate(((1.12, 0.18, 0.09, 0.21), (-1.16, 0.18, 0.085, 0.20), (0.96, 1.28, 0.08, 0.19), (-0.96, -0.02, 0.09, 0.21))):
        R.barrel(m, (x, y, z), r, h)
    for i, (x, z, r) in enumerate(((0.44, 0.94, 0.072), (0.56, 0.92, 0.068), (0.50, 1.02, 0.066), (-0.36, 0.98, 0.072))):
        R.sack(m, (x, y, z), r, seed + 20 + i)
    P.flag(m, (-1.26, y, -1.24), 1.12, 0.38, 0.24, 0.25, 0.4)
    # a pair of small posts with lanterns at the front corners of the cross
    for x in (-0.34, 0.34):
        m.beam('timber_dark', v(x, y, 0.40), v(x, 0.46, 0.40), 0.05)
        m.box('iron', v(x, 0.50, 0.40), (0.075, 0.09, 0.075))
        m.box('flame', v(x, 0.50, 0.44), (0.04, 0.055, 0.03))
    for i in range(10):
        g = rng(seed + i, 89)
        a = g.uniform(0, 2 * PI)
        rr = g.uniform(1.05, 1.34)
        _rock(m, v(np.cos(a) * rr, 0.025, np.sin(a) * rr), g.uniform(0.04, 0.07), seed * 3 + i, 'cobble' if i % 2 else 'soil')
    return m


# -- armoury -----------------------------------------------------------------------------------------------------

def _strong_door(m, f, u, y, w, h, age):
    """A heavy plank door with iron bands, studs and a ring, in a stone or timber frame."""
    trim = {1: 'timber', 2: 'rock_pale', 3: 'rock_pale'}[age]
    m.box('void', f.p(u, y + h / 2, -0.006), (w + 0.05, h + 0.06, 0.03), yaw=f.yaw, skip=('-z',))
    m.box('planks', f.p(u, y + h / 2, 0.012), (w, h, 0.036), yaw=f.yaw, skip=('-z',))
    for k in range(4):
        xx = -w / 2 + w * (k + 0.5) / 4
        m.box('timber_dark', f.p(u + xx, y + h / 2, 0.035), (0.016, h, 0.012), yaw=f.yaw)
    for frac in (0.18, 0.50, 0.82):
        m.box('iron', f.p(u, y + h * frac, 0.048), (w * 0.99, 0.06, 0.028), yaw=f.yaw)
        for k in range(4):
            xx = -w / 2 + w * (k + 0.5) / 4
            m.box('steel', f.p(u + xx, y + h * frac, 0.066), (0.04, 0.04, 0.022), yaw=f.yaw)
    m.box('iron', f.p(u, y + h + 0.02, 0.034), (w + 0.16, 0.065, 0.06), yaw=f.yaw)
    for s in (-1, 1):
        m.box(trim, f.p(u + s * (w / 2 + 0.05), y + h / 2, 0.03), (0.09, h + 0.07, 0.09), yaw=f.yaw, jitter=0.005, seed=age * 7 + s)
        m.box(trim, f.p(u + s * (w / 2 + 0.01), y + 0.02, 0.10), (0.12, 0.04, 0.18), yaw=f.yaw)
    m.box('iron', f.p(u, y + h + 0.075, 0.04), (w + 0.22, 0.06, 0.07), yaw=f.yaw)
    m.lathe('iron', f.p(u + w * 0.30, y + h * 0.46, 0.062), [(0.042, 0.0), (0.042, 0.016)], 8, False)
    m.box('void', f.p(u + w * 0.30, y + h * 0.46, 0.078), (0.04, 0.04, 0.014), yaw=f.yaw)


def _barred(m, f, u, y, w, h, age):
    """A narrow barred window: a dark slit in a stone surround with iron rods."""
    trim = {1: 'timber', 2: 'rock_pale', 3: 'rock_pale'}[age]
    m.box('void', f.p(u, y + h / 2, 0.004), (w + 0.04, h, 0.03), yaw=f.yaw, skip=('-z',))
    m.box('window', f.p(u, y + h / 2, 0.012), (w * 0.7, h * 0.86, 0.012), yaw=f.yaw)
    for s in (-1, 1):
        m.box(trim, f.p(u + s * (w / 2 + 0.03), y + h / 2, 0.028), (0.06, h + 0.06, 0.065), yaw=f.yaw, jitter=0.004, seed=int(10 + s + w * 100))
    m.box(trim, f.p(u, y + h + 0.03, 0.034), (w + 0.14, 0.06, 0.075), yaw=f.yaw, jitter=0.004, seed=7)
    m.box(trim, f.p(u, y - 0.03, 0.042), (w + 0.16, 0.05, 0.09), yaw=f.yaw)
    for s in (-0.28, 0.0, 0.28):
        m.beam('iron', f.p(u + s * w, y + 0.01, 0.03), f.p(u + s * w, y + h - 0.01, 0.03), 0.018, up=f.n)
    m.beam('iron', f.p(u - w / 2, y + h * 0.5, 0.032), f.p(u + w / 2, y + h * 0.5, 0.032), 0.016, up=f.n)


def _shield(m, at, n, r=0.105, mat='own', rim='iron'):
    """A light round shield facing `n`, its boss of iron."""
    at, n = np.asarray(at, np.float64), unit(np.asarray(n, np.float64))
    a = unit(np.cross(UP, n))
    b = np.cross(n, a)
    ring = [at + (a * np.cos(t) + b * np.sin(t)) * r for t in np.linspace(0, 2 * PI, 13)]
    for i in range(12):
        m.poly(mat, [at + n * 0.022, ring[i], ring[i + 1]], out=n)
        m.poly('timber_dark', [ring[i] - n * 0.01, ring[i + 1] - n * 0.01, ring[i + 1], ring[i]], out=ring[i] + ring[i + 1] - at * 2)
    m.ball(rim, at + n * 0.032, 0.026, sides=7, rings=4)


def _bow(m, x, y, z, h):
    """A bow hung on the wall facing +z, its stave curved toward +x and its string taut."""
    pts = [v(x - 0.01, y, z), v(x + 0.075, y + h * 0.34, z), v(x + 0.10, y + h * 0.5, z), v(x + 0.075, y + h * 0.66, z), v(x - 0.01, y + h, z)]
    for a, b in zip(pts, pts[1:]):
        m.beam('timber_pale', a, b, 0.032)
    m.beam('linen', pts[0] + v(0, 0.01, 0.0), pts[-1] - v(0, 0.01, 0.0), 0.01)
    for yy in (y + 0.035, y + h - 0.03):
        m.box('iron', v(x - 0.005, yy, z + 0.02), (0.03, 0.04, 0.045))


def armoury(age):
    """2 by 2 tiles: a squat stone house with a heavy iron-bound door, narrow barred windows and a lean-to sheltering
    racks of spears, bows and shields along its front wall."""
    m = Model()
    seed = 2600 + age
    cx, cz, wx, wz = -0.02, -0.35, 1.50, 0.84
    eave = 0.70
    rise = 0.48
    wall = {1: 'planks', 2: 'fieldstone', 3: 'limestone'}[age]
    roof = {1: 'thatch_old', 2: 'shingles', 3: 'slate'}[age]
    base = 0.11 if age == 1 else 0.06
    if age == 1:
        for x in (-wx / 2 + 0.08, -wx / 6, wx / 6, wx / 2 - 0.08):
            for z in (-wz / 2 + 0.08, wz / 2 - 0.08):
                m.lathe('rock_pale', v(cx + x, 0, cz + z), [(0.085, 0), (0.055, 0.09), (0.10, 0.135)], 7, False)
        P.walls(m, cx, cz, wx, wz, base, eave, wall)
        P.frame(m, cx, cz, wx, wz, base, eave, 'timber_dark', 0.06, 0.32, seed, braces=True)
        P.gable_roof(m, cx, cz, wx, wz, eave, rise, roof, 'x', 0.09, 0.10, seed + 1, gable=wall, thatch=True,
                     ridge='thatch_old', barge='timber_dark')
    elif age == 2:
        P.footing(m, cx, cz, wx, wz, 0.13, 'fieldstone_dark', seed)
        P.walls(m, cx, cz, wx, wz, base, eave, wall)
        P.quoins(m, cx, cz, wx, wz, base, eave, 'rock_pale', seed)
        P.gable_roof(m, cx, cz, wx, wz, eave, rise, roof, 'x', 0.08, 0.08, seed + 1, gable=wall, ridge='timber_dark')
    else:
        P.footing(m, cx, cz, wx, wz, 0.14, 'ashlar', seed)
        P.walls(m, cx, cz, wx, wz, base, eave, wall)
        P.quoins(m, cx, cz, wx, wz, base, eave, 'rock_pale', seed)
        m.box('rock_pale', v(cx, eave - 0.025, cz), (wx + 0.05, 0.06, wz + 0.05))
        P.gable_roof(m, cx, cz, wx, wz, eave, rise, roof, 'x', 0.05, 0.06, seed + 1, gable=wall, gable_frame=False,
                     ridge='lead', barge='rock_pale')
        G.coped_gable(m, cx, cz, wx, wz, eave, rise, 'x', 'limestone', 'rock_pale', 0.05, 0.11)
    front = P.Face('+z', cx, cz, wx, wz)
    side = P.Face('+x', cx, cz, wx, wz)
    zw = cz + wz / 2
    # the heavy door at the left of the front, barred slits beside it and along the side
    _strong_door(m, front, -0.33, base, 0.40, 0.46, age)
    _barred(m, front, -0.67, base + 0.16, 0.07, 0.24, age)
    _barred(m, side, -0.06, base + 0.16, 0.085, 0.25, age)
    _barred(m, side, 0.22, base + 0.16, 0.085, 0.25, age)
    P.banner(m, side, -0.28, eave - 0.03, 0.17, 0.38)
    _shield(m, v(cx + wx / 2 + 0.035, 0.40, cz + 0.24), (1, 0, 0), 0.115, 'own')
    # the lean-to over the right half of the front wall, on two posts
    lx0, lx1 = 0.05, 0.93
    pz_hi, py_hi = zw + 0.015, 0.78
    pz_lo, py_lo = 0.47, 0.58
    pmat = {1: 'thatch', 2: 'shingles', 3: 'slate'}[age]
    P.slope(m, pmat, v(lx0, py_lo, pz_lo), v(lx1, py_lo, pz_lo), v(lx0, py_hi, pz_hi), v(lx1, py_hi, pz_hi),
            courses=3 if age == 1 else 4, lift=0.045 if age == 1 else 0.022, thick=0.055 if age == 1 else 0.03,
            ragged=0.03 if age == 1 else 0.0, seed=seed + 2, under='timber' if age == 1 else 'timber_dark')
    m.beam('timber' if age == 1 else 'timber_dark', v(lx0 - 0.02, py_hi + 0.005, pz_hi), v(lx1 + 0.02, py_hi + 0.005, pz_hi), 0.07)
    m.beam('timber' if age == 1 else 'timber_dark', v(lx0 - 0.02, py_lo - 0.012, pz_lo), v(lx1 + 0.02, py_lo - 0.012, pz_lo), 0.06)
    for k, x in enumerate((lx0 + 0.04, lx1 - 0.04)):
        if age == 1:
            m.rock('rock_pale', v(x, 0.03, pz_lo), 0.065, 0.05, 0.065, seed + 30 + k, 0.25, 2)
            m.beam('logs', v(x, 0.02, pz_lo), v(x, py_lo - 0.03, pz_lo), 0.08)
        elif age == 2:
            m.box('rock_pale', v(x, 0.055, pz_lo), (0.15, 0.11, 0.15), jitter=0.006, seed=seed + 30 + k)
            m.beam('timber_dark', v(x, 0.09, pz_lo), v(x, py_lo - 0.03, pz_lo), 0.076)
            m.beam('timber_dark', v(x, py_lo - 0.22, pz_lo), v(x + (0.16 if k else -0.16), py_lo - 0.02, pz_lo), 0.042)
        else:
            m.box('ashlar', v(x, 0.24, pz_lo), (0.14, 0.40, 0.14), skip=('-y',))
            m.box('rock_pale', v(x, 0.04, pz_lo), (0.17, 0.08, 0.17), jitter=0.004, seed=seed + 30 + k)
            m.box('rock_pale', v(x, py_lo - 0.035, pz_lo), (0.185, 0.05, 0.185))
    for x in (0.26, 0.50, 0.74):
        m.beam('timber' if age == 1 else 'timber_dark', v(x, py_lo - 0.008, pz_lo + 0.015), v(x, py_hi - 0.02, pz_hi - 0.02), 0.046)
    # racks along the front under the lean-to: spears on the left, bows and shields on the front rail
    x0, x1, zr = 0.09, 0.35, 0.49
    for x in (x0, x1):
        m.box('rock_pale' if age > 1 else 'timber', v(x, 0.04, zr + 0.02), (0.10, 0.08, 0.12), jitter=0.004, seed=seed + 40)
        m.beam('timber_dark', v(x, 0.07, zr + 0.015), v(x, 0.58, zr), 0.055)
    m.beam('timber', v(x0 - 0.02, 0.17, zr + 0.005), v(x1 + 0.02, 0.17, zr + 0.005), 0.046)
    m.beam('timber', v(x0 - 0.02, 0.49, zr), v(x1 + 0.02, 0.49, zr), 0.046)
    for i in range(4):
        x = x0 + 0.045 + i * (x1 - x0 - 0.09) / 3
        foot = v(x, 0.0, zr - 0.05)
        top = v(x + (i - 1.5) * 0.02, 0.73, zr + 0.13 + 0.02 * (i % 2))
        m.beam('timber_pale', foot, top, 0.028)
        d = unit(top - foot)
        _spike(m, 'steel', top - d * 0.07, top + d * 0.12, 0.032)
        m.box('iron', top - d * 0.075, (0.042, 0.032, 0.042))
    # bows hung from the front rail, shields on the rail and a crate of arrows
    for x in (0.47, 0.57):
        _bow(m, x, 0.20, pz_lo + 0.045, 0.33)
    _shield(m, v(0.80, 0.37, pz_lo + 0.085), (0, 0, 1), 0.11, 'own')
    R.crate(m, (0.66, 0, 0.36), 0.13, 0.25)
    R.barrel(m, (-0.06, 0, 0.30), 0.075, 0.18)
    P.flag(m, (-0.95, 0, 0.78), 1.12, 0.32, 0.20, 0.25, 0.5)
    R.stones(m, (-0.34, 0, 0.48), 4, 0.10, 0.026, seed + 50, 'fieldstone_dark')
    return m
