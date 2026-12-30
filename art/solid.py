"""Makes the buildings, walls, sites, ruins and rocks as shapes the game turns before the eye, from the same models the
sheet is drawn from.

    python3 solid.py WORK ASSETS [--only PREFIX]

Of each model only what can be seen from the game's height is kept, first what shows most; each corner knows how open the
sky over it is and how high the sun must stand to reach it. Life's `shader/shapes.blood` draws them."""
import ctypes
import json
import os
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

import fewer
import mats
import roster
import sculpt
import banners
import undergrowth
import woods

np.seterr(all='ignore')

HERE = os.path.dirname(os.path.abspath(__file__))
# Left out: grass and what is painted on the ground.
NOT = ('tuft', 'worn', 'ground_catch', 'reed', 'wheat', 'wheat_green', 'sprouts')
# Allowed for the farm alone: its grain is grown as shapes.
GRAIN = ('sprouts', 'wheat', 'wheat_green')
# Stuffs first used by the farm: they go after the others so that their numbers stay.
FRESH = ('furrow',) + GRAIN + ('berry', 'core_leaf', 'skin') + ('hexglass', 'hexfire', 'hexcore', 'blood') + ('rock_black', 'char', 'ember', 'ash', 'moor', 'scales')
KINDS = ('hall', 'house', 'farm', 'barracks', 'stable', 'camp', 'quarry', 'store', 'shrine', 'site', 'rubble', 'wall', 'tower', 'relic',
         'boulder', 'gold', 'stone', 'span', 'stair', 'smelter', 'smithy', 'orchard', 'piggery', 'bakery', 'granary', 'market', 'armoury',
         'sanctum', 'gloom', 'bloodpool', 'bloodstream', 'clutter', 'hearth', 'bench', 'stump', 'pit', 'fish', 'banner', 'gateleaf', 'portcullis')
# Of leaves: each is made four times, from near to far, and turned about as it stands, so that no side of it is the sunny one.
WOODS = ('tree', 'bush', 'berry', 'berry_picked', 'dead')
# The same of blades: thin, and every one of them meant.
BLADES = ('grass', 'bloom', 'heather', 'reeds', 'tuft', 'leaf')
# How many triangles, near and from far.
MOST = {'hall': (12000, 1100), 'house': (3000, 260), 'farm': (11000, 500), 'barracks': (5000, 420), 'stable': (5000, 420), 'camp': (2400, 220),
        'quarry': (3000, 240), 'store': (2800, 220), 'shrine': (3000, 260), 'site': (1400, 160), 'rubble': (400, 60), 'wall': (1350, 90),
        'tower': (2600, 220), 'relic': (700, 100), 'boulder': (430, 60), 'gold': (700, 90), 'stone': (500, 80), 'span': (1500, 140), 'stair': (620, 110),
        'smelter': (3000, 240), 'smithy': (3000, 240), 'orchard': (4500, 340), 'piggery': (3000, 240), 'bakery': (3000, 240),
        'granary': (3000, 240), 'market': (4500, 360), 'armoury': (3000, 240), 'sanctum': (5200, 420),
        'gloom': (1600, 220), 'bloodpool': (700, 120), 'bloodstream': (260, 60), 'clutter': (520, 90), 'hearth': (2600, 260), 'bench': (420, 60), 'stump': (260, 60), 'pit': (900, 160), 'fish': (180, 60), 'banner': (900, 170),
        'gateleaf': (500, 60), 'portcullis': (500, 60)}
# What lies low and has no large faces: how far its corners may move, in tiles, and the pixels a part of it must show, for the
# shape between near and far and for the one from afar.
LOW = {'hearth': ((0.018, 20), (0.036, 50)), 'bench': ((0.012, 12), (0.030, 30)), 'stump': ((0.010, 12), (0.030, 40)),
       'pit': ((0.014, 12), (0.040, 60)), 'fish': ((0.004, 1), (0.010, 1)), 'banner': ((0.005, 1), (0.011, 1)),
       'bloodpool': ((0.004, 4), (0.010, 8)), 'bloodstream': ((0.004, 4), (0.010, 8))}
