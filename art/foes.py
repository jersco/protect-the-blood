"""Those who wait on the land, on the king's bones too: an outlaw with an axe, one of the dead, a troll with a club.
python3 foes.py outlaw|dead|troll OUT"""
import sys
import king as K
from king import *

WHO, OUT = sys.argv[1], sys.argv[2]
sleeve = {'upper arm', 'bracer', 'palm', 'finger', 'thumb'}; legs = {'thigh', 'greave', 'boot'}
kept = sleeve | legs | {'cuirass', 'belt', 'skirt', 'head', 'lock'}
kept |= dict(outlaw={'buckle', 'nose', 'mantle', 'pauldron3', 'knee'}, dead={'pauldron3', 'pauldron2', 'blade', 'guard', 'grip', 'pommel', 'cape', 'cape in', 'hair'}, troll={'nose'})[WHO]
if WHO == 'dead': kept -= {'lock'}
m.parts = [p for p in m.parts if p.name in kept]
def each(*names): return [p for p in m.parts if p.name in names]
def repaint(names, paint):
    for p in each(*names): p.paint = paint
def swell(names, a, b, k):
    """Thicker or thinner round the line from a to b."""
    ax_ = unit(b - a)
    for p in each(*names):
        c = a + ((p.g - a) @ ax_)[..., None] * ax_; p.g = c + (p.g - c) * k
def about(names, at_, k):
    for p in each(*names): p.g = at_ + (p.g - at_) * k
def refur(root, tip):
    for p in each('lock'): p.paint = lock_paint(int(p.key[4:]), root, tip)
RUST = rgb(60, 42, 36)
def rusty(base=rgb(62, 58, 58), **k):
    st = bright(base=base, gold=False, **k)
    def paint(c):
        col, L, g, s = st(c); P = c['P']; r = fbm(P * 15, 141); f = fbm(P * 52, 143); q = step(.36, .66, r + .4 * (f - .5)) * .85
        col = mix(col, mix(np.broadcast_to(RUST, P.shape), np.broadcast_to(rgb(96, 58, 40), P.shape), f[..., None]), q[..., None]); L = mix(L, .62 + .6 * f, q * .8); g = mix(g, .10, q); s = mix(s, np.broadcast_to(rgb(150, 116, 92), P.shape), q[..., None]); return col, L, g, s
    return paint
def torn(paint, frm=.55, seed=151, much=.5):
    """With its lower part in rags: what is gone is cut away."""
    def of(c):
        col, L, g, s = paint(c); v = c['v']; strip = noise(np.stack([c['s'] * 26, 0 * v, 0 * v], -1), seed); hole = fbm(c['P'] * V(15, 8, 15), seed + 1)
        gone = np.maximum(step(0, .02, v - (1.02 - (1 - frm) * strip)), step(.70, .74, hole + .16 * (v - .5)) * much * 2); L = L * mix(1, .6, step(.60, .70, hole + .16 * (v - .5))); return col, L, np.where(gone > .5, -1.0, g), s
    return of
wood = lambda base=rgb(92, 66, 44): (lambda c: (np.broadcast_to(base, c['P'].shape) * 1.0, .50 + .75 * fbm(c['P'] * V(50, 50, 50), 7), np.full(c['v'].shape, .12), np.broadcast_to(base * 1.7, c['P'].shape) * 1.0))
ring_h = lambda y, rx, rz, z=0.0, power=2.2, n=16: ring(H(0, y, z), Y, rx, rz, n, power=power)
shoulder = lambda k, paint, name='shoulder': m.add(tube([(V(.120, 1.405, -.012), .030, .050 * k, V(1, .25, 0)), (V(.180, 1.415, -.012), .066 * k, .090 * k, V(1, .1, 0)), (V(.238, 1.415, -.012), .088 * k, .100 * k, V(1, -.45, 0)), (sh + d * .035, .092 * k, .096 * k, d), (sh + d * .10, .088 * k, .092 * k, d), (sh + d * .17, .074 * k, .078 * k, d)], 10), lambda i, j, p: (CHEST, ARM_L, float(step(.15, .27, p[0]))), paint, 1.0, mirror=True, name=name, crease=60, edge=.2)

