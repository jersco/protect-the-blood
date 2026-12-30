"""Makes the people of the towns, their soldiers, their horses and carts as shapes that `scene/shader/person.blood` dresses and moves.

    python3 folk.py ASSETS [PICTURE]

A person is one high: x is ahead, y up, z to their right. All that anybody may wear or carry is in the shape at once, in
pieces, and a person's record says which of the pieces they have on (`scene/folk.blood` chooses). Every corner knows the
two bones it hangs on; they stand at rest here with arms and legs straight down, and the shader bends them."""
import os
import sys

import numpy as np

import drapes
from life import V, fine, normals, rgb, step

ONE = 16384.0
# The bones, as scene/shader/person.blood numbers them.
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
# Seen from above and from afar a body has to be stouter than life to have any weight: heads, hands, feet and limbs are so
# many times as large as they would be. `scene/shader/person.blood` finds the face by HEADS and CHIN (`face_at`).
HEADS, CHIN, HANDS, FEET, LIMBS, RAGGED = 1.10, .880, 1.12, 1.10, 1.04, 1.70
ALWAYS = 31


def wild(p, k):
    """A throw between -1 and 1 for each place, the same for corners that lie on one another."""
    return (np.sin(np.round(p * 4096) @ V([12.9898, 78.233, 37.719]) + k * 19.19) * 43758.5453) % 1 * 2 - 1


def beaten(p, deep):
    """As the hammer left it: every corner a little beside where it should be."""
    return p + np.stack([wild(p, k) for k in (1, 2, 3)], 1) * deep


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

    def tube(self, rings, sides, piece, bone, dye, stuff, tone=1.0, shut=(True, True), dense=2, bend=None, wave=None, flow=0.0, thin=False, front=(1.0, 0, 0), folds=None, deep=1.0, torn=0.0, shade=9.0, jag=0.0, beat=0.0):
        """Rings (x, y, z, half its depth, half its width) along a line. `bend(p)` gives the second bone and its share.

        `folds` names a table of `drapes.py` for what hangs up and down; they are `deep` times as deep as they fell and darker
        inside. The last ring is `torn` off so far, here more and there less; one of iron has teeth of `jag`, and is `beaten`."""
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
        if folds:
            o = p - mid
            a = np.arctan2(o[:, 2], o[:, 0])
            out = drapes.off(folds, a, p[:, 1], sides, abs(c[0, 1] - c[-1, 1]) / max(m - 1, 1), mid[:, 2].mean() < -.01) * deep
            r = np.hypot(o[:, 0], o[:, 2])
            p[:, [0, 2]] += (o[:, [0, 2]] / np.maximum(r, 1e-6)[:, None]) * np.maximum(out, -.3 * r)[:, None]
            base = tone
            inside = np.clip(1 + shade * out, .62, 1.18)
            tone = lambda q, w: (np.asarray(base(q, w) if callable(base) else base) * (inside if np.ndim(base(q, w) if callable(base) else base) < 2 else inside[:, None]))
        if torn:
            a = np.arctan2(p[:, 2] - mid[:, 2], p[:, 0] - mid[:, 0])
            p[:, 1] += RAGGED * torn * s ** 5 * (.5 + .28 * np.sin(a * 5 + 1.3) + .30 * np.sin(a * 11 + .4) + .22 * np.sin(a * 3 + 4))
        if jag:
            e = slice((m - 1) * sides, m * sides)
            p[e] += d[-1] * (jag * np.where(np.arange(sides) % 2 == 1, 1.0, -.4) * (.7 + .5 * wild(p[e], 5)))[:, None]
        if beat:
            p = beaten(p, beat)
        b2, w = (None, 0.0) if bend is None else bend(p)
        tone = tone(p, s) if callable(tone) else tone
        flow = flow(p, s) if callable(flow) else flow
        self.add(p, t, piece, bone, dye, stuff, tone, b2, w, flow, out=mid)
        if thin:
            # Its inside, for what is open below.
            self.add(p - normals(p, V(t)) * 0.0, V(t)[:, ::-1], piece, bone, dye, stuff, np.asarray(tone) * .45, b2, w, flow, out=2 * p - mid)

    def orb(self, at, r, piece, bone, dye, stuff, sides=12, rows=8, shape=None, tone=1.0, bone2=None, w=0.0, flow=0.0, up=(0, 1, 0), beat=0.0):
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
        p = beaten(q + V(at, float), beat)
        self.add(p, t, piece, bone, dye, stuff, tone(p, d) if callable(tone) else tone, bone2, w(p) if callable(w) else w, flow, out=V(at, float))

    def sheet(self, grid, piece, bone, dye, stuff, tone=1.0, thick=.004, flow=0.0, bone2=None, w=0.0, toward=(0, 0, 0), beat=0.0):
        """A cloth through a grid of points, seen from both sides; `toward` is where its inside looks."""
        g = V(grid, float)
        m, n = g.shape[:2]
        p = beaten(g.reshape(-1, 3), beat)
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
        much = np.where(b1 == HEAD, 1 - w, 0) + np.where(b2 == HEAD, w, 0)
        p = p + (p - [0, CHIN, 0]) * ((HEADS - 1) * much)[:, None]
        k = 4
        out = np.zeros(len(p) + k, np.dtype([('p', '<i2', 4), ('n', 'i1', 4), ('c', 'u1', 4), ('b', 'u1', 4), ('d', 'u1', 4)]))
        # The shadow under them.
        out['p'][:4, :3] = V([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], float) * ONE
        out['b'][:4, 0] = 255
        out['b'][:4, 3] = ALWAYS
        out['p'][k:, :3] = np.round(np.clip(p, -1.99, 1.99) * ONE)
        out['p'][k:, 3] = np.round(np.clip(flow, 0, 1.9) * ONE)
        # The sky is less open under an arm, between the legs, on what looks down.
        open_ = (.62 + .38 * step(-.8, .6, n[:, 1])) * hidden(p, n, b1)
        out['n'][k:, :3] = np.round(n * 127)
        out['n'][k:, 3] = np.round(open_ * 127)
        out['c'][k:, :3] = np.round(np.clip(c, 0, 1.99) * 127.5)
        out['c'][k:, 3] = 255
        out['b'][k:, 0], out['b'][k:, 1], out['b'][k:, 2], out['b'][k:, 3] = b1, b2, np.round(np.clip(w, 0, 1) * 255), piece
        out['d'][k:, 0], out['d'][k:, 1] = dye, stuff
        return out, np.concatenate([[(0, 2, 1), (0, 3, 2)], t + k]).astype('<u2')