# How deep what stands on the ground goes into it, in tiles, so that slopes show no gap; and what is so low that its foot would show.
DEEP, SHALLOW = -0.30, -0.035
# How far its corners may move from near, where that is not as for all.
STAYS = {'banner': (0.003, 1)}
# What is sewn on the town's cloth: it waves with that and has colours of its own.
SEWN = {'sewn': 'plaster_white', 'edge': 'char', 'hem': 'gilt'}
# The gloom shapes, each to its own room: gibbet oak, stocks, shrine, charnel wall, cairn, lantern post, headstones,
# charm tree, plague mound, barricade, chapel end, bone heap.
# A piece of wall that is open for stairs has as many as any other.
GLOOM = {'stair.4': (1350, 90),
         'gloom.0': (900, 130), 'gloom.1': (320, 70), 'gloom.2': (720, 120), 'gloom.3': (1600, 210), 'gloom.4': (900, 110),
         'gloom.5': (400, 60), 'gloom.6': (420, 80), 'gloom.7': (1000, 130), 'gloom.8': (760, 100), 'gloom.9': (780, 110),
         'gloom.10': (1600, 230), 'gloom.11': (1450, 190),
         # the sculptures: saint, gargoyle, hand, ruin, basin
         'gloom.12': (3900, 0), 'gloom.13': (2600, 0), 'gloom.14': (3100, 0), 'gloom.15': (6000, 0), 'gloom.16': (3200, 0)}
SIDE = 256          # of a texture, in pixels
ROUND = 32          # from how many sides it is looked at
FINE = 72.0         # pixels to a tile then
# Toward the sun over the ground, as life's shader/light.blood has it.
SUN = np.array([-0.28, 0.96]) / 1.0
STEPS = [0.06, 0.15, 0.25, 0.36, 0.5, 0.65, 0.85, 1.1, 1.4, 1.8, 2.3]
METAL = {'blood', 'glass', 'gilt', 'steel', 'iron', 'gold', 'lead'}
# Smoke has blackened what is built, to this much of the light it threw back when it was new.
SOOT = {'dressed': 0.62, 'rough': 0.62, 'trim': 0.58, 'ashlar': 0.66, 'limestone': 0.60, 'fieldstone': 0.70, 'rock_pale': 0.62, 'plaster': 0.62,
        'plaster_white': 0.50, 'plaster_ochre': 0.66, 'plaster_rose': 0.62, 'daub': 0.70, 'tiles': 0.62, 'tiles_dark': 0.70, 'thatch': 0.62,
        'thatch_old': 0.72, 'hay': 0.62, 'rock': 0.74, 'linen': 0.60, 'cobble': 0.85, 'endgrain': 0.30}
SHARP = {'window', 'lit', 'fire', 'flame', 'void', 'glass', 'hexglass', 'hexfire', 'hexcore', 'ember'}


def library():
    so = os.path.join(tempfile.gettempdir(), 'realm_look_%d.so' % os.getuid())
    src = os.path.join(HERE, 'look.c')
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src):
        subprocess.run(['cc', '-O3', '-ffast-math', '-shared', '-fPIC', '-o', so + '.new', src], check=True)
        os.replace(so + '.new', so)
    return ctypes.CDLL(so)


LIB = None


def seen(pos, tri, toward, fine):
    """The picture of it by an eye that way: how deep, which triangle, and where each corner is in it."""
    global LIB
    LIB = LIB or library()
    f = toward / np.linalg.norm(toward)
    right = np.cross([0, 1, 0], f)
    right = np.array([1.0, 0, 0]) if np.linalg.norm(right) < 1e-6 else right / np.linalg.norm(right)
    up = np.cross(f, right)
    at = np.stack([pos @ right, -(pos @ up), -(pos @ f)], 1)
    low = at[:, :2].min(0)
    at[:, :2] = (at[:, :2] - low) * fine + 2.0
    w, h = [int(x) + 4 for x in np.ceil(at[:, :2].max(0))]
    p = at.astype(np.float32)
    deep, who = np.empty((h, w), np.float32), np.empty((h, w), np.int32)
    t = tri.astype(np.uint32)
    LIB.draw(p.ctypes.data_as(ctypes.c_void_p), t.ctypes.data_as(ctypes.c_void_p), len(t), w, h,
             deep.ctypes.data_as(ctypes.c_void_p), who.ctypes.data_as(ctypes.c_void_p))
    return deep, who, at


def together(pos, tri):
    """Which piece of the whole each triangle belongs to: those that touch are one."""
    key = np.round(pos * 2000).astype(np.int64)
    _, at = np.unique(key, axis=0, return_inverse=True)
    at = at.reshape(-1)
    root = np.arange(at.max() + 1)

    def find(a):
        while root[a] != a:
            root[a] = root[root[a]]
            a = root[a]
        return a
    for a, b, c in at[tri]:
        a, b, c = find(a), find(b), find(c)
        root[b] = a
        root[find(c)] = a
    names = np.array([find(a) for a in at[tri][:, 0]])
    return np.unique(names, return_inverse=True)[1].reshape(-1)


