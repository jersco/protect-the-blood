"""The castle in its three steps, each of its own material: a great hall of timber, a hall of stone with a tower, and
a keep with corner turrets. The stone is the land's: each model names `rough`, `dressed` and `trim` of one stone, so
that another stone is the same model again. Footprint 4 by 4 tiles, the middle at 0, 0."""
import numpy as np

import gothic as G
import mats
import parts as P
import props as R
import sculpt
import textures as T
from mesh import Model, rng, unit, v, UP

PI = np.pi

# name: rough wall stone, dressed stone, the mortar between them
STONES = {
    'lime': ((134, 129, 122), (158, 153, 144), (88, 83, 77)),
    'sand': ((128, 82, 70), (148, 100, 84), (84, 62, 54)),
    'basalt': ((78, 77, 81), (104, 103, 106), (52, 50, 51)),
}
for _i, (_name, (_rough, _dressed, _mortar)) in enumerate(STONES.items()):
    mats.MATERIALS['rough_' + _name] = mats.M((T.stonework, dict(tone=_rough, mortar=_mortar, rows=11, cols=7,
                                                                  seed=110 + _i, rounded=False, moss=0.2)), 1.2, bump=1.4)
    mats.MATERIALS['dressed_' + _name] = mats.M((T.stonework, dict(tone=_dressed, mortar=_mortar, rows=8, cols=4,
                                                                    seed=120 + _i, rounded=False, moss=0.08)), 1.2, bump=1.0)
    mats.MATERIALS['trim_' + _name] = mats.M((T.mottled, dict(tone=tuple(min(c + 16, 236) for c in _dressed),
                                                              seed=130 + _i, freq=12, strength=0.3)), 1.5, bump=0.8)


def _merlons(m, stone, cx, cz, wx, wz, y, sides=('+x', '+z', '-x', '-z'), step=0.21, high=0.15):
    """A parapet: a low wall with teeth, each with a cap."""
    for f in P.faces(cx, cz, wx, wz, sides):
        m.box('rough_' + stone, f.p(0, y + 0.05, -0.04), (f.wide, 0.1, 0.085), yaw=f.yaw)
        n = max(2, int(round(f.wide / step)))
        for i in range(n + 1):
            u = -f.wide / 2 + 0.05 + (f.wide - 0.1) * i / n
            m.box('dressed_' + stone, f.p(u, y + 0.1 + high / 2, -0.04), (0.1, high, 0.085), yaw=f.yaw,
                  jitter=0.004, seed=i)
            m.box('trim_' + stone, f.p(u, y + 0.1 + high + 0.012, -0.04), (0.12, 0.028, 0.1), yaw=f.yaw)


def _corbels(m, stone, cx, cz, wx, wz, y, sides=('+x', '+z'), step=0.13):
    """Little stone brackets under a parapet that stands out."""
    for f in P.faces(cx, cz, wx, wz, sides):
        for u in np.arange(-f.wide / 2 + 0.07, f.wide / 2 - 0.05, step):
            m.box('trim_' + stone, f.p(u, y - 0.04, 0.025), (0.045, 0.08, 0.06), yaw=f.yaw)


def _slit(m, stone, f, u, y, h=0.2):
    """An arrow slit in a dressed surround."""
    m.box('trim_' + stone, f.p(u, y + h / 2, 0.004), (0.085, h + 0.06, 0.02), yaw=f.yaw, skip=('-z',))
    m.box('void', f.p(u, y + h / 2, 0.016), (0.022, h, 0.012), yaw=f.yaw, skip=('-z',))


def _arched(m, stone, f, u, y, w=0.13, h=0.2):
    """A lit window under a pointed arch of stone."""
    G.lancet(m, f, u, y, w, h, 'trim_' + stone)


def _buttress(m, stone, f, u, h, deep=0.17, w=0.13, point=True):
    """A stepped prop of stone against a wall, with its pinnacle."""
    G.buttress(m, f, u, h, deep, w, 'rough_' + stone, 'trim_' + stone, point)


def _cone_roof(m, at, r, h, mat='slate', flag=0.34, phase=0.6):
    G.spire(m, at, r, h, mat, 8, flag=(flag, 0.34, 0.19, 0.25, phase) if flag else None)


