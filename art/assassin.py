"""The assassin: a deep hood, a cloak torn into ribbons, a close suit of dark leather with plates of
black iron on it, a red scarf and two curved knives."""
import sys
from plates import *

HIP, CHEST, HEAD, ARM_L, FORE_L, HAND_L, ARM_R, FORE_R, HAND_R, LEG_L, SHIN_L, FOOT_L, LEG_R, SHIN_R, FOOT_R = range(15); CLOTH = 19
OTHER = np.array([0, 1, 2, 6, 7, 8, 3, 4, 5, 12, 13, 14, 9, 10, 11, 15, 16, 17, 18, 19], float)
m = Model((2048, 2048)); m.other = lambda b: OTHER[b.astype(int)]; m.cloth = CLOTH
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
one = lambda b: (lambda i, j, p: (b, b, 0))
def between(a, b, lo, hi, f=lambda p: p[1]): return lambda i, j, p: (a, b, float(step(lo, hi, f(p))))
NIGHT = rgb(36, 35, 43); COAL = rgb(26, 25, 31); BLOOD = rgb(118, 10, 16); TAN = rgb(58, 25, 24); SOOT = rgb(40, 32, 33); BRASS = rgb(112, 108, 112)   # blackened iron, oxblood straps

def over(P, col, L, k, c2, l2):
    k = np.clip(k, 0, 1); return mix(col, np.broadcast_to(c2, P.shape), k[..., None]), mix(L, l2, k)

# --- trunk: a laced leather coat
def coat(c):
    col, L, g, s = leather(SOOT)(c); P = c['P']; x = P[..., 0]; ax_ = np.abs(x); y = P[..., 1]; f = step(0, .04, P[..., 2])
    # Seams that follow the ribs, a darker quilted breast, laces down the middle.
    for off, sl in ((.052, .10), (.118, .16)):
        d = np.abs(ax_ - off - sl * (y - 1.2)); L = L * (1 - .55 * step(.0065, .002, d) * f) + .22 * bands(d, .0085, .004) * f
        col, L = over(P, col, L, step(.0032, .002, np.abs(d - .013)) * step(.32, .40, np.abs((y * 60) % 1 - .5)) * f, rgb(110, 40, 36), 1.0)
    col, L = over(P, col, L, step(.022, .019, ax_) * f, COAL, .7); zz = np.abs(((y * 26) % 1) - .5) * 2
    col, L = over(P, col, L, step(.0045, .003, np.abs(ax_ - .019 * zz)) * step(.024, .020, ax_) * f, rgb(120, 24, 24), 1.1)
    col, L = over(P, col, L, step(.0060, .0042, np.hypot(ax_ - .025, ((y * 26 + .5) % 1 - .5) / 26)) * f, BRASS, 1.1)
    back = step(0, -.04, P[..., 2]); L = L * (1 - .5 * step(.006, .002, ax_) * back); return col, L, g, s
rings = [(V(0, 1.485, -.022), .050, .052, Y), (V(0, 1.452, -.018), .118, .076, Y), (V(0, 1.395, -.006), .160, .100, Y), (V(0, 1.31, .006), .158, .112, Y), (V(0, 1.22, .006), .136, .100, Y), (V(0, 1.12, .002), .112, .084, Y), (V(0, 1.05, .0), .112, .084, Y), (V(0, .97, -.004), .130, .100, Y), (V(0, .90, -.006), .128, .102, Y)]
m.add(tube(rings, 16, power=2.25), lambda i, j, p: (HIP, CHEST, float(step(.98, 1.14, p[1]))), coat, 1.25, name='coat', crease=35)
def round_body(a, y):
    """A point on the coat at angle a (0 in front), a little outside it."""
    ys = [r[0][1] for r in rings][::-1]; rx = np.interp(y, ys, [r[1] for r in rings][::-1]); rz = np.interp(y, ys, [r[2] for r in rings][::-1]); z = np.interp(y, ys, [r[0][2] for r in rings][::-1])
    k = (abs(np.sin(a)) ** 2.25 + abs(np.cos(a)) ** 2.25) ** (-1 / 2.25); return V(np.sin(a) * k * rx, y, z + np.cos(a) * k * rz)