def hidden(p, n, bone):
    """How much of the sky a place keeps that others of the same body stand before: between the legs, under the arms, under
    the chin and where the thighs go up under a coat."""
    k = np.ones(len(p))
    side = np.abs(p[:, 2])
    leg = (bone >= RTHIGH) & (bone <= LFOOT)
    k *= np.where(leg, 1 - .45 * step(.030, -.02, side - .042 + .02) * step(.10, .45, p[:, 1]) - .35 * step(.33, .46, p[:, 1]), 1)
    arm = (bone >= RARM) & (bone <= LFORE)
    k *= np.where(arm, 1 - .50 * step(.2, -.8, n[:, 2] * np.sign(p[:, 2])) * step(.54, .72, p[:, 1]), 1)
    trunk_ = (bone == HIPS) | (bone == CHEST)
    k *= np.where(trunk_, 1 - .42 * step(.4, .95, np.abs(n[:, 2])) * step(.56, .70, p[:, 1]) * step(.80, .76, p[:, 1]), 1)
    k *= np.where((bone == HEAD) | trunk_, 1 - .45 * step(.905, .870, p[:, 1]) * step(.815, .845, p[:, 1]), 1)
    return np.maximum(k, .30)


def both(f):
    """Does something for the right side and then for the left."""
    f(1, RTHIGH, RSHIN, RFOOT, RARM, RFORE)
    f(-1, LTHIGH, LSHIN, LFOOT, LARM, LFORE)


def joint(bone2, y, soft):
    """The second bone takes over about the height y."""
    return lambda p: (bone2, step(y + soft, y - soft, p[:, 1]))


# How deep and how wide a trunk is at its heights: hips, a waist drawn in by the belt, ribs, and shoulders with some weight.
TRUNK = [(.470, .000, .055, .073), (.505, -.004, .065, .086), (.545, -.002, .056, .077), (.595, .003, .055, .073), (.655, .009, .067, .089), (.715, .012, .075, .105), (.765, .003, .070, .111), (.800, -.005, .053, .087), (.825, -.004, .035, .042)]


def trunk(low, high, more, lift=0.0):
    """The rings of what is worn round the trunk, from one height to another."""
    t = V(TRUNK)
    ys = [low] + [y for y in t[:, 0] if low + .012 < y < high - .012] + [high]
    return [(np.interp(y, t[:, 0], t[:, 1]), y + lift, 0, np.interp(y, t[:, 0], t[:, 2]) + more, np.interp(y, t[:, 0], t[:, 3]) + more) for y in ys]


def bends(p):
    # The chest turns on the hips at the belt.
    return CHEST, step(.50, .62, p[:, 1])


def body(f, gloved=False):
    """What everybody is under their clothes: breeches of wool that hang over the boots, and bare arms, or gloves."""
    # Well inside of what is worn over it, or it comes through where corners were taken out.
    f.tube(trunk(.470, .825, -.014 if f.near else -.028) + [(.000, .850, 0, .034, .035), (.006, .880, 0, .034, .036)], 12, ALWAYS, HIPS, OTHER, CLOTH, bend=bends, tone=lambda p, s: np.where(p[:, 1] > .80, .9, .8))
    m, h = LIMBS, HANDS

    def side(z, thigh, shin, foot, arm, fore):
        q = lambda r, k=1.0: [(x, y, z * w, a * k, b * k) for x, y, w, a, b in r]
        f.tube(q([(0, .505, .041, .054, .046), (.004, .430, .044, .056, .047), (.005, .345, .044, .050, .043), (.007, .275, .043, .045, .040), (-.002, .230, .043, .049, .043), (-.006, .188, .043, .049, .043), (-.005, .158, .043, .034, .031)], m), 14, ALWAYS, thigh, HOSE, CLOTH, bend=joint(shin, .262, .03), folds='breech', deep=1.5, shade=22)
        f.tube(q([(0, .800, .094, .026, .022), (0, .775, .108, .036, .031), (0, .700, .107, .033, .030), (0, .635, .106, .027, .026), (0, .600, .106, .031, .028), (.002, .540, .106, .026, .023), (.004, .496, .106, .019, .017)], m), 9, ALWAYS, arm, SKIN, FLESH, bend=joint(fore, .627, .025), shut=(True, False))
        hand(f, z, fore, gloved)
        # A boot: its turned down top, a shaft that sags at the ankle, a foot that is broad before, and a sole under it.
        boot = lambda p, s: .80 - .16 * np.sin(p[:, 1] * 260) * (p[:, 1] < .10)
        f.tube(q([(-.004, .172, .042, .044, .041), (-.004, .150, .042, .046, .043), (-.004, .143, .042, .040, .037), (-.004, .110, .042, .037, .034), (-.003, .070, .042, .033, .031), (-.002, .030, .042, .036, .032)], m), 11, ALWAYS, shin, HIDE, LEATHER, boot, shut=(False, False), dense=1)
        l = FEET
        f.tube([(x * l, y, z * w, a, b * l) for x, y, w, a, b in ((-.042, .006, .042, .018, .018), (-.032, .010, .042, .029, .027), (.000, .014, .042, .034, .030), (.036, .001, .045, .021, .033), (.068, -.006, .048, .015, .031), (.092, -.010, .049, .010, .018))], 10, ALWAYS, foot, HIDE, LEATHER, front=(0, 1.0, 0), dense=1, tone=lambda p, s: np.where(p[:, 1] < -.009, .36, .62))
    both(side)
    # The head: brow and sockets, cheekbones over hollow cheeks, a jaw that narrows to the chin.
    f.orb((.010, .935, 0), (.066, .080, .0585), ALWAYS, HEAD, SKIN, FLESH, sides=20, rows=17, shape=lambda d: skull(d) * planes(d)[:, None], tone=lambda p, d: 1 + 2.6 * (planes(d) - 1))
    f.tube([(.062, .957, 0, .006, .007), (.079, .934, 0, .010, .010), (.080, .919, 0, .010, .0135), (.068, .911, 0, .004, .010)], 6, ALWAYS, HEAD, SKIN, FLESH, dense=1)
    if f.near:
        for z in (1, -1):
            f.orb((.002, .934, z * .058), (.013, .020, .008), ALWAYS, HEAD, SKIN, FLESH, sides=6, rows=5, tone=.86)


