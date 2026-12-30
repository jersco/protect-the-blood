"""Makes the beasts and birds of the open land as shapes that `scene/shader/beast.blood` walks, grazes and flies.

    python3 life.py ASSETS [PICTURE]

Metres, forward is z, up is y. Each corner knows which part of the beast it is, round what that part turns (hip and knee,
the root of the neck and the skull, the shoulder of a wing) and how much of the turn it takes."""
import os
import sys

import numpy as np

V = np.array
BODY, NECK, LEG, TAIL, WING, EAR, SHADOW = 0, 1, 2, 3, 4, 5, 7
ONE = 8192.0


def rgb(*c):
    return V(c, float) / 255


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Shape:
    def __init__(self):
        self.p, self.c, self.q, self.b, self.t, self.n = [], [], [], [], [], 0

    def add(self, p, t, colour, part, pivots=(0, 0, 0, 0), phase=0.0, w1=0.0, w2=0.0):
        n = len(p)
        self.p.append(p)
        self.t.append(np.asarray(t) + self.n)
        self.c.append(np.broadcast_to(colour, (n, 3)) * 1.0)
        self.q.append(np.broadcast_to(V(pivots, float), (n, 4)) * 1.0)
        b = np.zeros((n, 4))
        b[:, 0], b[:, 1], b[:, 2], b[:, 3] = part, phase * 255, np.asarray(w1) * 255, np.asarray(w2) * 255
        self.b.append(b)
        self.n += n

    def sweep(self, path, sides, paint, part, mirror=False, **k):
        """A tube through rings (x, y, z, half its width, half its height), rounded shut at both ends. `paint(p, n, s)`
        gives colours, s runs 0 to 1 along it; w1 and w2 may be made from s."""
        path = V(path, float)
        path = fine(path, k.pop('dense', 2))
        c, rx, ry = path[:, :3], path[:, 3], path[:, 4]
        d = np.gradient(c, axis=0)
        d /= np.linalg.norm(d, axis=1)[:, None]
        a = 2 * np.pi * (np.arange(sides) + 0.5) / sides
        rings = []
        for i in range(len(c)):
            side = V([1.0, 0, 0]) - d[i] * d[i][0]
            if np.linalg.norm(side) < 0.2:
                side = np.cross([0, 1.0, 0], d[i])
            side /= np.linalg.norm(side)
            up = np.cross(d[i], side)
            rings.append(c[i] + np.cos(a)[:, None] * side * rx[i] + np.sin(a)[:, None] * up * ry[i])
        m = len(c)
        p = np.concatenate(rings + [[c[0] - d[0] * min(rx[0], ry[0]) * 0.55], [c[-1] + d[-1] * min(rx[-1], ry[-1]) * 0.55]])
        s = np.concatenate([np.repeat(np.linspace(0, 1, m), sides), [0, 1]])
        t = []
        for i in range(m - 1):
            for j in range(sides):
                e = (j + 1) % sides
                x, y, z, w = i * sides + j, i * sides + e, (i + 1) * sides + j, (i + 1) * sides + e
                t += [(x, y, z), (y, w, z)]
        for j in range(sides):
            e = (j + 1) % sides
            t += [(m * sides, e, j), (m * sides + 1, (m - 1) * sides + j, (m - 1) * sides + e)]
        t = V(t)
        n = normals(p, t)
        for x in ((1, -1) if mirror else (1,)):
            q, u, o = p.copy(), t, n.copy()
            if x < 0:
                q[:, 0] *= -1
                o[:, 0] *= -1
                u = t[:, ::-1]
            own = {a: (b(s) if callable(b) else b) for a, b in k.items()}
            if 'phase' in own and isinstance(own['phase'], tuple):
                own['phase'] = own['phase'][0 if x > 0 else 1]
            self.add(q, u, paint(q, o, s) if callable(paint) else paint, part, **own)

    def blade(self, a, b, wide, colour, part, thick=0.012, mirror=True, **k):
        """A leaf from a to b: an ear, a tail feather."""
        a, b = V(a, float), V(b, float)
        d = b - a
        m = a + d * 0.45
        w = V(wide, float)
        n = np.cross(d, w)
        n = n / np.linalg.norm(n) * thick
        p = V([a, m + w, b, m - w, m + n, m - n])
        t = V([(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (1, 0, 5), (2, 1, 5), (3, 2, 5), (0, 3, 5)])
        for x in ((1, -1) if mirror else (1,)):
            q = p * V([x, 1, 1])
            self.add(q, t if x < 0 else t[:, ::-1], colour, part, **k)

    def ball(self, at, r, colour, part, mirror=False, **k):
        x, y, z = at
        a, b, c = r if hasattr(r, '__len__') else (r, r, r)
        self.sweep([(x, y, z - c * .8, a * .6, b * .6), (x, y, z, a, b), (x, y, z + c * .8, a * .6, b * .6)], 6, colour, part, mirror=mirror, dense=1, **k)

    def packed(self):
        p, t = np.concatenate(self.p), np.concatenate(self.t)
        c, q, b = np.concatenate(self.c), np.concatenate(self.q), np.concatenate(self.b)
        n = normals(p, t)
        # Which way is out: a tube's own order may be either.
        open_ = 0.60 + 0.40 * step(-0.9, 0.7, n[:, 1])
        low = step(0.0, 0.25, p[:, 1])
        open_ = np.where(b[:, 0] == LEG, open_ * (0.72 + 0.28 * low), open_)
        # The shadow comes first, so that what stands in it is painted over it.
        s = V([(-1, 0, -1), (1, 0, -1), (1, 0, 1), (-1, 0, 1)], float)
        out = np.zeros(len(p) + 4, np.dtype([('p', '<i2', 4), ('q', '<i2', 4), ('n', 'i1', 4), ('c', 'u1', 4), ('b', 'u1', 4)]))
        out['p'][:4, :3] = s * ONE
        out['b'][:4, 0] = SHADOW
        out['p'][4:, :3] = np.round(p * ONE)
        out['q'][4:] = np.round(q * ONE)
        out['n'][4:, :3] = np.round(n * 127)
        out['n'][4:, 3] = np.round(np.clip(open_, 0, 1) * 127)
        out['c'][4:, :3] = np.round(np.clip(c, 0, 1) * 255)
        out['c'][4:, 3] = 255
        out['b'][4:] = np.round(np.clip(b, 0, 255))
        t = np.concatenate([[(0, 2, 1), (0, 3, 2)], t + 4])
        return out, t.astype('<u2')


def fine(path, k):
    """More rings between those given, on a smooth way through them."""
    if k <= 1 or len(path) < 3:
        return path
    e = np.concatenate([[2 * path[0] - path[1]], path, [2 * path[-1] - path[-2]]])
    out = []
    for i in range(1, len(e) - 2):
        for j in range(k):
            t = j / k
            a, b, c, d = e[i - 1], e[i], e[i + 1], e[i + 2]
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    out.append(e[-2])
    out = V(out)
    out[:, 3:] = np.maximum(out[:, 3:], 0.004)
    return out


def normals(p, t):
    f = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
    n = np.zeros_like(p)
    for k in range(3):
        np.add.at(n, t[:, k], f)
    return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]