def _turret(m, stone, x, z, r, base, top, roof_h, flag=0.34, phase=0.6):
    """A round turret with a jutting head and a pointed roof."""
    at = v(x, 0, z)
    m.lathe('rough_' + stone, at, [(r * 1.18, base), (r, base + 0.3), (r, top)], 16, False)
    for y in (top * 0.55, top - 0.34):
        m.lathe('trim_' + stone, at, [(r * 1.0, y - 0.025), (r * 1.09, y), (r * 1.09, y + 0.035), (r * 1.0, y + 0.05)], 16, False)
    m.lathe('dressed_' + stone, at, [(r, top - 0.06), (r * 1.2, top + 0.06), (r * 1.2, top + 0.26), (r * 0.9, top + 0.26)], 16, False)
    for t in (PI * 0.5, 0.0, PI * 0.25):
        n = v(np.cos(t), 0, np.sin(t))
        for y, rad in ((top * 0.4, r), (top * 0.72, r), (top + 0.08, r * 1.2)):
            p = at + n * rad + UP * (y + 0.08)
            m.box('void', p, (0.02, 0.13, 0.024), yaw=PI / 2 - t)
    _cone_roof(m, at + UP * (top + 0.26), r * 1.02, roof_h, 'slate', flag, phase)


def _stair(m, stone, f, u, y1, run=0.62, w=0.34, steps=8):
    """Outside stone steps up to a door above the ground, rising along the wall from the side of `u` - `run`."""
    for i in range(steps):
        t = (i + 0.5) / steps
        high = y1 * (i + 1) / steps
        at = f.p(u - run + run * t, high / 2, w / 2)
        m.box('rough_' + stone, at, (run / steps + 0.004, high, w), yaw=f.yaw, skip=('-y',))
        m.box('trim_' + stone, at + UP * (high / 2 + 0.008), (run / steps + 0.018, 0.02, w + 0.02), yaw=f.yaw)
    m.box('rough_' + stone, f.p(u + 0.14, y1 / 2, w / 2), (0.28, y1, w), yaw=f.yaw, skip=('-y',))
    m.box('trim_' + stone, f.p(u + 0.14, y1 + 0.008, w / 2), (0.3, 0.022, w + 0.02), yaw=f.yaw)


def _crowsteps(m, stone, cx, cz, wx, wz, eave, rise, steps=6):
    """Gables whose edges climb in steps, at both ends of a ridge that runs along x."""
    for s in (-1, 1):
        x = cx + s * (wx / 2 - 0.035)
        m.poly('rough_' + stone, [v(x + s * 0.04, eave, cz - wz / 2), v(x + s * 0.04, eave, cz + wz / 2),
                                  v(x + s * 0.04, eave + rise, cz)], out=(s, 0, 0))
        for i in range(steps):
            width = wz * (1 - i / steps) + 0.1
            y = eave + rise * i / steps
            for side in (-1, 1):
                z = cz + side * (width / 2 - 0.07)
                m.box('rough_' + stone, v(x, y + rise / steps / 2 + 0.05, z), (0.12, rise / steps + 0.1, 0.14))
                m.box('trim_' + stone, v(x, y + rise / steps + 0.11, z), (0.15, 0.032, 0.17))
        m.box('rough_' + stone, v(x, eave + rise + 0.1, cz), (0.12, 0.22, 0.16))
        m.box('trim_' + stone, v(x, eave + rise + 0.22, cz), (0.15, 0.034, 0.19))
        m.ball('gilt', v(x, eave + rise + 0.29, cz), 0.035, sides=8, rings=5)


def _rack(m, at):
    """Spears and two shields against a rail."""
    at = np.asarray(at, np.float64)
    for s in (-1, 1):
        m.beam('timber', at + v(s * 0.16, 0, 0), at + v(s * 0.16, 0.24, 0), 0.028)
    m.beam('timber', at + v(-0.19, 0.23, 0), at + v(0.19, 0.23, 0), 0.028)
    for i in range(5):
        x = -0.13 + i * 0.065
        m.beam('timber_pale', at + v(x, 0, 0.07), at + v(x, 0.44, -0.012), 0.012)
        m.lathe('steel', at + v(x, 0.44, -0.012), [(0.018, 0), (0.0, 0.06)], 4, False)
    P.shield(m, at + v(-0.09, 0.09, 0.09), (0, 0.4, 1), 0.062)
    P.shield(m, at + v(0.1, 0.09, 0.09), (0, 0.4, 1), 0.062)