def hand(f, z, fore, gloved):
    """A fist about whatever it holds: a broad back, four fingers that fold round before it, a thumb across them."""
    dye, stuff, h = (HIDE, LEATHER, HANDS * 1.08) if gloved else (SKIN, FLESH, HANDS)
    x, y, w = HAND[0], HAND[1], z * HAND[2]
    k = .74 if gloved else 1.0

    def fist(d):
        box = 1 / np.maximum(np.maximum(np.abs(d[:, 0]), np.abs(d[:, 1])), np.maximum(np.abs(d[:, 2]), .60)) ** .62
        # The gaps between the fingers, which lie one over the other and close before the palm.
        gaps = 1 - .13 * (np.cos(d[:, 1] * 3 * np.pi) < -.35) * step(.0, .4, d[:, 0])
        return box * gaps
    if f.near:
        f.orb((x + .007, y, w), (.0225 * h, .0265 * h, .0185 * h), ALWAYS, fore, dye, stuff, sides=12, rows=11, shape=fist, tone=lambda p, d: k * (1 - .42 * (np.cos(d[:, 1] * 3 * np.pi) < -.35) * step(.0, .4, d[:, 0])))
        f.tube([(x - .004, y + .020, w - z * .012, .009 * h, .009 * h), (x + .016, y + .022, w - z * .018, .0095 * h, .009 * h), (x + .032, y + .012, w - z * .010, .008 * h, .0075 * h)], 6, ALWAYS, fore, dye, stuff, k, dense=1)
    else:
        f.orb((x + .007, y, w), (.026 * h, .029 * h, .021 * h), ALWAYS, fore, dye, stuff, sides=12, rows=8, tone=k)
    if gloved:
        # A cuff that stands off, over the sleeve.
        f.tube([(.004, .484, w, .021, .019), (.004, .510, w, .029, .027), (.002, .556, w, .038, .035)], 10, ALWAYS, fore, HIDE, LEATHER, .82, shut=(False, False), dense=1, thin=True)
    else:
        f.tube([(.004, .506, w, .0185, .017), (.004, .482, w, .0195, .016)], 8, ALWAYS, fore, dye, stuff, dense=1, shut=(False, False))


def planes(d):
    """The planes of a face, as a share of how far out it lies: for what looks ahead."""
    y, z = d[:, 1], np.abs(d[:, 2])
    at = lambda a, b, r, s: np.exp(-((y - a) / r) ** 2 - ((z - b) / s) ** 2)
    k = .055 * at(.24, .20, .10, .34) - .105 * at(.07, .37, .10, .17) + .050 * at(-.13, .55, .13, .18) - .065 * at(-.42, .50, .17, .17) + .075 * at(-.80, .0, .16, .26) - .040 * at(-.52, .0, .06, .24) + .030 * at(-.42, .0, .10, .20)
    return 1 + k * step(.15, .45, d[:, 0])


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


def skirt(f, piece, dye, stuff, top, hem, more, flare, folds, tone=1.0, sides=24, torn=.030):
    """From the hips down, in the folds it fell in, torn at its hem, and following the legs. `folds` is how deep they are. What
    hangs on the legs is level with their joints at the top (`hung` in scene/shader/person.blood), so all above HIP is the trunk's."""
    top = min(top, HIP[1] + .010)
    (cx, _, _, a, b) = trunk(top, top + .02, more)[0]
    rows = [(cx * (1 - s), top + (hem - top) * s, 0, a + (.012 + flare) * s ** .8, b + flare * .75 * s ** .8) for s in np.linspace(0, 1, (9 if hem < .2 else 7) if f.near else 5)]
    # A long one has room for the deep folds, a short one for those of a coat.
    f.tube(rows, sides, piece, SKIRT, dye, stuff, shut=(False, False), dense=1, thin=True, flow=lambda p, s: s, torn=torn, tone=lambda p, s: np.asarray(tone) * (1 - .30 * step(.75, 1, s)),
           folds='gown' if hem < .2 else 'coat', deep=folds * 1.7, shade=15)


def sleeves(f, piece, dye, stuff, more, to, tone=1.0, cuff=0.0, folds=.8):
    """To the elbow (`to` .60), or to the wrist (.50), where it is gathered into a cuff."""
    def side(z, thigh, shin, foot, arm, fore):
        rings = [(0, .808, .086, .028, .024), (0, .786, .109, .040, .034), (0, .705, .109, .037, .034), (0, .640, .107, .033, .031), (0, .600, .107, .036, .033), (.002, .545, .106, .034, .031), (.004, .520, .106, .024, .022), (.004, .505, .106, .025, .023)]
        r = [(x, y, z * w, (a + more) * LIMBS, (b + more) * LIMBS) for x, y, w, a, b in rings if y >= to - .001]
        x, y, w, a, b = r[-1]
        r[-1] = (x, y, w, a + cuff, b + cuff)
        f.tube(r, 12, piece, arm, dye, stuff, tone, shut=(True, False), bend=joint(fore, .627, .025), thin=cuff > 0, folds='sleeve' if folds else None, deep=folds * 1.35, shade=20)
        if to > .58:
            # Rolled up: a thick wad of it over the elbow.
            f.tube([(0, to + .030, z * .107, .040 + more, .037 + more), (0, to + .012, z * .107, .046 + more, .043 + more), (0, to - .006, z * .107, .040 + more, .037 + more)], 10, piece, arm, dye, stuff, np.asarray(tone) * .9, shut=(False, False), dense=1, bend=joint(fore, .627, .025))
    both(side)


def cloak(f, piece, dye, low, stuff=CLOTH, tone=1.0, wide=.150, torn=.045):
    """Round the shoulders and down the back to the height `low`, clear of the arms, in the folds a hanging one fell in
    (`drapes.hanging`); worn away in points at its hem."""
    # Cloth has to bend: enough rows and folds for that even from farther off.
    m, n = (13, 23) if f.near else (8, 11)
    _, deep = drapes.hanging(m, n)
    s, u = np.linspace(0, 1, m)[:, None] * np.ones(n), np.linspace(-1, 1, n) * np.ones((m, 1))
    a = np.pi + u * np.interp(s, [0, .12, .35, 1], [2.0, 1.85, 1.35, 1.22])
    r = np.interp(s, [0, .07, .14, .32, .6, 1], [.056, .118, .158, .172, .180, wide])
    # Few and wide at the shoulders, more toward the hem.
    fold = np.cos(a * 7 + .5) * .6 + np.cos(a * 11) * .4 * s + .5 * deep
    r = r * (1 + .13 * step(.08, .9, s) * fold)
    y = np.interp(s, [0, .07, .14, .32, 1], [.848, .830, .802, .690, low])
    y[-1] += RAGGED * torn * (.5 + .5 * np.sin(np.arange(n) * 2.4 + 1) * np.cos(np.arange(n) * 1.1)) * (.4 + .6 * (np.arange(n) % 2))
    g = np.stack([np.cos(a) * r * np.interp(s, [0, .14, .32, 1], [.80, .78, .90, .94]) - .008 - .030 * s, y, np.sin(a) * r * 1.02], 2)
    f.sheet(g, piece, CLOAK, dye, stuff, tone * np.clip(1 + .30 * step(.05, .5, s) * fold, .55, 1.2) * (1 - .30 * step(.7, 1, s)), flow=s, toward=(.02, .6, 0))


def bearded(d):
    """Over jaw and lip, thin toward the ears, and open at the mouth."""
    y, z = d[:, 1], np.abs(d[:, 2])
    lip = np.exp(-((y + .36) / .07) ** 2 - (z / .30) ** 2)
    mouth = np.exp(-((y + .50) / .055) ** 2 - (z / .24) ** 2)
    return np.clip(step(-.24, -.42, y + .22 * step(.35, .85, z)) * step(-.15, .15, d[:, 0]) + lip * (d[:, 0] > 0), 0, 1) * (1 - .9 * mouth)