def strap(y0, sway, ph, wd, out, name, paint, dens=1.4, n=24):
    """A band round the body; `sway` lets one side hang lower."""
    g = []
    for dy, o in ((-wd / 2, out * .3), (-wd / 2, out), (wd / 2, out), (wd / 2, out * .3)):
        r = []
        for a in np.linspace(0, 2 * np.pi, n + 1): p = round_body(a, y0 + sway * np.sin(a + ph)); q = unit(p * V(1, 0, 1)); r.append(p + q * o + V(0, dy, 0))
        g.append(r)
    m.add(np.array(g), lambda i, j, p: (HIP, CHEST, float(step(.98, 1.14, p[1]))), paint, dens, name=name, crease=30)
strap(1.225, .150, .3, .024, .006, 'bandolier', leather(TAN, rims=(.12, .88)))
strap(1.035, .006, 0, .030, .008, 'belt', leather(TAN, rims=(.12, .88)))
def buckle(p, n_, w, name, bone=HIP):
    d = unit(n_); m.add(tube([(p, w, w, d), (p + d * .016, w, w, d), (p + d * .019, w * .72, w * .72, d), (p + d * .010, w * .62, w * .62, d)], 4, side=X, power=6, turn=np.pi / 4), one(bone), iron(), 2.2, name=name, key='buckle', crease=20)
buckle(V(0, 1.035, .088), Z, .019, 'buckle')
# Throwing knives in the bandolier.
for k, a in enumerate((-.62, -.36, -.10)):
    y = 1.225 + .150 * np.sin(a + .3); p = round_body(a, y); o = unit(p * V(1, 0, 1)); t = unit(V(.35, 1, 0)); c0 = p + o * .010
    m.add(tube([(c0 - t * .046, .0025, .002), (c0 - t * .022, .0075, .0035), (c0 + t * .013, .0085, .0040), (c0 + t * .016, .0120, .0050), (c0 + t * .021, .0120, .0050), (c0 + t * .024, .0048, .0045), (c0 + t * .046, .0052, .0050), (c0 + t * .052, .0070, .0060), (c0 + t * .056, .003, .003)], 6, side=np.cross(t, o)), one(CHEST), steel(base=rgb(70, 74, 84), trims=(), gold=False), 1.6, name='knife', key='knife', crease=30)

# --- two short torn tails at the hips: the legs stay free
def tail_bones(i, j, p):
    s = LEG_L if p[0] > 0 else LEG_R; k = step(1.0, .55, p[1]) * step(-.01, .08, abs(p[0])); return (HIP, s, float(k * (.85 if p[2] > 0 else .55)))
def panel(a0, a1, bottom, name, seed, flare=.10, n=5):
    r = np.random.default_rng(seed); g = []
    for i, t in enumerate(np.linspace(0, 1, 7)):
        row = []
        for j, a in enumerate(np.linspace(a0, a1, n)):
            p = round_body(a, 1.0) * V(1, 0, 1); o = unit(p); y = mix(1.005, bottom, t) + (.07 * (r.random() - .45) if i == 6 else 0) ; row.append(p * (1.03 + .02) + o * (flare * t ** .8 + .018 * t * np.cos(j * 2.6 + seed)) + Y * y)
        g.append(row)
    m.add(np.array(g), tail_bones, cloth(COAL * 1.15, folds=1.6, worn=.9), .95, round_=False, name=name, crease=60, edge=.9)
panel(.95, 1.75, .66, 'tail1', 1, .05, 4); panel(-1.75, -.95, .66, 'tail2', 2, .05, 4)

# --- legs
hip, knee, ankle = V(.072, .93, 0), V(.082, .515, .012), V(.086, .115, -.018)
def trousers(c):
    col, L, g, s = cloth(rgb(38, 36, 40), folds=0, worn=0)(c); P = c['P']; y = P[..., 1]; r = fbm(P * V(14, 60, 14), 121); L = L * (.72 + .55 * r)
    # A strap round the thigh.
    for yy, k in ((.735, .020), (.665, .012)):
        d = np.abs(y - yy - .06 * (P[..., 0] - .08)); L = L * mix(1, .45, step(k + .008, k, d)); col, L = over(P, col, L, step(k, k - .002, d), TAN, .72 + .4 * r + .35 * bands(d, k - .004, .003))
    return col, L, g, s
