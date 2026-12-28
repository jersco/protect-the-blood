"""Those round the king, on the king's own bones: a guard with a halberd and a shield, an archer, a servant.
python3 guards.py guard|archer|servant OUT"""
import sys
import king as K
from king import *

WHO, OUT = sys.argv[1], sys.argv[2]
kept = {'cuirass', 'belt', 'buckle', 'skirt', 'skirt in', 'tabard', 'tabard back', 'thigh', 'greave', 'knee', 'boot', 'upper arm', 'elbow', 'bracer', 'palm', 'back plate', 'finger', 'thumb', 'fauld1', 'fauld2', 'pauldron2', 'pauldron3'}
if WHO == 'guard': kept |= {'knee spike', 'elbow spike', 'bracer spike', 'boot spike', 'pauldron flare', 'pauldron spike', 'lames'}
if WHO == 'archer': kept -= {'fauld1', 'fauld2', 'pauldron2', 'knee', 'back plate', 'elbow'}
if WHO == 'servant': kept -= {'fauld1', 'fauld2', 'pauldron2', 'pauldron3', 'knee', 'back plate', 'elbow'}
if WHO != 'guard': kept |= {'head', 'nose'}
if WHO == 'servant': kept |= {'hair', 'scalp'}
m.parts = [p for p in m.parts if p.name in kept]; rng2 = np.random.default_rng(3)
def repaint(names, paint):
    for p in m.parts:
        if p.name in names: p.paint = paint
IRON = dict(base=rgb(50, 50, 55))
WINE, MUD, LINEN = rgb(78, 16, 20), rgb(70, 56, 46), rgb(150, 136, 116)

def quilted(base):
    """A padded coat, sewn in upright rolls."""
    co = cloth(base, folds=0, worn=.6)
    def paint(c):
        col, L, g, s = co(c); f = np.abs((c['u'] * 22) % 1 - .5) * 2; L = L * mix(.55, 1.12, step(0, .55, 1 - f)) ; row = np.abs((c['t'] * 11) % 1 - .5) * 2; L = L * mix(1, .72, step(.90, .98, row)); return col, L, g, s
    return paint
if WHO == 'guard':
    repaint({'cuirass'}, iron(trims=(.93,), rivets=((.87, 18),), **IRON)); repaint({'fauld1', 'fauld2'}, iron(trims=(.80,), rivets=((.30, 16),), **IRON)); repaint({'pauldron2', 'pauldron3'}, iron(trims=(.84,), trim_w=.012, rivets=((.60, 12),), **IRON))
    repaint({'greave'}, iron(trims=(.12, .94), rivets=((.20, 8),), **IRON)); repaint({'knee', 'elbow'}, iron(**IRON)); repaint({'bracer'}, iron(trims=(.17, .88), rivets=((.27, 8),), **IRON)); repaint({'back plate'}, iron(**IRON))
    repaint({'skirt'}, tattered(cloth(WINE * .8, folds=8, worn=1.1), .55, 241)); repaint({'tabard'}, tattered(cloth(WINE, folds=2.2, worn=1.1), .62, 243, 30)); repaint({'buckle'}, iron(**IRON))
if WHO == 'archer':
    repaint({'cuirass'}, quilted(rgb(42, 34, 33))); repaint({'pauldron3'}, iron(trims=(.84,), **IRON)); repaint({'upper arm', 'thigh'}, cloth(rgb(58, 50, 50), folds=0, worn=.3)); repaint({'greave', 'boot'}, leather(rgb(38, 29, 27), rims=(.12, .5, .94))); repaint({'bracer'}, leather(rgb(46, 32, 28), rims=(.17, .4, .6, .88)))
    repaint({'skirt'}, tattered(quilted(rgb(40, 32, 31)), .66, 247)); repaint({'tabard'}, tattered(cloth(WINE, folds=2.2, worn=1.1), .62, 243, 30)); repaint({'buckle'}, iron(**IRON))
