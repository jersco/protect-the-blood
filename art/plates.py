"""Black iron and torn cloth for those seen up close: a paint of hammered plate, spikes, claws and jagged plates as grids of
points, and cloth that ends in rags. `iron.py` has the same for the many on the land."""
from paints import *

TARNISH = rgb(112, 82, 42)   # what is left of the gold


def iron(base=rgb(54, 54, 59), trims=(), rivets=(), trim_w=.012, trim=rgb(96, 96, 102), blows=34.0, **_):
    """Plate as the hammer left it: each blow at its own slant, rust and soot in the hollows, scratches to the bare metal.
    `trims`: how far along the part a raised rim lies (0 to 1), its edge chipped."""
    def paint(c):
        P, v, u = c['P'], c['v'], c['u']; g = fbm(P * 14, 201); fine = fbm(P * 62, 203)
        bent = np.stack([g, fbm(P * 17, 205), fbm(P * 15, 207)], -1); blow = np.floor(P * blows + bent * 2.4)
        # Which way a blow slants says how much of the sky it shows.
        slant = noise(blow + .5, 209); L = .42 + .62 * slant + .30 * (fine - .5) + .22 * bands(v, .24, .15)
        col = np.broadcast_to(base, P.shape) * 1.0
        rust = step(.50, .80, fbm(P * 12 + 7, 211)) * (.35 + .65 * fine); col = mix(col, rgb(74, 42, 27), rust[..., None] * .75); L = L * mix(1, .82, rust)
        soot = step(.46, .24, g); L = L * mix(1, .38, soot)
        cut = fbm(np.stack([P[..., 0] * 30 + P[..., 1] * 130, P[..., 1] * 44 - P[..., 2] * 100, P[..., 2] * 30], -1), 213); bare = step(.70, .76, cut); col = mix(col, rgb(150, 150, 154), bare[..., None] * .75); L = mix(L, .95, bare * .8)
        gloss = .60 - .40 * rust; spec = np.broadcast_to(rgb(186, 190, 200), P.shape) * 1.0
        for at in trims:
            e = (v - at) * c['long'] / trim_w + .7 * (noise(P * 44, 215) - .5); on = step(1.0, .86, np.abs(e)); L = L * mix(1, .35, step(1.9, 1.0, np.abs(e)) * (1 - on))
            col = mix(col, trim, on[..., None] * .8); L = mix(L, .52 + .75 * slant - .35 * e, on)
        for at, n in rivets:
            du = ((u * n) % 1 - .5) / n * c['wide']; dv = (v - at) * c['long']; r = np.hypot(du, dv)
            L = L * mix(1, .35, step(.0135, .0085, np.hypot(du, dv - .003))); on = step(.0088, .0070, r); L = mix(L, 1.15 - 60 * dv, on)
        return col, L, gloss, spec
    return paint


def tattered(paint, frm=.55, seed=231, strips=24.0, holes=.35):
    """What `paint` gives, its lower part in rags from `frm` on: what is torn away is cut out, and its rim is dark and frayed."""
    def of(c):
        col, L, g, s = paint(c); v = c['v']; at = c['s'] * strips; k = np.floor(at); x = np.abs(at - k - .5) * 2
        long = noise(np.stack([k * 1.7, 0 * v, 0 * v], -1), seed); fray = noise(c['P'] * 70, seed + 2)
        end = frm + (1 - frm) * (.30 + .70 * long) - .20 * (1 - frm) * x ** 2 - .05 * fray; hole = fbm(c['P'] * V(15, 8, 15), seed + 1) + .16 * (v - .5)
        slit = step(.90, .97, x + .10 * (fray - .5)) * (v > frm + .10 * long); gone = (v > end) | (hole > 1 - holes) | (slit > .5)
        L = L * mix(1, .55, np.maximum(step(.06, .0, end - v), step(.07, .0, 1 - holes - hole))); return col, L, np.where(gone, -1.0, g), s
    return of


def thorn(a, b, r, n=5):
    """A spike from `a` to `b`."""
    a, b = np.asarray(a, float), np.asarray(b, float); d = unit(b - a); side = V(1, 0, 0) if abs(d[0]) < .8 else V(0, 0, 1)
    return tube([(a - d * r * .6, r, r, d), (b, r * .05, r * .05, d)], n, side=side, power=1.6, cap=False)


def claw(line, r, n=6):
    """A horn along `line`, thick at its root, to a point."""
    k = len(line) - 1; return tube([(np.asarray(p, float), r * (1 - .95 * (i / k) ** 1.4), r * (1 - .95 * (i / k) ** 1.4)) for i, p in enumerate(line)], n, side=V(0, 0, 1))


def gnawed(g, rows, deep, along, seed=1):
    """The rows of a part moved `along` a direction by up to `deep`, one point far and the next little: an edge of teeth."""
    g = np.array(g, float); n = g.shape[1]; k = np.random.default_rng(seed).random(n) * .7 + .45; k = np.where(np.arange(n) % 2 == 1, k, -.15 * k)
    if np.allclose(g[0, 0], g[0, -1]): k[-1] = k[0]
    for r in rows: g[r] += np.outer(k * deep, np.asarray(along, float))
    return g


def flare(c, out, ahead, reach, wide, half, drop, lift, jag, seed, n=9, thick=.010):
    """A plate over a joint at `c`: it reaches `out`, falls by `drop`, turns up again by `lift` at its end, and ends in teeth."""
    out, ahead, up = unit(np.asarray(out, float)), unit(np.asarray(ahead, float)), V(0, 1, 0)
    r = np.random.default_rng(seed).random(n); a = np.linspace(-half, half, n); tooth = np.where(np.arange(n) % 2 == 1, .5 + .7 * r, -.4 * r); top = []
    for s in (0, .35, .7, 1):
        q = (.22 + .78 * s) * reach + (jag * tooth if s == 1 else 0); y = -drop * s ** 1.7 + lift * np.maximum(np.cos(a), 0) ** 2 * s ** 4 - (jag * .5 * tooth if s == 1 else 0)
        top.append(c + np.outer(np.cos(a) * q, out) + np.outer(np.sin(a) * q * wide, ahead) + np.outer(y, up))
    under = [t - up * thick for t in top[::-1]]; return np.array(top + under + top[:1])