m.add(tube([(hip + V(-.004, .03, -.004), .070, .092), (V(.074, .80, .003), .071, .088), (V(.078, .66, .010), .059, .071), (V(.081, .57, .014), .049, .057), (knee, .047, .054), (V(.083, .46, .004), .048, .055)], 10), between(LEG_L, SHIN_L, .56, .47), trousers, 1.0, mirror=True, name='thigh')
def boot(c):
    col, L, g, s = leather(rgb(42, 32, 32))(c); P = c['P']; y = P[..., 1]; w = fbm(P * 24, 5)
    for k, yy in enumerate((.425, .350, .275, .200)):
        d = np.abs(y - yy - .05 * (P[..., 0] - .084) * (-1) ** k); L = L * mix(1, .42, step(.020, .012, d)); col, L = over(P, col, L, step(.0125, .0112, d), TAN * 1.05, .70 + .45 * w + .35 * bands(d, .0095, .003))
        b = np.sqrt((P[..., 0] - .136) ** 2 + (y - yy) ** 2 + (P[..., 2] - .005) ** 2)
        col, L = over(P, col, L, step(.012, .010, b) * step(.004, .006, b), BRASS, 1.1)
    return col, L * (1 - .3 * step(.18, .10, y)), g, s
m.add(tube([(V(.083, .470, .010), .049, .055), (V(.083, .488, .012), .0535, .061), (V(.083, .480, .010), .056, .064), (V(.083, .430, .002), .053, .062), (V(.084, .35, -.010), .055, .066), (V(.085, .24, -.016), .046, .054), (V(.086, .14, -.012), .040, .050), (V(.086, .085, -.004), .044, .060)], 10, power=2.1), one(SHIN_L), boot, 1.25, mirror=True, name='boot', crease=35)
foot = lambda z, y, w, h: (V(.088, y, z), w, h, Z)
def shoe(c):
    col, L, g, s = leather(rgb(40, 31, 31))(c); y = c['P'][..., 1]; L = L * mix(.35, 1, step(.010, .022, y)); z = c['P'][..., 2]; d = np.abs(z - .035); L = L * mix(1, .45, step(.022, .014, d)); col, L = over(c['P'], col, L, step(.014, .012, d), TAN, .95); return col, L, g, s
m.add(tube([foot(-.078, .046, .026, .036), foot(-.062, .054, .038, .050), foot(-.015, .062, .044, .060), foot(.045, .048, .047, .046), foot(.10, .036, .049, .034), foot(.150, .028, .036, .026), foot(.180, .023, .022, .020), foot(.194, .019, .006, .010)], 10, power=2.6), one(FOOT_L), shoe, 1.1, mirror=True, name='shoe', crease=35)

# --- arms
sh = V(.166, 1.405, -.012); d = unit(V(.26, -1, .03)); elbow = sh + d * .285; d2 = unit(V(.12, -1, .16)); wrist = elbow + d2 * .245
def sleeve(c):
    col, L, g, s = cloth(NIGHT * 1.1, folds=0, worn=0)(c); P = c['P']; r = fbm(P * V(18, 46, 18), 131); L = L * (.62 + .75 * r); return col, L, g, s
m.add(tube([(sh - d * .035, .036, .044), (sh + d * .02, .051, .058), (sh + d * .10, .049, .053), (sh + d * .20, .040, .043), (elbow, .037, .041), (elbow + d2 * .06, .040, .042)], 10), lambda i, j, p: (ARM_L, FORE_L, float(step(-.06, .03, np.dot(p - elbow, d)))), sleeve, 1.0, mirror=True, name='sleeve')
ax = d2; up_ = unit(np.cross(d2, Z)); up_ = up_ if up_[0] > 0 else -up_; fw = unit(np.cross(up_, ax)); fw = fw if fw[2] > 0 else -fw
def bracer(c):
    col, L, g, s = leather(TAN * .72, rims=(.13, .90), stitch=(.17, .86))(c); P = c['P']; v = c['v']; o = (P - elbow) @ up_; f = (P - elbow) @ fw; a = np.arctan2(f, o); t = (P - elbow) @ ax
    # Curls cut into the leather and set with brass, on the outside.
    q = np.stack([a * .07, t - .125], -1); r = np.hypot(q[..., 0], q[..., 1]); th = np.arctan2(q[..., 0], q[..., 1]); lines = bands(np.abs(np.sin(r * 95 + 2.0 * np.sin(th * 3))), 1, .42) * step(.062, .052, r)
    L = L * (1 - .55 * lines) + .30 * bands(np.abs(np.sin(r * 95 + 2 * np.sin(th * 3) + .5)), 1, .3) * step(.062, .052, r)
    plate = step(1.05, 1.0, np.abs(a) + .5 * np.abs(q[..., 1]) / .06 * .35) * step(.088, .084, np.abs(q[..., 1])); edge = step(1.12, 1.07, np.abs(a) + .5 * np.abs(q[..., 1]) / .06 * .35) * step(.093, .089, np.abs(q[..., 1]))
    L = L * mix(1, .4, edge * (1 - plate)); worn = fbm(P * 34, 135); col, L = over(P, col, L, plate, rgb(70, 70, 80), (.50 + .75 * worn) * (1 - .5 * lines) + .35 * bands(np.abs(a), .0, .16)); g = mix(g, .6, plate); s = mix(s, np.broadcast_to(rgb(190, 196, 210), P.shape), plate[..., None])
    for tt in (.075, .125, .175):       # laced on the inside
        k = step(.0055, .0040, np.abs(t - tt - .012 * np.abs(np.abs(a) - 3.14) * 3)) * step(2.45, 2.55, np.abs(a)); col, L = over(P, col, L, k, rgb(120, 40, 36), .95)
    return col, L, g, s