if WHO == 'servant':
    repaint({'cuirass', 'upper arm'}, cloth(rgb(96, 84, 74), folds=0, worn=.5)); repaint({'skirt'}, cloth(rgb(88, 76, 66), folds=8, worn=1)); repaint({'tabard'}, cloth(LINEN, folds=2.6, worn=1.2)); repaint({'thigh'}, cloth(rgb(64, 54, 48), folds=0, worn=.4)); repaint({'greave', 'boot'}, leather(rgb(72, 52, 40), rims=(.94,)))
    repaint({'bracer'}, cloth(rgb(106, 94, 82), folds=0, worn=.6)); repaint({'buckle'}, leather()); repaint({'palm'}, for_ear); repaint({'finger', 'thumb'}, for_ear)
    for p in m.parts:   # an apron from the breast down, and a plain body
        if p.name in ('cuirass',): p.g = V(0, 1.2, 0) + (p.g - V(0, 1.2, 0)) * V(.90, 1, .92)

ring_h = lambda y, rx, rz, z=0.0, power=2.2, n=16: ring(H(0, y, z), Y, rx, rz, n, power=power)
if WHO == 'guard':
    # A closed helm: a slit to see through, holes to breathe through, and a crest that turns a blow.
    def helm(c):
        col, L, g, s = iron(**IRON)(c); P = c['P']; x = P[..., 0]; a = np.abs(np.arctan2(x, P[..., 2] - hz)); y = P[..., 1] - hy
        slit = step(.0105, .0085, np.abs(y - .135 + .02 * a)) * step(1.05, 1.0, a); near = step(.022, .012, np.abs(y - .135 + .02 * a)) * step(1.15, 1.05, a)
        L = mix(L * 1.0, 1.25, near * (1 - slit)); col = mix(col, rgb(8, 6, 8), slit[..., None]); L = mix(L, .3, slit); g = mix(g, .02, slit)
        bar = step(.012, .010, np.abs(x)) * step(0, .03, P[..., 2]); L = mix(L, 1.15, bar * (1 - slit)); hx = np.abs((a * 9) % 1 - .5) / 9 * .12; hv = np.abs(((y * 46) % 1) - .5) / 46; hole = step(.0048, .0034, np.hypot(hx * 1.0, hv)) * step(.095, .090, y) * step(.020, .026, y) * step(.15, .22, a) * step(.95, .88, a); col = mix(col, rgb(8, 6, 8), hole[..., None]); L = mix(L, .35, hole)
        for at in (.004, .235): d = np.abs(y - at); L = L * mix(1, .5, step(.014, .009, d)) + .5 * step(.007, .005, d)
        return col, L, g, s
    g = [ring_h(-.050, .118, .120, .004), ring_h(-.030, .128, .136, .006), ring_h(.02, .124, .138, .008), ring_h(.10, .122, .138, .008), ring_h(.18, .121, .132, .002), ring_h(.235, .112, .120, -.004), ring_h(.275, .084, .092, -.008), ring_h(.300, .040, .048, -.010), ring_h(.306, .002, .002, -.010)]
    # Drawn out before into an edge, as an axe is, and longest over the mouth.
    for q, much in zip(g, (.050, .052, .046, .030, .022, .012, 0, 0, 0)): front = np.clip((q[:, 2] - hz) / .13, 0, 1) ** 5; q[:, 2] += much * front; q[:, 1] -= .060 * front * (q is g[0]); q[:, 0] *= 1 - .30 * front
    m.add(gnawed(g, (0,), -.060, Y, 7), one(HEAD), helm, 2.4, name='helm', crease=32)
    cr = [(H(0, .10, -.142), .009, .010, Z), (H(0, .235, -.128), .010, .022, V(0, 1, .4)), (H(0, .312, -.055), .010, .026, V(0, .5, 1)), (H(0, .318, .02), .010, .026, V(0, -.2, 1)), (H(0, .270, .090), .009, .018, V(0, -1, .8)), (H(0, .215, .126), .006, .008, V(0, -1, .3))]
    m.add(tube(cr, 6, side=X), one(HEAD), iron(**IRON), 1.8, name='crest', crease=40)
    for y, z, up, back in ((.300, .035, .085, .020), (.318, -.030, .105, .050), (.285, -.095, .080, .080)):
        m.add(thorn(H(0, y, z), H(0, y + up, z - back), .016), one(HEAD), iron(**IRON), 1.2, name='comb', key='comb', crease=30)
    m.add(claw([H(.100, .190, -.010), H(.165, .205, -.015), H(.215, .265, -.010), H(.225, .345, .015), H(.200, .410, .045)], .034), one(HEAD), iron(base=rgb(44, 40, 38)), 1.4, mirror=True, name='horn', crease=40)