if WHO == 'outlaw':
    HIDE, SOOT, RAG = rgb(74, 50, 36), rgb(40, 36, 38), rgb(62, 58, 48)
    def patched(c):
        # Pieces of leather sewn one over the other.
        col, L, g, s = leather(HIDE, rims=(.12, .9))(c); a = (c['u'] * 9 + .5 * np.floor(c['t'] * 11)) % 1; b = (c['t'] * 11) % 1; e = np.minimum(np.minimum(a, 1 - a) * 1.2, np.minimum(b, 1 - b)); q = noise(np.stack([np.floor(c['u'] * 9 + .5 * np.floor(c['t'] * 11)), np.floor(c['t'] * 11), 0 * a], -1) * 1.7, 5)
        L = L * mix(.42, 1, step(.02, .14, e)) * (.72 + .55 * q); L = L + .30 * bands(b, .16, .08); return col, L, g, s
    repaint({'cuirass'}, patched); repaint({'skirt'}, torn(cloth(RAG, folds=8, worn=1.2), .62, 155, .2)); repaint({'pauldron3'}, rusty(trims=(.84,), rivets=((.60, 9),))); repaint({'knee'}, leather(HIDE * .8, rims=(.4,)))
    repaint({'upper arm', 'thigh'}, cloth(SOOT, folds=0, worn=.6)); repaint({'greave'}, leather(rgb(66, 46, 36), rims=(.12, .30, .48, .66, .84))); repaint({'boot'}, leather(rgb(52, 38, 32), rims=(.4, .7))); repaint({'bracer'}, leather(rgb(78, 52, 36), rims=(.17, .4, .64, .88), stitch=(.5,))); repaint({'buckle'}, rusty())
    repaint({'mantle'}, pelt(rgb(26, 19, 16), rgb(74, 56, 44))); refur(rgb(28, 20, 16), rgb(96, 74, 58)); shoulder(.97, cloth(SOOT, folds=0, worn=.6))
    # A deep hood, and a rag over the mouth.
    g = [ring_h(y, rx, rz, z, n=18) for y, rx, rz, z in ((-.03, .124, .128, -.030), (.05, .122, .128, -.026), (.12, .124, .132, -.018), (.18, .124, .136, -.010), (.235, .110, .130, -.004), (.285, .072, .098, -.014), (.312, .030, .050, -.030), (.318, .002, .002, -.036))]
    for i, q in enumerate(g):
        if i < 4: q[:, 2] = np.where(q[:, 2] > hz + .050, hz + .050 + (q[:, 2] - hz - .050) * (.10 if i < 3 else .55), q[:, 2])
    m.add(np.array(g), one(HEAD), cloth(rgb(70, 26, 24), folds=0, worn=.6), 1.6, name='hood', crease=60, edge=.4)
    a_ = np.radians(np.linspace(-84, 84, 9)); rr = lambda y: .118 if y > .03 else .112
    g = np.array([[H(np.sin(b) * rr(y) * .94, y + .012 * np.cos(b * 2) * (y > .05), np.cos(b) * rr(y) + .004 * (y > .05) * np.cos(b * 3)) for b in a_] for y in (.093, .070, .035, .0, -.045, -.085)])
    m.add(g, between(CHEST, HEAD, hy - .08, hy - .02), cloth(rgb(46, 42, 44), folds=1.4, worn=.4), 1.8, round_=False, flip=True, name='rag', crease=60, edge=.3)
    # The axe.
    q = lambda z, x: G + fwR * z - axR * x; nn = np.cross(fwR, axR); pole = lambda z, w: (G + fwR * z, w, w * 1.2, fwR)
    m.add(tube([pole(-.30, .020), pole(-.27, .017), pole(.1, .0155), pole(.62, .0165), pole(.66, .014)], 6, side=axR), one(HAND_R), wood(), 1.2, name='haft', crease=40)
    face_ = np.array([[q(.42, .012), q(.38, .09), q(.26, .19)], [q(.47, .012), q(.46, .11), q(.40, .235)], [q(.54, .012), q(.56, .11), q(.56, .240)], [q(.60, .012), q(.635, .08), q(.70, .195)]]); th = np.array([1.6, .8, .08])[None, :, None] * nn * .013
    m.add(np.concatenate([face_ + th, (face_ - th)[:, ::-1]], 1)[:, [0, 1, 2, 3, 4, 5, 0]], one(HAND_R), rusty(rgb(96, 98, 104)), 1.7, name='axe', crease=25)
    # A round shield of planks.
    def boards(c):
        co, L, g, s = wood(rgb(86, 58, 40))(c); x, y = (c['u'] - .5) * 2, (c['v'] - .5) * 2; r = np.hypot(x, y); pl = np.abs((x * 3.5) % 1 - .5) * 2; L = L * mix(1, .45, step(.88, 1, pl)); half = step(-.02, .02, x) * step(-.02, .02, y) + step(.02, -.02, x) * step(.02, -.02, y); co = mix(co, rgb(94, 26, 24), (half * .8 * step(.35, .5, fbm(c['P'] * 24, 9)))[..., None])
        a_, b_, g2, s2 = rusty()(c); k = np.maximum(step(.86, .89, r), step(.27, .24, r)); co = mix(co, a_, k[..., None]); L = mix(L * mix(1, .5, step(.36, .26, r)), b_ + .1, k); return co, L, mix(g, g2, k), mix(s, s2, k[..., None])
    mid = elbow + d2 * .17 + up_ * .105; rs = np.linspace(-1, 1, 9)
    def disc(o):
        out = []
        for y in rs:
            row = []
            for x in rs:
                r = max(abs(x), abs(y)); k = r / max(np.hypot(x, y), 1e-6) if r else 0; X_, Y_ = x * k, y * k; rr_ = np.hypot(X_, Y_); row.append(mid + fw * X_ * .235 + d2 * Y_ * .235 + up_ * (.045 * (1 - rr_ ** 2) + .035 * step(.30, .0, rr_) + o))
            out.append(row)
        return np.array(out)
    m.add(disc(0), one(FORE_L), boards, 1.3, round_=False, flip=True, name='shield', crease=50, edge=.5); m.add(disc(-.014), one(FORE_L), wood(rgb(58, 42, 32)), .5, round_=False, name='shield in', crease=60, edge=.2)

