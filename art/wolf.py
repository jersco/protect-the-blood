"""The beast: a werewolf. It stands up like a man on the hind legs of a wolf, hunched, with shoulders too wide and arms too long for
it, black and shaggy but for the lean grey hide of chest and belly."""
import sys
from paints import *

HIPS, CHEST, NECK, HEAD, JAW, ARM_L, FORE_L, PAW_L, ARM_R, FORE_R, PAW_R, LEG_L, SHIN_L, HOCK_L, LEG_R, SHIN_R, HOCK_R, TAIL = range(18)
OTHER = np.array([0, 1, 2, 3, 4, 8, 9, 10, 5, 6, 7, 14, 15, 16, 11, 12, 13, 17, 18, 19], float)
m = Model((2048, 2048)); m.airy = ('lock',); m.other = lambda b: OTHER[b.astype(int)]
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1); rnd = np.random.default_rng(21)
one = lambda b: (lambda i, j, p: (b, b, 0))
ROOT, TIP, BACK, PALE = rgb(26, 24, 29), rgb(62, 56, 62), rgb(46, 42, 49), rgb(128, 118, 112)
HIDE, BARE, GUM, BONE_, CLAW = rgb(58, 46, 48), rgb(150, 122, 106), rgb(110, 26, 30), rgb(214, 200, 168), rgb(44, 38, 38)
PIV = dict(HIPS=V(0, 1.02, -.10), CHEST=V(0, 1.22, -.04), NECK=V(0, 1.78, .06), HEAD=V(0, 1.95, .24), JAW=V(0, 1.165, .70), ARM=V(.31, 1.67, .02), FORE=V(.45, 1.27, -.06), PAW=V(.50, .84, .09), LEG=V(.145, 1.00, -.09), SHIN=V(.20, .62, .12), HOCK=V(.20, .31, -.24), TAIL=V(0, 1.03, -.23))