if WHO == 'archer':
    def brim(c):
        col, L, g, s = iron(trims=(.62,), trim_w=.006, **IRON)(c); return col, L, g, s
    g = [ring_h(.200, .108, .116, -.010), ring_h(.186, .158, .166, -.012), ring_h(.194, .162, .170, -.012), ring_h(.222, .114, .122, -.010), ring_h(.262, .102, .108, -.010), ring_h(.302, .066, .072, -.010), ring_h(.318, .002, .002, -.010)]
    m.add(gnawed(g, (1, 2), -.022, Y, 9), one(HEAD), brim, 1.9, name='kettle', crease=32)
    # A rag over the mouth, up to the eyes.
    round_ = np.radians(np.linspace(-84, 84, 9)); m.add(np.array([[H(np.sin(b) * .113, y + .010 * np.cos(b * 2) * (y > .05), np.cos(b) * .121) for b in round_] for y in (.098, .070, .030, -.010, -.050, -.090)]), between(CHEST, HEAD, hy - .08, hy - .02), tattered(cloth(rgb(34, 30, 32), folds=1.4, worn=.6), .70, 245, 40), 1.8, round_=False, flip=True, name='rag', crease=60, edge=.3)
if WHO != 'servant':
    # A hood of mail (the archer's of wool) under the helmet and over the shoulders.
    hood_ = mail(rgb(56, 58, 64)) if WHO == 'guard' else cloth(rgb(58, 18, 20), folds=0, worn=.9)
    g = [ring(V(0, y, z), Y, rx, rz, 18, power=2.2) for y, rx, rz, z in ((1.590, .098, .102, -.016), (1.560, .108, .110, -.016), (1.520, .140, .130, -.014), (1.480, .205, .160, -.010), (1.435, .246, .190, -.006), (1.405, .250, .196, -.004), (1.41, .20, .15, 0))]
    m.add(gnawed(g, (5,), -.060, Y, 11), between(CHEST, HEAD, 1.52, 1.60), hood_, 1.0, name='coif', crease=60, edge=.4)
if WHO == 'archer':
    g = [ring_h(y, rx, rz, z) for y, rx, rz, z in ((.02, .106, .112, -.030), (.08, .110, .116, -.030), (.15, .110, .114, -.022), (.19, .10, .10, -.02))]
    for q in g: q[:, 2] = np.where(q[:, 2] > hz + .035, hz + .035 + (q[:, 2] - hz - .035) * .10, q[:, 2])
    m.add(np.array(g), one(HEAD), cloth(rgb(58, 18, 20), folds=0, worn=.9), 1.4, name='hood', crease=60, edge=.3)

if WHO != 'guard':
    # Where the plates would be, the sleeve runs on into the shoulder.
    slv = cloth(rgb(58, 50, 50) if WHO == 'archer' else rgb(96, 84, 74), folds=0, worn=.4)
    m.add(tube([(V(.140, 1.405, -.012), .030, .050, V(1, .25, 0)), (V(.188, 1.418, -.012), .062, .086, V(1, .1, 0)), (V(.238, 1.418, -.012), .084, .096, V(1, -.45, 0)), (sh + d * .035, .088, .092, d), (sh + d * .10, .087, .090, d), (sh + d * .16, .070, .074, d)], 10), lambda i, j, p: (CHEST, ARM_L, float(step(.17, .27, p[0]))), slv, 1.0, mirror=True, name='shoulder', crease=60, edge=.2)