def hood(f, piece, dye, tone=1.0, cape=True):
    """Deep before the face and drawn out to a tail that falls down the back; its cape lies on the shoulders in folds."""
    f.orb((.004, .940, 0), (.066, .080, .0585), piece, HEAD, dye, CLOTH, sides=16, rows=13, tone=lambda p, d: tone * (1 - .55 * step(.42, .62, d[:, 0]) * step(.66, .5, d[:, 1])),
          shape=lambda d: over(WRAPPED, .32 + .10 * step(.1, .5, d[:, 0]) + .45 * step(-.1, -1, d[:, 0]) * step(.0, .6, d[:, 1]) + .16 * step(.5, .95, d[:, 1]))(d))
    f.tube([(-.070, .985, 0, .040, .036), (-.108, .955, 0, .028, .026), (-.122, .890, 0, .019, .018), (-.126, .815, 0, .012, .012), (-.122, .760, 0, .004, .004)], 7, piece, HEAD, dye, CLOTH, tone=lambda p, s: tone * (1 - .25 * s))
    if cape:
        f.tube([(.004, .872, 0, .054, .054), (.000, .846, 0, .064, .080), (-.002, .808, 0, .088, .134), (-.002, .765, 0, .100, .160), (0, .716, 0, .104, .166)], 18, piece, CHEST, dye, CLOTH, tone=lambda p, s: tone * (1 - .32 * step(.7, 1, s) - .16 * (np.cos(np.arctan2(p[:, 2], p[:, 0]) * 7) < -.2) * s), shut=(False, False), thin=True, torn=.062,
               wave=lambda a, s: 1 + .07 * s * np.cos(a * 7) + .05 * s * np.cos(a * 3 + 1), bend=lambda p: (HEAD, step(.84, .875, p[:, 1])))


def brimmed(f, piece, dye, stuff, brim, crown, high, droop=.0, tone=1.0, peak=1.0, worn=0.0):
    """A hat: its crown and a brim round it, that has been sat on where it is `worn`."""
    y = .968
    f.tube([(.004, y - .004, 0, .076, .069), (.003, y + high * .55, 0, .071 * crown, .064 * crown), (-.004 - worn, y + high, 0, .046 * crown * peak, .042 * crown * peak)], 14, piece, HEAD, dye, stuff, tone, shut=(False, True))
    f.tube([(.004, y - .002, 0, .078, .071), (.004, y + .012, 0, .077, .070)], 14, piece, HEAD, dye, stuff, np.asarray(tone) * .55, dense=1, shut=(False, False))
    n = 18 if f.near else 9
    a = 2 * np.pi * np.arange(n + 1) / n
    sag = lambda x: worn * (.9 * np.cos(x * 2 + .6) + .7 * np.sin(x * 3) + .4 * np.cos(x))
    g = V([[(np.cos(x) * r * 1.04 + .004, h + sag(x) * k, np.sin(x) * r) for x in a] for r, h, k in ((.060, y + .004, 0), ((.066 + brim) * .5 + .01, y - droop * .35, .4), (.066 + brim, y - droop, 1))])
    # Its edge is frayed.
    g[-1] *= 1 + worn * np.where(np.arange(n + 1) % 2, 1, -1)[:, None] * [5, .35, 5]
    f.sheet(g, piece, HEAD, dye, stuff, np.asarray(tone), thick=.008, toward=(0, y - .5, 0))


def belt(f, piece, more, buckle=True, tone=.62, pouch=True):
    """Of leather, drawn so tight that the cloth stands out over and under it, with its end hanging and a pouch on it."""
    f.tube([(x, y, z, a, b) for x, y, z, a, b in trunk(.536, .570, more)], 16, piece, HIPS, HIDE, LEATHER, tone, dense=1, shut=(False, False), bend=bends)
    if buckle:
        f.orb((.056 + more, .553, .006), (.007, .017, .015), piece, HIPS, RAW, METAL, sides=6, rows=4, tone=rgb(84, 72, 52))
    if f.near:
        f.tube([(.058 + more, .548, -.018, .004, .009), (.066 + more, .510, -.022, .004, .009), (.068 + more, .462, -.020, .003, .008)], 5, piece, SKIRT, HIDE, LEATHER, tone, dense=1)
    if pouch:
        f.orb((.020, .522, .088 + more), (.030, .034, .018), piece, HIPS, HIDE, LEATHER, sides=8, rows=6, tone=lambda p, d: tone * (1.35 - .5 * (d[:, 1] > .1)), shape=lambda d: 1 / np.maximum(np.abs(d[:, 0]), np.maximum(np.abs(d[:, 1]), .6)) ** .5)


# The pieces of those who work. The numbers are the bits of a record's `wears`.
TUNIC, GOWN, APRON, JERKIN, HOOD, STRAW_HAT, COIF, FELT_HAT, SHORN, LONG, SCARF, BEARD, SHAWL, SLEEVES, ROLLED, SATCHEL, AXE, HOE, HAMMER, PICK, LOG, SACK, BASKET, BUN, FULL_BEARD, SASH, MUG, LADLE, BROOM, TRAY = range(30)
STEELY, BROWN = rgb(74, 74, 76), rgb(66, 50, 36)


def blouse(low, high, more):
    """A trunk whose cloth hangs over the belt."""
    return [(x, y, z, a + .011 * np.exp(-((y - .592) / .020) ** 2), b + .011 * np.exp(-((y - .592) / .020) ** 2)) for x, y, z, a, b in fine(V(trunk(low, high, more)), 2)]


