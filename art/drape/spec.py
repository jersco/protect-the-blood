"""A body and garments on it as grids, for `drape.js` to let the garments fall: `python3 spec.py FOLDER` writes spec.json.

    python3 spec.py WORK
    cp drape.js WORK; ba script.run --root WORK --path drape.js --params '{"name":"coat","frames":36}'   # and gown, breech, sleeve, cloak
    python3 ../drapes.py WORK"""
import json, sys, os
import numpy as np
V = np.array
def ring(rows, n, dense):
    r = V(rows, float); s = np.linspace(0, 1, len(r)); t = np.linspace(0, 1, dense)
    r = np.stack([np.interp(t, s, r[:, k]) for k in range(5)], 1)
    a = 2 * np.pi * np.arange(n) / n
    p = np.stack([r[:, :1] + np.cos(a) * r[:, 3:4], np.repeat(r[:, 1:2], n, 1), r[:, 2:3] + np.sin(a) * r[:, 4:5]], 2)
    return p
# x, y, z, half depth, half width
trunk = [(0, .44, 0, .050, .070), (-.004, .500, 0, .066, .088), (-.002, .545, 0, .058, .078), (.002, .600, 0, .055, .072), (.008, .665, 0, .066, .086), (.011, .725, 0, .073, .101), (.003, .772, 0, .066, .106), (-.004, .805, 0, .050, .084), (-.004, .830, 0, .036, .042)]
leg = lambda z: [(0, .500, z * .043, .056, .048), (.005, .430, z * .045, .057, .048), (.006, .345, z * .045, .047, .042), (.010, .270, z * .043, .042, .037), (-.006, .200, z * .043, .043, .038), (-.004, .110, z * .042, .032, .030), (0, .045, z * .042, .026, .025)]
arm = [(0, .800, .094, .028, .024), (0, .775, .110, .037, .034), (0, .700, .110, .034, .031), (0, .630, .107, .028, .027), (0, .590, .106, .032, .029), (.003, .530, .106, .025, .023), (.004, .490, .106, .020, .018)]
y = lambda rows, more: [(a, b, c, d + more, e + more) for a, b, c, d, e in rows]
coat = [(-.004, .815, 0, .058, .092), (.003, .780, 0, .078, .118), (.011, .725, 0, .086, .114), (.008, .665, 0, .080, .100), (.002, .600, 0, .070, .087), (-.002, .555, 0, .064, .084), (-.003, .500, 0, .078, .100), (0, .420, 0, .092, .112), (0, .330, 0, .100, .122)]
gown = coat[:6] + [(-.003, .500, 0, .080, .102), (0, .330, 0, .104, .124), (0, .180, 0, .122, .140), (0, .050, 0, .136, .152)]
breech = [(0, .510, .043, .060, .050), (.004, .430, .046, .064, .052), (.006, .345, .047, .058, .050), (.008, .270, .046, .056, .049), (-.002, .205, .045, .054, .047), (-.004, .165, .044, .040, .037)]
sleeve = [(0, .806, .090, .030, .026), (0, .780, .112, .044, .040), (0, .700, .112, .045, .040), (0, .630, .110, .042, .039), (0, .590, .109, .043, .039), (.003, .545, .107, .040, .036), (.004, .505, .106, .024, .022)]
def even(rows, n, dense):
    """Rows at even heights."""
    r = V(rows, float); o = np.argsort(r[:, 1]); q = np.linspace(r[0, 1], r[-1, 1], dense)
    return ring([[np.interp(h, r[o, 1], r[o, k]) if k != 1 else h for k in range(5)] for h in q], n, dense)
def cloak(n, m):
    g = np.zeros((m, n, 3))
    for i, s in enumerate(np.linspace(0, 1, m)):
        a = np.pi + np.linspace(-1, 1, n) * (1.9 - .5 * s)
        r = np.interp(s, [0, .10, .25, 1], [.062, .126, .150, .175]); h = np.interp(s, [0, .10, .25, 1], [.845, .806, .710, .110])
        g[i] = np.stack([np.cos(a) * r * (.66 + .22 * s) - .004 - .03 * s, np.full(n, h), np.sin(a) * r * 1.04], 1)
    return g
body = [ring(trunk, 32, 40), ring(leg(1), 20, 40), ring(leg(-1), 20, 40), ring(arm, 16, 36)]
b2 = ring(arm, 16, 36); b2[..., 2] *= -1; body.append(b2[:, ::-1])
out = {'body': [b.tolist() for b in body], 'cloth': {}}
def put(name, g, pins, more, closed=True, stiff=1.0, seed=1):
    r = np.random.default_rng(seed); g = g + r.normal(0, .0008, g.shape)
    out['cloth'][name] = {'g': g.tolist(), 'pins': pins, 'more': more, 'closed': closed, 'stiff': stiff}
h = lambda rows, m, lo, hi: [i for i, q in enumerate(np.linspace(rows[0][1], rows[-1][1], m)) if lo <= q <= hi]
put('coat', even(coat, 60, 42), [0, 1] + h(coat, 42, .548, .566), .10)
put('gown', even(gown, 68, 60), [0, 1] + h(gown, 60, .546, .568), .11, seed=2)
put('breech', even(breech, 40, 44), [0, 1, 42, 43], .15, seed=3)
put('sleeve', even(sleeve, 36, 38), [0, 1, 36, 37], .15, seed=4)
put('cloak', cloak(56, 48), [0, 1, 2], .10, closed=False, seed=5)
json.dump(out, open(os.path.join(sys.argv[1], 'spec.json'), 'w'))