if WHO == 'servant':
    m.add(np.array([ring(V(0, y, z), Y, rx, rz, 16) for y, rx, rz, z in ((1.555, .062, .064, -.014), (1.550, .082, .086, -.012), (1.520, .092, .096, -.012), (1.485, .125, .105, -.012), (1.45, .15, .11, -.012))]), one(CHEST), cloth(LINEN * .8, folds=0, worn=.4), 1.4, name='collar', crease=60, edge=.4)

wood = lambda base=rgb(58, 44, 34): (lambda c: (np.broadcast_to(base, c['P'].shape) * 1.0, .60 + .60 * fbm(c['P'] * V(60, 60, 60), 7), np.full(c['v'].shape, .12), np.broadcast_to(base * 1.7, c['P'].shape) * 1.0))
if WHO == 'guard':
    pole = lambda z, w: (G + fwR * z, w, w, fwR)
    m.add(tube([pole(-.62, .012), pole(-.60, .016), pole(.2, .0155), pole(1.06, .0145)], 6, side=axR), one(HAND_R), wood(), 1.0, name='pole', crease=40)
    # The head: an axe before, a beak behind, a point above.
    def edge_(c):
        col, L, g, s = iron(**IRON)(c); return col, L, np.full(L.shape, .9), s
    q = lambda z, x: G + fwR * z - axR * x
    face_ = np.array([[q(.80, .012), q(.80, .07), q(.690, .190)], [q(.86, .012), q(.86, .09), q(.84, .235)], [q(.90, .012), q(.90, .09), q(.885, .185)], [q(.94, .012), q(.95, .09), q(.985, .240)], [q(.98, .012), q(.985, .07), q(1.11, .180)]])
    nn = np.cross(fwR, axR); th = np.array([1, .6, .06])[None, :, None] * nn * .012
    m.add(np.concatenate([face_ + th, (face_ - th)[:, ::-1]], 1)[:, [0, 1, 2, 3, 4, 5, 0]], one(HAND_R), edge_, 1.6, name='axe', crease=25)
    m.add(tube([(q(.90, -.010), .010, .030, -axR), (q(.895, -.07), .008, .020, -axR), (q(.86, -.145), .002, .003, -axR)], 4, side=nn, power=1.4), one(HAND_R), edge_, 1.6, name='beak', crease=25)
    m.add(tube([(q(1.02, 0), .020, .020, fwR), (q(1.08, 0), .017, .017, fwR), (q(1.12, 0), .030, .010, fwR), (q(1.38, 0), .002, .002, fwR)], 6, side=axR, power=1.4), one(HAND_R), edge_, 1.6, name='point', crease=25)
    # The shield, on the left forearm.
    def shield(c):
        co, L, g, s = cloth(WINE, folds=0, worn=.6)(c); u, v = c['u'], c['v']; P = c['P']; x = (u - .5) * 2; rim = np.minimum(np.minimum(u, 1 - u) * .44, np.minimum(v, 1 - v) * .66); pl = np.abs((u * 6) % 1 - .5) * 2; L = L * mix(1, .60, step(.90, 1, pl)) * (.75 + .5 * fbm(P * 30, 5))
        cross = np.maximum(step(.14, .12, np.abs(x)), step(.075, .062, np.abs(v - .36))); co = mix(co, rgb(158, 148, 130), cross[..., None] * .55); L = mix(L, L * .9, cross)
        k = step(.026, .023, rim); a_, b_, g2, s2 = iron(**IRON)(c); co = mix(co, a_, k[..., None]); L = mix(L * mix(1, .5, step(.040, .026, rim)), b_ + .15, k); g = mix(g, .7, k); cut = fbm(P * V(20, 90, 20), 55); L = L * mix(1, .45, step(.70, .74, cut))
        # Three claws have gone through it, and its boards have come apart.
        claws = np.abs(((x * .8 + v * 1.1) * 5.0) % 1 - .5) * 2; torn_ = step(.86, .95, claws + .10 * fbm(P * 40, 57)) * step(.30, .36, v) * step(.74, .66, v) * step(.75, .6, np.abs(x)); co = mix(co, rgb(12, 9, 8), torn_[..., None]); L = mix(L, .4, torn_); return co, L, g, mix(s, s2, k[..., None])
    g = []; mid = elbow + d2 * .15 + up_ * .105
    for t in np.linspace(0, 1, 7):
        w = .225 * (1 if t < .45 else np.sqrt(max(1 - ((t - .45) / .55) ** 2.2, .0004))); g.append([mid + d2 * (-.30 + .68 * t) + fw * w * x + up_ * (.055 * (1 - x * x) - .02 * (2 * t - 1) ** 2) for x in np.linspace(1, -1, 7)])
    g = np.array(g); at_ = [g[0, 0], g[0, 3], g[0, 6], g[2, 0], g[2, 6], g[4, 0], g[4, 6], g[5, 0], g[5, 6], g[6, 3]]; g[0, 1::2] -= d2 * .045; middle = g[3, 3]
    for q_ in at_: m.add(thorn(q_, q_ + unit(q_ - middle) * .075 + up_ * .010, .016), one(FORE_L), iron(**IRON), 1.0, name='tooth', key='tooth', crease=30)
    m.add(thorn(g[2, 3], g[2, 3] + up_ * .150, .042, 6), one(FORE_L), iron(**IRON), 1.2, name='boss', crease=30)
    m.add(g, one(FORE_L), shield, 1.5, round_=False, name='shield', crease=60, edge=.8); m.add(g - up_ * .012, one(FORE_L), wood(rgb(70, 50, 36)), .5, round_=False, flip=True, name='shield in', crease=60, edge=.3)