def pebble(pts, rows=5):
    """A stone in few triangles about the points of one in many."""
    lo, hi = pts.min(0), pts.max(0)
    mid, half = (lo + hi) / 2, (hi - lo) / 2
    a = np.arange(rows) * 2 * np.pi / rows + mid[0] * 7
    base = np.stack([mid[0] + np.cos(a) * half[0], np.full(rows, max(lo[1], 0.0) if hi[1] > 0 else lo[1]), mid[2] + np.sin(a) * half[2]], 1)
    top = np.stack([mid[0] + np.cos(a + 0.4) * half[0] * 0.62, np.full(rows, lo[1] + (hi[1] - lo[1]) * 0.8), mid[2] + np.sin(a + 0.4) * half[2] * 0.62], 1)
    crown = np.array([[mid[0], hi[1], mid[2]]])
    p = np.concatenate([base, top, crown])
    t = []
    for i in range(rows):
        j = (i + 1) % rows
        t += [(i, rows + i, j), (j, rows + i, rows + j), (rows + i, 2 * rows, rows + j)]
    n = (p - (mid - np.array([0, half[1] * 0.3, 0]))) / np.maximum(half, 1e-3)
    n[np.linalg.norm(n, axis=1) < 1e-6] = (0, 1, 0)
    n /= np.linalg.norm(n, axis=1)[:, None]
    uv = np.stack([p[:, 0] + p[:, 1] * 0.5, p[:, 2] + p[:, 1] * 0.5], 1)
    return p, n, uv, np.array(t)


# Old houses, that have sunk and grown: how far one leans at its ridge, and how much higher it is there, in tiles.
CROOKED = {'house': (0.17, 0.30), 'bakery': (0.12, 0.14), 'smithy': (0.09, 0.12), 'armoury': (0.07, 0.10), 'granary': (0.10, 0.10), 'store': (0.10, 0.08)}


def crooked(thing_name, pos):
    """Where the corners of an old house are: it leans, each its own way, twists a little and is drawn out upward."""
    kind, *rest = thing_name.split('.')
    if kind not in CROOKED:
        return pos
    lean, taller = CROOKED[kind]
    way = sum(int(x) * k for x, k in zip(rest, (2.3, 1.7))) + len(kind)
    up = np.clip(pos[:, 1] / 1.5, 0, 1.3)
    bent = lean * up ** 2.2
    turn = 0.07 * np.sin(way * 3.1) * up
    x = pos[:, 0] * np.cos(turn) + pos[:, 2] * np.sin(turn) + bent * np.cos(way)
    z = pos[:, 2] * np.cos(turn) - pos[:, 0] * np.sin(turn) + bent * np.sin(way)
    return np.stack([x, pos[:, 1] + taller * up ** 2, z], 1)


def left_out(thing_name, name):
    """Grass and what is painted on the ground, but grain in a farm's shapes."""
    return name in NOT and not (thing_name.startswith('farm') and name in GRAIN)


def gather(thing, make=None):
    pos, nrm, uv, mat, tri, tag = [], [], [], [], [], []
    count = 0
    model = (make or thing.make)()
    for name, v, t in model.meshes():
        if left_out(thing.name, name):
            continue
        v = np.nan_to_num(v.astype(np.float64))
        dense = mats.MATERIALS[SEWN.get(name, name)]['dense']
        p, n, w = v[:, :3], v[:, 3:6], v[:, 6:8] * dense
        marks = np.concatenate(model.tags[name]) if name in model.tags else np.zeros(len(p), np.uint8)
        part = together(p, t)
        keep = []
        for k in range(part.max() + 1):
            mine = t[part == k]
            if len(mine) < 24 or getattr(model, 'whole', False) or thing.name.split('.')[0] in WOODS:
                keep.append(mine)
                continue
            used = np.unique(mine)
            size = p[used].max(0) - p[used].min(0)
            if max(size) > 0.30 or name in SHARP or max(size) > 3.5 * max(size[0], size[2], 1e-3) or name in ('hide', 'hide_dark', 'leather'):
                keep.append(mine)
                continue
            if max(size) < 0.035:
                continue
            a, b, c, d = pebble(p[used])
            pos.append(a); nrm.append(b); uv.append(c * dense); mat += [name] * len(a); tag.append(np.zeros(len(a), np.uint8)); tri.append(d + count); count += len(a)
        if keep:
            t = np.concatenate(keep)
            used, back = np.unique(t, return_inverse=True)
            pos.append(p[used]); nrm.append(n[used]); uv.append(w[used]); mat += [name] * len(used); tag.append(marks[used])
            tri.append(back.reshape(-1, 3) + count); count += len(used)
    return crooked(thing.name, np.concatenate(pos)), np.concatenate(nrm), np.concatenate(uv), np.array(mat), np.concatenate(tri), np.concatenate(tag)