m.add(tube([(elbow + d2 * .050, .038, .040), (elbow + d2 * .046, .0425, .0445), (elbow + d2 * .08, .0445, .0465), (elbow + d2 * .14, .043, .045), (elbow + d2 * .205, .037, .040), (elbow + d2 * .236, .037, .040), (elbow + d2 * .241, .032, .035)], 10, power=2.15), one(FORE_L), bracer, 1.6, mirror=True, name='bracer', crease=24)
at = lambda a, o, f: wrist + ax * a + up_ * o + fw * f
# Iron on the lean limbs: thorns down the outside of the forearm, a jagged plate on the shin, one with a point on the knee.
for t in (.095, .140, .185):
    m.add(thorn(elbow + d2 * t + up_ * .034, elbow + d2 * (t - .045) + up_ * (.098 - .12 * t), .011), one(FORE_L), iron(), 1.2, mirror=True, name='thorn', key='thorn', crease=26)
shin = np.radians(np.linspace(-80, 80, 7)); half = lambda y, r, z: np.array([V(.084 + np.sin(b) * r, y, z + np.cos(b) * r * 1.12) for b in shin])
m.add(gnawed([half(.462, .058, .012), half(.420, .066, .008), half(.330, .062, -.004), half(.190, .049, -.010)], (0,), .050, Y, 31), one(SHIN_L), iron(rivets=((.4, 5),)), 1.2, mirror=True, round_=False, flip=True, name='shin', crease=28)
m.add(gnawed([half(.590, .040, .022), half(.560, .062, .024), half(.520, .064, .026), half(.488, .052, .020)], (0, 3), .022, V(0, 1, .3), 33), lambda i, j, p: (LEG_L, SHIN_L, .5), iron(), 1.2, mirror=True, round_=False, flip=True, name='knee', crease=28)
m.add(thorn(V(.084, .545, .086), V(.090, .590, .160), .015), lambda i, j, p: (LEG_L, SHIN_L, .5), iron(), 1.2, mirror=True, name='thorn', crease=26)
GRIP = at(.086, -.020, 0); GLOVE = rgb(38, 30, 32)
palm = lambda a, w, t, o: (at(a, o, 0), w, t, ax)
m.add(tube([palm(-.02, .036, .032, 0), palm(.01, .040, .029, .003), palm(.05, .050, .026, .006), palm(.083, .051, .024, .008), palm(.094, .046, .017, .006)], 8, side=fw, power=3.2, turn=np.pi / 8), one(HAND_L), leather(GLOVE, stitch=(.45,)), 1.6, mirror=True, name='palm', crease=30)
for k, (f, l, r) in enumerate(((-.0375, .90, .0112), (-.0130, 1.0, .0124), (.0120, 1.04, .0128), (.0365, .97, .0122))):
    q = [at(.076, .010, f), at(.104 + .008 * l, .006, f), at(.118 + .007 * l, -.024, f), at(.096, -.050, f), at(.068, -.046, f)]
    pts = [(q[0], r, r), (mix(q[0], q[1], .8), r * 1.10, r * 1.08), (q[1], r * 1.04, r), (mix(q[1], q[2], .55), r * .92, r * .92), (q[2], r * 1.05, r), (mix(q[2], q[3], .55), r * .9, r * .88), (q[3], r * .92, r * .9), (q[4], r * .62, r * .6)]
    def finger(c):
        col, L, g, s = leather(GLOVE, rims=(.40,))(c); sk = 0 * c['v']; col = mix(col, np.broadcast_to(rgb(196, 134, 104), col.shape), sk[..., None]); return col, mix(L, .9 - .25 * bands(c['v'], .66, .03), sk), g, s
    m.add(tube(pts, 6, side=fw, power=2.6, turn=np.pi / 6), one(HAND_L), finger, 2.2, mirror=True, name='finger', key='finger', crease=38, edge=.6)