if WHO == 'archer':
    # The bow in the left hand, and arrows on the back.
    b = lambda z, a_: (GRIP + fw * z + ax * a_)
    pts = [(-.66, -.075, .006), (-.60, -.030, .010), (-.40, .045, .013), (-.12, .030, .015), (0, .012, .017), (.12, .030, .015), (.40, .045, .013), (.60, -.030, .010), (.66, -.075, .006)]
    m.add(tube([(b(z, a_ - .02), w, w * .8) for z, a_, w in pts], 6, side=up_), one(HAND_L), wood(rgb(52, 36, 28)), 1.2, name='bow', crease=45)
    m.add(tube([(b(-.655, -.092), .0022, .0022, fw), (b(.655, -.092), .0022, .0022, fw)], 4), one(HAND_L), wood(rgb(190, 180, 160)), .5, name='string', crease=60)
    qv = V(-.09, 1.24, -.215); qd = unit(V(-.32, 1, -.05)); m.add(tube([(qv - qd * .24, .045, .045, qd), (qv - qd * .22, .056, .052, qd), (qv + qd * .20, .062, .056, qd), (qv + qd * .21, .052, .046, qd)], 10), one(CHEST), leather(rgb(42, 29, 26), rims=(.08, .55, .93)), 1.2, name='quiver', crease=35)
    for k in range(6):
        o = V(np.cos(k * 1.05) * .030, 0, np.sin(k * 1.05) * .026); m.add(tube([(qv + qd * .12 + o, .0045, .0045, qd), (qv + qd * (.36 + .02 * (k % 3)) + o, .0045, .0045, qd)], 4), one(CHEST), wood(rgb(140, 112, 78)), .8, name='shaft', key='shaft'); m.add(np.array([[qv + qd * (.27 + .02 * (k % 3) + t * .07) + o + V(np.cos(k * 1.05), 0, np.sin(k * 1.05)) * x * .018 for x in (-1, 0, 1)] for t in (0, .5, 1)]), one(CHEST), cloth(rgb(150, 142, 130), folds=0, worn=.3), 1.2, round_=False, name='feather', key='feather', crease=80)

m.size = (1024, 1024)
if __name__ == '__main__':
    m.pack(1000); m.build(); m.bake({'of': light}); lean(m); m.save(OUT)
