"""Makes what is left of somebody when nothing else is: a skeleton that hangs on the same bones as the people of folk.py, so
that it lies just as they fell.

    python3 skeleton.py ASSETS"""
import os
import sys

import numpy as np

from folk import ALWAYS, CHEST, HEAD, HIPS, LARM, LFOOT, LFORE, LSHIN, LTHIGH, RARM, RAW, RFOOT, RFORE, RSHIN, RTHIGH, Folk, both
from life import V

BONE = 14
# Stouter than life, or nobody would see them from up here.
STOUT = 1.28


def tone(at, dark=1.0):
    """Old ivory, browner in the hollows and toward the ends."""
    def f(p, s):
        k = .80 + .20 * np.sin(p[:, 1] * 90 + p[:, 2] * 40 + at) * .5
        return np.stack([k * .80, k * .70, k * .53], 1) * dark
    return f


def long(f, a, b, thick, bone, ends=1.7, sides=6, at=0.0):
    """A long bone with a knuckle at each end."""
    a, b = V(a, float), V(b, float)
    rows = []
    for t, k in [(0, ends * .75), (.05, ends), (.14, 1.05), (.5, .86), (.86, 1.05), (.95, ends), (1, ends * .7)]:
        rows.append((*(a + (b - a) * t), thick * STOUT * k, thick * STOUT * k * .92))
    f.tube(rows, sides, ALWAYS, bone, RAW, BONE, tone(at), dense=1)


def bow(f, pts, thick, bone, at=0.0, flat=.55, sides=5):
    f.tube([(*p, thick * STOUT, thick * STOUT * flat) for p in pts], sides, ALWAYS, bone, RAW, BONE, tone(at), dense=1)


def head(f):
    def shape(d):
        k = np.ones((len(d), 3))
        low = np.clip((-.05 - d[:, 1]) / .7, 0, 1)
        k[:, 2] = 1 - .40 * low
        k[:, 0] = 1 - .22 * low * (d[:, 0] < 0)
        # The sockets and the hole of the nose.
        for y, z, r, deep in [(.00, .43, .36, .55), (.00, -.43, .36, .55), (-.40, 0, .20, .35)]:
            q = np.hypot(d[:, 1] - y, d[:, 2] - z)
            k *= (1 - deep * np.clip(1 - q / r, 0, 1) ** .6 * (d[:, 0] > .1))[:, None]
        return k

    def dark(p, d):
        c = np.ones(len(d))
        for y, z, r in [(.00, .43, .40), (.00, -.43, .40), (-.40, 0, .23)]:
            c *= 1 - .96 * np.clip(2.2 * (1 - np.hypot(d[:, 1] - y, d[:, 2] - z) / r), 0, 1) * (d[:, 0] > .1)
        return np.stack([c * .84, c * .75, c * .58], 1)
    f.orb((.004, .942, 0), (.060, .066, .052), ALWAYS, HEAD, RAW, BONE, sides=24, rows=20, shape=shape, tone=dark)
    # The jaw, a little open, and a row of teeth.
    bow(f, [(-.004, .905, .040), (.014, .880, .036), (.044, .868, .022), (.052, .866, 0), (.044, .868, -.022), (.014, .880, -.036), (-.004, .905, -.040)], .0085, HEAD, 1.0, .8)
    bow(f, [(.040, .884, .022), (.054, .884, 0), (.040, .884, -.022)], .0055, HEAD, 7.0, .7)