q = [at(.018, -.008, .036), at(.050, -.022, .058), at(.080, -.044, .054), at(.098, -.060, .028)]
m.add(tube([(q[0], .0155, .0155), (q[1], .0152, .0150), (q[2], .0135, .0130), (q[3], .0095, .0090)], 6, side=fw, power=2.4), one(HAND_L), leather(GLOVE, rims=(.5,)), 2.0, mirror=True, name='thumb', crease=38, edge=.6)

# --- two curved knives, one in each hand
def edge_(c):
    P = c['P']; u, v = c['u'], c['v']; s = fbm(P * 40, 91); L = .62 + .5 * s; col = np.broadcast_to(rgb(74, 78, 90), P.shape) * 1.0
    # Ground bright along the cutting edge, dark and etched toward the back.
    k = step(.16, .06, np.abs(u - .5)); L = mix(L * mix(.62, 1, step(.5, .15, np.abs(u - .5) )), 1.5, k); nick = (k > .5) & (fbm(P * 42, 95) > .62); etch = bands(np.abs(np.sin(c['t'] * 150 + 3 * np.sin(u * 12))), 1, .3) * step(.30, .36, np.abs(u - .5)) * step(.75, .55, v); L = L * (1 - .5 * etch)
    red = step(.50, .62, v * .75 + .55 * (fbm(P * V(30, 30, 30), 97) - .5) + .10) * step(.95, .5, 0 * v); col = mix(col, np.broadcast_to(rgb(120, 6, 10), P.shape), red[..., None] * .92); L = mix(L, .55 + .5 * s, red); return col, L, np.where(nick, -1.0, .96), np.broadcast_to(rgb(232, 242, 255), P.shape) * 1.0
bl = []
for t in np.linspace(0, 1, 9):
    ang_ = t * 1.05; R_ = .44; c0 = GRIP + fw * (.075 + R_ * np.sin(ang_)) + ax * (-R_ * (1 - np.cos(ang_))) ; di = fw * np.cos(ang_) - ax * np.sin(ang_); w = np.interp(t, (0, .1, .45, .8, 1), (.015, .024, .027, .021, .001)); bl.append((c0, w, np.interp(t, (0, 1), (.0060, .0015)), di))
m.add(tube(bl, 6, side=ax, power=1.2, turn=np.pi / 2), one(HAND_L), edge_, 1.7, mirror=True, name='blade', crease=16)
sw = lambda z, w, t: (GRIP + fw * z, w, t, fw)
m.add(tube([(GRIP + fw * .066 + ax * a, w, w * .7, ax) for a, w in ((-.050, .006), (-.040, .011), (0, .015), (.040, .011), (.050, .006))], 6, side=fw), one(HAND_L), iron(), 1.6, mirror=True, name='guard', crease=30)
m.add(tube([sw(-.085, .012, .012), sw(-.03, .0148, .0148), sw(.02, .0142, .0142), sw(.062, .0130, .0130)], 6, side=ax), one(HAND_L), leather(rgb(70, 24, 24), rims=(.2, .35, .5, .65, .8)), 1.3, mirror=True, name='grip')
m.add(tube([sw(-.108, .006, .006), sw(-.102, .016, .015), sw(-.090, .018, .017), sw(-.080, .012, .012)], 6, side=ax), one(HAND_L), iron(), 1.5, mirror=True, name='pommel', crease=25)

# --- head: what the hood and the scarf leave of a face
hy, hz = 1.545, -.005; SKIN = rgb(186, 128, 98)
def face(c):
    P = c['P']; x = P[..., 0]; ax_ = np.abs(x); y = P[..., 1] - hy; z = P[..., 2] - hz; f = step(.0, .05, z); s = fbm(P * 30, 101)
    # A mask of black leather, stitched up the middle and cut for the eyes; nothing of a face.
    col = np.broadcast_to(rgb(30, 25, 27), P.shape) * 1.0; L = (.62 + .5 * s) * mix(1, .30, step(.135, .185, y))
    L = L * (1 - .6 * step(.0035, .001, ax_) * f) + .25 * bands(ax_, .0065, .003) * f; col, L = over(P, col, L, step(.0030, .0018, np.abs((y * 1.0) % .012 - .006)) * step(.012, .010, ax_) * step(.112, .106, y) * f, rgb(96, 20, 22), 1.0)
    for k in range(4): L = L * (1 - .5 * step(.0030, .0012, np.abs(ax_ - .018 - .008 * k)) * step(.070, .064, y) * step(.036, .042, y) * f)      # slits to breathe through
    ex, ey = (ax_ - .0370) / .0300, (y - .1290 - .42 * (ax_ - .036)) / .0130; r = np.hypot(ex, ey * (1 + .4 * ex * ex)); col, L = over(P, col, L, step(1.7, 1.0, r) * f, rgb(8, 4, 6), .4)
    eye = step(.86, .70, r) * step(.70, .50, ey) * f; hot = step(.55, .10, np.hypot((ax_ - .035) / .016, ey * .8)); col, L = over(P, col, L, eye, mix(np.broadcast_to(rgb(210, 18, 8), P.shape), np.broadcast_to(rgb(255, 150, 70), P.shape), hot[..., None]), 1.0)
    rim = bands(r, 1.62, .22) * f; L = L + .5 * rim; return col, L, mix(.25, 1.0, eye > .5), np.clip(col * 2.0 + .04, 0, 1)