def coat(back, belly, dark=None, line=0.0, spots=None):
    """The back darker than the belly, and a dark line along the spine if there is one."""
    def paint(p, n, s):
        c = back + (belly - back) * step(-0.15, -0.75, n[:, 1])[:, None]
        if dark is not None:
            c = c + (dark - c) * (line * step(0.8, 0.98, n[:, 1]))[:, None]
        if spots is not None:
            k = np.sin(p[:, 2] * 9.1 + 2.0 * np.sin(p[:, 1] * 7.3 + 1.0)) * np.cos(p[:, 1] * 8.0 + p[:, 0] * 6.0)
            c = c + (spots - c) * step(0.1, 0.25, k)[:, None]
        return c
    return paint


def beast(body, neck, head, fore, hind, back, belly, legs, face, muzzle, ears, tail, tailc=None, graze=None, sides=10, dark=None, line=0.0, spots=None, nose=(28, 24, 24), eye=0.012, more=None):
    s = Shape()
    paint = coat(back, belly, dark, line, spots)
    s.sweep([(0, y, z, a, b) for z, y, a, b in body], sides, paint, BODY)
    root = neck[0]
    skull = head[0]
    piv = (root[1], root[0], skull[1], skull[0])
    # How far the neck must sink for the muzzle to reach the ground.
    if graze is None:
        end = V([head[-1][1], head[-1][0]])
        best = 0
        for g in np.linspace(0, 2.4, 200):
            # The skull is held back by a third of it.
            a, b = turned(V([skull[1], skull[0]]), V(piv[:2]), g), turned(end, V(piv[2:]), 0)
            m = a + turned(end - V(piv[2:]), V([0, 0]), g * 0.58)
            best = g
            if m[0] < 0.05 or g > 1.75:
                break
        graze = best
    k = dict(pivots=piv, phase=graze / np.pi)
    s.sweep([(0, y, z, a, b) for z, y, a, b in neck], sides - 1 if sides % 2 else sides, paint, NECK, w1=lambda t: step(0.0, 0.75, t), w2=0.0, **k)

    def snout(p, n, t):
        c = face + (muzzle - face) * step(0.55, 0.85, t)[:, None]
        c = c + (rgb(*nose) - c) * step(0.955, 0.99, t)[:, None]
        return c + (belly - c) * 0.6 * step(-0.3, -0.9, n[:, 1])[:, None]
    s.sweep([(0, y, z, a, b) for z, y, a, b in head], 8, snout, NECK, w1=1.0, w2=1.0, **k)
    m = head[1] if len(head) > 3 else head[0]
    s.ball((m[2] * 0.86, m[1] + m[3] * 0.32, m[0] + eye * 2), eye, rgb(12, 10, 12), NECK, mirror=True, w1=1.0, w2=1.0, **k)
    for a, b, w in ears:
        s.blade(a, b, w, face * 0.82, NECK, w1=1.0, w2=1.0, **k)
    if more:
        more(s, k)
    for which, leg in ((0, fore), (1, hind)):
        hip, knee = leg[1], leg[len(leg) // 2]
        # Two feet that cross from each other go together.
        phase = ((0.0, 0.5), (0.5, 0.0))[which]

        def hoofed(p, n, t, legs=legs):
            c = back * 0.94 + (legs - back * 0.94) * step(0.25, 0.6, t)[:, None]
            return c + (rgb(*nose) * 1.2 - c) * step(0.93, 0.97, t)[:, None]
        s.sweep(leg, 6, hoofed, LEG, mirror=True, pivots=(hip[1], hip[2], knee[1], knee[2]), phase=phase, w1=lambda t: step(0.0, 0.22, t), w2=lambda t: step(0.42, 0.58, t))
    if tail:
        a = tail[0]
        s.sweep([(0, y, z, w, w) for z, y, w in tail], 5, tailc if tailc is not None else back * 0.8, TAIL, pivots=(a[1], a[0], 0, 0), w1=lambda t: t)
    return s


def turned(p, at, a):
    """(y, z) turned forward and down by a round `at`."""
    y, z = p[0] - at[0], p[1] - at[1]
    return V([at[0] + y * np.cos(a) - z * np.sin(a), at[1] + z * np.cos(a) + y * np.sin(a)])


def leg(x, z, top, knee, foot, r, back=0.0, hock=0.0, hoof=0.03):
    """A leg from the shoulder or the hip to the ground: the thick of it, the knee, the thin of it, the hoof."""
    return [(x * 0.80, top + r * 0.6, z, r * 0.8, r * 1.7), (x, top * 0.90, z + back * 0.3, r * 0.95, r * 1.75), (x, (top + knee) / 2 + 0.02, z + back, r * 0.62, r * 0.95), (x, knee, z + hock, r * 0.40, r * 0.50),
            (x, knee * 0.55, z + hock * 0.7 + foot * 0.2, r * 0.27, r * 0.30), (x, knee * 0.17, z + foot, r * 0.31, r * 0.33), (x, 0.012, z + foot + hoof * 0.7, hoof * 0.72, hoof)]


def deer(stag):
    f = 1.0 if stag else 0.88
    back, belly = rgb(112, 74, 44) * (0.86 if stag else 1.05), rgb(196, 168, 130)
    thick = 1.25 if stag else 0.9

    def antlers(s, k):
        horn = rgb(170, 140, 100)
        for side in (1, -1):
            q = V([side, 1, 1])
            main = [(.035, 1.50, .66), (.10, 1.66, .60), (.20, 1.82, .56), (.25, 1.98, .60), (.24, 2.12, .67)]
            tines = [[(.05, 1.55, .65), (.075, 1.60, .75), (.09, 1.69, .82)], [(.15, 1.74, .58), (.20, 1.78, .70), (.21, 1.87, .77)], [(.235, 1.93, .58), (.32, 2.01, .56), (.35, 2.12, .57)]]
            for line, r in [(main, .021)] + [(t, .014) for t in tines]:
                m = len(line)
                s.sweep([tuple(V(p) * q * V([1, 1, 1])) + (r * (1 - .72 * i / (m - 1)),) * 2 for i, p in enumerate(line)], 4, horn, NECK, w1=1.0, w2=1.0, dense=1, **k)
    body = [(-.57, .97, .08, .10), (-.50, .99, .155, .175), (-.29, .98, .185, .21), (-.02, .94, .18, .205), (.24, .94, .18, .235), (.44, .98, .135, .19), (.53, 1.02, .07, .10)]
    neck = [(.36, 1.00, .10 * thick, .16 * thick), (.48, 1.12, .085 * thick, .135 * thick), (.56, 1.27, .066 * thick, .098 * thick), (.61, 1.40, .056, .074)]
    head = [(.57, 1.44, .050, .062), (.66, 1.455, .060, .068), (.76, 1.42, .044, .051), (.87, 1.375, .029, .034), (.925, 1.355, .025, .026)]
    s = beast(body, neck, head, leg(.10, .33, .90, .47, .0, .070, .02, .02), leg(.105, -.42, .94, .53, .02, .088, .03, -.10), back, belly, rgb(104, 76, 50), rgb(124, 88, 56), rgb(96, 74, 58),
              [((.045, 1.50, .60), (.20, 1.57, .54), (.0, .045, .03))], [(-.60, 1.04, .035), (-.66, .98, .04), (-.67, .90, .018)], rgb(226, 214, 192), dark=back * .6, line=.5, more=antlers if stag else None)
    if not stag:
        for i in range(len(s.p)):
            s.p[i] = s.p[i] * f
            s.q[i] = s.q[i] * f
    return s


def boar():
    back, belly = rgb(58, 48, 42), rgb(84, 70, 60)

    def tusks(s, k):
        s.sweep([(.045, .40, .86, .012, .012), (.068, .42, .88, .010, .010), (.072, .47, .885, .004, .004)], 4, rgb(226, 214, 184), NECK, mirror=True, w1=1.0, w2=1.0, dense=1, **k)
        # The bristles of its back, on end.
        for i in range(9):
            z = .52 - i * .11
            y = .87 - .010 * i - .012 * abs(i - 3)
            s.blade((0, y - .05, z + .03), (0, y + .07, z - .07), (.022, 0, 0), back * .55, BODY, mirror=False)
    body = [(-.52, .56, .08, .10), (-.42, .60, .16, .18), (-.15, .61, .19, .215), (.14, .63, .195, .235), (.36, .63, .165, .22), (.50, .60, .12, .17)]
    neck = [(.34, .62, .15, .20), (.47, .60, .135, .18), (.56, .575, .12, .15)]
    head = [(.52, .57, .11, .14), (.62, .54, .10, .115), (.74, .47, .068, .075), (.88, .40, .046, .050), (.94, .38, .046, .044)]
    return beast(body, neck, head, leg(.11, .32, .52, .27, .0, .075, .0, .01, .03), leg(.11, -.36, .54, .30, .0, .085, .02, -.05, .03), back, belly, rgb(40, 34, 32), rgb(52, 44, 40), rgb(76, 62, 56),
                 [((.07, .66, .57), (.115, .77, .55), (.03, .0, .02))], [(-.56, .62, .014), (-.62, .55, .010), (-.61, .42, .016)], dark=back * .5, line=.9, more=tusks)


def cattle(bull):
    back = rgb(52, 38, 32) if bull else rgb(108, 62, 38)
    belly = back * 1.25

    def horns(s, k):
        s.sweep([(.08, 1.38, 1.04, .030, .030), (.21, 1.42, 1.06, .026, .026), (.31, 1.50, 1.13, .018, .018), (.33, 1.62, 1.17, .006, .006)], 5, lambda p, n, t: rgb(214, 200, 170) + (rgb(40, 34, 32) - rgb(214, 200, 170)) * step(.6, 1, t)[:, None], NECK, mirror=True, w1=1.0, w2=1.0, **k)
    h = 1.0 if bull else .85
    body = [(-.98, 1.10, .10, .13), (-.86, 1.12, .24, .25), (-.50, 1.06, .30, .335), (-.05, 1.02, .325, .37), (.40, 1.10, .29, .39 * (h + .05)), (.70, 1.14, .20, .31), (.84, 1.15, .11, .18)]
    neck = [(.60, 1.16, .20 * h, .29 * h), (.80, 1.20, .16 * h, .24 * h), (.98, 1.25, .13 * h, .17 * h)]
    head = [(.94, 1.29, .115, .125), (1.06, 1.27, .118, .125), (1.22, 1.17, .085, .095), (1.38, 1.05, .072, .076), (1.44, 1.01, .066, .060)]
    return beast(body, neck, head, leg(.20, .50, .98, .50, .0, .13, .0, .01, .06), leg(.20, -.68, 1.02, .56, .0, .15, .03, -.08, .06), back, belly, back * .8, back * .9, rgb(150, 130, 116),
                 [((.11, 1.36, 1.00), (.27, 1.33, .97), (.0, .045, .03))], [(-1.02, 1.20, .03), (-1.10, .95, .022), (-1.08, .62, .018), (-1.06, .46, .045)], back * .5, dark=back * .6, line=.6, more=horns if bull else horns, spots=None if bull else rgb(206, 190, 168), eye=.018)


def sheep():
    wool, face = rgb(204, 196, 178), rgb(46, 40, 38)

    def ram(s, k):
        s.sweep([(.05, .92, .55, .026, .030), (.11, .97, .47, .026, .030), (.15, .90, .40, .022, .026), (.16, .80, .44, .017, .019), (.17, .79, .53, .008, .008)], 5, rgb(150, 126, 92), NECK, mirror=True, w1=1.0, w2=1.0, **k)
    body = [(-.50, .60, .10, .12), (-.42, .62, .19, .20), (-.16, .61, .225, .235), (.12, .61, .22, .235), (.33, .63, .17, .20), (.43, .65, .10, .12)]
    neck = [(.28, .68, .13, .16), (.38, .76, .11, .13), (.46, .84, .085, .095)]
    head = [(.44, .88, .062, .075), (.53, .87, .062, .070), (.63, .80, .046, .050), (.70, .75, .036, .036)]
    s = beast(body, neck, head, leg(.105, .24, .48, .26, .0, .050, .0, .01, .026), leg(.11, -.32, .50, .29, .0, .058, .02, -.04, .026), wool, wool * .72, face, face, face * 1.2,
              [((.055, .90, .47), (.16, .88, .45), (.0, .028, .015))], [(-.52, .64, .045), (-.57, .55, .04), (-.57, .46, .02)], wool * .9, more=ram)
    r = np.random.default_rng(4)
    # A fleece is not smooth.
    for i in range(2):
        s.p[i] = s.p[i] * (1 + r.uniform(-.045, .06, (len(s.p[i]), 1)) * V([1, .5, .4]))
    return s


def hare():
    back, belly = rgb(128, 98, 66), rgb(206, 190, 166)
    body = [(-.19, .15, .035, .04), (-.15, .17, .075, .085), (-.03, .175, .078, .085), (.08, .165, .062, .070), (.15, .17, .035, .045)]
    neck = [(.09, .175, .048, .055), (.13, .205, .040, .045), (.16, .23, .034, .036)]
    head = [(.145, .235, .034, .036), (.18, .245, .040, .042), (.215, .235, .030, .031), (.24, .228, .020, .020)]
    return beast(body, neck, head, leg(.035, .08, .13, .07, .01, .020, .0, .0, .014), leg(.05, -.10, .15, .06, .03, .036, .03, -.05, .018), back, belly, back * 1.05, back * 1.05, back * .8,
                 [((.018, .275, .165), (.035, .42, .10), (.018, .0, .010))], [(-.19, .19, .020), (-.22, .21, .022), (-.235, .225, .012)], rgb(236, 228, 214), sides=8, eye=.008, dark=back * .6, line=.6, graze=.7)


def fox():
    back, belly = rgb(168, 78, 34), rgb(222, 208, 188)
    body = [(-.30, .33, .04, .045), (-.25, .34, .072, .078), (-.08, .335, .078, .085), (.10, .335, .075, .088), (.22, .345, .055, .070), (.28, .355, .03, .04)]
    neck = [(.18, .355, .055, .066), (.26, .395, .048, .056), (.32, .43, .042, .046)]
    head = [(.30, .435, .043, .044), (.36, .44, .050, .046), (.42, .42, .028, .029), (.49, .402, .014, .015)]
    return beast(body, neck, head, leg(.045, .18, .30, .16, .0, .024, .0, .0, .017), leg(.048, -.19, .31, .17, .0, .032, .02, -.045, .017), back, belly, rgb(38, 28, 26), back * 1.05, rgb(220, 206, 186),
                 [((.030, .47, .335), (.045, .565, .325), (.022, .0, .005))], [(-.29, .35, .025), (-.42, .32, .050), (-.56, .28, .056), (-.68, .25, .020)], lambda p, n, t: back + (belly - back) * step(.75, .85, t)[:, None], sides=8, eye=.008, graze=.8)


def bird(colour, under, beak, large, long=.0):
    """On the wing. Its wings are one arm and its hand, each a flat sheet of feathers with a body."""
    s = Shape()
    s.sweep([(0, 0, -.17, .010, .010), (0, .0, -.10, .035, .032), (0, 0, .0, .052, .050), (0, .008, .09, .040, .040), (0, .018, .14, .030, .031), (0, .018, .18, .026, .026), (0, .010, .205, .012, .012)], 7,
            lambda p, n, t: colour + (under - colour) * step(-.1, -.7, n[:, 1])[:, None], BODY, dense=1)
    s.sweep([(0, .012, .195, .010, .010), (0, .006, .225, .008, .008), (0, .0, .25, .002, .002)], 4, beak, BODY, dense=1)
    tail, half = V([(-.02, .005, -.12), (.02, .005, -.12), (.06 + long, 0, -.30), (0, .004, -.33), (-.06 - long, 0, -.30)]), V([(0, 1, 3), (1, 2, 3), (0, 3, 4)])
    s.add(tail + V([0, .005, 0]), half, colour * .9, BODY)
    s.add(tail - V([0, .005, 0]), half[:, ::-1], colour * .8, BODY)
    span = [(.03, .11, -.06), (.17, .13, -.11), (.32, .135, -.115), (.46, .09, -.09), (.60, -.01, -.06)]
    for x in (1, -1):
        p, w1, w2 = [], [], []
        for i, (a, front, rear) in enumerate(span):
            p += [(x * a, .02, front), (x * a, .012, (front + rear) / 2 + .02), (x * a, .008, rear - (.03 if i == 1 else 0))]
            w1 += [min(a / .06, 1)] * 3
            w2 += [step(.17, .24, a)] * 3
        p = V(p)
        t = []
        for i in range(len(span) - 1):
            for j in range(2):
                o, u = i * 3 + j, (i + 1) * 3 + j
                t += [(o, u, o + 1), (u, u + 1, o + 1)]
        t = V(t) if x < 0 else V(t)[:, ::-1]
        tip = step(.40, .60, np.abs(p[:, 0]))[:, None]
        c = colour * (1 - tip) + (colour * .5 if colour.mean() < .4 else rgb(40, 40, 44)) * tip
        k = dict(pivots=(.015, .03, .015, .20), w1=V(w1), w2=V(w2))
        # Seen from above and from below.
        top, low = p + V([0, .004, 0]), p - V([0, .004, 0])
        n = normals(top, t)
        s.add(top, t if n[4, 1] > 0 else t[:, ::-1], c, WING, **k)
        s.add(low, t[:, ::-1] if n[4, 1] > 0 else t, c * .8, WING, **k)
    for i in range(len(s.p)):
        s.p[i] = s.p[i] * large
        s.q[i] = s.q[i] * large
    return s


BEASTS = [('stag', lambda: deer(True)), ('hind', lambda: deer(False)), ('boar', boar), ('bull', lambda: cattle(True)), ('cow', lambda: cattle(False)), ('sheep', sheep), ('hare', hare), ('fox', fox),
          ('crow', lambda: bird(rgb(26, 26, 32), rgb(34, 34, 40), rgb(20, 20, 22), 1.15)), ('gull', lambda: bird(rgb(208, 212, 216), rgb(240, 240, 240), rgb(214, 160, 50), 1.35))]


def picture(path):
    """All of them side by side, as they stand, for whoever makes them."""
    import ctypes
    from PIL import Image
    import solid
    tiles = []
    for name, make in BEASTS:
        out, t = make().packed()
        p, n, c = out['p'][4:, :3] / ONE, out['n'][4:, :3] / 127.0, out['c'][4:, :3] / 255.0
        o = out['n'][4:, 3] / 127.0
        t = t[2:].astype(int) - 4
        size = max(p.max(0) - p.min(0))
        row = []
        for a in (0.0, .9, 2.4):
            d = V([np.cos(a) * .866, .5, np.sin(a) * .866])
            deep, who, at = solid.seen(p, t, d, 250 / size)
            sun = V([.5, .75, .45]) / np.linalg.norm([.5, .75, .45])
            l = (np.maximum(n @ sun, 0) * .9 + .35) * o
            face = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]) @ d
            col = (c * l[:, None])[t].mean(1)
            col[face < 0] = (1, 0, 1)
            im = np.full(who.shape + (3,), .42)
            im[who >= 0] = col[who[who >= 0]]
            im = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
            box = Image.new('RGB', (300, 260), (107, 107, 107))
            box.paste(im.crop((0, 0, 300, 260)) if im.width > 300 else im, (max(0, (300 - im.width) // 2), max(0, 255 - im.height)))
            row.append(box)
        tiles.append(row)
    out = Image.new('RGB', (300 * 6, 260 * ((len(tiles) + 1) // 2)))
    for i, row in enumerate(tiles):
        for j, im in enumerate(row):
            out.paste(im, ((i % 2 * 3 + j) * 300, i // 2 * 260))
    out.save(path)


def main():
    folder = os.path.join(sys.argv[1], 'beasts')
    os.makedirs(folder, exist_ok=True)
    for name, make in BEASTS:
        out, t = make().packed()
        out.tofile(os.path.join(folder, name + '.v'))
        t[:6].tofile(os.path.join(folder, name + '.s.i'))
        t[6:].tofile(os.path.join(folder, name + '.i'))
        print(name, len(out), len(t))
    if len(sys.argv) > 2:
        picture(sys.argv[2])


if __name__ == '__main__':
    main()