def shown(pos, tri):
    """The most pixels each triangle fills from any side."""
    most = np.zeros(len(tri), np.int64)
    for k in range(ROUND):
        a = 2 * np.pi * (k + 0.37) / ROUND
        _, who, _ = seen(pos, tri, np.array([np.cos(a) * 0.8660254, 0.5, np.sin(a) * 0.8660254]), FINE)
        most = np.maximum(most, np.bincount(who[who >= 0], minlength=len(tri)))
    return most


def drawn_in(pos, tri):
    """Each corner a little way into its own face: right in the corner it would lie in the shadow of what it touches, and
    that shadow would run over the whole face."""
    heart = pos[tri].mean(1)
    total, many = np.zeros_like(pos), np.zeros(len(pos))
    for k in range(3):
        np.add.at(total, tri[:, k], heart)
        np.add.at(many, tri[:, k], 1)
    way = total / np.maximum(many, 1)[:, None] - pos
    way[many == 0] = 0
    long = np.linalg.norm(way, axis=1)
    return pos + way * (np.minimum(0.035, long * 0.3) / np.maximum(long, 1e-9))[:, None]


def sunk(pos, uv, tri, deep):
    """The places in the texture of corners that go down into the ground to `deep`: the stone goes on down with them as large
    as it is, where it was drawn long over the foot of every wall."""
    e1, e2 = pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]]
    a, b = uv[tri[:, 1]] - uv[tri[:, 0]], uv[tri[:, 2]] - uv[tri[:, 0]]
    aa, ab, bb = (e1 * e1).sum(1), (e1 * e2).sum(1), (e2 * e2).sum(1)
    det = aa * bb - ab * ab
    good = det > 1e-10
    det = np.where(good, det, 1.0)
    total, many = np.zeros_like(uv), np.zeros(len(pos))
    for k in range(3):
        fall = np.where(pos[tri[:, k], 1] < 0.012, deep - pos[tri[:, k], 1], 0.0)
        # As far along the face as the way down is long.
        up1, up2 = e1[:, 1], e2[:, 1]
        s, t = (bb * up1 - ab * up2) / det, (aa * up2 - ab * up1) / det
        along = s[:, None] * e1 + t[:, None] * e2
        long = np.linalg.norm(along, axis=1)
        steep = good & (long > 0.3)
        step = (fall / np.maximum(long, 0.3))[:, None] * (s[:, None] * a + t[:, None] * b)
        np.add.at(total, tri[steep, k], step[steep])
        np.add.at(many, tri[steep, k], 1)
    return uv + total / np.maximum(many, 1)[:, None]