def worker(f):
    body(f)
    # A tunic to the middle of the thigh; a gown to the ankle.
    for piece, hem, flare, folds in ((TUNIC, .310, .016, .95), (GOWN, .070, .070, .80)):
        f.tube(blouse(.474, .815, .012), 20, piece, HIPS, MAIN, CLOTH, bend=bends, shut=(False, False), folds='coat', deep=1.0, shade=11)
        skirt(f, piece, MAIN, CLOTH, .552, hem, .014, flare, folds, torn=.052)
    # Rags wound about the shins.
    for z, shin in ((1, RSHIN), (-1, LSHIN)):
        f.tube([(-.004, .040, z * .042, .039, .036), (-.004, .110, z * .042, .041, .038), (-.004, .185, z * .042, .052, .046), (-.002, .218, z * .043, .050, .044)], 11, TUNIC, shin, RAW, CLOTH, lambda p, s: rgb(104, 92, 74) * (.55 + .50 * (np.sin(p[:, 1] * 190 + np.arctan2(p[:, 2] - z * .042, p[:, 0])) > -.3))[:, None], dense=3, shut=(False, False))
    # The neck of a shirt under it.
    f.tube([(.002, .812, 0, .052, .062), (.004, .838, 0, .044, .046), (.006, .852, 0, .041, .042)], 12, TUNIC, CHEST, OTHER, CLOTH, .72, shut=(False, False), dense=1)
    belt(f, TUNIC, .017)
    belt(f, GOWN, .016, tone=.55, pouch=False)
    f.tube([(x, y, z, a, b) for x, y, z, a, b in trunk(.528, .578, .021)], 16, SASH, HIPS, TOWN, CLOTH, shut=(False, False), bend=bends, wave=lambda a, s: 1 + .05 * np.sin(s * 14 + a * 2))
    # Its ends hang at the side.
    for x, low in ((.010, .400), (.034, .430)):
        f.tube([(x, .555, -.098, .012, .008), (x + .004, .500, -.112, .013, .006), (x + .010, low, -.118, .017, .004)], 6, SASH, SKIRT, TOWN, CLOTH, tone=lambda p, s: 1 - .3 * s, flow=lambda p, s: s, dense=1)
    sleeves(f, SLEEVES, MAIN, CLOTH, .004, .505, cuff=.003)
    sleeves(f, ROLLED, MAIN, CLOTH, .005, .600, cuff=.004)
    # Rags about the bare forearms.
    for z, arm in ((1, RFORE), (-1, LFORE)):
        f.tube([(.001, .585, z * .107, .036, .033), (.002, .550, z * .106, .034, .031), (.003, .512, z * .106, .029, .027)], 9, ROLLED, arm, RAW, CLOTH, lambda p, s: rgb(98, 86, 68) * (.55 + .50 * (np.sin(p[:, 1] * 210 + np.arctan2(p[:, 2] - z * .106, p[:, 0])) > -.3))[:, None], dense=2, shut=(False, False))
    # A vest of leather, open before the chest.
    f.tube(trunk(.470, .806, .024), 18, JERKIN, HIPS, HIDE, LEATHER, bend=bends, shut=(False, False), thin=True, tone=lambda p, s: .92 - .55 * (np.abs(p[:, 2]) < .014) * (p[:, 0] > 0), folds='coat', deep=.25)
    for z in (1, -1):
        f.tube([(.000, .806, z * .100, .050, .020), (.000, .794, z * .118, .052, .016), (.000, .776, z * .128, .044, .010)], 9, JERKIN, CHEST, HIDE, LEATHER, .78, dense=1)
    # An apron: before the belly on the hips, and from there on it hangs before the legs.
    m = 9 if f.near else 5
    u = np.linspace(-1, 1, m)
    tone = lambda s: [1.02 * (1 - .24 * (.3 + .7 * s) * (np.cos(z * 9) < 0) - .35 * s ** 3) for z in u]
    g = V([[(np.cos(z * 1.02) * (a + .004) + x, y, np.sin(z * 1.02) * (b + .004)) for z in u] for x, y, _, a, b in trunk(.486, .580, .026)[::-1]])
    f.sheet(g, APRON, HIPS, OTHER, CLOTH, V([tone(0)] * len(g)), toward=(-1, .5, 0))
    s_ = np.linspace(0, 1, m)
    g = V([[(.050 + .046 * np.cos(z * 1.02) + .050 * s ** .7 + .009 * s ** .6 * np.cos(z * 9), HIP[1] + .010 - (.262 + .014 * np.cos(z * 8)) * s, np.sin(z * 1.02) * .108 + z * .012 * s) for z in u] for s in s_])
    f.sheet(g, APRON, SKIRT, OTHER, CLOTH, V([tone(s) for s in s_]), flow=s_[:, None] * np.ones(m), toward=(-1, .5, 0))
    f.tube(trunk(.566, .584, .024), 14, APRON, HIPS, OTHER, CLOTH, .8, dense=1, shut=(False, False), bend=bends)
    hood(f, HOOD, TOWN)
    brimmed(f, STRAW_HAT, RAW, STRAW, .070, 1.0, .062, .026, rgb(104, 84, 54), .80, worn=.014)
    brimmed(f, FELT_HAT, HIDE, CLOTH, .042, 1.0, .082, .004, .9, .62, worn=.013)
    f.orb((.010, .938, 0), (.066, .080, .0585), COIF, HEAD, OTHER, CLOTH, sides=14, rows=10, tone=.85, shape=over(lambda d: step(-.02, .06, d[:, 1] * .9 - d[:, 0] * .62 + .22) * step(-.75, -.55, d[:, 1]), .09))
    # Hair: cropped, to the shoulders, in a knot; a cloth about the head; beards.
    f.orb((.008, .938, 0), (.066, .080, .0585), SHORN, HEAD, HAIR, STRANDS, sides=14, rows=10, shape=over(HAIRED, .085))
    f.orb((.008, .938, 0), (.066, .080, .0585), LONG, HEAD, HAIR, STRANDS, sides=14, rows=10, shape=over(HAIRED, .12))
    f.tube([(-.034, .955, 0, .030, .052), (-.044, .900, 0, .028, .056), (-.046, .850, 0, .024, .056), (-.052, .795, 0, .016, .046)], 9, LONG, HEAD, HAIR, STRANDS, tone=lambda p, s: 1 - .2 * s)
    f.orb((.008, .938, 0), (.066, .080, .0585), BUN, HEAD, HAIR, STRANDS, sides=14, rows=10, shape=over(HAIRED, .085))
    f.orb((-.068, .972, 0), (.026, .026, .028), BUN, HEAD, HAIR, STRANDS, sides=8, rows=6, tone=.9)
    f.orb((.006, .938, 0), (.066, .080, .0585), SCARF, HEAD, TOWN, CLOTH, sides=14, rows=10, shape=over(lambda d: 1 - step(.50, .66, d[:, 0]) * step(.70, .55, d[:, 1]), .13))
    f.tube([(-.040, .900, 0, .034, .050), (-.050, .860, 0, .026, .058), (-.060, .810, 0, .010, .036)], 8, SCARF, HEAD, TOWN, CLOTH, .9)
    chin = bearded
    f.orb((.012, .935, 0), (.066, .080, .0585), BEARD, HEAD, HAIR, STRANDS, sides=14, rows=12, shape=over(chin, .10))
    f.orb((.012, .935, 0), (.066, .080, .0585), FULL_BEARD, HEAD, HAIR, STRANDS, sides=14, rows=12, shape=over(chin, .20))
    f.tube([(.052, .892, 0, .030, .044), (.064, .862, 0, .026, .040), (.066, .825, 0, .017, .026), (.062, .790, 0, .005, .008)], 9, FULL_BEARD, HEAD, HAIR, STRANDS, tone=lambda p, s: 1 - .15 * s)
    cloak(f, SHAWL, OTHER, .400, tone=.85, wide=.185)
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
    bark, wood = rgb(96, 70, 48), rgb(148, 116, 76)
    for a, b, r in (((-.33, .876, .098), (.30, .856, .104), .037), ((-.28, .930, .074), (.24, .915, .082), .029)):
        f.tube([(*a, r * 1.02, r * 1.02), (*((V(a) + V(b)) / 2), r, r), (*b, r * .92, r * .92)], 9, LOG, CHEST, RAW, WOOD, tone=bark, dense=1, shut=(False, False))
        d = (V(b) - V(a)) / np.linalg.norm(V(b) - V(a))
        for e, k in ((V(a), r * 1.0), (V(b), r * .90)):
            f.tube([(*(e - d * .004), k, k), (*(e + d * .004), k, k)], 9, LOG, CHEST, RAW, WOOD, tone=wood, dense=1)
    f.tube([(-.118, .610, 0, .050, .062), (-.146, .650, 0, .088, .108), (-.150, .730, 0, .094, .112), (-.130, .800, 0, .066, .080), (-.090, .856, .040, .026, .030), (-.060, .886, .060, .030, .036)], 11, SACK, CHEST, RAW, CLOTH, tone=lambda p, s: rgb(124, 104, 76) * (1 - .25 * (s > .74) * (s < .9))[:, None])
    f.tube([(-.118, .575, 0, .052, .070), (-.124, .640, 0, .062, .084), (-.128, .760, 0, .070, .096), (-.128, .772, 0, .064, .090), (-.126, .748, 0, .058, .082)], 12, BASKET, CHEST, RAW, STRAW, rgb(104, 78, 48), shut=(True, False), dense=1)
    r = np.random.default_rng(3)
    for i in range(9 if f.near else 3):
        f.orb((-.126 + r.uniform(-.034, .034), .760 + r.uniform(0, .02), r.uniform(-.055, .055)), .024, BASKET, CHEST, RAW, FLESH, sides=6, rows=5, tone=[rgb(112, 44, 32), rgb(124, 96, 44), rgb(78, 92, 48)][i % 3])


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
    from iron import SOOT, bands, panel, shoulder, spike, strips, studs
    body(f, gloved=True)
    # A padded coat with a skirt.
    f.tube(blouse(.474, .822, .015), 18, GAMBESON, HIPS, OTHER, QUILT, bend=bends, shut=(False, False), folds='coat', deep=.25, tone=.92)
    skirt(f, GAMBESON, OTHER, QUILT, .552, .345, .015, .016, .40, .92)
    sleeves(f, GAMBESON, OTHER, QUILT, .006, .505, .92, cuff=.002, folds=.6)
    # A collar that stands.
    f.tube([(.000, .806, 0, .060, .074), (.002, .838, 0, .050, .054), (.004, .858, 0, .050, .052)], 12, GAMBESON, CHEST, OTHER, QUILT, .8, shut=(False, False), dense=1, thin=True)
    # Mail over it, to the knee, slit to ride.
    f.tube(blouse(.474, .826, .021), 18, HAUBERK, HIPS, STEEL, MAIL, .62, bend=bends, shut=(False, False), folds='coat', deep=.25)
    skirt(f, HAUBERK, STEEL, MAIL, .552, .305, .024, .026, .45, .62, torn=.022)
    sleeves(f, MAIL_SLEEVES, STEEL, MAIL, .012, .585, .62, cuff=.006, folds=.4)
    # The town's colour over that, without sleeves.
    for way in (1, -1):
        panel(f, TABARD, TOWN, blouse(.490, .812, .036)[::-1], .92, 51 + way, way, bend=bends)
    for way, low in ((1, .225), (-1, .240)):
        strips(f, TABARD, TOWN, way, .100, .098, HIP[1] + .012, low, 4, 21 + way, spread=.066, uneven=.110)
    for piece, more in ((GAMBESON, .021), (HAUBERK, .027), (TABARD, .042)):
        belt(f, piece, more)
    # Plates one over the other with teeth at their edges, and a keel down the middle.
    keel = lambda a, s: 1 + .13 * np.maximum(np.cos(a), 0) ** 8
    bands(f, [(.812, .690, .078, .094, .134, .152, .008), (.712, .628, .122, .136, .126, .138, .008), (.650, .556, .112, .126, .104, .120, .004)], PLATE, HIPS, wave=keel, bend=bends)
    bands(f, [(.566, .505, .102, .120, .126, .148, .002)], PLATE, HIPS, jag=.020, tone=.56)
    studs(f, [(np.cos(a) * c + .008, y, np.sin(a) * d) for y, c, d in ((.706, .132, .150), (.570, .108, .124)) for a in np.arange(-1.2, 1.3, .48)], .0065, PLATE, HIPS, look=(0, .66, 0))

    def side(z, thigh, shin, foot, arm, fore):
        # Broken lames on the shoulders, spiked; a cuff of leather with splints of iron on it; a greave with teeth.
        shoulder(f, z, PAULDRONS, arm, large=1.06 if z > 0 else .90, lames=2, spikes=3 if z > 0 else 1, seed=11 + int(z))
        f.tube([(.004, .506, z * .106, .036, .034), (.003, .540, z * .106, .043, .041), (.002, .604, z * .106, .053, .050)], 11, BRACERS, fore, HIDE, LEATHER, lambda p, s: .62 + .2 * s, dense=1, shut=(False, False), jag=.012, thin=True)
        for a in (-.7, .3, 1.3):
            c, q = np.cos(a), np.sin(a) * z
            f.tube([(c * .042, .512, z * .106 + q * .040, .006, .013), (c * .052, .560, z * .106 + q * .049, .007, .015), (c * .064, .622, z * .106 + q * .060, .003, .003)], 4, BRACERS, fore, STEEL, METAL, lambda p, s: .65 + .7 * s ** 3, dense=1, front=(c, 0, q), beat=.003)
        f.orb((-.006, .627, z * .110), (.050, .032, .046), BRACERS, arm, STEEL, METAL, tone=.7, sides=8, rows=5, bone2=fore, w=.5, beat=.004)
        f.tube([(-.002, .075, z * .042, .040, .037), (-.006, .150, z * .042, .052, .047), (.002, .240, z * .042, .062, .055)], 11, GREAVES, shin, STEEL, METAL, lambda p, s: .62 + .8 * s ** 6, dense=1, shut=(False, False), jag=.018, beat=.003, thin=True, wave=lambda a, s: 1 + .12 * np.maximum(np.cos(a), 0) ** 4)
        f.orb((.020, .266, z * .043), (.046, .040, .045), GREAVES, thigh, STEEL, METAL, tone=.76, sides=8, rows=5, bone2=shin, w=.5, beat=.004)
        spike(f, (.052, .270, z * .044), (.092, .296, z * .048), .015, GREAVES, thigh, bend=lambda p: (shin, .5))
        # A pelt on the shoulders.
        f.orb((-.010, .802, z * .088), (.092, .056, .084), FURS, CHEST, RAW, FUR, sides=13, rows=8, tone=lambda p, d: rgb(66, 56, 50) * (.8 + .5 * (wild(d, 4) > 0))[:, None], shape=lambda d: 1 + .20 * wild(d, 4) * (d[:, 1] < .7), up=(0, 1, z * .5))
    both(side)
    f.orb((-.040, .826, 0), (.074, .050, .090), FURS, CHEST, RAW, FUR, sides=13, rows=7, tone=rgb(56, 48, 44), shape=lambda d: 1 + .20 * wild(d, 6))
    f.tube([(.000, .808, 0, .074, .094), (.002, .838, 0, .056, .060), (.004, .868, 0, .054, .054)], 14, GORGET, CHEST, STEEL, METAL, lambda p, s: .62 + .8 * s ** 5, shut=(False, False), dense=1, jag=.016, beat=.003, thin=True)
    # Mail that hangs from the helmet about face and neck.
    f.orb((.006, .937, 0), (.066, .080, .0585), AVENTAIL, HEAD, STEEL, MAIL, sides=14, rows=11, tone=.60, shape=over(WRAPPED, .13))
    f.tube([(.004, .885, 0, .055, .055), (.000, .850, 0, .066, .078), (-.002, .812, 0, .092, .134), (0, .766, 0, .106, .160)], 18, AVENTAIL, CHEST, STEEL, MAIL, .60, shut=(False, False), thin=True, torn=.034, wave=lambda a, s: 1 + .03 * s * np.cos(a * 9), bend=lambda p: (HEAD, step(.835, .88, p[:, 1])))
    dent = .0028
    skull_ = (.066, .080, .0585)
    # A round cap hammered out of four, with a long bar before the nose, over a hood that is in rags.
    f.orb((.006, .946, 0), skull_, NASAL, HEAD, STEEL, METAL, sides=14, rows=10, tone=.72, beat=dent, shape=lambda d: over(lambda e: step(-.06, .0, e[:, 1]), .20 + .14 * step(.75, 1, d[:, 1]))(d))
    f.tube([(.004, .950, 0, .080, .073), (.004, .930, 0, .083, .076)], 14, NASAL, HEAD, STEEL, METAL, .95, dense=1, shut=(False, False), thin=True, jag=.009, beat=dent)
    f.tube([(.082, .955, 0, .005, .013), (.094, .925, 0, .005, .010), (.090, .888, 0, .004, .014), (.084, .872, 0, .002, .003)], 5, NASAL, HEAD, STEEL, METAL, .95, dense=1)
    spike(f, (.000, 1.034, 0), (-.012, 1.092, 0), .015, NASAL, HEAD)
    f.orb((.002, .934, 0), skull_, NASAL, HEAD, RAW, CLOTH, sides=13, rows=9, tone=rgb(44, 38, 36), shape=over(WRAPPED, .15))
    f.tube([(.000, .880, 0, .058, .058), (-.002, .842, 0, .078, .094), (-.004, .795, 0, .100, .150)], 14, NASAL, CHEST, RAW, CLOTH, rgb(44, 38, 36), dense=1, shut=(False, False), thin=True, jag=.030, bend=lambda p: (HEAD, step(.84, .875, p[:, 1])))
    # An iron hat with a hacked brim.
    y = .966
    f.tube([(.004, y - .006, 0, .078, .071), (.002, y + .030, 0, .073, .066), (-.008, y + .064, 0, .040, .036)], 13, KETTLE, HEAD, STEEL, METAL, .70, shut=(False, True), dense=1, beat=dent)
    n = 16 if f.near else 9
    a = 2 * np.pi * np.arange(n + 1) / n
    g = V([[(np.cos(x) * (q - c * k) * 1.08 + .004, h - .012 * k * np.cos(2 * x + 1), np.sin(x) * (q - c * k)) for x, c in zip(a, .014 * (np.arange(n + 1) % 2))] for q, h, k in ((.066, y + .002, 0), (.092, y - .010, .3), (.122, y - .030, 1))])
    f.sheet(g, KETTLE, HEAD, STEEL, METAL, V([.58, .70, 1.15])[:, None] * np.ones(n + 1), thick=.007, toward=(0, y - .5, 0), beat=dent)
    # A pointed one with cheeks of iron, and bars before the face.
    f.orb((.004, .944, 0), skull_, BASCINET, HEAD, STEEL, METAL, sides=14, rows=11, tone=.72, beat=dent, shape=lambda d: over(lambda e: 1 - step(.62, .74, e[:, 0]) * step(.40, .28, e[:, 1]), .19 + .30 * step(.72, 1, d[:, 1]))(d))
    f.tube([(.028, .968, -.074, .010, .007), (.090, .966, 0, .012, .007), (.028, .968, .074, .010, .007)], 5, BASCINET, HEAD, STEEL, METAL, .95, front=(0, 1, 0), beat=dent)
    f.orb((.012, .930, 0), skull_, BASCINET, HEAD, RAW, LEATHER, sides=10, rows=8, tone=SOOT, shape=lambda d: over(lambda e: step(-.50, -.25, e[:, 0]), .17 + .10 * step(.7, 1, d[:, 0]))(d))
    for z in (-.030, -.010, .010, .030):
        f.rod((.099 - 9 * z * z, .968, z), (.095 - 9 * z * z, .872 + abs(z), z), .0055, BASCINET, HEAD, STEEL, METAL, 1.0, sides=4)
    # A face of iron with a narrow slit, and a rim broken off below.
    f.tube([(0, 1.026, 0, .040, .038), (.002, 1.000, 0, .074, .067), (.004, .955, 0, .083, .073), (.005, .900, 0, .081, .069), (.008, .852, 0, .070, .060)], 15, GREAT_HELM, HEAD, STEEL, METAL, lambda p, s: .70 + .75 * s ** 7, shut=(True, False), dense=1, jag=.020, beat=dent, thin=True, wave=lambda a, s: 1 + .18 * np.maximum(np.cos(a), 0) ** 4)
    f.tube([(.058, .962, -.054, .006, .006), (.097, .952, -.010, .006, .006), (.097, .952, .010, .006, .006), (.058, .962, .054, .006, .006)], 4, GREAT_HELM, HEAD, RAW, LEATHER, SOOT * .5, dense=1, front=(0, 1, 0))
    f.tube([(.068, 1.004, 0, .005, .008), (.104, .955, 0, .005, .007), (.094, .852, 0, .003, .003)], 4, GREAT_HELM, HEAD, STEEL, METAL, 1.05, dense=1)
    # A comb of spikes, and a rag of horsehair in the town's colour.
    for i, x in enumerate((.050, .018, -.016, -.050)):
        spike(f, (x, 1.022 - 4 * x * x, 0), (x - .018, 1.094 - 5 * x * x, 0), .013, PLUME, HEAD)
    f.tube([(-.056, 1.010, 0, .010, .012), (-.100, .980, 0, .016, .022), (-.122, .905, 0, .013, .024), (-.128, .810, 0, .001, .006)], 7, PLUME, HEAD, TOWN, STRANDS, tone=lambda p, s: 1 - .3 * s)
    hood(f, HOODED, TOWN, .80)
    # Half a mask under it, to the eyes.
    f.orb((.014, .912, 0), skull_, HOODED, HEAD, RAW, LEATHER, sides=12, rows=9, tone=rgb(46, 38, 34), shape=over(lambda d: step(.16, .04, d[:, 1]) * step(-.2, .1, d[:, 0]), .16))
    f.orb((.008, .938, 0), (.066, .080, .0585), HAIR_UNDER, HEAD, HAIR, STRANDS, sides=14, rows=10, shape=over(HAIRED, .085))
    f.tube([(-.030, .965, 0, .034, .056), (-.044, .900, 0, .032, .066), (-.050, .850, 0, .026, .070), (-.056, .800, 0, .020, .066)], 11, HAIR_UNDER, HEAD, HAIR, STRANDS, tone=lambda p, s: 1 - .3 * s, shut=(True, False), jag=.040, thin=True)
    chin = bearded
    f.orb((.012, .935, 0), (.066, .080, .0585), STUBBLE, HEAD, HAIR, STRANDS, sides=14, rows=12, shape=over(chin, .09))
    cloak(f, SOLDIERS_CLOAK, TOWN, .100, tone=.85, wide=.215, torn=.170)
    arms(f)