BONE = rgb(142, 130, 106); GRAVE = rgb(74, 76, 66)
if WHO == 'dead':
    def dry(c):
        P = c['P']; f = fbm(P * V(34, 12, 34), 161); q = fbm(P * 11, 163); col = mix(np.broadcast_to(GRAVE, P.shape), np.broadcast_to(BONE * .80, P.shape), step(.42, .66, q)[..., None]); L = .46 + .85 * f; return col, L, np.full(L.shape, .16), np.broadcast_to(rgb(206, 196, 164), P.shape) * 1.0
    def ribs(c):
        # Ribs under what is left of the skin; dark between them.
        col, L, g, s = dry(c); P = c['P']; x = np.abs(P[..., 0]); y = P[..., 1]; front = step(-.06, .02, P[..., 2]); w = (y * 21 - x * 3.4 * (1 if True else 0)) % 1; r = bands(w, .5, .42); on = step(1.10, 1.14, y) * step(1.40, 1.36, y) * step(.004, .02, x)
        col = mix(col, mix(np.broadcast_to(rgb(20, 14, 16), P.shape), np.broadcast_to(BONE, P.shape), step(.15, .5, r)[..., None]), on[..., None]); L = mix(L, .25 + 1.0 * r, on); st = step(.026, .018, x) * front * step(1.15, 1.18, y); col = mix(col, BONE, st[..., None]); L = mix(L, .75 + .4 * bands((y * 24) % 1, .5, .4), st); hollow = bands(np.hypot(x / .14, (y - 1.09) / .055), 0, 1) * front; L = L * (1 - .75 * hollow); return col, L, g, s
    for p in each('cuirass'): p.g = V(0, 1.2, 0) + (p.g - V(0, 1.2, 0)) * V(.80, 1, .66); y = p.g[..., 1]; k = 1 - .30 * bands(y, 1.10, .12); p.g[..., 0] *= k; p.g[..., 2] *= k
    for p in each('belt', 'skirt'): p.g = p.g * V(.86, 1, .86)
    repaint({'cuirass'}, ribs); swell({'thigh'}, hip, knee, .62); swell({'greave'}, knee, ankle, .58); swell({'upper arm'}, sh, elbow, .55); swell({'bracer'}, elbow, wrist, .56); swell({'palm', 'finger', 'thumb'}, wrist, wrist + d2, .86); swell({'boot'}, V(.122, .04, -.1), V(.122, .04, .2), .74)
    def long_bone(c):
        col, L, g, s = dry(c); v = c['v']; e = np.maximum(step(.22, .06, v), step(.80, .94, v)); col = mix(col, BONE, (.55 + .35 * e)[..., None]); gap = bands(np.abs((c['u'] * 2) % 1 - .5), .5, .16) * step(.1, .2, v) * step(.9, .8, v); L = L * (1 - .75 * gap) * (.85 + .25 * e); return col, L, g, s
    repaint({'thigh', 'upper arm', 'bracer', 'greave'}, long_bone); repaint({'palm', 'finger', 'thumb', 'boot'}, dry); repaint({'belt'}, leather(rgb(48, 38, 32), rims=(.06, .94)))
    repaint({'skirt'}, torn(cloth(rgb(58, 56, 50), folds=8, worn=1.3), .30, 171)); repaint({'pauldron3', 'pauldron2'}, rusty(trims=(.84,), rivets=((.60, 12),))); about({'pauldron3', 'pauldron2'}, sh, .90)
    repaint({'cape'}, torn(cloth(rgb(50, 54, 52), folds=5, worn=1.4), .45, 173)); repaint({'cape in'}, torn(cloth(rgb(30, 32, 32), folds=5, worn=1), .45, 173)); repaint({'blade'}, rusty(rgb(92, 90, 88))); repaint({'guard', 'pommel'}, rusty()); repaint({'grip'}, leather(rgb(40, 32, 30), rims=(.2, .5, .8))); repaint({'hair'}, hair(rgb(120, 120, 112), rgb(186, 188, 180)))
    shoulder(.62, dry)
    m.add(tube([(V(0, 1.42, -.03), .058, .058, Y), (V(0, 1.50, -.028), .046, .048, Y), (V(0, 1.58, -.020), .046, .050, Y)], 8), between(CHEST, HEAD, 1.44, 1.56), dry, 1.0, name='neck', crease=60)
    def skull(c):
        P = c['P']; x = P[..., 0]; ax_ = np.abs(x); y = P[..., 1] - hy; z = P[..., 2] - hz; f = step(.0, .05, z); s = fbm(P * 32, 181); col = np.broadcast_to(BONE, P.shape) * 1.0; L = .72 + .55 * (s - .4)
        def put(k, c2):
            nonlocal col; col = mix(col, np.broadcast_to(c2, P.shape), np.clip(k, 0, 1)[..., None])
        # Hollow cheeks, deep sockets with a cold light in them, no nose, bare teeth.
        k = bands(np.hypot((ax_ - .070) / .040, (y - .062) / .034), 0, 1) * step(-.02, .03, z); L = L * (1 - .85 * k ** .6)
        r = np.hypot((ax_ - .040) / .029, (y - .126 + .12 * (ax_ - .04)) / .025); k = step(1.05, .82, r) * f; put(k, rgb(8, 7, 10)); L = mix(L, .3, k); L = L + .35 * bands(r, 1.25, .2) * f * (y > .13)
        r = np.hypot(ax_ - .039, (y - .125)); k = step(.0125, .0060, r) * f; put(k, rgb(120, 214, 255)); L = mix(L, 1.6, k); halo = step(.024, .008, r) * f * (1 - k); put(halo * .6, rgb(30, 92, 130)); L = mix(L, .9, halo * .6)
        k = step(1.0, .8, np.hypot(ax_ / (.0045 + .35 * np.clip(.112 - y, 0, .04)), 1.0 * (np.abs(y - .092) > .020) * 2)) * f; put(k, rgb(10, 8, 10)); L = mix(L, .3, k)
        k = step(.026, .023, np.abs(y - .040)) * step(.052, .046, ax_) * f; put(k, rgb(186, 170, 128)); t = np.abs((ax_ * 88) % 1 - .5) * 2; L = mix(L, (.95 - .75 * step(.70, .95, t)) * (1 - .8 * bands(y, .040, .005)), k)
        cr = np.abs(x - .030 - .010 * np.sin(y * 160)) ; k = step(.0035, .0012, cr) * step(.155, .17, y); L = L * (1 - .7 * k); return col, L, np.where(r < .010, .02, .18), np.broadcast_to(rgb(226, 214, 180), P.shape) * 1.0
    repaint({'head'}, skull); about({'head'}, H(0, .12, 0), V(.93, 1.0, .95))
    # An old helmet, open before, with a bar for the nose.
    g = [ring_h(.150, .104, .112, -.008), ring_h(.150, .114, .122, -.008), ring_h(.185, .114, .122, -.008), ring_h(.235, .098, .106, -.008), ring_h(.280, .058, .064, -.008), ring_h(.318, .010, .010, -.008), ring_h(.322, .002, .002, -.008)]
    m.add(np.array(g), one(HEAD), rusty(trims=(.12,), rivets=((.10, 14),)), 2.0, name='helm', crease=32)
    m.add(tube([(H(0, .180, .117), .012, .006, Y), (H(0, .130, .122), .011, .006, Y), (H(0, .088, .126), .014, .006, Y), (H(0, .082, .126), .006, .004, Y)], 6, power=3), one(HEAD), rusty(), 2.0, name='nasal', crease=30)

