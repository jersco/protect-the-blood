"""Makes the people of the towns, their soldiers, their horses and carts as shapes that `scene/folk.wgsl` dresses and moves.

    python3 folk.py ASSETS [PICTURE]

A person is one high: x is ahead, y up, z to their right. All that anybody may wear or carry is in the shape at once, in
pieces, and a person's record says which of the pieces they have on (`scene/folk.blood` chooses). Every corner knows the
two bones it hangs on; they stand at rest here with arms and legs straight down, and the shader bends them."""
import os
import sys

import numpy as np

from life import V, fine, normals, rgb, step

ONE = 16384.0
# The bones, as folk.wgsl numbers them.
HIPS, CHEST, HEAD, RTHIGH, LTHIGH, RSHIN, LSHIN, RFOOT, LFOOT, RARM, LARM, RFORE, LFORE, TOOL, SHIELD, BOW, SKIRT, CLOAK, STRING = range(19)
HBODY, HNECK, HTAIL, HLEG, WHEEL = 20, 21, 22, 23, 32
# What dyes a corner: its own colour, or one that the shader finds for this person.
RAW, MAIN, OTHER, HAIR, SKIN, HOSE, HIDE, STEEL, TOWN, MARE, MANE = range(11)
# What it is made of.
FLESH, CLOTH, LEATHER, METAL, MAIL, WOOD, STRANDS, STRAW, QUILT, FUR = range(10)
# Where the bones begin at rest.
HIP, KNEE, ANKLE = V([0, .490, .042]), V([0, .2625, .042]), V([0, .035, .042])
SHOULDER, ELBOW, HAND = V([0, .782, .106]), V([0, .627, .106]), V([0, .462, .106])
NECK = V([0, .845, 0])
ALWAYS = 31