def lit(pos, nrm, tri, whole):
    """How open the sky is over each corner, 0 to 1, and as how steep a tangent the sun must stand to reach it."""
    wpos, wtri = whole
    at = (drawn_in(pos, tri) if len(tri) else pos) + nrm * 0.02
    both = np.concatenate([wpos, at])
    got, all_ = np.zeros(len(pos)), np.zeros(len(pos))
    g = (1 + 5 ** 0.5) / 2
    for k in range(44):
        y = (k + 0.5) / 44
        a = 2 * np.pi * k / g
        d = np.array([np.cos(a) * np.sqrt(1 - y * y), y, np.sin(a) * np.sqrt(1 - y * y)])
        deep, _, p = seen(both, wtri, d, 30.0)
        q = p[len(wpos):]
        x, z = q[:, 0].astype(int), q[:, 1].astype(int)
        free = deep[z, x] > q[:, 2] - 0.05
        face = np.maximum(nrm @ d, 0.0) + 0.12
        got += free * face
        all_ += face
    ends = np.full(len(pos), 2.5)
    shut = np.zeros(len(pos), bool)
    # From on high down: until something first stands in its way.
    for s in STEPS[::-1]:
        d = np.array([SUN[0], s, SUN[1]])
        deep, _, p = seen(both, wtri, d, 54.0)
        q = p[len(wpos):]
        x, z = q[:, 0].astype(int), q[:, 1].astype(int)
        # A little of all about it, so that edges of shadows are soft.
        free = sum((deep[np.clip(z + j, 0, deep.shape[0] - 1), np.clip(x + i, 0, deep.shape[1] - 1)] > q[:, 2] - 0.04).astype(int) for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        shut |= free < 3
        ends = np.where(shut, ends, s)
    ends = np.where(ends <= STEPS[0], 0.0, ends)
    return got / all_, ends


def split(pos, nrm, uv, mat, part, tri, whole, room, tag=None):
    """Cuts large faces in two where light changes along them more than their corners tell."""
    if tag is None:
        tag = np.zeros(len(pos), np.uint8)
    for _ in range(8):
        sky, sun = lit(pos, nrm, tri, whole)
        a = np.concatenate([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])
        long = np.linalg.norm(pos[a[:, 0]] - pos[a[:, 1]], axis=1).reshape(3, -1)
        side = long.argmax(0)
        length = long.max(0)
        n = len(tri)
        e = a.reshape(3, n, 2)[side, np.arange(n)]
        mid = (pos[e[:, 0]] + pos[e[:, 1]]) / 2
        mn = nrm[e[:, 0]] + nrm[e[:, 1]]
        mn /= np.maximum(np.linalg.norm(mn, axis=1), 1e-9)[:, None]
        third = pos[tri[np.arange(n), (side + 2) % 3]]
        msky, msun = lit(mid + (third - mid) * np.minimum(0.1, 0.03 / np.maximum(np.linalg.norm(third - mid, axis=1), 1e-9))[:, None], mn, tri[:0], whole)
        off = np.abs(msky - (sky[e[:, 0]] + sky[e[:, 1]]) / 2) + 0.35 * np.minimum(np.abs(msun - (sun[e[:, 0]] + sun[e[:, 1]]) / 2), 1.0)
        want = np.where((length > 0.15) & (off * length > 0.03), off * length, 0)
        spare = room - n
        if spare <= 0 or not (want > 0).any():
            break
        pick = np.argsort(-want)[:spare]
        pick = pick[want[pick] > 0]
        other = tri[pick, (side[pick] + 2) % 3]
        x, y = e[pick, 0], e[pick, 1]
        m = len(pos) + np.arange(len(pick))
        pos, nrm = np.concatenate([pos, mid[pick]]), np.concatenate([nrm, mn[pick]])
        uv = np.concatenate([uv, (uv[x] + uv[y]) / 2])
        mat, part, tag = np.concatenate([mat, mat[x]]), np.concatenate([part, part[x]]), np.concatenate([tag, tag[x]])
        tri = tri.copy()
        tri[pick] = np.stack([x, m, other], 1)
        tri = np.concatenate([tri, np.stack([m, y, other], 1)])
    return pos, nrm, uv, mat, part, tri, tag


def packed(pos, nrm, uv, mat, part, tri, sky, sun, names, tag=None, blades=False):
    """Corners and triangles as the shader takes them. `blades` bend in the wind far more than the leaves of a tree."""
    # Whole copies of the texture are left out, face by face of what holds together.
    out = np.zeros(len(pos), np.dtype([('p', '<i2', 4), ('n', 'i1', 4), ('uv', '<i2', 2), ('b', 'u1', 4)]))
    out['p'][:, :3] = np.clip(np.round(pos * 4096), -32767, 32767)
    out['p'][:, 3] = part
    n = nrm / np.maximum(np.linalg.norm(nrm, axis=1), 1e-9)[:, None]
    out['n'][:, :3] = np.round(n * 127)
    out['n'][:, 3] = np.round(np.clip(sky, 0, 1) * 127)
    out['uv'] = np.clip(np.round(uv * 2048), -32767, 32767)
    out['b'][:, 0] = [names.index(SEWN.get(m, m)) for m in mat]
    crop = {'wheat': 32, 'wheat_green': 64, 'sprouts': 128}
    flag = {m: (1 if m == 'window' else 2 if m == 'own' else 4 if m in ('fire', 'flame', 'lit', 'hexglass', 'hexfire', 'hexcore', 'ember') else 8 if m in METAL else 0) | crop.get(m, 0) for m in names}
    out['b'][:, 2] = [10 if m in SEWN else flag[m] for m in mat]
    out['b'][:, 1] = np.round(np.clip(sun / 2.5, 0, 1) * 255)
    # A stalk's random number stays in the last byte; 16 marks a real grain corner (not the dark row inside).
    out['b'][:, 3] = np.zeros(len(pos), np.uint8) if tag is None else np.asarray(tag, np.uint8)
    if tag is not None:
        out['b'][:, 2] |= np.where(tag > 0, 24 if blades else 16, 0).astype(np.uint8)
    same, first, back = np.unique(out, return_index=True, return_inverse=True)
    t = back.reshape(-1)[tri]
    t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 2] != t[:, 0])]
    # In the order they are first used.
    flat = t.reshape(-1)
    _, at = np.unique(flat, return_index=True)
    order = flat[np.sort(at)]
    new = np.empty(len(same), np.int64)
    new[order] = np.arange(len(order))
    assert len(order) < 65536
    return same[order].tobytes(), new[t].astype('<u2').tobytes(), len(order), len(t)