def _yard(m, stone, seed, paved=True):
    g = rng(seed, 5)
    if paved:
        P.paving(m, 0.0, 0.05, 1.78, 1.74, seed, 0.014, bites=7)
    for i in range(30):
        x, z = g.uniform(-1.86, 1.86), g.uniform(-1.86, 1.86)
        if max(abs(x), abs(z)) > 1.68:
            R.tuft(m, v(x, 0, z), g.uniform(0.06, 0.1), seed * 50 + i)


def _timber(stone):
    """Step 1: a long hall of logs on a stone foot, a steep shingled roof, a porch, and a watch tower of timber."""
    m = Model()
    seed = 700
    _yard(m, stone, seed, paved=False)
    g = rng(seed)
    # earth worn bare before the door and along the way to it
    for k, (x, z, rx, rz) in enumerate(((0.25, 1.2, 1.0, 0.62), (0.8, 1.45, 0.7, 0.4), (-0.6, 1.05, 0.55, 0.42))):
        y = 0.004 + k * 0.002
        m.poly('worn', [(x - rx, y, z - rz), (x + rx, y, z - rz), (x + rx, y, z + rz), (x - rx, y, z + rz)],
               uv=[(0, 0), (1, 0), (1, 1), (0, 1)], out=(0, 1, 0))
    cx, cz, wx, wz = 0.1, -0.28, 2.36, 1.32
    # the stone foot
    P.walls(m, cx, cz, wx + 0.1, wz + 0.1, 0.0, 0.2, 'rough_' + stone)
    m.box('trim_' + stone, v(cx, 0.215, cz), (wx + 0.14, 0.035, wz + 0.14))
    P.walls(m, cx, cz, wx, wz, 0.22, 0.86, 'planks_dark')
    front, side = P.Face('+z', cx, cz, wx, wz), P.Face('+x', cx, cz, wx, wz)
    # great posts, a sill and a plate, braces between
    for f in (front, side):
        n = 6 if f is front else 3
        us = np.linspace(-f.wide / 2 + 0.04, f.wide / 2 - 0.04, n + 1)
        for u in us:
            m.beam('logs', f.p(u, 0.22, 0.03), f.p(u, 0.9, 0.03), 0.09, up=f.n)
            m.beam('timber_pale', f.p(u - 0.11, 0.86, 0.06), f.p(u, 0.66, 0.06), 0.035, up=f.n)
            m.beam('timber_pale', f.p(u + 0.11, 0.86, 0.06), f.p(u, 0.66, 0.06), 0.035, up=f.n)
        for y in (0.27, 0.88):
            m.beam('logs', f.p(-f.wide / 2, y, 0.045), f.p(f.wide / 2, y, 0.045), 0.095, up=f.n)
    for u in (-1.0, -0.62, 0.86):
        G.lancet(m, front, u, 0.4, 0.13, 0.2, 'timber_pale')
    for u in (-0.3, 0.3):
        G.lancet(m, side, u, 0.4, 0.13, 0.2, 'timber_pale')
    P.gable_roof(m, cx, cz, wx, wz, 0.9, 0.9, 'shingles', 'x', 0.2, 0.12, seed, gable='planks_dark', barge='logs')
    # a second, steeper roof on a narrow storey stands out of the first
    P.walls(m, cx, cz, wx - 0.5, 0.62, 1.2, 1.72, 'planks_dark')
    upper = P.Face('+z', cx, cz, wx - 0.5, 0.62)
    for u in np.linspace(-0.76, 0.76, 7):
        G.lancet(m, upper, u, 1.52, 0.07, 0.1, 'timber_pale', sill=False)
    P.gable_roof(m, cx, cz, wx - 0.5, 0.62, 1.7, 0.86, 'shingles', 'x', 0.14, 0.14, seed + 9, gable='planks_dark', barge='logs')
    G.lancet(m, P.Face('+x', cx, cz, wx, wz), 0.0, 1.02, 0.14, 0.22, 'timber_pale')
    # crossed carved beams at the ridge ends, with gilt heads
    for s in (-1, 1):
        x = cx + s * (wx / 2 + 0.13)
        for t in (-1, 1):
            tip = v(x - s * 0.24, 2.92, cz + t * 0.2)
            m.beam('logs', v(x - s * 0.24, 2.46, cz - t * 0.08), tip, 0.05)
            m.ball('gilt', tip + v(0, 0.035, t * 0.02), 0.038, sides=8, rings=5)
    # the porch: carved posts under its own gable
    px, pz = cx + 0.18, cz + wz / 2 + 0.26
    m.box('rough_' + stone, v(px, 0.09, pz), (0.94, 0.18, 0.56), skip=('-y',))
    m.box('planks', v(px, 0.2, pz), (0.98, 0.04, 0.6))
    for i in range(3):
        m.box('rough_' + stone, v(px, 0.03 + (2 - i) * 0.052 / 2, pz + 0.34 + i * 0.09), (0.56, 0.052 * (3 - i), 0.1))
    for s in (-1, 1):
        for d in (-0.2, 0.22):
            m.cylinder('logs', (px + s * 0.4, 0.22, pz + d), 0.045, 0.66, 10)
            m.ball('gilt', v(px + s * 0.4, 0.84, pz + d + 0.03), 0.028, sides=8, rings=5)
    P.gable_roof(m, px, pz - 0.04, 0.92, 0.66, 0.9, 0.86, 'shingles', 'z', 0.12, 0.08, seed + 2, gable='planks', barge='logs')
    for t in (-1, 1):
        tip = v(px + t * 0.15, 1.98, pz + 0.37)
        m.beam('logs', v(px - t * 0.06, 1.66, pz + 0.37), tip, 0.04)
        m.ball('gilt', tip + UP * 0.03, 0.03, sides=8, rings=5)
    porch = P.Face('+z', cx, cz, wx, wz)
    G.door(m, porch, px - cx, 0.38, 0.36, 'planks_dark', 'logs', y=0.22, step=None)
    P.shield(m, v(px, 1.12, pz + 0.34), (0, 0, 1), 0.1)
    for s in (-1, 1):
        P.banner(m, P.Face('+z', px, pz - 0.04, 0.92, 0.66), s * 0.3, 0.86, 0.13, 0.46)
    for u in (-0.78, 0.66):
        P.shield(m, front.p(u, 0.62, 0.1), front.n, 0.075)
    # the watch tower at the back left
    tx, tz = cx - wx / 2 - 0.26, cz + 0.16
    P.walls(m, tx, tz, 0.74, 0.74, 0.0, 0.3, 'rough_' + stone)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.beam('logs', v(tx + sx * 0.33, 0.28, tz + sz * 0.33), v(tx + sx * 0.25, 2.1, tz + sz * 0.25), 0.1)
    P.walls(m, tx, tz, 0.56, 0.56, 0.3, 1.5, 'planks_dark')
    for y in (0.85, 1.45):
        for s in (-1, 1):
            m.beam('timber', v(tx - 0.3, y - 0.5, tz + s * 0.3), v(tx + 0.28, y, tz + s * 0.29), 0.05)
            m.beam('timber', v(tx + s * 0.3, y - 0.5, tz - 0.3), v(tx + s * 0.29, y, tz + 0.28), 0.05)
    m.box('planks', v(tx, 2.1, tz), (0.84, 0.07, 0.84))
    for f in P.faces(tx, tz, 0.82, 0.82):
        m.box('planks', f.p(0, 2.23, -0.02), (0.82, 0.18, 0.035), yaw=f.yaw)
        for u in (-0.3, -0.1, 0.1, 0.3):
            m.box('timber_dark', f.p(u, 2.23, 0.004), (0.035, 0.2, 0.02), yaw=f.yaw)
    P.shield(m, v(tx, 2.23, tz + 0.43), (0, 0, 1), 0.07)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.beam('timber', v(tx + sx * 0.36, 2.12, tz + sz * 0.36), v(tx + sx * 0.36, 2.66, tz + sz * 0.36), 0.055)
    G.spire(m, (tx, 2.66, tz), 0.56, 1.3, 'shingles', 4, 'logs', flag=(0.44, 0.44, 0.25, 0.25, 0.6), crockets=False)
    P.banner(m, P.Face('+z', tx, tz, 0.74, 0.74), 0.0, 1.86, 0.24, 0.66)
    # a fence of stakes from the back corner of the house, and the yard's things
    for i in range(10):
        x, z = cx + wx / 2 + 0.03 + i * 0.062, cz - wz / 2 + 0.03 + (i % 2) * 0.012
        m.cylinder('logs', (x, 0, z), 0.034, 0.46 + g.uniform(-0.03, 0.05), 7, top=False)
        m.cone('timber_pale', (x, 0.46, z), 0.034, 0.07, 7)
    for y in (0.16, 0.36):
        m.beam('timber', v(cx + wx / 2, y, cz - wz / 2 + 0.07), v(cx + wx / 2 + 0.6, y, cz - wz / 2 + 0.07), 0.035)
    P.chimney(m, (cx - 0.62, 1.4, cz - 0.42), 0.9, 'rough_' + stone, 0.16)
    R.log_pile(m, (-0.95, 0, 0.86), 0.55, 3, 0.042, (1, 0, 0), seed)
    R.barrel(m, (1.34, 0, 0.3), 0.085, 0.2)
    R.barrel(m, (1.48, 0, 0.12), 0.072, 0.17)
    R.crate(m, (1.42, 0, -0.14), 0.16)
    R.cart(m, (1.18, 0, 1.05), -0.9, 'sack', 1.1)
    R.well(m, (-1.38, 0, 1.3))
    _rack(m, (1.55, 0, -0.62))
    for x, z in ((-0.62, 1.66), (1.1, 1.66)):
        P.flag(m, (x, 0, z), 0.95, 0.36, 0.22, 0.2, x)
        R.stones(m, (x, 0, z), 4, 0.07, 0.04, 9)
    return m