class Folk:
    def __init__(self, fine_):
        self.near = fine_
        self.rows, self.t, self.n = [], [], 0

    def add(self, p, t, piece, bone, dye, stuff, tone=1.0, bone2=None, w=0.0, flow=0.0, out=None):
        """`bone2` takes the share `w` of a corner. `out` is a point or a line of points that the faces look away from."""
        p = np.asarray(p, float)
        t = np.asarray(t, int)
        k = len(p)
        if out is not None:
            f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
            m = p[t].mean(1)
            o = np.asarray(out, float)
            o = o[t].mean(1) if o.ndim == 2 else o
            if np.sum(np.einsum('ij,ij->i', f, m - o)) < 0:
                t = t[:, ::-1]
        tone = np.asarray(tone, float)
        c = np.broadcast_to(tone[:, None] if tone.ndim == 1 and len(tone) == k and k != 3 else tone, (k, 3)) * 1.0
        n = normals(p, t)
        self.rows.append((p, n, c, np.broadcast_to(bone, k), np.broadcast_to(bone if bone2 is None else bone2, k), np.broadcast_to(w, k) * 1.0, piece, np.broadcast_to(dye, k), stuff, np.broadcast_to(flow, k) * 1.0))
        self.t.append(t + self.n)
        self.n += k

    def tube(self, rings, sides, piece, bone, dye, stuff, tone=1.0, shut=(True, True), dense=2, bend=None, wave=None, flow=0.0, thin=False, front=(1.0, 0, 0)):
        """Rings (x, y, z, half its depth, half its width) along a line. `bend(p)` gives the second bone and its share."""
        path = V(rings, float)
        path = fine(path, dense if self.near else 1)
        if not self.near and len(path) > 5:
            path = path[np.unique(np.round(np.linspace(0, len(path) - 1, 5)).astype(int))]
        sides = sides if self.near else max(5, sides // 2)
        c = path[:, :3]
        d = np.gradient(c, axis=0)
        d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]
        a = 2 * np.pi * (np.arange(sides) + .5) / sides
        pts, mid, s = [], [], []
        m = len(c)
        for i in range(m):
            u = V(front) - d[i] * np.dot(V(front), d[i])
            if np.linalg.norm(u) < .25:
                u = V([0, 1.0, 0]) - d[i] * d[i][1]
            u /= np.linalg.norm(u)
            v = np.cross(d[i], u)
            k = 1.0 if wave is None else wave(a, i / (m - 1))
            pts.append(c[i] + (np.cos(a) * k * path[i, 3])[:, None] * u + (np.sin(a) * k * path[i, 4])[:, None] * v)
            mid.append(np.repeat(c[i:i + 1], sides, 0))
            s.append(np.full(sides, i / (m - 1)))
        t = []
        for i in range(m - 1):
            for j in range(sides):
                e = (j + 1) % sides
                t += [(i * sides + j, i * sides + e, (i + 1) * sides + j), (i * sides + e, (i + 1) * sides + e, (i + 1) * sides + j)]
        n = m * sides
        for end, i, sign in ((shut[0], 0, -1), (shut[1], m - 1, 1)):
            if not end:
                continue
            pts.append((c[i] + d[i] * sign * min(path[i, 3], path[i, 4]) * .5)[None])
            mid.append(c[i:i + 1])
            s.append([i / (m - 1)])
            for j in range(sides):
                e = (j + 1) % sides
                t.append((n, i * sides + e, i * sides + j) if sign < 0 else (n, i * sides + j, i * sides + e))
            n += 1
        p, mid, s = np.concatenate(pts), np.concatenate(mid), np.concatenate(s)
        b2, w = (None, 0.0) if bend is None else bend(p)
        tone = tone(p, s) if callable(tone) else tone
        flow = flow(p, s) if callable(flow) else flow
        self.add(p, t, piece, bone, dye, stuff, tone, b2, w, flow, out=mid)
        if thin:
            # Its inside, for what is open below.
            self.add(p - normals(p, V(t)) * 0.0, V(t)[:, ::-1], piece, bone, dye, stuff, np.asarray(tone) * .45, b2, w, flow, out=2 * p - mid)

    def orb(self, at, r, piece, bone, dye, stuff, sides=12, rows=8, shape=None, tone=1.0, bone2=None, w=0.0, flow=0.0, up=(0, 1, 0)):
        """An egg about `at`. `shape(d)` says how far out it lies in the direction d, as a share of `r`."""
        if not self.near:
            sides, rows = max(6, sides // 2), max(4, rows // 2)
        a = 2 * np.pi * (np.arange(sides) + .5) / sides
        b = np.pi * np.arange(1, rows) / rows
        d = np.concatenate([[(0, 1, 0)], np.stack([np.outer(np.sin(b), np.cos(a)).ravel(), np.repeat(np.cos(b), sides), np.outer(np.sin(b), np.sin(a)).ravel()], 1), [(0, -1, 0)]]).astype(float)
        k = np.ones(len(d)) if shape is None else shape(d)
        k = k if np.ndim(k) == 2 else np.asarray(k)[:, None]
        q = d * k * V(np.broadcast_to(r, 3), float)
        up = V(up, float) / np.linalg.norm(up)
        if up[1] < .999:
            x = np.cross(up, [0, 0, 1.0])
            x /= np.linalg.norm(x)
            z = np.cross(x, up)
            q = q[:, :1] * x + q[:, 1:2] * up + q[:, 2:] * z
        t = []
        for j in range(sides):
            e = (j + 1) % sides
            t += [(0, 1 + j, 1 + e), (len(d) - 1, 1 + (rows - 2) * sides + e, 1 + (rows - 2) * sides + j)]
            for i in range(rows - 2):
                o = 1 + i * sides
                t += [(o + j, o + sides + j, o + e), (o + e, o + sides + j, o + sides + e)]
        p = q + V(at, float)
        self.add(p, t, piece, bone, dye, stuff, tone(p, d) if callable(tone) else tone, bone2, w(p) if callable(w) else w, flow, out=V(at, float))

    def sheet(self, grid, piece, bone, dye, stuff, tone=1.0, thick=.004, flow=0.0, bone2=None, w=0.0, toward=(0, 0, 0)):
        """A cloth through a grid of points, seen from both sides; `toward` is where its inside looks."""
        g = V(grid, float)
        m, n = g.shape[:2]
        p = g.reshape(-1, 3)
        t = []
        for i in range(m - 1):
            for j in range(n - 1):
                o = i * n + j
                t += [(o, o + 1, o + n), (o + 1, o + n + 1, o + n)]
        t = V(t)
        k = normals(p, t)
        if np.sum(np.einsum('ij,ij->i', k, p - V(toward, float))) < 0:
            t, k = t[:, ::-1], -k
        flow = flow.ravel() if hasattr(flow, 'ravel') else flow
        w = w.ravel() if hasattr(w, 'ravel') else w
        tone = tone.ravel() if hasattr(tone, 'ravel') else tone
        self.add(p + k * thick / 2, t, piece, bone, dye, stuff, tone, bone2, w, flow)
        self.add(p - k * thick / 2, t[:, ::-1], piece, bone, dye, stuff, np.asarray(tone) * .5, bone2, w, flow)

    def rod(self, a, b, r, piece, bone, dye, stuff, tone=1.0, r2=None, sides=6):
        a, b = V(a, float), V(b, float)
        self.tube([(*a, r, r), (*b, r2 or r, r2 or r)], sides, piece, bone, dye, stuff, tone, dense=1)

    def packed(self, high=1.0):
        p, n, c, b1, b2, w, dye, flow = (np.concatenate([r[i] for r in self.rows]) for i in (0, 1, 2, 3, 4, 5, 7, 9))
        piece = np.concatenate([np.full(len(r[0]), r[6]) for r in self.rows])
        stuff = np.concatenate([np.full(len(r[0]), r[8]) for r in self.rows])
        t = np.concatenate(self.t)
        k = 4
        out = np.zeros(len(p) + k, np.dtype([('p', '<i2', 4), ('n', 'i1', 4), ('c', 'u1', 4), ('b', 'u1', 4), ('d', 'u1', 4)]))
        # The shadow under them.
        out['p'][:4, :3] = V([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], float) * ONE
        out['b'][:4, 0] = 255
        out['b'][:4, 3] = ALWAYS
        out['p'][k:, :3] = np.round(np.clip(p, -1.99, 1.99) * ONE)
        out['p'][k:, 3] = np.round(np.clip(flow, 0, 1.9) * ONE)
        # The sky is less open under an arm, between the legs, on what looks down.
        open_ = .62 + .38 * step(-.8, .6, n[:, 1])
        out['n'][k:, :3] = np.round(n * 127)
        out['n'][k:, 3] = np.round(open_ * 127)
        out['c'][k:, :3] = np.round(np.clip(c, 0, 1.99) * 127.5)
        out['c'][k:, 3] = 255
        out['b'][k:, 0], out['b'][k:, 1], out['b'][k:, 2], out['b'][k:, 3] = b1, b2, np.round(np.clip(w, 0, 1) * 255), piece
        out['d'][k:, 0], out['d'][k:, 1] = dye, stuff
        return out, np.concatenate([[(0, 2, 1), (0, 3, 2)], t + k]).astype('<u2')


def both(f):
    """Does something for the right side and then for the left."""
    f(1, RTHIGH, RSHIN, RFOOT, RARM, RFORE)
    f(-1, LTHIGH, LSHIN, LFOOT, LARM, LFORE)


def joint(bone2, y, soft):
    """The second bone takes over about the height y."""
    return lambda p: (bone2, step(y + soft, y - soft, p[:, 1]))


# How deep and how wide a trunk is at its heights.
TRUNK = [(.470, .000, .046, .060), (.505, -.004, .058, .082), (.545, -.002, .053, .075), (.595, .002, .047, .064), (.655, .006, .056, .076), (.715, .008, .063, .092), (.765, .002, .058, .098), (.800, -.004, .044, .074), (.825, -.004, .032, .038)]


def trunk(low, high, more, lift=0.0):
    """The rings of what is worn round the trunk, from one height to another."""
    t = V(TRUNK)
    ys = [low] + [y for y in t[:, 0] if low + .012 < y < high - .012] + [high]
    return [(np.interp(y, t[:, 0], t[:, 1]), y + lift, 0, np.interp(y, t[:, 0], t[:, 2]) + more, np.interp(y, t[:, 0], t[:, 3]) + more) for y in ys]


def bends(p):
    # The chest turns on the hips at the belt.
    return CHEST, step(.50, .62, p[:, 1])


def body(f, shoulders=True):
    """What everybody is under their clothes."""
    f.tube(trunk(.470, .825, 0) + [(.000, .850, 0, .029, .030), (.006, .880, 0, .029, .031)], 12, ALWAYS, HIPS, OTHER, CLOTH, bend=bends, tone=lambda p, s: np.where(p[:, 1] > .80, 1.0, .9))

    def side(z, thigh, shin, foot, arm, fore):
        q = lambda r: [(x, y, z * w, a, b) for x, y, w, a, b in r]
        f.tube(q([(0, .500, .040, .046, .044), (.004, .430, .043, .049, .043), (.004, .345, .043, .040, .036), (.004, .275, .042, .034, .031), (-.002, .245, .042, .033, .030), (-.012, .190, .042, .036, .032), (-.006, .110, .042, .026, .024), (0, .045, .042, .021, .020)]), 9, ALWAYS, thigh, HOSE, CLOTH, bend=joint(shin, .262, .03))
        # The arm, bare to whatever sleeve lies over it, and its hand with a thumb.
        f.tube(q([(0, .800, .094, .024, .020), (0, .775, .108, .032, .028), (0, .700, .107, .028, .026), (0, .635, .106, .024, .023), (0, .600, .106, .026, .024), (.002, .540, .106, .022, .020), (.004, .496, .106, .0165, .015)]), 8, ALWAYS, arm, SKIN, FLESH, bend=joint(fore, .627, .025), shut=(True, False))
        f.tube(q([(.003, .500, .106, .0165, .0145), (.006, .478, .106, .022, .0135), (.010, .455, .105, .0225, .0145), (.014, .434, .103, .016, .013)]), 7, ALWAYS, fore, SKIN, FLESH)
        if f.near:
            f.tube(q([(.016, .482, .101, .008, .008), (.030, .462, .096, .0085, .008), (.030, .444, .094, .006, .006)]), 5, ALWAYS, fore, SKIN, FLESH, dense=1)
        # A shoe of soft leather.
        f.tube(q([(-.030, .010, .042, .016, .019), (-.022, .014, .042, .026, .023), (.012, .010, .043, .024, .025), (.050, .002, .046, .017, .026), (.076, -.004, .047, .010, .018)]), 8, ALWAYS, foot, HIDE, LEATHER, front=(0, 1.0, 0), dense=1)
        f.tube(q([(-.002, .030, .042, .026, .025), (-.002, .075, .042, .028, .027), (-.004, .110, .042, .031, .029)]), 8, ALWAYS, shin, HIDE, LEATHER, shut=(False, False), dense=1, thin=False)
    both(side)
    # The head: a brow, cheeks and a jaw that narrows to the chin.
    f.orb((.010, .935, 0), (.066, .080, .0585), ALWAYS, HEAD, SKIN, FLESH, sides=14, rows=12, shape=skull)
    if f.near:
        f.tube([(.066, .952, 0, .004, .006), (.081, .930, 0, .009, .009), (.079, .918, 0, .008, .012), (.070, .913, 0, .004, .009)], 6, ALWAYS, HEAD, SKIN, FLESH, dense=1)
        for z in (1, -1):
            f.orb((.006, .934, z * .058), (.013, .019, .007), ALWAYS, HEAD, SKIN, FLESH, sides=6, rows=5, tone=.92)


def skull(d):
    low = step(.10, -.85, d[:, 1])
    k = np.ones((len(d), 3))
    k[:, 2] = 1 - .36 * low
    k[:, 0] = np.where(d[:, 0] > 0, 1 - .06 * low, 1 - .30 * low)
    # Flat before the ears, full behind.
    k[:, 0] *= np.where(d[:, 0] < 0, 1.10, 1.0)
    return k


def over(cover, out, r=(.066, .080, .0585)):
    """What lies on the skull where `cover(d)` is 1 and sinks into it where it is 0."""
    def shape(d):
        c = cover(d)[:, None]
        return skull(d) * (1 + (np.broadcast_to(out, len(d))[:, None] * c - .10 * (1 - c)))
    return shape


HAIRED = lambda d: step(.02, .10, np.maximum(d[:, 1] * .95 - d[:, 0] * .70 + .06, -d[:, 0] * .8 + d[:, 1] * .30 + .10) * (1 - .9 * step(.55, .8, d[:, 0]) * step(.62, .45, d[:, 1])))
WRAPPED = lambda d: 1 - step(.52, .70, d[:, 0]) * step(.62, .48, d[:, 1])


def skirt(f, piece, dye, stuff, top, hem, more, flare, folds, tone=1.0, sides=16, slit=False):
    """From the belt down, in folds, and following the legs."""
    (cx, _, _, a, b) = trunk(top, top + .02, more)[0]
    rows = [(cx * (1 - s), top + (hem - top) * s, 0, a + (.018 + flare) * s ** .8, b + flare * .75 * s ** .8) for s in np.linspace(0, 1, 6 if f.near else 4)]
    wave = lambda x, s: 1 + folds * s * np.cos(x * (sides / 2)) if f.near else 1.0
    f.tube(rows, sides, piece, SKIRT, dye, stuff, shut=(False, False), dense=1, wave=wave, thin=True, flow=lambda p, s: s,
           tone=lambda p, s: np.asarray(tone) * (1 - .22 * s * (np.cos(np.arctan2(p[:, 2], p[:, 0]) * (sides / 2)) < 0)))


def sleeves(f, piece, dye, stuff, more, to, tone=1.0, cuff=0.0):
    """To the elbow (`to` .60), or to the wrist (.50)."""
    def side(z, thigh, shin, foot, arm, fore):
        rings = [(0, .806, .088, .026, .022), (0, .784, .109, .034, .030), (0, .705, .108, .030, .028), (0, .640, .106, .026, .025), (0, .600, .106, .028, .026), (.002, .545, .106, .024, .022), (.004, .505, .106, .020, .019)]
        r = [(x, y, z * w, a + more, b + more) for x, y, w, a, b in rings if y >= to - .001]
        x, y, w, a, b = r[-1]
        r[-1] = (x, y, w, a + cuff, b + cuff)
        f.tube(r, 9, piece, arm, dye, stuff, tone, shut=(True, False), bend=joint(fore, .627, .025), thin=cuff > 0)
    both(side)


def cloak(f, piece, dye, low, stuff=CLOTH, tone=1.0, wide=.150):
    # Cloth has to bend: enough rows and folds for that even from farther off.
    m, n = (10, 15) if f.near else (8, 11)
    g, flow, shade = np.zeros((m, n, 3)), np.zeros((m, n)), np.ones((m, n))
    for i in range(m):
        s = i / (m - 1)
        for j in range(n):
            a = np.pi + (j / (n - 1) * 2 - 1) * (1.95 - .55 * s)
            r = np.interp(s, [0, .12, .3, 1], [.050, .110, .128, wide])
            fold = 1 + .075 * s * np.cos(a * 9) if f.near else 1
            y = np.interp(s, [0, .12, .3, 1], [.842, .806, .700, low])
            g[i, j] = (np.cos(a) * r * (.62 + .25 * s) * fold - .004 - .035 * s, y, np.sin(a) * r * 1.04 * fold)
            flow[i, j] = s
            shade[i, j] = tone * (1 - .22 * s * (np.cos(a * 9) < 0))
    f.sheet(g, piece, CLOAK, dye, stuff, shade, flow=flow, toward=(.02, .6, 0))


def hood(f, piece, dye, tone=1.0, cape=True):
    f.orb((.002, .938, 0), (.066, .080, .0585), piece, HEAD, dye, CLOTH, sides=14, rows=11, tone=tone,
          shape=lambda d: over(WRAPPED, .30 + .35 * step(-.1, -1, d[:, 0]) * step(.0, .6, d[:, 1]))(d))
    if cape:
        f.tube([(.004, .872, 0, .050, .050), (.000, .846, 0, .058, .072), (-.002, .808, 0, .078, .122), (-.002, .765, 0, .088, .142), (0, .728, 0, .092, .148)], 14, piece, CHEST, dye, CLOTH, tone, shut=(False, False), thin=True, wave=lambda a, s: 1 + .03 * s * np.cos(a * 7), bend=lambda p: (HEAD, step(.84, .875, p[:, 1])))


def brimmed(f, piece, dye, stuff, brim, crown, high, droop=.0, tone=1.0, peak=1.0):
    """A hat: its crown and a brim round it."""
    y = .968
    f.tube([(.004, y - .004, 0, .073, .066), (.003, y + high * .55, 0, .070 * crown, .063 * crown), (.000, y + high, 0, .046 * crown * peak, .042 * crown * peak)], 12, piece, HEAD, dye, stuff, tone, shut=(False, True))
    n = 14 if f.near else 8
    a = 2 * np.pi * np.arange(n + 1) / n
    g = V([[(np.cos(x) * r * 1.04 + .004, h, np.sin(x) * r) for x in a] for r, h in ((.060, y + .004), ((.066 + brim) * .5 + .01, y - droop * .35), (.066 + brim, y - droop))])
    f.sheet(g, piece, HEAD, dye, stuff, tone, thick=.007, toward=(0, y - .5, 0))


def belt(f, piece, more, buckle=True, tone=1.0):
    f.tube([(x, y, z, a, b) for x, y, z, a, b in trunk(.540, .566, more)], 14, piece, HIPS, HIDE, LEATHER, tone, dense=1, shut=(False, False), bend=bends)
    if buckle and f.near:
        f.orb((.053 + more, .553, 0), (.006, .013, .011), piece, HIPS, RAW, METAL, sides=6, rows=4, tone=rgb(150, 122, 70))


# The pieces of those who work. The numbers are the bits of a record's `wears`.
TUNIC, GOWN, APRON, JERKIN, HOOD, STRAW_HAT, COIF, FELT_HAT, SHORN, LONG, SCARF, BEARD, SHAWL, SLEEVES, ROLLED, SATCHEL, AXE, HOE, HAMMER, PICK, LOG, SACK, BASKET, BUN, FULL_BEARD, SASH, MUG, LADLE, BROOM, TRAY = range(30)
STEELY, PALE, BROWN = rgb(150, 154, 162), rgb(196, 170, 126), rgb(120, 84, 52)


def worker(f):
    body(f)
    # A tunic to the middle of the thigh; a gown to the ankle.
    for piece, hem, flare, folds in ((TUNIC, .335, .042, .045), (GOWN, .070, .085, .055)):
        f.tube(trunk(.530, .815, .010), 14, piece, HIPS, MAIN, CLOTH, bend=bends, shut=(False, False))
        skirt(f, piece, MAIN, CLOTH, .545, hem, .012, flare, folds)
    belt(f, TUNIC, .015)
    belt(f, GOWN, .014, tone=.8)
    f.tube([(x, y, z, a, b) for x, y, z, a, b in trunk(.532, .572, .017)], 14, SASH, HIPS, TOWN, CLOTH, dense=1, shut=(False, False), bend=bends)
    sleeves(f, SLEEVES, MAIN, CLOTH, .005, .505, cuff=.004)
    sleeves(f, ROLLED, MAIN, CLOTH, .006, .600, cuff=.006)
    # A vest of leather, open before the chest.
    f.tube(trunk(.505, .808, .016), 14, JERKIN, HIPS, HIDE, LEATHER, bend=bends, shut=(False, False), tone=lambda p, s: 1 - .45 * (np.abs(p[:, 2]) < .012) * (p[:, 0] > 0))
    # An apron hangs before the legs.
    m = 7 if f.near else 4
    g = V([[(.052 + .020 * s + .024 * np.cos(z * 1.3), .575 - .335 * s, z * (.062 + .020 * s)) for z in np.linspace(-1, 1, m)] for s in np.linspace(0, 1, m)])
    f.sheet(g, APRON, SKIRT, OTHER, CLOTH, 1.12, flow=np.linspace(0, 1, m)[:, None] * np.ones(m), toward=(-1, .5, 0))
    f.tube(trunk(.560, .580, .017), 12, APRON, HIPS, OTHER, CLOTH, 1.05, dense=1, shut=(False, False), bend=bends)
    hood(f, HOOD, TOWN)
    brimmed(f, STRAW_HAT, RAW, STRAW, .082, 1.0, .050, .016, rgb(176, 146, 88))
    brimmed(f, FELT_HAT, HIDE, CLOTH, .034, .95, .066, -.012, 1.25, .72)
    f.orb((.010, .938, 0), (.066, .080, .0585), COIF, HEAD, OTHER, CLOTH, sides=14, rows=10, tone=1.2, shape=over(lambda d: step(-.02, .06, d[:, 1] * .9 - d[:, 0] * .62 + .22) * step(-.75, -.55, d[:, 1]), .09))
    # Hair: cropped, to the shoulders, in a knot; a cloth about the head; beards.
    f.orb((.008, .938, 0), (.066, .080, .0585), SHORN, HEAD, HAIR, STRANDS, sides=14, rows=10, shape=over(HAIRED, .085))
    f.orb((.008, .938, 0), (.066, .080, .0585), LONG, HEAD, HAIR, STRANDS, sides=14, rows=10, shape=over(HAIRED, .12))
    f.tube([(-.034, .955, 0, .030, .052), (-.044, .900, 0, .028, .056), (-.046, .850, 0, .024, .056), (-.052, .795, 0, .016, .046)], 9, LONG, HEAD, HAIR, STRANDS, tone=lambda p, s: 1 - .2 * s)
    f.orb((.008, .938, 0), (.066, .080, .0585), BUN, HEAD, HAIR, STRANDS, sides=14, rows=10, shape=over(HAIRED, .085))
    f.orb((-.068, .972, 0), (.026, .026, .028), BUN, HEAD, HAIR, STRANDS, sides=8, rows=6, tone=.9)
    f.orb((.006, .938, 0), (.066, .080, .0585), SCARF, HEAD, TOWN, CLOTH, sides=14, rows=10, shape=over(lambda d: 1 - step(.50, .66, d[:, 0]) * step(.70, .55, d[:, 1]), .13))
    f.tube([(-.040, .900, 0, .034, .050), (-.050, .860, 0, .026, .058), (-.060, .810, 0, .010, .036)], 8, SCARF, HEAD, TOWN, CLOTH, .9)
    chin = lambda d: step(-.02, -.22, d[:, 1] + .10 * step(.7, .95, d[:, 0])) * step(-.15, .15, d[:, 0])
    f.orb((.012, .935, 0), (.066, .080, .0585), BEARD, HEAD, HAIR, STRANDS, sides=14, rows=12, shape=over(chin, .10))
    f.orb((.012, .935, 0), (.066, .080, .0585), FULL_BEARD, HEAD, HAIR, STRANDS, sides=14, rows=12, shape=over(chin, .16))
    f.tube([(.052, .892, 0, .028, .040), (.060, .862, 0, .022, .034), (.056, .820, 0, .010, .016)], 8, FULL_BEARD, HEAD, HAIR, STRANDS, tone=lambda p, s: 1 - .15 * s)
    cloak(f, SHAWL, OTHER, .470, tone=.95, wide=.150)
    # A bag at the side, on a strap across the chest.
    f.orb((-.010, .500, -.110), (.040, .042, .020), SATCHEL, HIPS, HIDE, LEATHER, sides=8, rows=6, shape=lambda d: 1 / np.maximum(np.abs(d[:, 0]), np.maximum(np.abs(d[:, 1]), .55)) ** .55)
    if f.near:
        r = 14
        line = [(np.cos(a) * (.080 + .004 * np.cos(2 * a)), .660 + .150 * np.sin(a) * 1.0, np.sin(a) * .100) for a in np.linspace(0, 2 * np.pi, r)]
        f.tube([(*q, .005, .010) for q in line], 4, SATCHEL, CHEST, HIDE, LEATHER, .8, dense=1, shut=(False, False))
    tools(f)


def tools(f):
    """In the hands: they hang on the right one, the handle up."""
    x, y, z = HAND
    at = lambda a, b=0.0, c=0.0: (x + b, y + a, z + c)
    f.rod(at(-.205), at(.335), .0095, AXE, TOOL, RAW, WOOD, BROWN)
    head = [(at(.315, -.022), .017, .012), (at(.318, .010), .021, .012), (at(.320, .055), .034, .007), (at(.318, .092), .058, .002)]
    f.tube([(*p, a, b) for p, a, b in head], 6, AXE, TOOL, RAW, METAL, STEELY, dense=1, front=(0, 1, 0))
    f.rod(at(-.205), at(.420), .0090, HOE, TOOL, RAW, WOOD, BROWN)
    f.tube([(*at(.412, 0), .010, .012), (*at(.405, .050), .008, .034), (*at(.375, .105), .003, .040)], 6, HOE, TOOL, RAW, METAL, STEELY * .85, dense=1, front=(0, 1, 0))
    f.rod(at(-.150), at(.215), .0095, HAMMER, TOOL, RAW, WOOD, BROWN)
    f.tube([(*at(.212, -.050), .017, .017), (*at(.212, -.020), .021, .021), (*at(.212, .040), .021, .021), (*at(.212, .058), .018, .018)], 8, HAMMER, TOOL, RAW, METAL, STEELY * .9, dense=1)
    f.rod(at(-.205), at(.325), .0098, PICK, TOOL, RAW, WOOD, BROWN)
    f.tube([(*at(.262, -.150), .002, .003), (*at(.312, -.070), .011, .009), (*at(.326, .0), .015, .013), (*at(.312, .070), .011, .009), (*at(.262, .150), .002, .003)], 6, PICK, TOOL, RAW, METAL, STEELY * .9, dense=1, front=(0, 1, 0))
    if f.near: household(f, at)
    # What is carried: two logs on the shoulder, a sack, a basket on the back.
    bark, wood = rgb(96, 70, 48), rgb(196, 152, 96)
    for a, b, r in (((-.33, .876, .098), (.30, .856, .104), .037), ((-.28, .930, .074), (.24, .915, .082), .029)):
        f.tube([(*a, r * 1.02, r * 1.02), (*((V(a) + V(b)) / 2), r, r), (*b, r * .92, r * .92)], 9, LOG, CHEST, RAW, WOOD, tone=bark, dense=1, shut=(False, False))
        d = (V(b) - V(a)) / np.linalg.norm(V(b) - V(a))
        for e, k in ((V(a), r * 1.0), (V(b), r * .90)):
            f.tube([(*(e - d * .004), k, k), (*(e + d * .004), k, k)], 9, LOG, CHEST, RAW, WOOD, tone=wood, dense=1)
    f.tube([(-.118, .610, 0, .050, .062), (-.146, .650, 0, .088, .108), (-.150, .730, 0, .094, .112), (-.130, .800, 0, .066, .080), (-.090, .856, .040, .026, .030), (-.060, .886, .060, .030, .036)], 11, SACK, CHEST, RAW, CLOTH, tone=lambda p, s: rgb(176, 148, 104) * (1 - .25 * (s > .74) * (s < .9))[:, None])
    f.tube([(-.118, .575, 0, .052, .070), (-.124, .640, 0, .062, .084), (-.128, .760, 0, .070, .096), (-.128, .772, 0, .064, .090), (-.126, .748, 0, .058, .082)], 12, BASKET, CHEST, RAW, STRAW, rgb(150, 108, 62), shut=(True, False), dense=1)
    r = np.random.default_rng(3)
    for i in range(9 if f.near else 3):
        f.orb((-.126 + r.uniform(-.034, .034), .760 + r.uniform(0, .02), r.uniform(-.055, .055)), .024, BASKET, CHEST, RAW, FLESH, sides=6, rows=5, tone=[rgb(168, 58, 40), rgb(186, 140, 50), rgb(110, 132, 60)][i % 3])


def household(f, at):
    """What is in the hands of those who are at home. Nobody sees it from far, so only the near shape has it."""
    clay, pale = rgb(150, 92, 62), rgb(190, 152, 104)
    f.tube([(*at(-.022), .015, .015), (*at(-.018), .018, .018), (*at(.028), .017, .017), (*at(.030), .013, .013), (*at(.020), .012, .012)], 9, MUG, TOOL, RAW, WOOD, tone=lambda p, s: clay * (1 - .6 * (s > .7))[:, None], dense=1)
    f.tube([(*at(.018, .016), .003, .004), (*at(.010, .031), .003, .004), (*at(-.008, .030), .003, .004), (*at(-.014, .016), .003, .004)], 5, MUG, TOOL, RAW, WOOD, clay * .9, dense=1, front=(0, 0, 1))
    f.rod(at(-.050), at(.200), .0055, LADLE, TOOL, RAW, WOOD, pale * .8)
    f.orb(at(.212), (.021, .013, .021), LADLE, TOOL, RAW, WOOD, sides=8, rows=5, tone=pale * .75)
    f.rod(at(-.230), at(.400), .0080, BROOM, TOOL, RAW, WOOD, pale * .7)
    f.tube([(*at(.385), .014, .016), (*at(.410), .022, .030), (*at(.460), .026, .050), (*at(.505), .024, .062)], 9, BROOM, TOOL, RAW, STRAW, rgb(178, 142, 78), dense=1)
    # A board across both hands, with a loaf, a cheese and a jug.
    q = [at(a, b, c) for a in (-.006, .006) for b in (-.040, .105) for c in (-.245, .035)]
    t = V([(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)])
    f.add(V(q)[t.ravel()], np.arange(36).reshape(-1, 3), TRAY, TOOL, RAW, WOOD, pale * .75, out=V(at(0, .032, -.105)))
    f.orb(at(.026, .040, -.170), (.030, .021, .048), TRAY, TOOL, RAW, FLESH, sides=10, rows=6, tone=rgb(176, 118, 58))
    f.tube([(*at(.006, .050, -.085), .022, .022), (*at(.028, .050, -.085), .022, .022)], 9, TRAY, TOOL, RAW, FLESH, rgb(214, 180, 96), dense=1)
    f.tube([(*at(.006, .040, -.020), .016, .016), (*at(.030, .040, -.020), .023, .023), (*at(.056, .040, -.020), .013, .013), (*at(.070, .040, -.020), .017, .017)], 9, TRAY, TOOL, RAW, WOOD, clay, dense=1)


# The pieces of those who fight.
(GAMBESON, HAUBERK, TABARD, PLATE, PAULDRONS, BRACERS, GREAVES, AVENTAIL, NASAL, KETTLE, BASCINET, GREAT_HELM, HOODED, PLUME, SOLDIERS_CLOAK, ROUND, HEATER, KITE, SPEAR, HALBERD, SWORD, BOW_, QUIVER, GORGET, MAIL_SLEEVES,
 STUBBLE, HAIR_UNDER, LANCE, FURS) = range(29)


def fighter(f):
    body(f)
    # A padded coat with a skirt.
    f.tube(trunk(.530, .822, .013), 14, GAMBESON, HIPS, OTHER, QUILT, bend=bends, shut=(False, False))
    skirt(f, GAMBESON, OTHER, QUILT, .545, .365, .013, .024, .022)
    sleeves(f, GAMBESON, OTHER, QUILT, .007, .505, cuff=.002)
    # Mail over it, to the knee, slit to ride.
    f.tube(trunk(.530, .826, .018), 14, HAUBERK, HIPS, STEEL, MAIL, .62, bend=bends, shut=(False, False))
    skirt(f, HAUBERK, STEEL, MAIL, .545, .325, .024, .040, .022, .62)
    sleeves(f, MAIL_SLEEVES, STEEL, MAIL, .011, .600, .62, cuff=.003)
    # The town's colour over that, without sleeves.
    f.tube(trunk(.530, .812, .024), 14, TABARD, HIPS, TOWN, CLOTH, bend=bends, shut=(False, False))
    m = 8 if f.near else 4
    for way, low in ((1, .270), (-1, .290)):
        g = V([[(way * (.078 + .052 * s ** .8 + .012 * np.cos(z * 1.4) + .006 * s * np.cos(z * 7)), .552 + (low - .552) * s, z * (.066 + .020 * s)) for z in np.linspace(-1, 1, m)] for s in np.linspace(0, 1, m)])
        f.sheet(g, TABARD, SKIRT, TOWN, CLOTH, flow=np.linspace(0, 1, m)[:, None] * np.ones(m), toward=(-way, .5, 0))
    for piece, more in ((GAMBESON, .019), (HAUBERK, .024), (TABARD, .030)):
        belt(f, piece, more)
    # A breastplate that follows the chest: a ridge down its middle, narrow at the waist, a rolled edge.
    ridge = lambda a, s: 1 + .10 * np.maximum(np.cos(a), 0) ** 6
    f.tube([(.004, .556, 0, .072, .088), (.004, .585, 0, .070, .082), (.010, .640, 0, .083, .096), (.014, .700, 0, .092, .110), (.008, .752, 0, .086, .110), (.000, .790, 0, .070, .086), (-.002, .806, 0, .058, .066)], 16, PLATE, HIPS, STEEL, METAL, bend=bends, shut=(False, False), wave=ridge)
    for i, (y, a) in enumerate(((.548, .088), (.522, .098), (.496, .107))):
        f.tube([(.002, y + .016, 0, a - .006, a + .010), (.002, y - .014, 0, a, a + .017)], 14, PLATE, HIPS, STEEL, METAL, .92 - .04 * i, dense=1, shut=(False, False), thin=True)

    def side(z, thigh, shin, foot, arm, fore):
        # Three small plates, one over the other, that follow the arm.
        for i, (y, r) in enumerate(((.786, .047), (.762, .044), (.738, .040))):
            f.orb((-.001, y, z * (.106 + .004 * i)), (r, .034, r * .92), PAULDRONS, arm, STEEL, METAL, sides=11, rows=7, tone=1 - .05 * i, shape=lambda d: np.where(d[:, 1] > -.35, 1.0, .74), up=(0, 1, z * .55))
        f.tube([(.002, .606, z * .106, .031, .029), (.002, .570, z * .106, .031, .028), (.004, .515, z * .106, .024, .022)], 9, BRACERS, fore, HIDE, LEATHER, shut=(False, False))
        f.orb((-.006, .627, z * .110), (.034, .026, .031), BRACERS, arm, STEEL, METAL, sides=8, rows=6, bone2=fore, w=.5)
        f.tube([(.004, .262, z * .042, .043, .040), (-.004, .215, z * .042, .046, .041), (-.006, .150, z * .042, .038, .035), (-.002, .085, z * .042, .031, .030)], 10, GREAVES, shin, STEEL, METAL, .95, shut=(False, False), wave=lambda a, s: 1 + .08 * np.maximum(np.cos(a), 0) ** 4)
        f.orb((.018, .264, z * .042), (.030, .032, .036), GREAVES, thigh, STEEL, METAL, sides=8, rows=6, bone2=shin, w=.5)
        # A pelt on the shoulders.
        f.orb((-.010, .800, z * .085), (.060, .036, .058), FURS, CHEST, RAW, FUR, sides=11, rows=7, tone=rgb(92, 74, 60), shape=lambda d: 1 + .10 * np.sin(d[:, 0] * 13 + d[:, 2] * 17), up=(0, 1, z * .5))
    both(side)
    f.orb((-.034, .822, 0), (.046, .030, .060), FURS, CHEST, RAW, FUR, sides=11, rows=7, tone=rgb(80, 64, 52), shape=lambda d: 1 + .10 * np.sin(d[:, 0] * 13 + d[:, 2] * 17))
    f.tube([(.000, .812, 0, .060, .074), (.002, .838, 0, .046, .050), (.004, .866, 0, .044, .044)], 12, GORGET, CHEST, STEEL, METAL, .95, shut=(False, False))
    # Mail that hangs from the helmet about face and neck.
    f.orb((.006, .937, 0), (.066, .080, .0585), AVENTAIL, HEAD, STEEL, MAIL, sides=14, rows=11, tone=.60, shape=over(WRAPPED, .13))
    f.tube([(.004, .885, 0, .050, .050), (.000, .850, 0, .058, .066), (-.002, .812, 0, .076, .108), (0, .778, 0, .086, .128)], 14, AVENTAIL, CHEST, STEEL, MAIL, .60, shut=(False, False), thin=True, bend=lambda p: (HEAD, step(.835, .88, p[:, 1])))
    # Helmets: round with a bar before the nose; a brim like a pot's; one drawn to a point; a closed one.
    f.orb((.006, .944, 0), (.066, .080, .0585), NASAL, HEAD, STEEL, METAL, sides=14, rows=10, shape=lambda d: over(lambda e: step(-.02, .03, e[:, 1]), .16 + .26 * step(.75, 1, d[:, 1]))(d))
    f.tube([(.004, .940, 0, .077, .070), (.004, .953, 0, .078, .071)], 14, NASAL, HEAD, RAW, METAL, rgb(140, 116, 74), dense=1, shut=(False, False), thin=True)
    f.tube([(.080, .950, 0, .004, .009), (.089, .925, 0, .004, .009), (.088, .905, 0, .004, .011)], 5, NASAL, HEAD, STEEL, METAL, .9, dense=1)
    brimmed(f, KETTLE, STEEL, METAL, .044, 1.06, .060, .014, 1.0, .62)
    f.orb((.004, .944, 0), (.066, .080, .0585), BASCINET, HEAD, STEEL, METAL, sides=14, rows=11, shape=lambda d: over(lambda e: 1 - step(.50, .62, e[:, 0]) * step(.42, .30, e[:, 1]), .17 + .42 * step(.72, 1, d[:, 1]))(d))
    f.tube([(.000, .876, 0, .070, .062), (.004, .905, 0, .079, .066), (.004, .960, 0, .080, .069), (.002, .996, 0, .074, .065), (0, 1.018, 0, .048, .044)], 14, GREAT_HELM, HEAD, STEEL, METAL, shut=(False, True), dense=1, wave=lambda a, s: 1 + .10 * np.maximum(np.cos(a), 0) ** 5,
           tone=1.0)
    f.tube([(.052, .950, -.050, .004, .004), (.092, .950, 0, .004, .0045), (.052, .950, .050, .004, .004)], 4, GREAT_HELM, HEAD, RAW, LEATHER, rgb(10, 9, 12), dense=1)
    f.tube([(.090, .985, 0, .004, .006), (.094, .945, 0, .004, .006), (.082, .888, 0, .004, .006)], 4, GREAT_HELM, HEAD, RAW, METAL, rgb(150, 122, 70), dense=1)
    # Horsehair in the town's colour.
    f.tube([(.018, 1.020, 0, .006, .006), (-.004, 1.062, 0, .016, .010), (-.052, 1.060, 0, .020, .013), (-.092, 1.005, 0, .017, .012), (-.104, .940, 0, .006, .005)], 7, PLUME, HEAD, TOWN, STRANDS)
    hood(f, HOODED, TOWN, .92)
    f.orb((.008, .938, 0), (.066, .080, .0585), HAIR_UNDER, HEAD, HAIR, STRANDS, sides=14, rows=10, shape=over(HAIRED, .085))
    chin = lambda d: step(-.02, -.22, d[:, 1] + .10 * step(.7, .95, d[:, 0])) * step(-.15, .15, d[:, 0])
    f.orb((.012, .935, 0), (.066, .080, .0585), STUBBLE, HEAD, HAIR, STRANDS, sides=14, rows=12, shape=over(chin, .09))
    cloak(f, SOLDIERS_CLOAK, TOWN, .150, tone=.9, wide=.185)
    arms(f)


def arms(f):
    x, y, z = HAND
    at = lambda a, b=0.0, c=0.0: (x + b, y + a, z + c)
    f.rod(at(-.44), at(.70), .0088, SPEAR, TOOL, RAW, WOOD, BROWN * .9, .0078)
    f.tube([(*at(.685), .010, .010), (*at(.715), .006, .010), (*at(.745), .004, .022), (*at(.785), .003, .014), (*at(.835), .001, .001)], 6, SPEAR, TOOL, RAW, METAL, STEELY, dense=1)
    f.rod(at(-.44), at(.66), .0092, HALBERD, TOOL, RAW, WOOD, BROWN * .8)
    f.tube([(*at(.60, -.070), .003, .003), (*at(.62, -.012), .022, .010), (*at(.62, .030), .036, .006), (*at(.625, .075), .066, .002)], 6, HALBERD, TOOL, RAW, METAL, STEELY * .95, dense=1, front=(0, 1, 0))
    f.tube([(*at(.66), .010, .010), (*at(.72), .006, .011), (*at(.82), .001, .001)], 5, HALBERD, TOOL, RAW, METAL, STEELY, dense=1)
    f.rod(at(-.40), at(.96), .0100, LANCE, TOOL, RAW, WOOD, BROWN, .0075)
    f.tube([(*at(.95), .009, .009), (*at(.985), .004, .014), (*at(1.05), .001, .001)], 6, LANCE, TOOL, RAW, METAL, STEELY, dense=1)
    n = 6 if f.near else 3
    g = V([[at(.90 - .085 * b * (1 - .55 * a), -.008 - .20 * a, .012 * np.sin(a * 6)) for b in (0, .5, 1)] for a in np.linspace(0, 1, n)])
    f.sheet(g, LANCE, TOOL, TOWN, CLOTH, thick=.003, toward=(0, 0, -9))
    # A sword in its sheath at the left hip.
    a, b = V([.030, .560, -.092]), V([-.150, .270, -.128])
    d = (b - a) / np.linalg.norm(b - a)
    f.tube([(*a, .014, .006), (*(a + d * .30), .011, .005), (*b, .006, .004)], 6, SWORD, HIPS, HIDE, LEATHER, .8, dense=1)
    f.rod(a - d * .085, a, .0075, SWORD, HIPS, HIDE, LEATHER, .7)
    c = np.cross(d, [0, 0, 1.0])
    f.rod(a - c * .042, a + c * .042, .0062, SWORD, HIPS, RAW, METAL, rgb(150, 126, 82))
    f.orb(a - d * .092, .012, SWORD, HIPS, RAW, METAL, sides=6, rows=5, tone=rgb(150, 126, 82))
    # Shields: they hang on the left hand and look to the left.
    lx, ly, lz = x, y, -z - .030

    def shield(piece, outline, bulge, rim):
        q = V([(0.0, 0.0)] + [(k * u, k * w) for k in (.5, .93, 1.0) for u, w in outline])
        m = len(outline)
        r = np.concatenate([[0], np.repeat([.25, .87, 1.0], m)])
        t = [(0, 1 + (j + 1) % m, 1 + j) for j in range(m)]
        for k in range(2):
            for j in range(m):
                e = (j + 1) % m
                o = 1 + k * m
                t += [(o + j, o + e, o + m + j), (o + e, o + m + e, o + m + j)]
        p = np.stack([lx + q[:, 0], ly + q[:, 1], lz - bulge * (1 - r)], 1)
        t = V(t)
        k = normals(p, t)
        if k[0, 2] > 0:
            t = t[:, ::-1]
        edge = np.concatenate([[0], np.zeros(2 * m), np.ones(m)]) if rim else 0
        dye = np.where(np.broadcast_to(edge, len(p)) > .5, STEEL, TOWN)
        f.add(p, t, piece, SHIELD, dye, CLOTH, 1.0)
        f.add(p + [0, 0, .010], t[:, ::-1], piece, SHIELD, RAW, WOOD, BROWN * .8)
        o = V([(lx + u, ly + w, lz) for u, w in list(outline) + [outline[0]]])
        f.tube([(*c, .0075, .0075) for c in o], 5, piece, SHIELD, STEEL, METAL, .9, dense=1, shut=(False, False), front=(0, 0, 1))
        f.orb((lx, ly, lz - bulge - .004), (.030, .030, .018), piece, SHIELD, STEEL, METAL, sides=9, rows=6)
    k = 16 if f.near else 8
    shield(ROUND, [(np.cos(a) * .142, np.sin(a) * .142) for a in 2 * np.pi * np.arange(k) / k], .032, True)
    shield(HEATER, [(-.105, .125), (0, .135), (.105, .125), (.108, .030), (.080, -.070), (0, -.175), (-.080, -.070), (-.108, .030)], .026, True)
    shield(KITE, [(-.070, .150), (0, .175), (.070, .150), (.098, .085), (.088, -.010), (.052, -.130), (0, -.255), (-.052, -.130), (-.088, -.010), (-.098, .085)], .026, True)
    # A bow in the left hand, its string, and an arrow when it is drawn (that one the shader hides by itself).
    bow = [(-.075, .345), (-.040, .270), (-.004, .140), (.004, 0), (-.004, -.140), (-.040, -.270), (-.075, -.345)]
    f.tube([(x + u, y + w, -z, .0045 + .006 * (1 - abs(w) / .36), .0045 + .005 * (1 - abs(w) / .36)) for u, w in bow], 6, BOW_, BOW, RAW, WOOD, BROWN * 1.1)
    f.tube([(x - .075, y + .345, -z, .0017, .0017), (x - .075, y, -z, .0017, .0017), (x - .075, y - .345, -z, .0017, .0017)], 4, BOW_, STRING, RAW, CLOTH, rgb(200, 190, 160), dense=1, flow=lambda p, s: (np.abs(p[:, 1] - y) < .02) * 1.0)
    # The quiver on the back, with its arrows.
    a, b = V([-.078, .600, -.040]), V([-.098, .815, .062])
    d = (b - a) / np.linalg.norm(b - a)
    f.tube([(*a, .022, .022), (*((a + b) / 2), .027, .027), (*b, .030, .030)], 9, QUIVER, CHEST, HIDE, LEATHER, dense=1, shut=(True, False), thin=True)
    r = np.random.default_rng(5)
    for i in range(6 if f.near else 2):
        o = b + V([r.uniform(-.015, .015), 0, r.uniform(-.015, .015)])
        f.rod(o - d * .05, o + d * .055, .003, QUIVER, CHEST, RAW, WOOD, BROWN, sides=4)
        f.tube([(*(o + d * .030), .010, .002), (*(o + d * .070), .010, .002)], 4, QUIVER, CHEST, RAW, CLOTH, rgb(206, 200, 186) if i % 3 else rgb(150, 50, 40), dense=1)


# A horse, and what may be on it.
CAPARISON, SADDLE, BARDING, BLANKET = range(4)


def horse(f):
    h = lambda rows: [(x, y, 0, a, b) for x, y, a, b in rows]
    f.tube(h([(-.430, .730, .050, .040), (-.400, .725, .112, .094), (-.300, .715, .148, .122), (-.130, .690, .150, .128), (.050, .680, .150, .124), (.210, .695, .152, .112), (.300, .715, .115, .082), (.340, .725, .060, .045)]), 14, ALWAYS, HBODY, MARE, FLESH, front=(0, 1, 0))
    nod = lambda p: (HNECK, step(.22, .36, p[:, 0] * .75 + (p[:, 1] - .72) * .55 + .06))
    f.tube(h([(.200, .740, .125, .076), (.300, .830, .112, .064), (.390, .930, .088, .052), (.460, 1.020, .070, .044), (.505, 1.075, .052, .040)]), 11, ALWAYS, HBODY, MARE, FLESH, bend=nod, front=(-.7, .7, 0))
    f.tube(h([(.470, 1.085, .044, .036), (.510, 1.080, .058, .046), (.570, 1.035, .052, .042), (.640, .970, .036, .031), (.690, .925, .031, .030), (.712, .905, .022, .024)]), 10, ALWAYS, HNECK, MARE, FLESH, front=(.6, .7, 0), tone=lambda p, s: 1 - .42 * step(.72, .95, s))
    for z in (1, -1):
        f.tube([(.480, 1.120, z * .024, .014, .010), (.486, 1.155, z * .030, .012, .008), (.496, 1.188, z * .030, .002, .002)], 5, ALWAYS, HNECK, MARE, FLESH, dense=1)
        f.orb((.556, 1.055, z * .041), (.012, .010, .006), ALWAYS, HNECK, RAW, METAL, sides=6, rows=5, tone=rgb(14, 10, 10))
        # Reins to the rider's hands.
        if f.near:
            f.tube([(.672, .935, z * .032, .003, .004), (.500, .950, z * .056, .003, .004), (.320, .980, z * .050, .003, .004), (.150, .985, z * .015, .003, .004)], 4, SADDLE, HNECK, HIDE, LEATHER, .7, dense=2)
            f.tube([(.628 + .02 * np.sin(a), .985 + .045 * np.cos(a) * .9, .039 * z * np.abs(np.sin(a)) ** .7, .004, .006) for a in np.linspace(0, np.pi, 5)], 4, SADDLE, HNECK, HIDE, LEATHER, .7, dense=1)
    # Its mane falls to one side.
    n = 9 if f.near else 5
    g = V([[(np.interp(s, [0, .5, 1], [.235, .375, .530]) - .02 * t, np.interp(s, [0, .5, 1], [.862, 1.035, 1.140]) - (.115 - .02 * np.cos(s * 40)) * t, .012 + (.075 - .02 * s) * np.sin(min(t * 1.4, 1) * np.pi / 2)) for t in (0, .5, 1)] for s in np.linspace(0, 1, n)])
    f.sheet(g, ALWAYS, HBODY, MANE, STRANDS, thick=.012, toward=(.3, .9, -1), bone2=HNECK, w=np.repeat(step(.1, .6, np.linspace(0, 1, n))[:, None], 3, 1))
    f.tube([(-.420, .800, 0, .020, .022), (-.480, .770, 0, .030, .030), (-.520, .640, 0, .036, .038), (-.520, .480, 0, .030, .034), (-.505, .360, 0, .008, .010)], 8, ALWAYS, HTAIL, MANE, STRANDS, flow=lambda p, s: s)
    # Legs: two bones each, numbered from the right fore on: thigh, shank.
    for i, (x, z, fore) in enumerate(((.225, .078, 1), (.225, -.078, 1), (-.300, .080, 0), (-.300, -.080, 0))):
        top, knee = .660, (.330 if fore else .360)
        r = ((.075, .050), (.052, .038), (.036, .030), (.034, .028), (.021, .019), (.027, .023)) if fore else ((.105, .055), (.078, .044), (.040, .030), (.036, .027), (.021, .019), (.028, .023))
        line = [(x, top, z * .9), (x, .500, z), (x, knee + .045, z), (x, knee - .010, z), (x, .160, z), (x, .062, z)]
        f.tube([(*c, a, b) for c, (a, b) in zip(line, r)], 8, ALWAYS, HLEG + i * 2, MARE, FLESH, bend=joint(HLEG + i * 2 + 1, knee, .03), tone=lambda p, s: 1 - .45 * step(.55, .9, s))
        f.tube([(x, .062, z, .025, .022), (x + .008, .030, z, .032, .028), (x + .012, .004, z, .037, .032)], 8, ALWAYS, HLEG + i * 2 + 1, RAW, LEATHER, rgb(44, 36, 32), dense=1)
    # Saddle, girth, and a cloth under it; for some a long one in the town's colour, or plates.
    f.tube([(-.170, .853, 0, .012, .078), (-.140, .890, 0, .014, .066), (-.050, .848, 0, .020, .088), (.040, .868, 0, .016, .062), (.062, .905, 0, .010, .036)], 9, SADDLE, HBODY, HIDE, LEATHER, front=(0, 1, 0))

    def drape(piece, x0, x1, low, more, dye, stuff, tone=1.0, bone2=None, wave=.010):
        n, m = (9, 13) if f.near else (4, 7)
        g = np.zeros((n, m, 3))
        for i, x in enumerate(np.linspace(x0, x1, n)):
            a = np.interp(x, [-.43, -.40, -.30, -.13, .05, .21, .30, .34], [.05, .112, .148, .15, .15, .152, .125, .10]) + more
            b = np.interp(x, [-.43, -.40, -.30, -.13, .05, .21, .30, .34], [.04, .094, .122, .128, .124, .112, .092, .08]) + more
            y = np.interp(x, [-.43, -.30, -.13, .05, .21, .34], [.73, .715, .69, .68, .695, .725])
            for j, u in enumerate(np.linspace(-1, 1, m)):
                t = abs(u) * 1.5
                if t < 1:
                    g[i, j] = (x, y + a * np.cos(t * np.pi / 2), np.sign(u) * b * np.sin(t * np.pi / 2))
                else:
                    g[i, j] = (x, y - (y - low) * (t - 1) * 2, np.sign(u) * (b + (.012 + wave * np.sin(x * 60)) * (t - 1) * 2))
        f.sheet(g, piece, HBODY, dye, stuff, tone, thick=.006, toward=(0, .6, 0))
    drape(BLANKET, -.200, .090, .600, .005, TOWN, CLOTH, .85)
    drape(CAPARISON, -.420, .150, .330, .024, TOWN, CLOTH)
    drape(CAPARISON, .150, .335, .350, .026, TOWN, CLOTH, .95)
    f.tube(h([(.250, .800, .128, .088), (.340, .885, .112, .076), (.420, .975, .090, .064), (.480, 1.050, .076, .056)]), 10, CAPARISON, HBODY, TOWN, CLOTH, .95, bend=nod, front=(-.7, .7, 0), shut=(False, False), thin=True)
    f.tube(h([(.270, .700, .130, .096), (.325, .730, .098, .086), (.362, .745, .040, .040)]), 11, BARDING, HBODY, STEEL, METAL, front=(0, 1, 0), shut=(False, True))
    f.tube(h([(.500, 1.115, .030, .038), (.560, 1.068, .034, .036), (.640, 1.000, .024, .028), (.676, .966, .010, .014)]), 8, BARDING, HNECK, STEEL, METAL, front=(.6, .7, 0))


def cart(f):
    """A handcart before whoever pushes it, with sacks and a barrel."""
    wood = rgb(134, 98, 62)
    at, y = .640, .400

    def board(a, b, c, tone):
        a, b = V(a, float), V(b, float)
        p = V([(x, q, z) for x in (a[0], b[0]) for q in (a[1], b[1]) for z in (a[2], b[2])])
        t = [(0, 1, 3), (0, 3, 2), (4, 6, 7), (4, 7, 5), (0, 4, 5), (0, 5, 1), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 5, 7), (1, 7, 3)]
        # Each side its own corners, so that edges stay sharp.
        t = V(t)
        f.add(p[t.ravel()], np.arange(36).reshape(-1, 3), ALWAYS, HBODY, RAW, WOOD, wood * tone, out=(a + b) / 2)
    board((at - .24, y - .085, -.165), (at + .24, y - .070, .165), 0, .9)
    for i in range(3 if f.near else 1):
        h = .056 if f.near else .17
        o = y - .068 + i * .060
        for z in (1, -1):
            board((at - .25, o, z * .176 - .008), (at + .25, o + h, z * .176 + .008), 0, 1 - .09 * (i % 2))
        for x in (1, -1):
            board((at + x * .246 - .008, o, -.17), (at + x * .246 + .008, o + h, .17), 0, .95 - .09 * (i % 2))
    for z in (1, -1):
        for x in (-.235, 0, .235):
            board((at + x - .010, y - .10, z * .188 - .007), (at + x + .010, y + .125, z * .188 + .007), 0, .8)
        f.rod((at - .10, y - .078, z * .130), (.215, .530, z * .130), .0125, ALWAYS, HBODY, RAW, WOOD, wood * .85, .0105)
        f.rod((at - .185, y - .08, z * .150), (at - .200, .02, z * .150), .010, ALWAYS, HBODY, RAW, WOOD, wood * .7)
        n = 16 if f.near else 9
        c = V([at, .190, z * .215])
        ring = lambda r: [(c[0] + np.cos(a) * r, c[1] + np.sin(a) * r, c[2]) for a in np.linspace(0, 2 * np.pi, n + 1)]
        f.tube([(*q, .013, .011) for q in ring(.172)], 5, ALWAYS, WHEEL, RAW, WOOD, wood * .72, dense=1, shut=(False, False), front=(0, 0, 1)) if f.near else f.tubes_far(ring(.172), wood * .72)
        if f.near:
            f.tube([(*q, .004, .012) for q in ring(.187)], 4, ALWAYS, WHEEL, RAW, METAL, STEELY * .5, dense=1, shut=(False, False), front=(0, 0, 1))
        for k in range(8 if f.near else 3):
            a = np.pi * 2 * k / 8 if f.near else np.pi * k / 3
            o = V([np.cos(a), np.sin(a), 0])
            f.rod(c + (o * .02 if f.near else -o * .165), c + o * .165, .0075, ALWAYS, WHEEL, RAW, WOOD, wood * .8, sides=5)
        f.rod(c - [0, 0, .022], c + [0, 0, .022], .024, ALWAYS, WHEEL, RAW, WOOD, wood * .65, sides=8)
    f.rod((at, .190, -.21), (at, .190, .21), .012, ALWAYS, HBODY, RAW, WOOD, wood * .6)
    sack = rgb(178, 150, 106)
    for x, u, z, r, k in ((-.13, .06, -.075, .085, 1.0), (-.11, .07, .080, .080, .9), (.03, .055, -.070, .082, .95), (-.05, .155, .000, .080, 1.05)):
        f.tube([(at + x - r, y + u - .015, z, r * .45, r * .5), (at + x - r * .4, y + u, z, r * .80, r * .92), (at + x + r * .5, y + u, z, r * .78, r * .88), (at + x + r * 1.05, y + u + .012, z, r * .30, r * .34), (at + x + r * 1.30, y + u + .020, z, r * .36, r * .40)], 9, ALWAYS, HBODY, RAW, CLOTH, sack * k, front=(0, 1, 0))
    f.tube([(at + .150, y - .065, .045, .070, .070), (at + .150, y + .040, .045, .084, .084), (at + .150, y + .145, .045, .070, .070)], 12, ALWAYS, HBODY, RAW, WOOD, wood * 1.05)
    for u in (-.02, .10):
        f.tube([(at + .150, y + u - .008, .045, .083, .083), (at + .150, y + u + .008, .045, .083, .083)], 12, ALWAYS, HBODY, RAW, METAL, STEELY * .5, dense=1, shut=(False, False))