ang = np.radians([180, 145, 112, 86, 66, 47, 30, 14, 0, -14, -30, -47, -66, -86, -112, -145, -180])
prof = [(-.055, .056, .052, .052, .042, .038, .034, .032), (-.012, .064, .060, .062, .066, .070, .074, .075), (.012, .070, .072, .078, .086, .094, .100, .102), (.060, .086, .084, .090, .096, .104, .114, .118), (.090, .096, .088, .095, .101, .106, .118, .126),
        (.112, .102, .090, .097, .1045, .101, .106, .115), (.130, .106, .091, .096, .098, .0935, .1000, .112), (.148, .108, .092, .097, .1035, .1060, .1100, .113), (.175, .108, .092, .096, .102, .107, .110, .111), (.215, .100, .086, .090, .093, .096, .098, .099), (.250, .070, .064, .064, .066, .068, .069, .070)]
g = []
for y, back, side, ch, f47, f30, f14, f0 in prof:
    r = np.array([back, back * .98, side * 1.03, side, ch, f47, f30, f14, f0]); r = np.r_[r, r[-2::-1]]; g.append(np.c_[np.sin(ang) * r * .96, np.full(17, hy + y), hz + np.cos(ang) * r])
m.add(np.array(g), between(CHEST, HEAD, hy - .06, hy - .01), face, 3.2, name='head', crease=55, edge=0)

# --- the hood
CL = cloth(rgb(38, 36, 44), folds=0, worn=0)
def hood(c):
    col, L, g, s = CL(c); P = c['P']; v, u = c['v'], c['u']; q = fbm(P * V(9, 14, 9), 141); r = fbm(P * V(30, 12, 30), 143)
    w = np.sin(P[..., 2] * 34 + 9 * P[..., 1] + 5 * q); L = L * (.52 + .20 * q + .50 * r) * (1 + .28 * w); L = L * (1 - .4 * step(.42, .30, q))
    seam = np.abs(P[..., 0]); up = step(1.72, 1.78, P[..., 1]); L = L * (1 - .5 * step(.006, .002, seam) * up) + .2 * bands(seam, .010, .004) * up
    inside = step(.30, .20, v); L = L * mix(1, .06, inside); return col, L, g, s
def hoop(z, y, ra, rb, lean=0, n=16, peak=.0):
    t = np.linspace(0, 2 * np.pi, n + 1) + np.pi; x = np.sin(t); c_ = np.cos(t); k = (np.abs(x) ** 2.1 + np.abs(c_) ** 2.1) ** (-1 / 2.1); yy = c_ * k * rb; yy = yy + peak * np.clip(c_, 0, 1) ** 6
    return np.c_[x * k * ra, y + yy, z + lean * c_]
g = [hoop(.000, 1.680, .080, .108), hoop(.064, 1.684, .088, .126, .034), hoop(.106, 1.688, .090, .142, .066, peak=.026), hoop(.116, 1.692, .100, .158, .080, peak=.036), hoop(.084, 1.694, .114, .166, .058, peak=.036), hoop(.032, 1.698, .125, .170, .026, peak=.034), hoop(-.035, 1.698, .130, .170, peak=.032), hoop(-.105, 1.690, .110, .148, peak=.020), hoop(-.160, 1.664, .084, .112, -.020), hoop(-.196, 1.610, .062, .076, -.045), hoop(-.212, 1.530, .046, .040, -.050), hoop(-.218, 1.440, .034, .026, -.030), hoop(-.214, 1.330, .020, .016, -.016), hoop(-.206, 1.220, .003, .004)]
def hood_bones(i, j, p): return (CHEST, HEAD, float(step(1.50, 1.60, p[1])))
m.add(np.array(g), hood_bones, hood, 1.3, name='hood', crease=50, edge=.7)