def _hall(stone):
    """Step 2: a hall of stone two floors high between stepped gables, an outside stair, and a square tower."""
    m = Model()
    seed = 720
    _yard(m, stone, seed)
    cx, cz, wx, wz = 0.14, -0.34, 2.36, 1.3
    rough, trim = 'rough_' + stone, 'trim_' + stone
    P.footing(m, cx, cz, wx, wz, 0.18, 'dressed_' + stone, seed)
    P.walls(m, cx, cz, wx, wz, 0.1, 1.34, rough)
    P.quoins(m, cx, cz, wx, wz, 0.16, 1.34, 'dressed_' + stone, seed)
    for y in (0.66, 1.34):
        m.box(trim, v(cx, y, cz), (wx + 0.07, 0.05, wz + 0.07))
    front, side = P.Face('+z', cx, cz, wx, wz), P.Face('+x', cx, cz, wx, wz)
    for u in (-0.76, -0.22, 0.24, 1.0):
        _arched(m, stone, front, u, 0.76, 0.17, 0.32)
    for u in (-0.32, 0.32):
        _arched(m, stone, side, u, 0.76, 0.17, 0.32)
        _slit(m, stone, side, u, 0.26, 0.22)
    for u in (-0.9, -0.55):
        _slit(m, stone, front, u, 0.26, 0.22)
    for u in (-1.12, -0.49, 0.01):
        _buttress(m, stone, front, u, 1.3)
    for u in (-0.6, 0.0, 0.6):
        _buttress(m, stone, side, u, 1.3)
    P.gable_roof(m, cx, cz, wx - 0.1, wz, 1.36, 1.42, 'slate', 'x', 0.11, 0.02, seed + 2, gable=rough, gable_frame=False, ridge='lead')
    G.coped_gable(m, cx, cz, wx, wz, 1.36, 1.42, 'x', rough, trim, 0.08, 0.2)
    G.rose(m, side, 0.0, 1.74, 0.21, trim)
    # steep dormers along the roof
    for u in (-0.5, 0.12):
        dx = cx + u
        P.walls(m, dx, cz + 0.4, 0.24, 0.3, 1.5, 1.82, rough)
        G.lancet(m, P.Face('+z', dx, cz + 0.4, 0.24, 0.3), 0.0, 1.58, 0.1, 0.13, trim)
        P.gable_roof(m, dx, cz + 0.3, 0.24, 0.5, 1.82, 0.36, 'slate', 'z', 0.04, 0.03, seed + 40, gable=rough, gable_frame=False, ridge='lead', barge=trim)
    # the great door above the ground, under its hood, and the stair to it
    du = 0.62
    _stair(m, stone, front, du - 0.1, 0.62, 0.72, 0.36)
    G.door(m, front, du, 0.3, 0.3, 'planks_dark', trim, y=0.63, step=None)
    P.gable_roof(m, cx + du, cz + wz / 2 + 0.14, 0.52, 0.3, 1.2, 0.46, 'slate', 'z', 0.06, 0.03, seed + 3,
                 gable=rough, gable_frame=False)
    for s in (-1, 1):
        m.beam('timber_dark', front.p(du + s * 0.24, 0.98, 0.0), front.p(du + s * 0.24, 1.2, 0.26), 0.035, up=front.n)
        P.banner(m, front, du + s * 0.34, 1.26, 0.11, 0.38)
    P.shield(m, v(cx + du, 1.36, cz + wz / 2 + 0.33), (0, 0, 1), 0.085)
    for x in (cx - 0.55, cx + 0.5):
        P.chimney(m, (x, 1.85, cz - 0.3), 0.95, rough, 0.16)
    # the tower at the back left
    tx, tz, t = cx - wx / 2 - 0.16, cz - 0.3, 0.86
    P.footing(m, tx, tz, t, t, 0.22, 'dressed_' + stone, seed + 5)
    P.walls(m, tx, tz, t, t, 0.1, 2.36, rough)
    P.quoins(m, tx, tz, t, t, 0.2, 2.36, 'dressed_' + stone, seed + 5)
    for y in (0.86, 1.62, 2.34):
        m.box(trim, v(tx, y, tz), (t + 0.08, 0.05, t + 0.08))
    tf, ts = P.Face('+z', tx, tz, t, t), P.Face('+x', tx, tz, t, t)
    for y in (0.42, 1.12):
        _slit(m, stone, tf, -0.16, y)
        _slit(m, stone, tf, 0.16, y)
    for f in (tf, ts):
        _arched(m, stone, f, 0.0, 1.86, 0.16, 0.24)
    P.banner(m, tf, 0.0, 1.56, 0.28, 0.66)
    _corbels(m, stone, tx, tz, t + 0.1, t + 0.1, 2.46)
    m.box(trim, v(tx, 2.46, tz), (t + 0.18, 0.06, t + 0.18))
    _merlons(m, stone, tx, tz, t + 0.18, t + 0.18, 2.48)
    G.spire(m, (tx, 2.6, tz), 0.4, 1.6, 'slate', 8, flag=(0.4, 0.46, 0.26, 0.25, 0.6))
    for sx in (-1, 1):
        for sz in (-1, 1):
            G.pinnacle(m, (tx + sx * 0.45, 2.44, tz + sz * 0.45), 0.13, 0.3, 0.42, rough, trim)
    # gargoyles at the foot of its roof, and on the gable of the hall
    for x, z, turn in ((tx, tz + t / 2 + 0.10, 0), (tx + t / 2 + 0.10, tz, 90)):
        sculpt.beast(m, rough, (x, 2.60, z), turn, 0.55)
    sculpt.beast(m, rough, (cx + wx / 2 + 0.02, 2.86, cz), 90, 0.58)
    R.cart(m, (1.3, 0.02, 0.98), -1.2, 'sack', 1.1)
    R.barrel(m, (1.52, 0.02, 0.0), 0.085, 0.2)
    R.barrel(m, (1.62, 0.02, -0.2), 0.072, 0.17)
    R.crate(m, (1.5, 0.02, -0.46), 0.16)
    R.well(m, (-1.36, 0.02, 1.28))
    _rack(m, (-1.3, 0.02, 0.6))
    R.woodstack(m, (-0.55, 0.02, 1.1), 6, 3, PI / 2)
    for x, z in ((-0.2, 1.66), (1.55, 1.5)):
        P.flag(m, (x, 0.02, z), 1.0, 0.4, 0.24, 0.2, x)
        R.stones(m, (x, 0.02, z), 4, 0.07, 0.04, 9)
    return m


