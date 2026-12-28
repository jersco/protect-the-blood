"""Crude war gear for the bones of `folk.py`: plates beaten out of black iron with edges like teeth, spikes, and cloth torn
into strips. `folk.py`, `heavies.py` and `mages.py` put their soldiers together from it."""
import numpy as np

from folk import CLOTH, HIDE, HIPS, LEATHER, METAL, SKIRT, STEEL
from life import V, rgb

SOOT = rgb(16, 14, 14)


def some(k, seed):
    """`k` throws between 0 and 1, the same ones every time."""
    return np.random.default_rng(seed).random(k)


def spike(f, a, b, r, piece, bone, tone=.8, dye=STEEL, stuff=METAL, sides=5, **more):
    """A point of iron from `a` to `b`, bright at its tip."""
    f.tube([(*a, r, r), (*b, r * .08, r * .08)], sides, piece, bone, dye, stuff, tone=lambda p, s: tone * (.7 + 1.0 * s), dense=1, shut=(False, False), **more)


def horn(f, line, r, piece, bone, tone=.7, dye=STEEL, stuff=METAL, sides=7):
    """A horn along a line, in rings, to a point."""
    k = len(line) - 1
    f.tube([(*p, r * (1 - .94 * (i / k) ** 1.3), r * (1 - .94 * (i / k) ** 1.3)) for i, p in enumerate(line)], sides, piece, bone, dye, stuff, tone=lambda p, s: tone * (.75 + .25 * np.sign(np.sin(s * 34)) * (s < .8) + .8 * s ** 3), dense=2)


def studs(f, places, r, piece, bone, look=(0, 0, 0), **more):
    """Rivets: four small faces each, and only where the eye is near."""
    if not f.near:
        return
    for q in places:
        q = V(q)
        o = q - V(look)
        o = o / np.linalg.norm(o)
        spike(f, q - o * r * .3, q + o * r * .9, r, piece, bone, 1.25, sides=4, **more)


def lame(f, z, piece, bone, top, high, near_, reach, drop, half, lift=0.0, jag=.016, tone=.8, seed=1, x=0.0, stuff=METAL):
    """A plate over the shoulder, open toward the neck: from `near_` to `reach` out of the joint at `high`, falling by `drop`,
    its outer end lifted by `lift`; teeth all along its edge."""
    n, m = (11, 5) if f.near else (7, 3)
    a = np.linspace(-half, half, n)
    s = np.linspace(0, 1, m)
    tooth = np.where(np.arange(n) % 2 == 1, 1.0, -.35) * (.55 + .7 * some(n, seed))
    g = np.zeros((m, n, 3))
    for i, t in enumerate(s):
        r = near_ + (reach - near_) * t + (jag * .7 * tooth if i == m - 1 else 0)
        y = high + (top - high) * (1 - t) ** 1.5 - drop * t ** 1.6 + lift * np.maximum(np.cos(a), 0) ** 3 * t ** 3 - (jag * tooth if i == m - 1 else 0)
        g[i] = np.stack([x + np.sin(a) * r * .92, y, z * (.092 + np.cos(a) * r)], 1)
    k = tone * (.62 + .30 * s + .95 * s ** 6)
    f.sheet(g, piece, bone, STEEL, stuff, k[:, None] * np.ones(n), thick=.006, toward=(x, high - .10, z * .08), beat=.0035)


def shoulder(f, z, piece, bone, large=1.0, lames=3, spikes=3, seed=1, hooked=False):
    """Lames one under the other, the topmost the widest, and spikes out of it, or claws that bend back to the neck."""
    for i in range(lames):
        lame(f, z, piece, bone, .846 - .030 * i, .826 - .034 * i, .020, (.112 - .014 * i) * large, .036, 1.75 - .12 * i, lift=(.040 if i == 0 else .012) * large, jag=.017, tone=.62 - .04 * i, seed=seed + i)
    for i in range(spikes):
        a = (i - (spikes - 1) / 2) * .85
        q = V([np.sin(a) * .058 * large, .838, z * (.096 + np.cos(a) * .052 * large)])
        if hooked:
            horn(f, [q, q + V([np.sin(a) * .03, .045, z * .040]), q + V([np.sin(a) * .04, .105, z * .040]), q + V([np.sin(a) * .03, .150, z * .010])], .015, piece, bone, sides=5)
            continue
        spike(f, q, q + V([np.sin(a) * .036, .072 - .012 * abs(i - (spikes - 1) / 2), z * (.018 + .030 * np.cos(a))]) * large, .0125, piece, bone)