def turned_right(pos, nrm, tri):
    """A triangle's corners go round anticlockwise before whoever sees its face."""
    face = np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]])
    wrong = (face * (nrm[tri[:, 0]] + nrm[tri[:, 1]] + nrm[tri[:, 2]])).sum(1) < 0
    tri[wrong] = tri[wrong][:, ::-1]


def grown(thing_name, names):
    """One of leaves, at each of its levels. How high the sun must stand is not said: it may be turned any way."""
    out = []
    for level in range(len(woods.LEVELS)):
        pos, nrm, uv, mat, tri, tag = gather(THINGS[thing_name], lambda: WOOD[thing_name](level))
        turned_right(pos, nrm, tri)
        if level < 2 and thing_name.split('.')[0] not in BLADES:
            tri = tri[shown(pos, tri) >= (2, 8)[level]]
            used, back = np.unique(tri, return_inverse=True)
            pos, nrm, uv, mat, tag, tri = pos[used], nrm[used], uv[used], mat[used], tag[used], back.reshape(-1, 3)
        if level == 0:
            lo, hi = pos.min(0), pos.max(0)
        sky, _ = lit(pos, nrm, tri, (pos, tri))
        uv = uv - np.floor(uv.min(0))
        out.append(packed(pos, nrm, uv, mat, np.zeros(len(pos), np.int64), tri, sky, np.zeros(len(pos)), names, tag, thing_name.split('.')[0] in BLADES))
    return thing_name, out, out[0][3], hi[1], max(abs(lo[0]), hi[0], abs(lo[2]), hi[2])


def far_too(name):
    """Whether it was made for far off as well."""
    return name.startswith('gloom.') and int(name[6:]) >= 12


def coarse(thing, names, whole):
    """A sculpture as it is far off, in the light that falls on the whole of it."""
    pos, nrm, uv, mat, tri, tag = gather(thing, lambda: thing.make(1))
    turned_right(pos, nrm, tri)
    sky, sun = lit(pos, nrm, tri, whole)
    pos[:, 1] = np.where(pos[:, 1] < 0.012, DEEP, pos[:, 1])
    return packed(pos, nrm, uv - np.floor(uv.min(0)), mat, np.zeros(len(pos), np.int64), tri, sky, sun, names, tag)