# --- the scarf, in the owner's colour: the one bright thing on a dark figure
def scarf(c):
    col, L, g, s = cloth(BLOOD, folds=0, worn=0)(c); P = c['P']; f = np.sin((P[..., 1] * 1.0 + .18 * P[..., 0] + .05 * fbm(P * 12, 5)) * 190); L = L * (.62 + .30 * f + .5 * fbm(P * 26, 6)); return col, L, g, s
g = [ring(V(0, y, z), unit(V(0, 1, .22)), rx, rz, 14, power=2.1) for y, rx, rz, z in ((1.596, .070, .080, .000), (1.604, .082, .097, .006), (1.585, .094, .112, .010), (1.560, .098, .116, .010), (1.545, .092, .108, .008), (1.525, .104, .118, .008), (1.496, .104, .114, .004), (1.470, .078, .086, -.006))]
m.add(np.array(g), between(CHEST, HEAD, 1.50, 1.64), scarf, 1.4, name='scarf', crease=45, edge=.7)

# --- the cloak: a mantle with torn points, and ribbons under it
def cl(c):
    col, L, g, s = cloth(rgb(36, 34, 42), folds=0, worn=.0)(c); P = c['P']; a = np.arctan2(P[..., 0], P[..., 2]); f = np.sin(a * 11 + 3 * fbm(P * 7, 151)); L = L * (.72 + .30 * f * step(.1, .5, c['v']) + .42 * (fbm(P * V(24, 8, 24), 153) - .4)); col = mix(col, np.broadcast_to(rgb(66, 58, 56), P.shape), step(.6, 1, c['v'])[..., None] * .6); return col, L, g, s
def mantle(rows, n, jag, seed, name, k):
    r = np.random.default_rng(seed); g = []
    for i, (y, rx, rz, z) in enumerate(rows):
        q = ring(V(0, y, z), Y, rx, rz, n, power=2.15)
        if i == len(rows) - 1: e = jag * (np.arange(n) % 2) * (.5 + r.random(n)); q[:, 1] -= np.r_[e, e[0]]
        if i > 1: w = .012 * i / len(rows) * np.cos(np.linspace(0, 2 * np.pi, n + 1) * 9); q[:, [0, 2]] *= (1 + w / rx)[:, None]
        q[:, 1] += .115 * (i / (len(rows) - 1)) ** 1.5 * np.clip((q[:, 2] - z) / rz, 0, 1) ** 1.5     # short over the breast, long behind
        g.append(q)
    def bones(i, j, p): s_ = ARM_L if p[0] > 0 else ARM_R; return (CHEST, s_, float(k * step(.12, .26, abs(p[0])) * step(1.50, 1.38, p[1])))
    m.add(np.array(g), bones, cl, 1.15, round_=True, name=name, crease=50, edge=.9)
mantle([(1.520, .082, .090, -.008), (1.496, .120, .108, -.012), (1.462, .172, .124, -.014), (1.405, .206, .142, -.018), (1.325, .216, .160, -.022)], 24, .085, 4, 'mantle', .55)
# On the shoulders, over the mantle: two small jagged plates, and claws that bend up from them.
for i, (y, reach, lift) in enumerate(((1.462, .150, .045), (1.425, .165, .010))):
    m.add(flare(V(.120, y, -.014), X, Z, reach, .95, 1.25, .060, lift, .034, 41 + i, 7, .008), lambda i, j, p: (CHEST, ARM_L, .45), iron(base=rgb(36, 36, 41)), 1.3, mirror=True, name='plate', crease=26, edge=.35)
for z, up in ((.045, .095), (-.030, .130), (-.095, .090)):
    m.add(claw([V(.205, 1.445, z), V(.245, 1.470 + up * .3, z * 1.2), V(.250, 1.460 + up, z * 1.3)], .015, 5), lambda i, j, p: (CHEST, ARM_L, .45), iron(base=rgb(36, 36, 41)), 1.2, mirror=True, name='claw', key='claw', crease=30, edge=.5)