def tubes_far(f, line, tone):
    """A wheel's rim from far."""
    n = len(line) - 1
    q = V(line)
    c = q[:-1].mean(0)
    i = c + (q - c) * .82
    g = np.stack([q, i], 1)
    f.sheet(g, ALWAYS, WHEEL, RAW, WOOD, tone, thick=.02, toward=c - [0, 0, 1])


Folk.tubes_far = tubes_far
SHAPES = [('worker', worker), ('fighter', fighter), ('horse', horse), ('cart', cart)]


def picture(path):
    """Some of them side by side as they stand at rest, for whoever makes them."""
    from PIL import Image
    import solid
    dyes = {MAIN: rgb(74, 92, 130), OTHER: rgb(176, 160, 130), HAIR: rgb(90, 58, 36), SKIN: rgb(206, 156, 122), HOSE: rgb(92, 78, 64), HIDE: rgb(104, 68, 42), STEEL: rgb(160, 164, 172), TOWN: rgb(140, 40, 44), MARE: rgb(110, 70, 44), MANE: rgb(40, 30, 26)}
    W = [('worker', w) for w in ([TUNIC, SLEEVES, SHORN, BEARD, SATCHEL, AXE], [TUNIC, ROLLED, JERKIN, STRAW_HAT, SHORN, HOE], [GOWN, SLEEVES, APRON, SCARF], [GOWN, ROLLED, BUN, BASKET], [TUNIC, SLEEVES, HOOD, LOG], [TUNIC, ROLLED, APRON, COIF, FULL_BEARD, HAMMER], [TUNIC, SLEEVES, FELT_HAT, LONG, SHAWL, PICK, SASH], [TUNIC, SLEEVES, SHORN, SACK], [GOWN, SLEEVES, APRON, SCARF, TRAY], [TUNIC, ROLLED, SHORN, MUG], [GOWN, ROLLED, BUN, BROOM], [GOWN, ROLLED, APRON, COIF, LADLE])]
    W += [('fighter', w) for w in ([GAMBESON, KETTLE, SPEAR, ROUND, STUBBLE], [GAMBESON, HAUBERK, MAIL_SLEEVES, TABARD, NASAL, AVENTAIL, SPEAR, KITE], [HAUBERK, GAMBESON, PLATE, PAULDRONS, BRACERS, GREAVES, BASCINET, AVENTAIL, HALBERD, SWORD], [GAMBESON, TABARD, PLATE, PAULDRONS, GREAVES, BRACERS, GREAT_HELM, PLUME, GORGET, HEATER, SWORD, SOLDIERS_CLOAK],
                                   [GAMBESON, HOODED, BRACERS, BOW_, QUIVER], [GAMBESON, FURS, HAIR_UNDER, STUBBLE, HALBERD, SWORD])] + [('horse', [SADDLE, BLANKET]), ('horse', [CAPARISON, BARDING]), ('cart', [])]
    tiles = []
    made = {n: [m.packed() for m in build(n)] for n in ('worker', 'fighter', 'horse', 'cart')}
    for name, wears in W:
        for level, angles in ((0, (.7, 2.6)), (1, (.7,))):
            out, t = made[name][level]
            piece = out['b'][:, 3]
            on = np.isin(piece, wears + [ALWAYS])
            on[:4] = False
            t = t.astype(int)
            t = t[on[t].all(1)]
            p, n, c = out['p'][:, :3] / ONE, out['n'][:, :3] / 127.0, out['c'][:, :3] / 127.5
            c = c * V([dyes.get(d, V([1.0, 1, 1])) for d in out['d'][:, 0]])
            # At rest the feet are below the ground: that is as it should be.
            for a in angles:
                d = V([np.cos(a) * .92, .38, np.sin(a) * .92])
                deep, who, at = solid.seen(p, t, d, 330)
                sun = V([.75, .62, .2]) / np.linalg.norm([.75, .62, .2])
                sun = V([d[0] * .8 - d[2] * .5, .7, d[2] * .8 + d[0] * .5])
                sun /= np.linalg.norm(sun)
                l = np.maximum(n @ sun, 0) * .85 + .38 * out['n'][:, 3] / 127.0
                face = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]) @ d
                col = (c * l[:, None])[t].mean(1)
                col[face < 0] = (1, 0, 1)
                im = np.full(who.shape + (3,), .42)
                im[who >= 0] = col[who[who >= 0]]
                im = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
                box = Image.new('RGB', (230, 440), (107, 107, 107))
                box.paste(im, ((230 - im.width) // 2, max(0, 436 - im.height)))
                tiles.append(box)
    n = 12
    out = Image.new('RGB', (230 * n, 440 * ((len(tiles) + n - 1) // n)))
    for i, im in enumerate(tiles):
        out.paste(im, (i % n * 230, i // n * 440))
    out.save(path)


def build(name):
    make = dict(SHAPES)[name]
    out = []
    for near in (True, False):
        f = Folk(near)
        make(f)
        out.append(f)
    return out


def main():
    folder = os.path.join(sys.argv[1], 'folk')
    os.makedirs(folder, exist_ok=True)
    from heavies import heavy
    from mages import mage
    for name, make in SHAPES + [('mage', mage), ('heavy', heavy)]:
        for level, near in enumerate((True, False)):
            f = Folk(near)
            make(f)
            out, t = f.packed()
            out.tofile(os.path.join(folder, f'{name}.{level}.v'))
            t[:2].tofile(os.path.join(folder, f'{name}.{level}.s.i'))
            t[2:].tofile(os.path.join(folder, f'{name}.{level}.i'))
            print(name, level, len(out), len(t))
        for end in ('v', 'i', 's.i'):
            if os.path.exists(os.path.join(folder, f'{name}.2.{end}')):
                os.remove(os.path.join(folder, f'{name}.2.{end}'))
    # A third, for when they are small, and the second without what nobody would miss.
    import fewer
    fewer.people(folder)
    # As they were made, for the forge, which puts the pieces it changed the shape of into the game's own:
    # `node workshop/forge/store.mjs`.
    import shutil
    bodies = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'bodies')
    os.makedirs(bodies, exist_ok=True)
    for name in os.listdir(folder):
        if name.endswith('.v'):
            shutil.copy(os.path.join(folder, name), bodies)
    if len(sys.argv) > 2:
        picture(sys.argv[2])


if __name__ == '__main__':
    main()