def bands(f, rows, piece, bone, sides=18, jag=.014, tone=.62, wave=None, bend=None):
    """Plates about the trunk, each `(top, low, depth and width above, depth and width below, x)`, the upper over the lower."""
    for i, (top, low, a, b, c, d, x) in enumerate(rows):
        f.tube([(x, top, 0, a, b), (x, (top + low) / 2, 0, (a + c) / 2 + .003, (b + d) / 2 + .003), (x, low, 0, c, d)], sides, piece, bone, STEEL, METAL, tone=lambda p, s: tone * (.66 + .25 * s + .85 * s ** 7), dense=1, bend=bend, shut=(False, False), thin=i == len(rows) - 1, wave=wave, jag=jag, beat=.003)


def strips(f, piece, dye, way, x, wide, top, low, count, seed, spread=.060, bone=SKIRT, tone=1.0, stuff=CLOTH, curve=1.2, uneven=.10):
    """Cloth before (`way` 1) or behind (-1) the legs, torn into strips that end where they were torn."""
    long, m, r = some(count, seed), 6 if f.near else 4, some(count * 3, seed + 7)
    s = np.linspace(0, 1, m)
    for i in range(count):
        a, b = -1 + 2 * i / count, -1 + 2 * (i + 1.10) / count
        end = low + uneven * long[i]
        g = np.zeros((m, 3, 3))
        for j, u in enumerate((a, (a + b) / 2, b)):
            # Each narrows to a tip somewhere of its breadth.
            tip = a + (b - a) * (.25 + .5 * r[i])
            q = u + (tip - u) * np.clip((s - .62) / .38, 0, 1) ** 1.3 * .85
            y = top + (end - top) * s + (.030 * np.abs(u - tip) / max(b - a, .01)) * s ** 4
            out = x * np.cos(q * curve) + spread * s ** .75 + (.010 * (i % 2) + .010 * np.cos(q * 9)) * s ** .5
            g[:, j] = np.stack([way * out, y, np.sin(q * curve) * wide / np.sin(curve) * (1 + .12 * s)], 1)
        k = tone * (1 - .22 * (i % 2)) * (1 - .55 * s ** 3)
        f.sheet(g, piece, bone, dye, stuff, k[:, None] * V([1.0, .82, 1.0]), flow=s[:, None] * np.ones(3), toward=(-way, .5, 0))


def panel(f, piece, dye, rows, half, seed, way=1, bone=HIPS, bend=None, stuff=CLOTH):
    """A cloth before (`way` 1) or behind the chest, hanging from the shoulders over `rows` (x, y, z, depth, width) of what is
    under it; its sides are frayed, and it is darker in the folds and toward its edges."""
    n = 9 if f.near else 5
    u = np.linspace(-1, 1, n)
    edge = np.random.default_rng(seed).random((len(rows), 2)) * .30
    g = np.zeros((len(rows), n, 3))
    for i, (x, y, _, a, b) in enumerate(rows):
        q = np.where(u < 0, u * (1 - edge[i, 0]), u * (1 - edge[i, 1])) * half
        fold = .005 * np.cos(u * 10 + i * .5)
        g[i] = np.stack([x + way * np.cos(q) * (a + fold), y + (i == 0) * .016 * np.cos(u * 5 + seed), np.sin(q) * (b + fold)], 1)
    b2, w = (None, 0.0) if bend is None else bend(g.reshape(-1, 3))
    f.sheet(g, piece, bone, dye, stuff, np.ones((len(rows), 1)) * (.94 - .24 * (np.cos(u * 10) < 0) - .22 * u ** 6), bone2=b2, w=w, toward=(-way * .3, .65, 0))


def strap(f, line, piece, bone, wide=.012, tone=.5):
    """Of leather, crudely over all, with its rivets."""
    f.tube([(*p, .004, wide) for p in line], 5, piece, bone, HIDE, LEATHER, tone, dense=1, front=(1, 0, 0))