RAG = 170    # a strip's corner says how far aside of its middle it lies, in millimetres from this
LONG = 3.0   # what a whole turn of the cloth's own number is in metres (scene/shader/figure.blood, CLOTH_LONG)
def rag(base, seed, holes=1.0):
    """Cloth that has been torn for years: threads along it, holes that grow toward the end, a frayed rim."""
    def paint(c):
        P, u, v = c['P'], c['u'], c['v']; t = np.stack([c['s'] * 90, c['t'] * 3.2, 0 * u + seed], -1); s = fbm(t, 161); big = fbm(np.stack([c['s'] * 16, c['t'] * 3.5, 0 * u + seed], -1), 163)
        L = (.48 + .75 * s) * mix(.72, 1.12, step(0, .2, v)) + .22 * bands(u, .5 + .16 * np.sin(v * 9 + seed), .20); col = np.broadcast_to(base, P.shape) * mix(1.06, .80, v)[..., None]
        rim = np.minimum(u, 1 - u) * 2; cut = rim - mix(.10, .62, v ** 1.6) * fbm(np.stack([c['s'] * 6 * 0 + (u > .5) * 7, c['t'] * 16, 0 * u + seed], -1), 165) * 1.15; hole = big - mix(.99, .60, v ** 1.2 * holes) ; there = (cut > 0) & (hole < 0)
        L = L + .35 * bands(cut, .03, .05); return col, L, np.where(there, .03, -1.0), np.clip(col * 2.0 + .05, 0, 1)
    return paint
def ribbon(a, r0, y0, long, w, k, paint, key, out=.10, tie=CHEST, wide_top=1.0, twist=.35, rows=21):
    r = np.random.default_rng(k + 100); o = V(np.sin(a), 0, np.cos(a) * .78); p0 = V(0, y0, -.012) + o * r0; s = unit(np.cross(Y, o)); g = []; ph = r.random() * 6
    wide, mid = [], []
    for i, t in enumerate(np.linspace(0, 1, rows)):
        c0 = p0 + o * out * t ** .7 - Y * long * t; tw = twist * np.sin(t * 5 + ph) * t; q = s * np.cos(tw) + unit(o) * np.sin(tw); ww = w * np.interp(t, (0, .25, .7, 1), (wide_top, 1, .85, .40)); wide.append(ww); g.append([c0 - q * ww, c0 + unit(o) * ww * .30, c0 + q * ww]); mid.append(c0)
    m.add(np.array(g), lambda i, j, p: (tie, RAG + round((j - 1) * wide[i] * 1000), i / (rows - 1) * long / LONG, k), paint, .62, round_=False, name='ribbon', key=key, crease=80, edge=.5, soft=.6).mid = np.repeat(np.array(mid)[:, None], 3, 1)
INK = [rag(rgb(38, 35, 44), k) for k in range(4)]; PITCH = [rag(rgb(27, 25, 32), k + 5) for k in range(4)]; r = np.random.default_rng(11)
n = 21
for k in range(n):
    f = k / (n - 1); a = mix(np.radians(76), np.radians(284), f); mid = 1 - abs(2 * f - 1); ribbon(a, .172, 1.400, mix(1.30, 2.55, mid ** .7) * (.80 + .30 * r.random()), .044 + .016 * r.random(), k, INK[k % 4], 'ink%d' % (k % 4), .05)
for k in range(n - 1):
    f = (k + .4) / (n - 2); a = mix(np.radians(82), np.radians(278), min(f, 1)); mid = 1 - abs(2 * min(f, 1) - 1); ribbon(a, .152, 1.410, mix(1.15, 2.05, mid ** .7) * (.80 + .30 * r.random()), .046 + .016 * r.random(), k + 40, PITCH[k % 4], 'pitch%d' % (k % 4), .04)
RED = [rag(BLOOD, 31, .8), rag(BLOOD, 32, .8)]
ribbon(np.radians(171), .180, 1.385, 2.45, .040, 90, RED[0], 'red0', .09, wide_top=.8, twist=.6); ribbon(np.radians(194), .180, 1.380, 1.95, .034, 91, RED[1], 'red1', .08, wide_top=.8, twist=.6)
# The head is small for the body, which makes him tall.
HC = V(0, 1.530, -.01)
for p in m.parts:
    if p.name in ('head', 'hood'): p.g = HC + (p.g - HC) * V(.84, .88, .84)

def light(P, N): return (.72 + .34 * N[..., 1] + .10 * N[..., 2]) * mix(.80, 1.20, step(.0, 1.6, P[..., 1])) * 1.35
if __name__ == '__main__':
    m.pack(float(sys.argv[2]) if len(sys.argv) > 2 else 1100); m.build(); m.bake({'of': light}); m.save(sys.argv[1])
    for n_, v_ in dict(hip=hip, knee=knee, ankle=ankle, sh=sh, elbow=elbow, wrist=wrist, grip=GRIP).items(): print(n_, np.round(v_, 4).tolist())