def fine(path, k):
    """The path with k steps for each of its own, round where it was cornered."""
    a = np.array([np.r_[np.asarray(p[0], float), p[1], p[2]] for p in path]); e = np.r_[a[:1] * 2 - a[1:2], a, a[-1:] * 2 - a[-2:-1]]; out = []
    for i in range(len(a) - 1):
        p0, p1, p2, p3 = e[i:i + 4]
        for t in np.arange(k) / k: out.append(.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return [(q[:3], q[3], q[4]) for q in out + [a[-1]]]
def spine(i, j, p):
    y, z = p[1], p[2]; n_ = y + .55 * z
    if n_ < 1.62: return (HIPS, CHEST, float(step(1.06, 1.34, y)))
    return (CHEST, NECK, float(step(1.68, 1.88, n_))) if z < .15 else (NECK, HEAD, float(step(.15, .28, z)))

# --- what covers him
def coat(root=ROOT, tip=BACK, freq=60, along=1.6, tile=.42, size=240, across=False):
    base = pelt(root, tip, along=along, freq=freq)
    def paint(c):
        col, L, g, s = base(c); P = c['P']; k = short_coat(c, tile, size, across); L = (.34 + .74 * np.clip((k - .45) * 1.5, 0, 1.5)) * (.80 + .40 * fbm(P * 9, 203)); return col, L, g, s
    return paint
def flesh(P, L=0):
    """Hide with little hair on it: mottled, drawn over sinews, here and there a vein."""
    big = fbm(P * 11, 231); s = fbm(P * V(46, 22, 46), 233); f = fbm(P * 120, 235); vein = bands(fbm(P * V(16, 9, 16), 237), .5, .012)
    col = mix(np.broadcast_to(BARE, P.shape), np.broadcast_to(BARE * V(.62, .56, .60), P.shape), step(.42, .68, big)[..., None]); col = mix(col, np.broadcast_to(rgb(126, 82, 74), P.shape), (.35 * step(.55, .75, s))[..., None])
    return col, (.62 + .50 * s + .30 * (f - .5)) * (1 - .22 * vein), .30 + .12 * s
def half(cover, relief=None, **k):
    """Fur where `cover` is 1 and bare hide where it is 0, the edge of it in strands."""
    fur = coat(**k)
    def paint(c):
        P = c['P']; col, L, g, s = fur(c); m_ = np.clip(cover(P, c['N']) + .9 * (fbm(P * V(34, 9, 34), 239) - .5), 0, 1); m_ = step(.36, .60, m_)
        c2, l2, g2 = flesh(P); l2 = l2 * (relief(P) if relief else 1) * mix(1, .60, step(0, .8, m_) * (1 - m_) * 2)
        return mix(c2, col, m_[..., None]), mix(l2, L, m_), mix(g2, g, m_), mix(np.clip(c2 * 1.9, 0, 1), s, m_[..., None])
    return paint

# --- the trunk: a wide chest on a narrow waist, the back in a hump
trunk = [(V(0, .90, -.11), .095, .085), (V(0, .97, -.11), .165, .135), (V(0, 1.07, -.085), .152, .120), (V(0, 1.18, -.050), .130, .102), (V(0, 1.30, -.040), .166, .132), (V(0, 1.44, -.045), .236, .188), (V(0, 1.58, -.035), .286, .218), (V(0, 1.70, .010), .268, .205), (V(0, 1.80, .065), .185, .175), (V(0, 1.89, .135), .138, .150), (V(0, 1.955, .215), .120, .128), (V(0, 1.985, .285), .108, .112)]
tg = tube(fine(trunk, 2), 26, power=2.15)
bump = lambda P, x, y, rx, ry: np.exp(-((np.abs(P[..., 0]) - x) / rx) ** 2 - ((P[..., 1] - y) / ry) ** 2)
fr = step(.02, .12, tg[..., 2] + .06) * step(1.80, 1.66, tg[..., 1])
tg[..., 2] += fr * (.040 * bump(tg, .115, 1.535, .085, .070) - .022 * bump(tg, 0, 1.52, .022, .10) + .014 * bump(tg, .045, 1.25, .035, .11) - .012 * bump(tg, 0, 1.25, .014, .13) - .016 * bump(tg, .13, 1.40, .07, .035))
bk = step(-.05, -.14, tg[..., 2]) * step(1.0, 1.2, tg[..., 1]); tg[..., 2] -= bk * (.030 * bump(tg, .13, 1.60, .08, .10) - .014 * bump(tg, 0, 1.45, .020, .30))
def belly(P):
    """The muscles and ribs of the front, as light and dark."""
    x, y = np.abs(P[..., 0]), P[..., 1]; r = np.ones(x.shape); on = lambda a, b, e=.03: step(a - e, a + e, y) * step(b + e, b - e, y)
    r = r * (1 - .50 * bands(x, 0, .011) * on(1.06, 1.60))
    yp = 1.462 + 2.2 * np.clip(x - .10, 0, 1) ** 2 * 1.6 + .10 * np.clip(.05 - x, 0, 1); d = y - yp; w = step(.24, .20, x)
    r = r * (1 - .55 * bands(d, -.010, .020) * w) + .34 * bands(d, .050, .045) * w
    for q in (1.135, 1.215, 1.295, 1.372): r = r * (1 - .40 * bands(y + .25 * x, q, .010) * step(.080, .062, x)) + .16 * bands(y + .25 * x, q + .036, .026) * step(.080, .060, x)
    r = r * (1 - .38 * bands(x + .10 * (y - 1.25), .082, .014) * on(1.08, 1.40))
    rib = (y - .42 * x) / .047; r = r * (1 - (.44 * bands(rib % 1, .5, .24) - .20 * bands(rib % 1, .02, .2) ) * step(.080, .10, x) * on(1.20, 1.42))
    for k in range(3):   # four old cuts across it
        d = (P[..., 0] - .02) * .80 + (y - 1.50 + .040 * k) * .60; e = (P[..., 0] - .02) * -.60 + (y - 1.50) * .80; cut = bands(d, .004 * np.sin(e * 30), .0055) * step(.17, .13, np.abs(e + .02 * k)); r = r * (1 - .62 * cut) + .32 * bands(d, .009, .004) * step(.17, .13, np.abs(e))
    return r
cover = lambda P, N: 1 - step(.12, .50, N[..., 2]) * step(1.66, 1.58, P[..., 1] + .10 * np.abs(P[..., 0])) * step(1.02, 1.10, P[..., 1] - .5 * np.abs(P[..., 0]))
m.add(tg, spine, half(cover, belly), 1.0, name='body', crease=60, edge=.25)

# --- limbs
P_ = PIV; low = lambda a, b, t: mix(P_[a], P_[b], t)
part = lambda p, A, B: float(np.dot(p - P_[A], P_[B] - P_[A]) / np.sum((P_[B] - P_[A]) ** 2))
def limb(pts, bones, name, paint, dens=.95, n=14, k=2): g = tube(fine(pts, k), n, power=2.05); m.add(g, bones, paint, dens, mirror=True, name=name, crease=60, edge=.25); return g
def arm_b(i, j, p):
    a, b = part(p, 'ARM', 'FORE'), part(p, 'FORE', 'PAW')
    if a < .5: return (CHEST, ARM_L, float(step(-.32, .16, a)))
    return (ARM_L, FORE_L, float(step(-.20, .16, b))) if b < .5 else (FORE_L, PAW_L, float(step(.86, 1.04, b)))
ag = limb([(P_['ARM'] + V(-.17, .055, -.02), .060, .075), (P_['ARM'] + V(-.085, .055, -.01), .105, .130), (P_['ARM'] + V(.005, .010, .0), .118, .138), (low('ARM', 'FORE', .24), .104, .122), (low('ARM', 'FORE', .50), .078, .098), (low('ARM', 'FORE', .80), .062, .076), (P_['FORE'] + V(0, 0, -.006), .062, .074), (low('FORE', 'PAW', .20), .078, .086), (low('FORE', 'PAW', .42), .070, .076), (low('FORE', 'PAW', .72), .048, .052), (P_['PAW'], .040, .038)],
     arm_b, 'arm', half(lambda P, N: 1 - .95 * step(1.72, 1.60, P[..., 1]) * step(1.16, 1.26, P[..., 1]) * step(-.35, .25, N[..., 2] - .55 * N[..., 0]), lambda P: 1 - .30 * bands(P[..., 2] - .25 * (P[..., 1] - 1.45), .035, .012) * step(1.62, 1.50, P[..., 1])))
def leg_b(i, j, p):
    a, b = part(p, 'LEG', 'SHIN'), part(p, 'SHIN', 'HOCK')
    if p[1] > .72: return (HIPS, LEG_L, float(step(1.08, .86, p[1])))
    return (LEG_L, SHIN_L, float(step(-.18, .18, b))) if b < .6 and p[1] > .42 else (SHIN_L, HOCK_L, float(step(.84, 1.04, b)) if p[1] > .29 else 1.0)
lg = limb([(P_['LEG'] + V(-.045, .10, .0), .070, .110), (P_['LEG'] + V(-.005, .02, .01), .118, .150), (low('LEG', 'SHIN', .30), .122, .150), (low('LEG', 'SHIN', .65), .094, .118), (P_['SHIN'] + V(0, .03, .010), .070, .082), (P_['SHIN'] + V(0, -.045, -.015), .066, .078), (low('SHIN', 'HOCK', .38), .062, .080), (low('SHIN', 'HOCK', .74), .042, .050), (P_['HOCK'] + V(0, .0, -.012), .040, .046), (P_['HOCK'] + V(0, -.09, .055), .038, .040), (P_['HOCK'] + V(0, -.19, .130), .046, .044)],
     leg_b, 'leg', coat(freq=70), .85)
def skin(c):
    P = c['P']; s = fbm(P * 40, 211); L = .60 + .75 * s; L = L * (1 - .5 * step(.62, .70, fbm(P * V(90, 30, 90), 213))); L = L * (1 - .35 * bands((c['v'] * 9) % 1, .5, .18)); return np.broadcast_to(HIDE * 1.15, P.shape) * 1.0, L, np.full(L.shape, .35), np.broadcast_to(HIDE * 2.2, P.shape) * 1.0
def claw(c):
    v = c['v']; s = fbm(c['P'] * 90, 215); return mix(np.broadcast_to(CLAW, c['P'].shape), np.broadcast_to(BONE_, c['P'].shape), step(.25, 1, v)[..., None] * .80), .80 + .5 * s, np.full(v.shape, .75), np.broadcast_to(rgb(240, 232, 210), c['P'].shape) * 1.0
def paw(c0, bone, s, spread, name):
    m.add(tube([(c0 + V(0, .035, -.050) * s, .040 * s, .036 * s, Z), (c0 + V(0, .015, .0) * s, .062 * s, .046 * s, Z), (c0 + V(0, .0, .060) * s, .076 * s, .040 * s, Z), (c0 + V(0, -.010, .100) * s, .066 * s, .028 * s, Z)], 9, power=2.6), one(bone), coat(freq=70), 1.1, mirror=True, name=name, crease=40, edge=.5)
    for k in range(4):
        f = (k - 1.5) / 1.5; b = c0 + V(f * .052, -.004, .080 - .016 * abs(f)) * s; o = unit(V(f * spread, 0, 1)); l = (1 - .16 * abs(f)) * s
        k1, k2, k3 = b + o * .050 * l + Y * .026 * s, b + o * .108 * l + Y * .004 * s, b + o * .142 * l - Y * .034 * s
        m.add(tube([(b, .024 * s, .024 * s), (k1, .024 * s, .023 * s), (mix(k1, k2, .5), .0195 * s, .019 * s), (k2, .022 * s, .021 * s), (k3, .015 * s, .015 * s)], 6, power=2.3), one(bone), skin, 1.6, mirror=True, name=name + ' toe', key='toe', crease=50, edge=.25)
        m.add(tube([(k3 + Y * .008 * s - o * .010 * s, .0125 * s, .0135 * s), (k3 + o * .022 * s - Y * .006 * s, .0100 * s, .0115 * s), (k3 + o * .048 * s - Y * .030 * s, .0055 * s, .0065 * s), (k3 + o * .058 * s - Y * .058 * s, .0010, .0010)], 5), one(bone), claw, 1.8, mirror=True, name='claw', key='claw', crease=45)
paw(V(.200, .108, -.075), HOCK_L, 1.16, .34, 'foot')
# The hand: a man's, too long, each finger ending in a hook.
W = P_['PAW']; D = unit(V(.05, -1, .16)); A = unit(V(.92, .03, -.38)); A = unit(A - D * np.dot(A, D)); PN = np.cross(A, D); PN = PN if PN[2] < 0 else -PN
m.add(tube(fine([(W - D * .015, .040, .036), (W + D * .035, .046, .034), (W + D * .090, .060, .032), (W + D * .135, .058, .026)], 2), 10, side=A, power=2.5), one(PAW_L), half(lambda P, N: .55 * step(.79, .84, P[..., 1])), 1.4, mirror=True, name='palm', crease=50, edge=.4)
def finger(b, o, ls, r, bend, name='finger'):
    ds = [unit(o + PN * q) for q in bend]; j1 = b + ds[0] * ls[0]; j2 = j1 + ds[1] * ls[1]; j3 = j2 + ds[2] * ls[2]
    m.add(tube([(b - ds[0] * .02, r * 1.0, r * 1.0), (mix(b, j1, .5), r * .86, r * .86), (j1, r * 1.10, r * 1.08), (mix(j1, j2, .5), r * .76, r * .78), (j2, r * .92, r * .90), (j3, r * .60, r * .62)], 7, side=A, power=2.2), one(PAW_L), skin, 1.7, mirror=True, name=name, key='finger', crease=56, edge=.25)
    c1, c2 = unit(ds[2] + PN * .15), unit(ds[2] + PN * .85); m.add(tube([(j3 - ds[2] * .012, r * .66, r * .74), (j3 + c1 * .026, r * .55, r * .66), (j3 + c1 * .055 + PN * .008, r * .30, r * .40), (j3 + c1 * .070 + c2 * .024, .0008, .0008)], 5, side=A), one(PAW_L), claw, 1.8, mirror=True, name='claw', key='claw2', crease=45)
for k, (f, l) in enumerate(((-1, .92), (-.34, 1.05), (.34, 1.0), (1, .84))): finger(W + D * (.128 - .012 * abs(f)) + A * f * .046, unit(D + A * f * .30), (.080 * l, .062 * l, .036 * l), .0185, (-.10, .35, .85))
finger(W + D * .045 - A * .040, unit(D * .75 - A * .80), (.055, .045, .030), .0200, (.10, .35, .80), 'thumb')

# --- head
hd = lambda z, y, rx, ry, dy=0: (V(0, y, z), rx, ry, unit(V(0, dy, 1)))
def skull(c):
    col, L, g, s = coat(freq=110, along=1, tile=.26, size=170)(c); P = c['P']; z = P[..., 2]; y = P[..., 1]; ax_ = np.abs(P[..., 0]); fr = step(.80, .98, z)
    col = mix(col, mix(np.broadcast_to(HIDE, P.shape), np.broadcast_to(PALE * .7, P.shape), step(.4, .7, fbm(P * 60, 221))[..., None]), fr[..., None] * .85)
    # Skin drawn up in folds along the snout, dark hollows for the eyes.
    f = np.sin(z * 210 + 26 * ax_ + 2 * fbm(P * 20, 3)); L = L * (1 - .42 * np.clip(f, 0, 1) * step(.80, .86, z) * step(1.03, .96, z) * step(1.165, 1.20, y))
    e = np.sqrt(((ax_ - .070) / .040) ** 2 + ((y - 1.248) / .026) ** 2 + ((z - .800) / .055) ** 2); L = L * mix(.18, 1, step(.5, 1.25, e))
    # The lip, wet and red, and blood dried round it.
    lip = step(1.158, 1.150, y) * step(.72, .76, z); col = mix(col, GUM, lip[..., None]); L = mix(L, .55 + .3 * fbm(P * 60, 5), lip); g = mix(g, .7, lip)
    red = step(.58, .68, fbm(P * V(30, 18, 30), 223) + .35 * step(1.22, 1.15, y) - .15) * step(.86, .94, z) * (1 - lip); col = mix(col, rgb(58, 9, 12), red[..., None] * .8); g = mix(g, .5, red); return col, L, g, s
m.add(tube([hd(.52, 1.205, .098, .105), hd(.60, 1.232, .126, .120), hd(.69, 1.242, .134, .112), hd(.755, 1.236, .116, .094), hd(.805, 1.222, .088, .076, -.2), hd(.86, 1.208, .078, .068, -.2), hd(.935, 1.198, .070, .060), hd(1.00, 1.194, .064, .054), hd(1.050, 1.190, .052, .044), hd(1.070, 1.188, .030, .028)], 14, power=2.35), one(HEAD), skull, 1.9, name='skull', crease=44, edge=.2)
def nose_(c): P = c['P']; s = fbm(P * 90, 225); return np.broadcast_to(rgb(30, 26, 30), P.shape) * 1.0, .7 + .6 * s - .6 * bands(np.hypot(np.abs(P[..., 0]) - .016, P[..., 1] - 1.196), 0, .010), np.full(s.shape, .85), np.broadcast_to(rgb(190, 200, 210), P.shape) * 1.0
m.add(tube([(V(0, 1.216, 1.028), .034, .024, Z), (V(0, 1.216, 1.056), .040, .030, Z), (V(0, 1.212, 1.080), .032, .023, Z), (V(0, 1.210, 1.088), .012, .010, Z)], 8, power=2.4), one(HEAD), nose_, 2.6, name='nose', crease=50, edge=.3)
def jaw(c):
    col, L, g, s = coat(freq=110, along=1, tile=.26, size=170)(c); P = c['P']; top = step(.25, .6, c['N'][..., 1]); col = mix(col, np.broadcast_to(HIDE, P.shape), .6); col = mix(col, np.broadcast_to(GUM * .8, P.shape), top[..., None]); L = mix(L, .5 + .3 * fbm(P * 60, 5), top)
    red = step(.50, .58, fbm(P * V(26, 12, 26), 227)) * step(.80, .92, P[..., 2]) * (1 - top); col = mix(col, rgb(88, 10, 14), red[..., None] * .85); return col, L, mix(g, .65, top), s
DOWN_ = .42  # the mouth stands a little open
def jp(z, y):   # a place on the jaw, turned open round its hinge
    q = V(0, y, z) - P_['JAW']; a = DOWN_; return P_['JAW'] + V(0, q[1] * np.cos(a) - q[2] * np.sin(a), q[1] * np.sin(a) + q[2] * np.cos(a))
jd = V(0, -np.sin(DOWN_), np.cos(DOWN_))
m.add(tube([(jp(.66, 1.150), .082, .046, jd), (jp(.74, 1.138), .078, .040, jd), (jp(.84, 1.128), .068, .032, jd), (jp(.93, 1.126), .058, .028, jd), (jp(1.00, 1.128), .048, .025, jd), (jp(1.026, 1.132), .022, .016, jd)], 10, power=2.5), one(JAW), jaw, 1.8, name='jaw', crease=44, edge=.2)
def tongue(c): P = c['P']; return np.broadcast_to(rgb(150, 44, 50), P.shape) * 1.0, (.7 + .5 * fbm(P * 50, 5)) * mix(.35, 1, c['v']) * (1 - .4 * bands(P[..., 0], 0, .006)), np.full(c['v'].shape, .75), np.broadcast_to(rgb(255, 190, 180), P.shape) * 1.0
m.add(tube([(jp(.74, 1.168), .034, .010, jd), (jp(.84, 1.162), .034, .010, jd), (jp(.95, 1.160), .030, .009, jd), (jp(.98, 1.168), .024, .008, unit(jd + V(0, .3, 0))), (jp(1.005, 1.176), .008, .003, unit(jd + V(0, .5, 0)))], 8), one(JAW), tongue, 1.5, name='tongue', crease=50)
def tooth(c): v = c['v']; s = fbm(c['P'] * 100, 229); return mix(np.broadcast_to(rgb(150, 112, 70), c['P'].shape), np.broadcast_to(BONE_, c['P'].shape), step(.1, .55, v)[..., None]), .85 + .4 * s, np.full(v.shape, .7), np.broadcast_to(rgb(255, 250, 230), c['P'].shape) * 1.0
def fang(p, d, l, w, bone, mirror=True):
    d = unit(d); m.add(tube([(p - d * .008, w, w), (p + d * l * .5, w * .68, w * .74), (p + d * l + V(0, 0, -.12 * l), .0008, .0008)], 5), one(bone), tooth, 2.2, mirror=mirror, name='tooth', key='tooth', crease=40)
for z, l, w in ((1.035, .024, .0065), (1.002, .072, .0130), (.965, .024, .0075), (.945, .030, .0085), (.910, .034, .0095), (.870, .036, .0100), (.830, .030, .0095)): fang(V(np.interp(z, (.8, .99, 1.04), (.070, .056, .034)), 1.158, z), V(.10, -1, .05), l, w, HEAD)
for z, l, w in ((1.010, .020, .0060), (.982, .060, .0115), (.950, .020, .0070), (.925, .026, .0080), (.885, .030, .0090), (.845, .030, .0090)): q = jp(z, 1.148); fang(V(np.interp(z, (.8, .98, 1.02), (.056, .044, .026)), q[1], q[2]), V(.08, 1, .32), l, w, JAW)
# Eyes that give light: gloss 1 in the picture says so to the shader.
def eye(c): r = np.linalg.norm((c['P'] - c['P'].mean((0, 1)))[..., :2], axis=-1); return np.broadcast_to(rgb(255, 118, 26), c['P'].shape) * 1.0, np.full(c['v'].shape, 1.0), np.full(c['v'].shape, 1.0), np.broadcast_to(rgb(255, 240, 200), c['P'].shape) * 1.0
en = unit(V(.55, .12, .83)); ec = V(.0800, 1.2500, .8080)
m.add(tube([(ec - en * .010, .0290, .0165, en), (ec + en * .006, .0280, .0155, en), (ec + en * .013, .0130, .0075, en)], 8, side=unit(V(.83, -.38, -.52))), one(HEAD), eye, 1.0, mirror=True, name='eye', crease=80, edge=0)
b0 = V(.020, 1.276, .872)
m.add(tube([(b0, .010, .010), (V(.048, 1.278, .848), .019, .014), (V(.086, 1.292, .806), .022, .015), (V(.120, 1.302, .760), .016, .013), (V(.130, 1.284, .720), .004, .004)], 6, side=Y), one(HEAD), coat(freq=110), 1.6, mirror=True, name='brow', crease=36)
def ear(c): P = c['P']; col, L, g, s = coat(freq=120)(c); inn = step(.2, .7, c['N'][..., 2]); return mix(col, np.broadcast_to(HIDE * 1.1, P.shape), inn[..., None]), L * mix(1, .7, inn), g, s
m.add(tube([(V(.082, 1.310, .640), .046, .024, V(.35, 1, -.45)), (V(.108, 1.375, .605), .050, .018, V(.35, 1, -.5)), (V(.132, 1.428, .570), .032, .011, V(.3, 1, -.6)), (V(.146, 1.486, .530), .002, .002, V(.2, 1, -.7))], 6, side=unit(V(1, -.2, .5)), power=1.6), one(HEAD), ear, 1.5, mirror=True, name='ear', crease=40)


# The head, set on the neck: a little shorter in the snout, larger, and looking down its nose.
HC, HAT, BIG, NOD = V(0, 1.22, .60), V(0, 2.005, .340), 1.20, .04
def set_(p):
    q = np.array(p, float) - HC; q[..., 2] = np.where(q[..., 2] > .18, .18 + (q[..., 2] - .18) * .88, q[..., 2]); q = q * BIG; y, z = q[..., 1].copy(), q[..., 2].copy(); q[..., 1] = y * np.cos(NOD) - z * np.sin(NOD); q[..., 2] = y * np.sin(NOD) + z * np.cos(NOD); return HAT + q
for p in m.parts:
    if p.name in ('skull', 'nose', 'jaw', 'tongue', 'tooth', 'eye', 'brow', 'ear'):
        p.g = set_(p.g)
        def at_home(c, paint=p.paint):   # it was painted where it was made
            q = (c['P'] - HAT); y, z = q[..., 1], q[..., 2]; y, z = (y * np.cos(NOD) + z * np.sin(NOD)) / BIG, (z * np.cos(NOD) - y * np.sin(NOD)) / BIG; z = np.where(z > .18, .18 + (z - .18) / .88, z)
            return paint(dict(c, P=np.stack([q[..., 0] / BIG, y, z], -1) + HC))
        p.paint = at_home
jp0 = jp
def jp(z, y): return set_(jp0(z, y))
P_['JAW'] = set_(P_['JAW'])

# --- fur that stands off
def lock(p, n_, d, l, w, bones, key, sag=.15, mirror=True, tip=TIP, root=ROOT):
    """A lock of hair: a card that bows, curved across so that it is never a line. It lies on what looks along n_."""
    d = unit(np.asarray(d, float)); n_ = unit(np.asarray(n_, float)); s = unit(np.cross(d, n_)); o = np.cross(s, d); o = o if np.dot(o, n_) > 0 else -o; k = sum(map(ord, key)) % 5; g = []; tw = .5 * (rnd.random() - .5); by = .30 * (rnd.random() - .5)
    for t in (0, .22, .48, .76, 1):
        c0 = p - d * .025 - o * .010 + d * l * t * (1 - .12 * t) + o * l * .10 * np.sin(np.pi * t) - Y * sag * l * t * t + s * by * l * t * t; s_ = unit(s + o * tw * t)
        g.append([c0 + s_ * w * x * (1.18 - .62 * t * t) + o * w * .42 * (1 - abs(x) * 1.3) for x in (-1, 0, 1)])
    m.add(np.array(g), (lambda i, j, q, b=bones: b), lock_paint(k, root, tip, deep=.86, shine=.08), 2.4, round_=False, mirror=mirror, name='lock', key='lock%d%d' % (k, int(tip[0] * 255)), crease=80, edge=0, soft=1.0)
def grow(g, bones, ts, angs, l, w, out=.45, flow=-1.0, fall=.25, jit=.60, sag=.10, tip=TIP, root=ROOT, mirror=True, keep=None):
    """Locks on the tube g, in rows `ts` (0 to 1 along it) at the angles `angs` (0 behind, pi before, + outward). `flow` 1 lies toward its end."""
    R, C = g.shape[0], g.shape[1] - 1; mid = g[:, :-1].mean(1); at = np.r_[0, np.cumsum(np.linalg.norm(np.diff(mid, axis=0), axis=1))]; at = at / at[-1]
    for i, t in enumerate(ts):
        aa = angs(t) if callable(angs) else angs
        for j, a in enumerate(aa):
            t_ = np.clip(t + (rnd.random() - .5) * .6 * (ts[1] - ts[0] if len(ts) > 1 else 0), 0, 1); a_ = a + (.5 * (i % 2) + .5 * (rnd.random() - .5)) * (aa[1] - aa[0] if len(aa) > 1 else .3)
            r = np.interp(t_, at, np.arange(R)); i0 = min(int(r), R - 2); u = r - i0; c = (a_ / (2 * np.pi) * C) % C; j0 = int(c); v = c - j0
            p = (g[i0, j0] * (1 - v) + g[i0, j0 + 1] * v) * (1 - u) + (g[i0 + 1, j0] * (1 - v) + g[i0 + 1, j0 + 1] * v) * u; e1 = mid[i0 + 1] - mid[i0]; n_ = p - mix(mid[i0], mid[i0 + 1], u); n_ = unit(n_ - unit(e1) * np.dot(n_, unit(e1)))
            if keep and not keep(p, n_): continue
            L_ = (l(t, a) if callable(l) else l) * (1 - jit / 2 + jit * rnd.random()); lock(p, n_, n_ * out + unit(e1) * flow - Y * fall, L_, w * (.85 + .3 * rnd.random()), bones(0, 0, p), 'k%d' % rnd.integers(5), sag, mirror=mirror, tip=tip, root=root)
S_ = np.linspace; bare = lambda p, n_: not (n_[2] > .22 and 1.04 < p[1] < 1.60)
GREY, MID = rgb(84, 76, 78), rgb(40, 36, 42)
# Loins and small of the back, then the hump, then the mane over both shoulders and down the breast.
grow(tg, spine, S_(.05, .20, 4), S_(.2, 2.95, 7), .15, .046, .30, tip=BACK, fall=.4)
grow(tg, spine, S_(.18, .52, 8), S_(.15, 1.75, 5), .15, .046, .30, tip=BACK, keep=bare)
grow(tg, spine, S_(.52, .74, 6), S_(.12, 1.55, 6), .22, .050, .36, tip=TIP, keep=bare)
grow(tg, spine, S_(.70, .90, 7), S_(.12, 2.9, 9), lambda t, a: .32 if a < 1.8 else .17, .050, .36, tip=TIP, fall=.45, sag=.18, keep=lambda p, n_: not (n_[2] > .30 and p[1] < 1.70))
grow(tg, spine, S_(.86, .985, 5), S_(.1, 3.0, 8), lambda t, a: .24 if a < 2 else .20, .046, .55, tip=TIP, fall=.35, sag=.15)
grow(tg, spine, S_(.20, .95, 24), [0.0], lambda t, a: np.interp(t, (.2, .5, .75, .95), (.15, .22, .34, .26)), .044, .95, tip=GREY, mirror=False, fall=0, sag=.08)
for k in range(9): y = 1.76 - .030 * (k % 5); x = .050 * (k // 5) + .02; lock(V(x, y, .20 - .30 * (1.76 - y)), Z, V(.10 * (k % 3 - 1), -1, .12), .19, .036, spine(0, 0, V(0, y, .16)), 'b%d' % k, .05)
# Arms: a mantle on the shoulder, a fringe down the back of the upper arm, and heavy cuffs.
grow(ag, arm_b, S_(.08, .30, 5), S_(-3.0, 2.6, 10), lambda t, a: .20 if a > -1.2 else .10, .044, .22, 1.0, .35, tip=TIP)
grow(ag, arm_b, S_(.30, .54, 6), S_(-3.0, 2.6, 9), lambda t, a: .14 if abs(a) < 1.4 else .09, .036, .20, 1.0, .1, tip=BACK)
grow(ag, arm_b, S_(.53, .93, 10), S_(-3.0, 2.6, 8), lambda t, a: .20 if abs(a) < 1.4 else .11, .038, .30, 1.0, .1, tip=TIP)
# Legs: shaggy to the knee, a brush behind each hock.
grow(lg, leg_b, S_(.07, .42, 9), S_(-3.0, 2.7, 8), .15, .042, .17, 1.0, .1, tip=BACK)
grow(lg, leg_b, S_(.42, .70, 6), S_(-2.9, 2.4, 6), lambda t, a: .16 if abs(a) < 1.2 else .09, .034, .24, 1.0, .1, tip=BACK)
grow(lg, leg_b, S_(.70, .93, 5), S_(-1.6, 1.2, 4), .11, .030, .45, 1.0, .1, tip=TIP)
# The ruff behind the cheeks, the top of the skull, the beard.
hb = (HEAD, HEAD, 0.0); turn_ = lambda v: V(v[0], v[1] * np.cos(NOD) - v[2] * np.sin(NOD), v[1] * np.sin(NOD) + v[2] * np.cos(NOD))
for ring_, (z, r, l) in enumerate(((.575, .135, .20), (.625, .138, .19), (.665, .130, .15))):
    for a in S_(.25 + .15 * (ring_ % 2), 2.8, 9): s, c = np.sin(a), np.cos(a); p = set_(V(s * r, 1.228 + c * (r - .010), z)); lock(p, V(s, c, 0), V(s * .75, c * .75, -.80) - Y * .25, l * (.85 + .3 * rnd.random()), .040, hb, 'r%d' % rnd.integers(5), .12, tip=TIP)
for z in S_(.56, .765, 6):
    for a in (0, .42, .84, 1.3):
        rx, ry = np.interp(z, (.52, .69, .77), (.112, .132, .108)), np.interp(z, (.52, .69, .77), (.105, .112, .088)); p = V(np.sin(a) * rx, np.interp(z, (.52, .69, .77), (1.205, 1.242, 1.232)) + np.cos(a) * ry, z); lock(set_(p), V(np.sin(a), np.cos(a), 0), V(np.sin(a) * .35, np.cos(a) * .35, -1), .13, .034, hb, 'r%d' % (int(z * 40 + a * 3) % 4), .04, mirror=a > 0)
for y, z in ((1.17, .70), (1.21, .69), (1.135, .69)): lock(set_(V(.105, y, z)), X, V(.6, -.35, -.9), .17, .036, hb, 'r0', .15)
for t in (0, .25, .5, .75): lock(jp(.72 + .24 * t, 1.106) + V(.026, 0, 0), V(.3, -1, 0), V(.2, -1, -.8), .13, .030, (JAW, JAW, 0.0), 'r1', .05)
# Tail: a thin root under long hair.
tl = [V(0, 1.02, -.21), V(0, .99, -.33), V(0, .88, -.44), V(0, .74, -.51), V(0, .58, -.54)]
m.add(tube([(p, w, w) for p, w in zip(tl, (.050, .050, .046, .036, .012))], 7), one(TAIL), coat(), .8, name='tail', crease=45)
for k in range(26):
    t = k / 25 * 3.85; i = min(int(t), 3); p = mix(tl[i], tl[i + 1], t - i); ax = unit(tl[i + 1] - tl[i]); a = k * 2.4; o = unit(np.cos(a) * X + np.sin(a) * np.cross(ax, X)); lock(p + o * .025, o, ax * 1.2 + o * .50, .24 - .02 * i, .042, (TAIL, TAIL, 0.0), 'a%d' % (k % 5), .08, mirror=False, tip=TIP)
# An arrow somebody left in him, and the iron somebody once held him with.
def shaft(c): return np.broadcast_to(rgb(120, 88, 54), c['P'].shape) * 1.0, .8 + .4 * fbm(c['P'] * V(60, 60, 60), 3), np.full(c['v'].shape, .1), np.broadcast_to(rgb(190, 160, 110), c['P'].shape) * 1.0
a0, ad = V(-.150, 1.68, -.17), unit(V(-.42, .55, -.80)); m.add(tube([(a0 - ad * .05, .0065, .0065), (a0 + ad * .42, .0065, .0065)], 5), one(CHEST), shaft, 1.2, name='arrow', crease=50)
for k in range(3):
    o = unit(np.cross(ad, V(np.cos(k * 2.09), .2, np.sin(k * 2.09)))); m.add(np.array([[a0 + ad * .33, a0 + ad * .33 + o * .004], [a0 + ad * .345, a0 + ad * .345 + o * .032], [a0 + ad * .415, a0 + ad * .405 + o * .034], [a0 + ad * .42, a0 + ad * .42 + o * .004]]), one(CHEST), cloth(rgb(150, 140, 124), folds=0, worn=0), 1.5, round_=False, name='feather', key='feather', crease=60)
iron = steel(base=rgb(74, 70, 72), rivets=((.5, 6),), gold=False); q0, q1 = low('FORE', 'PAW', .86), low('FORE', 'PAW', .99); qd = unit(q1 - q0)
m.add(tube([(q0, .048, .048, qd), (q0, .066, .066, qd), (q1, .066, .066, qd), (q1, .048, .048, qd)], 14, cap=False), one(FORE_L), iron, 1.3, name='shackle', crease=30)
for k in range(4):
    c = mix(q0, q1, .5) + V(.075, -.012 - .046 * k, 0); a_ = (X, Z)[k % 2]; th = S_(0, 2 * np.pi, 11); up = lambda t: c + a_ * np.sin(t) * .017 + Y * np.cos(t) * .031
    m.add(np.array([ring(up(t), a_ * np.cos(t) * .017 - Y * np.sin(t) * .031, .0065, .0065, 5, side=(Z, X)[k % 2]) for t in th]), one(FORE_L), iron, 1.0, name='chain', key='chain', crease=60)

def light(P, N): return (.70 + .42 * N[..., 1] + .10 * N[..., 2]) * mix(.72, 1.18, step(.0, 1.9, P[..., 1])) * 1.15
if __name__ == '__main__':
    m.pack(float(sys.argv[2]) if len(sys.argv) > 2 else 900); m.build(); m.bake({'of': light}); m.save(sys.argv[1])
    for k, p in PIV.items(): print(k, np.round(p, 4).tolist())