def one(job):
    thing_name, names = job
    if thing_name in WOOD:
        return grown(thing_name, names)
    thing = THINGS[thing_name]
    kind = thing_name.split('.')[0]
    pos, nrm, uv, mat, tri, tag = gather(thing)
    turned_right(pos, nrm, tri)
    whole = (pos, tri)
    piece = together(pos, tri)
    # Its number tells how high it lies, and one of 128 that it is.
    part = np.zeros(len(pos), np.int64)
    top = max(pos[:, 1].max(), 0.1)
    for k in range(piece.max() + 1):
        used = np.unique(tri[piece == k])
        part[used] = int(np.clip(pos[used, 1].min() / top, 0, 1) * 255) * 128 + (k * 53 + 11) % 128
    most = shown(pos, tri)
    sculpted = far_too(thing_name)
    out = []
    near, far = GLOOM.get(thing_name, MOST[kind])
    if kind == 'hall' and thing_name == 'hall.1':
        near = 7000
    for level, room in enumerate((near, far)):
        least = 3 if level == 0 else 14
        pick = np.nonzero(most >= least)[0]
        # Every near triangle of a farm is kept: the stalks' thin halves are sub-pixel at the fine scale but real.
        if (kind in ('farm', 'banner') or sculpted) and level == 0:
            pick = np.arange(len(tri))
        pick = pick if sculpted else pick[np.argsort(-most[pick])][:int(room * (0.86 if level == 0 else 1.0))]
        t = tri[np.sort(pick)]
        used, back = np.unique(t, return_inverse=True)
        if sculpted and level == 1:
            out.append(coarse(thing, names, whole))
            continue
        a = (pos[used].copy(), nrm[used], uv[used].copy(), mat[used], part[used], back.reshape(-1, 3))
        if level == 0:
            cut = min(room, len(pick) + 900) if kind == 'farm' else room
            p, n, w, m, q, t, tg = split(*a, whole, cut, tag=tag[used])
        else:
            p, n, w, m, q, t, tg = a + (tag[used],)
        sky, sun = lit(p, n, t, whole)
        # What stands on the ground goes a little into it: slopes show no gap.
        deep = SHALLOW if kind in LOW and kind != 'banner' else DEEP
        w = sunk(p, w, t, deep)
        p[:, 1] = np.where(p[:, 1] < 0.012, deep, p[:, 1])
        # Texture places are counted from near nothing for each face.
        for k in np.unique(q):
            at = q == k
            w[at] -= np.floor(w[at].min(0))
        made = packed(p, n, w, m, q, t, sky, sun, names, tg)
        out.append(fewer.built(thing_name, *made[:2], *STAYS.get(kind, ())) if level == 0 else made)
    if kind in LOW:
        # All its faces are small: from afar it is the near one with its corners drawn together, not the few largest faces.
        out = [out[0], fewer.built(thing_name, *out[0][:2], *LOW[kind][0]), fewer.built(thing_name, *out[0][:2], *LOW[kind][1])]
    elif middle := fewer.between(thing_name, *out[0][:2]):
        out.insert(1, middle)
    lo, hi = pos.min(0), pos.max(0)
    return thing_name, out, len(tri), hi[1], max(abs(lo[0]), hi[0], abs(lo[2]), hi[2])


def stuffs(name):
    return {SEWN.get(m, m) for m, _, _ in THINGS[name].make().meshes() if not left_out(name, m)}


def picture(names, folder):
    """Every texture, its colour as the shader takes it and how high it is in its alpha, in one picture."""
    across = 8
    down = (len(names) + across - 1) // across
    art = np.zeros((down * SIDE, across * SIDE, 4), np.uint8)
    lib = mats.Library(mats.CHOSEN, folder)
    for i, name in enumerate(names):
        spec = mats.MATERIALS[name]
        rgb = np.ones((SIDE, SIDE, 3)) * 255.0
        high = np.full((SIDE, SIDE), 128.0)
        if spec['tex']:
            m = lib.material(name)
            rgb = np.asarray(Image.open(m['albedo']).convert('RGB').resize((SIDE, SIDE), Image.LANCZOS), np.float64)
            fn, args = spec['tex']
            h = np.asarray(fn(**args)[1], np.float64)
            lo, hi = np.percentile(h, 1), np.percentile(h, 99)
            h = np.clip((h - lo) / max(hi - lo, 1e-6), 0, 1)
            h = np.asarray(Image.fromarray((h * 255).astype(np.uint8)).resize((SIDE, SIDE), Image.LANCZOS), np.float64)
            high = 128 + (h - 128) * min(spec['bump'] / 1.4, 1.0)
        lin = lambda c: (np.asarray(c, np.float64) / 255) ** 2.2
        own = lin(rgb) * lin(np.array(spec['tint'])) * SOOT.get(re.sub('_(lime|sand)$', '', name), 1.0)
        y, x = divmod(i, across)
        cell = art[y * SIDE:(y + 1) * SIDE, x * SIDE:(x + 1) * SIDE]
        cell[..., :3] = np.round(255 * np.clip(own, 0, 1) ** (1 / 2.2))
        cell[..., 3] = np.clip(high, 1, 255)
    return Image.fromarray(art), across, down