def arms(f):
    from iron import SOOT, spike
    x, y, z = HAND
    at = lambda a, b=0.0, c=0.0: (x + b, y + a, z + c)
    f.rod(at(-.44), at(.70), .0088, SPEAR, TOOL, RAW, WOOD, BROWN * .9, .0078)
    f.tube([(*at(.685), .010, .010), (*at(.715), .006, .010), (*at(.750), .004, .026), (*at(.785), .003, .014), (*at(.870), .001, .001)], 6, SPEAR, TOOL, RAW, METAL, STEELY, dense=1)
    for k in (1, -1):
        spike(f, at(.765, 0, k * .012), at(.700, 0, k * .058), .0085, SPEAR, TOOL, sides=4)
    f.rod(at(-.44), at(.66), .0092, HALBERD, TOOL, RAW, WOOD, BROWN * .8)
    f.tube([(*at(.575, -.105), .002, .002), (*at(.62, -.012), .022, .010), (*at(.62, .030), .040, .006), (*at(.610, .092), .086, .002)], 6, HALBERD, TOOL, RAW, METAL, STEELY * .95, dense=1, front=(0, 1, 0))
    f.tube([(*at(.66), .010, .010), (*at(.72), .006, .011), (*at(.82), .001, .001)], 5, HALBERD, TOOL, RAW, METAL, STEELY, dense=1)
    f.rod(at(-.40), at(.96), .0100, LANCE, TOOL, RAW, WOOD, BROWN, .0075)
    f.tube([(*at(.95), .009, .009), (*at(.985), .004, .014), (*at(1.05), .001, .001)], 6, LANCE, TOOL, RAW, METAL, STEELY, dense=1)
    n = 6 if f.near else 3
    g = V([[at(.90 - .085 * b * (1 - .55 * a), -.008 - .20 * a, .012 * np.sin(a * 6)) for b in (0, .5, 1)] for a in np.linspace(0, 1, n)])
    f.sheet(g, LANCE, TOOL, TOWN, CLOTH, thick=.003, toward=(0, 0, -9))
    # A sword in its sheath at the left hip.
    a, b = V([.034, .560, -.118]), V([-.150, .270, -.160])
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
        # Boards that have split, some of them bare again.
        tone = .62 + .40 * (np.sin(q[:, 0] * 95) > -.3) * (.8 + .2 * wild(p, 8))
        f.add(beaten(p, .004), t, piece, SHIELD, dye, WOOD, tone)
        f.add(p + [0, 0, .010], t[:, ::-1], piece, SHIELD, RAW, WOOD, BROWN * .8)
        o = V([(lx + u, ly + w, lz) for u, w in list(outline) + [outline[0]]])
        f.tube([(*c, .0075, .0075) for c in o], 5, piece, SHIELD, STEEL, METAL, .8, dense=1, shut=(False, False), front=(0, 0, 1), beat=.004)
        for i, (u, w) in enumerate(outline):
            if i % (2 if m > 10 else 1) == 0:
                k = V([u, w]) / np.hypot(u, w)
                spike(f, (lx + u, ly + w, lz), (lx + u + k[0] * .032, ly + w + k[1] * .032, lz - .012), .011, piece, SHIELD, sides=4)
        f.orb((lx, ly, lz - bulge - .002), (.034, .034, .016), piece, SHIELD, STEEL, METAL, sides=9, rows=5, tone=.75, beat=.004)
        spike(f, (lx, ly, lz - bulge - .010), (lx, ly, lz - bulge - .066), .018, piece, SHIELD, sides=6)
    k = 16 if f.near else 8
    shield(ROUND, [(np.cos(a) * .142, np.sin(a) * .142) for a in 2 * np.pi * np.arange(k) / k], .032, True)
    shield(HEATER, [(-.105, .125), (0, .135), (.105, .125), (.108, .030), (.080, -.070), (0, -.175), (-.080, -.070), (-.108, .030)], .026, True)
    shield(KITE, [(-.070, .150), (0, .175), (.070, .150), (.098, .085), (.088, -.010), (.052, -.130), (0, -.255), (-.052, -.130), (-.088, -.010), (-.098, .085)], .026, True)
    # A bow in the left hand, its string, and an arrow when it is drawn (that one the shader hides by itself).
    bow = [(-.075, .345), (-.040, .270), (-.004, .140), (.004, 0), (-.004, -.140), (-.040, -.270), (-.075, -.345)]
    f.tube([(x + u, y + w, -z, .0045 + .006 * (1 - abs(w) / .36), .0045 + .005 * (1 - abs(w) / .36)) for u, w in bow], 6, BOW_, BOW, RAW, WOOD, BROWN * 1.1)
    f.tube([(x - .075, y + .345, -z, .0017, .0017), (x - .075, y, -z, .0017, .0017), (x - .075, y - .345, -z, .0017, .0017)], 4, BOW_, STRING, RAW, CLOTH, rgb(200, 190, 160), dense=1, flow=lambda p, s: (np.abs(p[:, 1] - y) < .02) * 1.0)
    # The quiver on the back, with its arrows.
    a, b = V([-.112, .600, -.044]), V([-.128, .830, .070])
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