def body(f):
    head(f)
    # The spine, knuckle after knuckle.
    n = 15 if f.near else 5
    for i in range(n):
        y = .520 + (.850 - .520) * i / (n - 1)
        f.orb((-.030 + .012 * np.sin(i / n * 6), y, 0), (.014, .5 * .33 / n * 1.05, .013), ALWAYS, HIPS if y < .58 else CHEST, RAW, BONE, sides=6, rows=5, tone=V([.60, .52, .40]))
    # Ribs, from the spine round to the breastbone.
    ribs = [(.785, .062, .050), (.760, .078, .060), (.733, .087, .066), (.706, .091, .068), (.679, .090, .066), (.652, .084, .060), (.628, .074, .048)]
    if not f.near:
        ribs = ribs[::2]
    for i, (y, wide, deep) in enumerate(ribs):
        for z in (1, -1):
            pts = []
            for a in np.linspace(0, 1, 7):
                t = a * np.pi * (.94 if i < 5 else .70)
                pts.append((-.026 + deep * (1 - np.cos(t)) * .56, y - .040 * np.sin(t * .5) ** 2 - .006 * a, z * wide * np.sin(t) ** .8 * .98 + z * .004))
            bow(f, pts, .0068 if f.near else .010, CHEST, i * 1.7)
    bow(f, [(.045, .775, 0), (.052, .725, 0), (.048, .675, 0)], .010, CHEST, 2.0, 1.2)

    def side(s, thigh, shin, foot, arm, fore):
        z = lambda *p: (p[0], p[1], p[2] * s)
        # Collar bone and shoulder blade, half of the hips.
        bow(f, [z(.040, .782, .008), z(.030, .796, .055), z(-.002, .795, .100)], .0070, CHEST, 3.0, 1.0)
        f.sheet([[z(-.036, .790, .035), z(-.030, .792, .092)], [z(-.044, .740, .038), z(-.038, .745, .072)], [z(-.040, .690, .045), z(-.038, .692, .052)]], ALWAYS, CHEST, RAW, BONE, V([.60, .52, .40]), .010, toward=(0, .74, 0))
        bow(f, [z(-.034, .520, .010), z(-.030, .548, .040), z(-.004, .552, .068), z(.026, .532, .064), z(.034, .500, .036), z(.030, .484, .008)], .013, HIPS, 5.0, .75)
        long(f, z(0, .497, .046), z(0, .270, .042), .0125, thigh, 1.75, 7, 1.0)
        f.orb(z(.012, .266, .042), (.013, .015, .012), ALWAYS, shin, RAW, BONE, sides=6, rows=5, tone=V([.66, .57, .43]))
        long(f, z(.002, .255, .040), z(0, .045, .040), .0100, shin, 1.7, 6, 2.0)
        if f.near:
            long(f, z(-.012, .245, .054), z(-.008, .050, .052), .0050, shin, 1.5, 5, 3.0)
        for k in ((-.012, 0, .012) if f.near else (0,)):
            bow(f, [z(-.026, .018, .042 + k * .3), z(.018, .022, .042 + k * .8), z(.050, .008, .043 + k), z(.074, .002, .044 + k)], .0060 if f.near else .013, foot, k * 90, .9)
        long(f, z(0, .785, .108), z(0, .632, .106), .0098, arm, 1.7, 6, 4.0)
        long(f, z(.006, .622, .101), z(.006, .490, .101), .0064, fore, 1.6, 5, 5.0)
        long(f, z(-.004, .622, .112), z(-.002, .490, .112), .0058, fore, 1.6, 5, 6.0)
        for k in ((-.016, -.005, .006, .017) if f.near else (0,)):
            bow(f, [z(.002 + k * .3, .484, .106 + k * .3), z(.008 + k * .7, .455, .105 + k * .3), z(.016 + k * .8, .425, .102)], .0036 if f.near else .010, fore, k * 80, .9, 4)
    both(side)


def main():
    folder = os.path.join(sys.argv[1], 'folk')
    for level, near in ((0, True), (1, False)):
        f = Folk(near)
        body(f)
        out, t = f.packed()
        for name in ([0] if near else [1, 2]):
            out.tofile(os.path.join(folder, f'bones.{name}.v'))
            t[:2].tofile(os.path.join(folder, f'bones.{name}.s.i'))
            t[2:].tofile(os.path.join(folder, f'bones.{name}.i'))
            print('bones', name, len(out), len(t))


if __name__ == '__main__':
    main()