def _keep(stone):
    """Step 3: a square keep on a battered foot, a turret at each corner, a fore tower over the door, a low wing."""
    m = Model()
    seed = 740
    _yard(m, stone, seed)
    rough, trim, dressed = 'rough_' + stone, 'trim_' + stone, 'dressed_' + stone
    cx, cz, wx, wz = -0.3, -0.38, 1.82, 1.7
    top = 2.4
    # the foot slopes outward
    m.lathe(dressed, v(cx, 0, cz), [((wx / 2 + 0.16) * 1.414, 0.0), ((wx / 2) * 1.414, 0.42)], 4, False, PI / 4,
            (1.0, wz / wx))
    P.walls(m, cx, cz, wx, wz, 0.1, top, rough)
    for y in (0.44, 1.14, 1.86):
        m.box(trim, v(cx, y, cz), (wx + 0.07, 0.05, wz + 0.07))
    front, side = P.Face('+z', cx, cz, wx, wz), P.Face('+x', cx, cz, wx, wz)
    for u in (-0.4, 0.4):
        _slit(m, stone, front, u, 0.64, 0.26)
        _arched(m, stone, front, u, 1.24, 0.17, 0.36)
        _arched(m, stone, front, u, 1.96, 0.12, 0.2)
    for u in (-0.36, 0.1, 0.5):
        _slit(m, stone, side, u, 0.64, 0.26)
        _arched(m, stone, side, u, 1.24, 0.15, 0.36)
        _arched(m, stone, side, u, 1.96, 0.11, 0.2)
    _corbels(m, stone, cx, cz, wx + 0.1, wz + 0.1, top + 0.03)
    m.box(trim, v(cx, top + 0.03, cz), (wx + 0.18, 0.07, wz + 0.18))
    _merlons(m, stone, cx, cz, wx + 0.18, wz + 0.18, top + 0.05, step=0.22, high=0.16)
    # the inner roof, behind the parapet
    P.gable_roof(m, cx, cz, wx - 0.34, wz - 0.42, top + 0.16, 1.05, 'slate', 'x', 0.06, 0.04, seed + 2,
                 gable=rough, gable_frame=False, ridge='lead', barge=trim)
    P.walls(m, cx, cz, wx - 0.34, wz - 0.42, top, top + 0.17, rough)
    # a slender needle rides the ridge
    m.lathe(rough, v(cx, top + 0.9, cz), [(0.13, 0), (0.12, 0.42)], 8, False, PI / 8)
    G.spire(m, (cx, top + 1.3, cz), 0.13, 0.86, 'lead', 8, trim, top=0.16)
    for i, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        tall = 0.16 if (sx, sz) == (-1, -1) else 0.0
        _turret(m, stone, cx + sx * wx / 2, cz + sz * wz / 2, 0.24 + tall * 0.2, 0.0, 2.62 + tall, 1.32 + tall,
                0.4 if i != 3 else 0.3, i * 1.3)
    # gargoyles look down from the parapet
    for x, z, turn in ((cx - 0.42, cz + wz / 2 + 0.06, 0), (cx + 0.42, cz + wz / 2 + 0.06, 0), (cx + wx / 2 + 0.06, cz, 90), (cx - wx / 2 - 0.06, cz, 270), (cx, cz - wz / 2 - 0.06, 180)):
        sculpt.beast(m, rough, (x, top + 0.22, z), turn, 0.62)
    # the great banner down the front
    P.banner(m, front, 0.0, 2.3, 0.34, 1.02)
    # the fore tower with the door and its drawn gate
    fx, fz, fw, fd = cx, cz + wz / 2 + 0.24, 0.86, 0.48
    P.walls(m, fx, fz, fw, fd, 0.0, 1.02, rough)
    P.quoins(m, fx, fz, fw, fd, 0.08, 1.02, dressed, seed + 4)
    m.box(trim, v(fx, 1.04, fz), (fw + 0.1, 0.06, fd + 0.1))
    _merlons(m, stone, fx, fz, fw + 0.1, fd + 0.1, 1.05, ('+x', '+z', '-x'), 0.2, 0.13)
    gate = P.Face('+z', fx, fz, fw, fd)
    G.door(m, gate, 0.0, 0.38, 0.34, 'planks_dark', trim, y=0.06, orders=3, step=trim, iron=False)
    for s in (-1, 1):
        G.pinnacle(m, (fx + s * fw / 2, 1.05, fz + fd / 2), 0.13, 0.24, 0.42, rough, trim)
    for u in np.linspace(-0.15, 0.15, 6):
        m.box('iron', gate.p(u, 0.4, 0.03), (0.012, 0.3, 0.01), yaw=gate.yaw)
        m.lathe('iron', gate.p(u, 0.25, 0.03) - UP * 0.035, [(0.0, 0.0), (0.012, 0.035)], 4, False)
    for y in (0.36, 0.48):
        m.box('iron', gate.p(0.0, y, 0.033), (0.34, 0.012, 0.01), yaw=gate.yaw)
    P.shield(m, gate.p(0.0, 0.86, 0.03), gate.n, 0.1)
    for s in (-1, 1):
        P.banner(m, gate, s * 0.31, 0.86, 0.11, 0.42)
        # braziers at the door
        at = gate.p(s * 0.36, 0.0, 0.2)
        m.cylinder('iron', at, 0.016, 0.22, 6)
        m.lathe('iron', at + UP * 0.22, [(0.02, 0), (0.055, 0.06)], 8, False)
        for k in range(3):
            m.cone('flame' if k else 'fire', at + UP * 0.27 + v((k - 1) * 0.018, 0, 0), 0.022 - k * 0.003, 0.09 - k * 0.01, 6)
    # a low wing of the great hall to the right
    hx, hz, hw, hd = cx + wx / 2 + 0.42, cz + 0.14, 0.72, 1.14
    P.walls(m, hx, hz, hw, hd, 0.0, 0.9, rough)
    P.footing(m, hx, hz, hw, hd, 0.14, dressed, seed + 7)
    m.box(trim, v(hx, 0.9, hz), (hw + 0.06, 0.05, hd + 0.06))
    wing, end = P.Face('+x', hx, hz, hw, hd), P.Face('+z', hx, hz, hw, hd)
    for u in (-0.34, 0.02, 0.36):
        _arched(m, stone, wing, u, 0.34, 0.13, 0.24)
    _arched(m, stone, end, 0.04, 0.34, 0.14, 0.26)
    for u in (-0.53, -0.16, 0.2, 0.53):
        _buttress(m, stone, wing, u, 0.86, 0.13, 0.09)
    G.coped_gable(m, hx, hz, hw, hd, 0.92, 0.96, 'z', rough, trim, 0.06, 0.16, ends=(1,))
    G.rose(m, end, 0.0, 1.16, 0.13, trim)
    P.gable_roof(m, hx, hz, hw, hd, 0.92, 0.96, 'slate', 'z', 0.09, 0.05, seed + 8, gable=rough, gable_frame=False,
                 ridge='lead', barge=trim)
    R.barrel(m, (1.5, 0.02, 0.9), 0.085, 0.2)
    R.barrel(m, (1.34, 0.02, 1.02), 0.072, 0.17)
    R.crate(m, (1.6, 0.02, 0.66), 0.16)
    _rack(m, (0.86, 0.02, 1.06))
    R.well(m, (-1.4, 0.02, 1.34))
    for x, z in ((-0.9, 1.72), (0.3, 1.72), (1.7, 1.45)):
        P.flag(m, (x, 0.02, z), 1.0, 0.4, 0.24, 0.2, x)
        R.stones(m, (x, 0.02, z), 4, 0.07, 0.04, 9)
    return m


def castle(step, stone='lime'):
    """Step 1 the timber hall, 2 the stone hall, 3 the keep, in the land's stone."""
    return (_timber, _hall, _keep)[step - 1](stone)