if WHO == 'troll':
    HIDE, MOSS, PALE = rgb(80, 86, 82), rgb(52, 62, 34), rgb(128, 122, 104)
    def hide(c, pale=0.0):
        """Skin like wet stone: cracked, with warts, and moss where the rain falls on it."""
        P, N = c['P'], c['N']; q = fbm(P * 9, 191); f = fbm(P * 38, 193); cr = np.abs(fbm(P * V(13, 17, 13), 195) - .5); col = mix(np.broadcast_to(HIDE * .82, P.shape), np.broadcast_to(PALE, P.shape), np.clip(step(.45, .75, q) * .8 + pale, 0, 1)[..., None]); L = .52 + .62 * f + .25 * (q - .5)
        L = L * mix(.42, 1, step(.0, .035, cr)); w = fbm(P * 27, 197); L = L + .45 * step(.70, .76, w) - .25 * bands(w, .67, .03)
        k = step(.35, .8, N[..., 1] + .9 * (fbm(P * 12, 199) - .5)); col = mix(col, mix(np.broadcast_to(MOSS * .7, P.shape), np.broadcast_to(MOSS * 1.35, P.shape), f[..., None]), (k * .62)[..., None]); return col, L, np.full(L.shape, .20), np.broadcast_to(rgb(176, 180, 158), P.shape) * 1.0
    skin = lambda c: hide(c); belly = lambda c: hide(c, .75 * step(.02, .12, c['P'][..., 2]) * step(1.36, 1.26, c['P'][..., 1]))
    for p in each('cuirass'):
        y = p.g[..., 1]; b = bands(y, 1.14, .24) ** .6; p.g[..., 0] *= 1.10 + .24 * b; p.g[..., 2] = p.g[..., 2] * (1.30 + .42 * b) + .05 * b
        up = step(1.34, 1.47, y); p.g[..., 2] += .02 * up
    for p in each('belt', 'skirt'): p.g = p.g * V(1.36, 1, 1.58) + V(0, 0, .035)
    for p in each('skirt'): p.g[..., 1] = 1.0 - (1.0 - p.g[..., 1]) * .80
    repaint({'cuirass'}, belly); repaint({'belt'}, leather(rgb(66, 46, 34), rims=(.06, .5, .94))); repaint({'skirt'}, torn(pelt(rgb(34, 26, 22), rgb(92, 72, 54)), .55, 201, .2))
    swell({'thigh'}, hip, knee, V(1.45, 1, 1.45)); swell({'greave'}, knee, ankle, 1.62); swell({'boot'}, V(.128, .0, -.1), V(.128, .0, .2), V(1.42, 1.15, 1)); swell({'upper arm'}, sh, elbow, 1.55); swell({'bracer'}, elbow, wrist, 1.62); about({'palm', 'finger', 'thumb'}, wrist, 1.62)
    def plain(p, n=7):   # the plates' steps smoothed out of what is skin now
        g = p.g; c = g[:, :-1].mean(1, keepdims=True); r = np.linalg.norm(g - c, axis=-1).mean(1); s_ = np.convolve(np.r_[r[1], r[1:-1], r[-2]], (.25, .5, .25), 'same'); k = np.where(r > .02, s_ / np.maximum(r, 1e-6), 1); p.g = c + (g - c) * k[:, None, None]
    for p in each('greave', 'bracer'): plain(p)
    repaint({'thigh', 'greave', 'upper arm', 'palm', 'finger', 'thumb'}, skin); repaint({'bracer'}, lambda c: tuple(mix(a, b, step(.30, .33, c['v'])[..., None] * step(.86, .83, c['v'])[..., None] if np.ndim(a) == 3 else step(.30, .33, c['v']) * step(.86, .83, c['v'])) for a, b in zip(hide(c), leather(rgb(82, 58, 42), rims=(.32, .43, .54, .65, .76, .84))(c))))
    def foot_(c):
        col, L, g, s = hide(c); v = c['v']; P = c['P']; x = (P[..., 0] - .122) / .11; toe = np.abs((x * 2 + .5) % 1 - .5) * 2; k = step(.70, .80, v); L = L * mix(1, .35, k * step(.75, .95, toe)); nail = step(.88, .92, v) * step(.75, .6, toe); col = mix(col, rgb(150, 134, 98), nail[..., None]); return col, L, g, s
    repaint({'boot'}, foot_); shoulder(1.52, skin)
    m.add(tube([(V(0, 1.36, .02), .17, .15, V(0, 1, .4)), (V(0, 1.46, .04), .135, .125, V(0, 1, .5)), (V(0, 1.55, .055), .105, .105, V(0, 1, .4)), (V(0, 1.62, .06), .09, .09, V(0, 1, .2))], 12), between(CHEST, HEAD, 1.42, 1.58), skin, .9, name='neck', crease=60)
    # The head sits low and forward: a small skull, a great jaw.
    HO = V(0, -.035, .085)
    def visage(c):
        col, L, g, s = hide(c, .25); P = c['P'] - HO; x = P[..., 0] / 1.16; ax_ = np.abs(x); y = P[..., 1] - hy; z = P[..., 2] - hz; f = step(.0, .05, z)
        def put(k, c2):
            nonlocal col; col = mix(col, np.broadcast_to(c2, P.shape), np.clip(k, 0, 1)[..., None])
        L = L * (1 - .8 * bands(np.hypot((ax_ - .040) / .038, (y - .128) / .026), 0, 1) ** .6 * f); r = np.hypot((ax_ - .038) / .0125, (y - .124) / .0085); k = step(1, .8, r) * f; put(k, rgb(255, 186, 58)); L = mix(L, 1.45, k); p_ = step(.42, .30, r) * f; put(p_, rgb(20, 8, 6)); L = mix(L, .4, p_)
        by = bands(y - .10 * ax_, .154, .017) * step(.085, .060, ax_) * f; L = L + .40 * by; k = step(.012, .008, np.abs(y - .034 - .25 * ax_ ** 1.2)) * step(.076, .068, ax_) * f; put(k, rgb(44, 14, 16)); L = mix(L, .4, k); t = np.abs((ax_ * 62) % 1 - .5) * 2; tk = k * step(.75, .5, t) * step(.0, .004, y - .031 - .25 * ax_ ** 1.2); put(tk, rgb(170, 150, 104)); L = mix(L, .95, tk)
        for yy in (.180, .194): L = L * (1 - .4 * bands(y + .006 * np.cos(x * 60), yy, .004) * step(.06, .04, ax_) * f)
        return col, L, g, s
    for p in each('head'):
        y = p.g[..., 1] - hy; z = p.g[..., 2] - hz; jaw = step(.075, .0, y) * step(0, .06, z); p.g = p.g * V(1.16, 1, 1) + V(0, 0, .040) * jaw[..., None] + V(0, 0, .026) * (bands(y, .154, .022) * step(.03, .07, z))[..., None] + HO; top = step(.18, .26, y); p.g[..., 1] -= .028 * top
        p.paint = visage; p.density *= .8
    for p in each('nose'): c0 = H(0, .12, .10); p.g = c0 + (p.g - c0) * V(2.1, 1.35, 1.75) + HO + V(0, -.012, .012); p.paint = lambda c: hide(c, .55)
    horn = lambda base=rgb(176, 158, 116): (lambda c: (mix(np.broadcast_to(base * .55, c['P'].shape), np.broadcast_to(base, c['P'].shape), step(.1, .6, c['v'])[..., None]), .7 + .4 * fbm(c['P'] * 50, 5), np.full(c['v'].shape, .4), np.broadcast_to(rgb(230, 216, 180), c['P'].shape) * 1.0))
    q = lambda x, y, z: H(x, y, z) + HO
    m.add(tube([(q(.060, .022, .118), .013, .013), (q(.068, .050, .140), .0145, .0145), (q(.072, .085, .150), .011, .011), (q(.068, .118, .146), .002, .002)], 6), one(HEAD), horn(), 2.0, mirror=True, name='tusk', crease=50)
    m.add(tube([(q(.098, .118, .0), .030, .012, V(1, .1, -.3)), (q(.140, .132, -.018), .038, .012, V(1, .2, -.4)), (q(.190, .150, -.045), .026, .008, V(1, .3, -.5)), (q(.235, .170, -.075), .003, .003, V(1, .3, -.5))], 6, side=Y), one(HEAD), lambda c: hide(c, .3), 1.6, mirror=True, name='ear', crease=50)
    refur(rgb(18, 18, 16), rgb(70, 74, 60))
    for p in each('lock'): p.g = V(0, 1.47, 0) + (p.g - V(0, 1.47, 0)) * V(1.16, 1.10, 1.02) + V(0, .015, -.012)
    m.parts = [p for p in m.parts if p.name != 'lock' or p.g[..., 2].mean() < .03]
    # A young tree, with iron driven into it.
    GB = wrist * R + (G - wrist * R) * 1.62; w = lambda z, r, r2=None: (GB + fwR * z, r, r2 or r, fwR)
    def bark(c):
        P = c['P']; f = fbm(np.stack([c['s'] * 40, c['t'] * 7, 0 * c['s']], -1), 211); base = mix(np.broadcast_to(rgb(58, 42, 32), P.shape), np.broadcast_to(rgb(116, 88, 62), P.shape), step(.4, .7, f)[..., None]); L = .40 + .95 * f; k = np.maximum(bands(c['v'], .60, .035) > 0, bands(c['v'], .84, .035) > 0) * 1.0; a_, b_, g2, s2 = rusty()(c); return mix(base, a_, k[..., None]), mix(L, b_, k), mix(.10, g2, k), mix(base * 1.6, s2, k[..., None])
    m.add(tube([w(-.26, .030), w(-.22, .040), w(0, .034), w(.20, .044), w(.50, .072), w(.72, .100, .092), w(.92, .108), w(1.02, .088), w(1.06, .050)], 9, side=axR), one(HAND_R), bark, .9, name='club', crease=45)
    for k_ in range(9):
        t = k_ * 2.4; z = .56 + .045 * k_; o = unit(np.cos(t) * axR + np.sin(t) * upR); r = .075 + .035 * step(.55, .85, z); m.add(tube([(GB + fwR * z + o * (r - .02), .017, .017, o), (GB + fwR * z + o * (r + .015), .014, .014, o), (GB + fwR * z + o * (r + .070), .001, .001, o)], 5), one(HAND_R), rusty(rgb(100, 98, 98)), 1.2, name='spike', key='spike', crease=30)

if WHO == 'troll':   # skin has no worn edges
    for p in each('cuirass', 'greave', 'boot', 'upper arm', 'thigh', 'palm', 'finger', 'thumb', 'head', 'nose'): p.edge = .08; p.crease = max(p.crease, 55)
if WHO == 'dead':
    for p in each('greave', 'bracer', 'cuirass', 'boot'): p.edge = .3
m.size = (1024, 1024)
if __name__ == '__main__':
    m.pack(1000); m.build(); m.bake({'of': light}); lean(m) if WHO == 'outlaw' else None; m.save(OUT)