THINGS = {t.name: t for t in roster.buildings(solid=True) + roster.wild() + roster.gloom() + roster.clutter() + roster.camp_fire() if t.name.split('.')[0] in KINDS}
WOOD = {'tree.%d' % i: lambda level, i=i: roster._grown(woods.tree(i, level)) for i in range(10)}
WOOD.update({'bush.%d' % i: lambda level, i=i: woods.bush(i + 3, 0.17, level) for i in range(3)})
WOOD.update({'berry.%d' % i: lambda level, i=i: woods.bush(i + 7, 0.24, level, True) for i in range(2)})
WOOD.update({'berry_picked.%d' % i: lambda level, i=i: woods.bush(i + 7, 0.24, level) for i in range(2)})
WOOD.update({'dead.%d' % i: lambda level, i=i: roster._grown(sculpt.dead(i, level)) for i in range(sculpt.DEAD)})
WOOD.update({'%s.%d' % (kind, i): lambda level, i=i, make=make: make(i, level)
             for kind, many, make in (('grass', 5, undergrowth.grass), ('bloom', 3, undergrowth.bloom), ('heather', 2, undergrowth.heather), ('tuft', 3, undergrowth.tuft))
             for i in range(many)})
WOOD.update({'reeds': undergrowth.reeds, 'leaf': undergrowth.leaf})
for name, make in WOOD.items():
    THINGS[name] = roster.Thing(name, lambda make=make: make(0), (1.3, 2.8, 3.0, 0.85))
# What the sheet has as a picture is another model here.
for kind, many, make in (('stump', 3, undergrowth.stump), ('pit', 2, undergrowth.pit), ('fish', 4, undergrowth.fish), ('banner', 3, banners.banner)):
    for i in range(many):
        THINGS['%s.%d' % (kind, i)] = roster.Thing('%s.%d' % (kind, i), lambda i=i, make=make: make(i), (1.0, 1.0, 1.0, 1.0))
# The same shape as another, in another stone.
SAME = {'hall_sand.%d' % a: 'hall.%d' % a for a in roster.AGES}

def main():
    work, assets = sys.argv[1:3]
    only = tuple(sys.argv[4].split(',')) if len(sys.argv) > 4 and sys.argv[3] == '--only' else ''
    os.makedirs(work, exist_ok=True)
    library()
    things = [n for n in THINGS if n.startswith(only)]
    # Materials by their first use, and those of the red stone in the places of the pale one's.
    known = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sheet.json')
    was = json.load(open(known))['names'] if os.path.exists(known) else []
    base = [m for m in was if not m.endswith('_sand')] if only else []
    if base:
        # A new stuff goes after those the other shapes know by their numbers.
        base += [m for m in FRESH if m not in base]
    else:
        with ProcessPoolExecutor(6) as pool:
            found = sorted(set().union(*pool.map(stuffs, THINGS)))
        # What the farm first brings goes after the stuffs the other shapes had, so their numbers stay.
        fresh = [m for m in FRESH if m in found]
        old = [m for m in found if m not in fresh]
        sand = [m for m in old if m.endswith('_lime')]
        base = sand + [m for m in old if m not in sand] + fresh
    sand = [m for m in base if m.endswith('_lime')]
    # The pale stone first and the red last, as the shader finds them.
    names = base + [m[:-5] + '_sand' for m in sand]
    done = {}
    with ProcessPoolExecutor(4) as pool:
        for name, levels, before, high, wide in pool.map(one, [(n, names) for n in things]):
            done[name] = (levels, high, wide)
            print(name, before, '->', *['%d/%d' % (l[3], l[2]) for l in levels], flush=True)
    folder = os.path.join(assets, 'solids')
    os.makedirs(folder, exist_ok=True)
    total = 0
    for name, (levels, _, _) in done.items():
        for level, (corners, tris, _, _) in enumerate(levels):
            for end, data in (('v', corners), ('i', tris)):
                with open(os.path.join(folder, '%s.%d.%s' % (name, level, end)), 'wb') as f:
                    f.write(data)
                total += len(data)
    # The pictures of the stuffs are painted only when all is, when there is a stuff more, or when they are asked for.
    if not only or names != was or '--stuffs' in sys.argv:
        art, across, down = picture(names, os.path.join(work, 'textures'))
        art.save(os.path.join(assets, 'solids.webp'), quality=84, alpha_quality=70, method=6, exact=True)
        with open(known, 'w') as f:
            json.dump({'names': names, 'across': across, 'down': down}, f)
    print(len(base), 'stuffs (`STUFFS` in show/pieces/solids.blood),', len(done), 'shapes,', total, 'bytes,', os.path.getsize(os.path.join(assets, 'solids.webp')), 'of pictures;', names)


if __name__ == '__main__':
    main()
