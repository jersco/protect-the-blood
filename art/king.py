"""The king: black, jagged plate with spikes on it, a red surcoat and cape in rags, a fur mantle, a crown of iron and a broad
sword."""
import sys
from plates import *

HIP, CHEST, HEAD, ARM_L, FORE_L, HAND_L, ARM_R, FORE_R, HAND_R, LEG_L, SHIN_L, FOOT_L, LEG_R, SHIN_R, FOOT_R, CAPE1, CAPE2, CAPE3 = range(18); CLOTH = 19; LONG = 3.0
OTHER = np.array([0, 1, 2, 6, 7, 8, 3, 4, 5, 12, 13, 14, 9, 10, 11, 15, 16, 17, 18, 19], float)
m = Model((2048, 2048)); m.other = lambda b: OTHER[b.astype(int)]
X, Y, Z = V(1, 0, 0), V(0, 1, 0), V(0, 0, 1)
one = lambda b: (lambda i, j, p: (b, b, 0))
def between(a, b, lo, hi, f=lambda p: p[1]):
    """From bone a where f is lo to bone b where it is hi."""
    return lambda i, j, p: (a, b, float(step(lo, hi, f(p))))
RED, GOLD = rgb(104, 14, 19), TARNISH; DARK = rgb(52, 46, 50)
bright = steel
steel = iron
gold = lambda base=GOLD, gilt=gold: gilt(base)

# --- trunk
def cuirass(c):
    col, L, g, s = steel(trims=(.93,), rivets=((.87, 18),))(c); P = c['P']; x = np.abs(P[..., 0]); front = step(.0, .05, P[..., 2])
    # Painted muscles of the plate, and a ridge down the middle, tarnished.
    y = P[..., 1]; rib = bands(y - .16 * x, 1.215, .022) + bands(y - .05 * x, 1.135, .018); L = L * (1 - .42 * rib * front) + .28 * bands(y - .16 * x, 1.240, .016) * front
    k = step(.013, .010, x) * front; col = mix(col, GOLD, k[..., None]); L = mix(L * mix(1, .5, step(.026, .013, x) * front), 1.05, k); return col, L, g, s
rings = [(V(0, 1.47, -.02), .115, .095, Y), (V(0, 1.435, -.015), .205, .125, Y), (V(0, 1.36, .0), .252, .165, Y), (V(0, 1.27, .012), .250, .178, Y), (V(0, 1.18, .008), .216, .158, Y), (V(0, 1.09, .0), .182, .134, Y), (V(0, 1.02, .0), .188, .138, Y)]
m.add(tube(rings, 16, power=2.35), one(CHEST), cuirass, 1.15, name='cuirass', crease=30)
m.add(tube([(V(0, 1.055, 0), .196, .147, Y), (V(0, 1.05, 0), .206, .157, Y), (V(0, .995, 0), .208, .159, Y), (V(0, .99, 0), .198, .149, Y)], 16, power=2.3), between(HIP, CHEST, .9, 1.2), leather(rgb(44, 32, 28), rims=(.06, .94)), 1.2, name='belt', crease=30)
m.add(tube([(V(0, 1.022, .150), .047, .047, Z), (V(0, 1.022, .172), .047, .047, Z), (V(0, 1.022, .180), .034, .034, Z), (V(0, 1.022, .170), .020, .020, Z)], 8, power=5, turn=np.pi / 8), between(HIP, CHEST, .9, 1.2), gold(), 1.6, name='buckle', crease=20)

# Three plates beaten round the breast and the belly, each over the next, with teeth for edges.
for i, y in enumerate((1.180, 1.255, 1.330)):
    size = lambda h: (np.interp(h, (1.09, 1.18, 1.27, 1.36), (.182, .216, .250, .252)), np.interp(h, (1.09, 1.18, 1.27, 1.36), (.134, .158, .178, .165)))
    m.add(gnawed([ring(V(0, h, .006), Y, size(h)[0] + o, size(h)[1] + o, 16, power=2.35) for h, o in ((y + .045, .003), (y, .015), (y - .050, .028), (y - .046, .006))], (2,), -.034, Y, 21 + i), one(CHEST), steel(rivets=((.22, 14),)), 1.1, name='lames', crease=28)

# --- surcoat below the belt: it goes with both thighs
def skirt_bones(i, j, p):
    side = LEG_L if p[0] > 0 else LEG_R; return (HIP, side, float(step(.98, .62, p[1]) * .82 * step(-.02, .10, abs(p[0]))))
g = []
for k, y in enumerate((1.0, .93, .84, .74, .63, .53)):
    t = k / 5; r = ring(V(0, y, 0), Y, mix(.196, .290, t ** .8), mix(.148, .235, t ** .8), 24, power=2.2)
    a = np.linspace(0, 2 * np.pi, 25); f = 1 + .075 * t * np.cos(a * 8); r[:, [0, 2]] *= f[:, None]
    if k == 5: r[:, 1] += np.r_[.090 * (rng.random(24) - .6), 0]; r[-1] = r[0]
    g.append(r)
inner = [g[-1] * V(.93, 1, .93), g[2] * V(.9, 1, .9)]
m.add(np.array(g + inner), skirt_bones, tattered(cloth(RED * .72, hem=None, folds=8, worn=1.1), .60, 233), .85, name='skirt', crease=60, edge=.6)
# Two rows of plates over the hips.
def plates(y0, y1, r0, r1, name):
    g = []
    for y, r in ((y0, r0 - .012), (y0 - .004, r0), (mix(y0, y1, .5), mix(r0, r1, .62)), (y1, r1), (y1 + .006, r1 - .014)):
        q = ring(V(0, y, 0), Y, r, r * .775, 16, power=2.3); a = np.linspace(0, 2 * np.pi, 17)
        if y < y0 - .01: q[:, 1] += .030 * np.abs(np.cos(a)) - .012
        g.append(q)
    m.add(gnawed(g, (3, 4), -.040, Y, int(y0 * 1000)), lambda i, j, p: (HIP, LEG_L if p[0] > 0 else LEG_R, float(step(1.0, .75, p[1]) * .55 * step(0, .12, abs(p[0])))), steel(trims=(.80,), rivets=((.30, 16),)), 1.1, name=name, crease=30)
plates(1.005, .895, .204, .240, 'fauld1'); plates(.915, .795, .226, .268, 'fauld2')
# The cloth in front, with the king's sign.
def tabard(c):
    col, L, g, s = tattered(cloth(RED, folds=2.2, worn=1.0), .74, 235, 34, .30)(c); P = c['P']; x = (c['u'] - .5) * c['wide'] ; y = c['t'] - .20
    rim = c['wide'] / 2 - np.abs(x); k = step(.017, .015, rim); col = mix(col, GOLD, k[..., None]); L = mix(L * mix(1, .55, step(.028, .017, rim)), .55 + .5 * L, k)
    # A drop of blood under a crown.
    yy = y - .035; w = .036 * np.clip(1 - np.abs((yy - .012) / .050), 0, 1) ** .55 * step(-.045, .02, yy) ** .8; drop = step(.0, .003, w - np.abs(x)) * (np.abs(yy) < .06)
    cy = y + .040; crown = (np.abs(x) < .038) * (cy > -.022 + .020 * np.abs(((x + .038) / .0253) % 1 - .5) * 2) * (cy < .012)
    e = np.maximum(drop, crown * 1.0); near = np.maximum(step(-.006, .0, w - np.abs(x)) * (np.abs(yy) < .062), 0)
    L = L * mix(1, .5, near * (1 - e)); col = mix(col, GOLD * 1.08, e[..., None]); L = mix(L, .80 + .45 * (fbm(P * 60, 3) - .3) - 3 * x * .8, e); g = mix(g, .6, e); return col, L, g, s
g = np.array([[V(x * mix(1, 1.32, t), mix(1.0, .36, t) + .012 * np.cos(x * 40) * (t == 1), mix(.166, .262, t ** .75) - .55 * x * x * (1 - t * .4)) for x in np.linspace(-.098, .098, 5)] for t in np.linspace(0, 1, 7)])
def tab_bones(i, j, p):
    s = LEG_L if p[0] > 0 else LEG_R; return (HIP, s, float(step(.98, .60, p[1]) * mix(.40, .62, step(0, .12, abs(p[0])))))
m.add(g, tab_bones, tabard, 1.5, round_=False, flip=True, name='tabard', crease=60); m.add(g - V(0, 0, .008), tab_bones, cloth(RED * .4), .3, round_=False, name='tabard back', key='tabard back')

# --- legs (the left; the right is its mirror)
hip, knee, ankle = V(.105, .93, 0), V(.115, .515, .012), V(.120, .115, -.018)
m.add(tube([(hip + V(0, .02, 0), .100, .115), (V(.108, .80, .005), .104, .115), (V(.112, .66, .010), .088, .098), (V(.115, .56, .012), .072, .080), (knee, .068, .075), (V(.116, .46, .004), .070, .078)], 10), between(LEG_L, SHIN_L, .56, .47), mail(rgb(56, 58, 64)), .7, mirror=True, name='thigh')
greave = steel(trims=(.12, .94), rivets=((.20, 8),))
def greave_(c):
    col, L, g, s = greave(c); x = c['u'] - .5; L = L * (1 - .3 * bands(x, .055, .05)) + .55 * bands(x, 0, .035); return col, L, g, s
m.add(tube([(V(.116, .500, .010), .072, .076), (V(.116, .487, .012), .092, .098), (V(.117, .42, -.004), .092, .100), (V(.118, .33, -.014), .088, .100), (V(.119, .22, -.016), .070, .076), (V(.120, .13, -.012), .074, .084), (V(.120, .105, -.008), .078, .092)], 10, power=2.2), one(SHIN_L), greave_, 1.1, mirror=True, name='greave', crease=30)
m.add(gnawed(tube([(V(.116, .470, .012), .094, .100), (V(.116, .515, .016), .104, .112), (V(.116, .545, .020), .116, .124)], 12, cap=False), (2,), .045, Y, 5), one(SHIN_L), steel(), 1.0, mirror=True, name='greave', crease=30)
# Knee: a plate with a point and a wing.
kn = [(V(.115, .585, .060), .050, .030, V(0, .5, 1)), (V(.115, .560, .082), .078, .052, V(0, .3, 1)), (V(.115, .530, .108), .060, .048, Z), (V(.115, .520, .128), .022, .022, Z)]
m.add(tube([(V(.115, .530, .030), .092, .074, Z), (V(.115, .530, .062), .096, .080, Z), (V(.115, .532, .088), .070, .062, Z), (V(.115, .535, .110), .026, .028, Z)], 8, turn=np.pi / 8), lambda i, j, p: (LEG_L, SHIN_L, .5), steel(trims=(.40,), trim_w=.010), 1.2, mirror=True, name='knee', crease=25)
m.add(thorn(V(.115, .540, .100), V(.122, .585, .205), .026), lambda i, j, p: (LEG_L, SHIN_L, .5), steel(), 1.2, mirror=True, name='knee spike', crease=25)
# Boots of plates, broad and heavy.
def foot(z, y, w, h): return (V(.122, y, z), w, h, Z)
m.add(tube([foot(-.105, .055, .046, .048), foot(-.085, .062, .064, .062), foot(-.02, .072, .072, .074), foot(.045, .062, .078, .062), foot(.10, .050, .082, .050), foot(.155, .040, .072, .040), foot(.195, .030, .040, .029)], 10, power=2.8), lambda i, j, p: (FOOT_L, FOOT_L, 0), steel(trims=(.44, .60, .76), trim_w=.007), 1.0, mirror=True, name='boot', crease=30)
for x in (-.034, 0, .034): m.add(thorn(V(.122 + x, .046, .165), V(.122 + x * 1.3, .012, .252 - abs(x)), .014), one(FOOT_L), steel(), 1.0, mirror=True, name='boot spike', key='boot spike', crease=30)

# --- arms, hanging a little outward
sh = V(.262, 1.405, -.012); d = unit(V(.24, -1, .03)); elbow = sh + d * .285; d2 = unit(V(.12, -1, .14)); wrist = elbow + d2 * .245
m.add(tube([(sh - d * .03, .070, .076), (sh + d * .06, .082, .086), (sh + d * .15, .080, .084), (sh + d * .235, .066, .070), (elbow, .062, .066), (elbow + d2 * .06, .066, .068)], 10), lambda i, j, p: (ARM_L, FORE_L, float(step(-.06, .03, np.dot(p - elbow, d)))), mail(rgb(56, 58, 64)), .75, mirror=True, name='upper arm')
m.add(tube([(elbow - V(-.012, 0, .046) , .040, .040, V(.2, 0, -1)), (elbow - V(-.014, 0, .066), .046, .046, V(.2, 0, -1)), (elbow - V(-.018, 0, .092), .016, .016, V(.2, 0, -1))], 8), lambda i, j, p: (ARM_L, FORE_L, .5), steel(), .9, mirror=True, name='elbow', crease=25)
m.add(thorn(elbow - V(-.018, 0, .080), elbow + V(.050, .030, -.190), .024), lambda i, j, p: (ARM_L, FORE_L, .5), steel(), 1.0, mirror=True, name='elbow spike', crease=25)
brace = steel(trims=(.17, .88), rivets=((.27, 8),))
m.add(tube([(elbow + d2 * .035, .064, .066), (elbow + d2 * .030, .088, .088), (elbow + d2 * .08, .086, .088), (elbow + d2 * .15, .072, .072), (elbow + d2 * .205, .058, .060), (elbow + d2 * .235, .074, .076), (elbow + d2 * .245, .058, .060)], 10, power=2.2), one(FORE_L), brace, 1.1, mirror=True, name='bracer', crease=30)
# Shoulder plates: three, each under the last, with a raised rim. Big: they make the figure.
def pauldron(c0, out, rx, rz, h, k, name, trims=(.84,)):
    a = unit(out); g = [(c0 + a * h, rx * .30, rz * .30, a), (c0 + a * h * .90, rx * .62, rz * .62, a), (c0 + a * h * .60, rx * .90, rz * .90, a), (c0 + a * h * .18, rx, rz, a), (c0 - a * h * .22, rx * 1.05, rz * 1.05, a), (c0 - a * h * .28, rx * 1.13, rz * 1.13, a), (c0 - a * h * .36, rx * 1.10, rz * 1.10, a), (c0 - a * h * .30, rx * .95, rz * .95, a)]
    g = tube(g, 12, side=V(0, 0, 1), power=2.2)
    g = gnawed(g, (5, 6), .034, -a, int(rx * 1000))
    m.add(g, lambda i, j, p: (CHEST, ARM_L, k), steel(trims=trims, trim_w=.014, rivets=((.60, 12),)), 1.35, mirror=True, name=name, crease=28)
pauldron(V(.335, 1.330, -.012), V(1, .22, 0), .098, .112, .10, .92, 'pauldron3')
pauldron(V(.318, 1.392, -.012), V(.80, .55, 0), .112, .128, .105, .75, 'pauldron2')
pauldron(V(.285, 1.445, -.012), V(.48, .88, 0), .130, .142, .115, .50, 'pauldron1')
# Over them two that flare out and end in teeth, and spikes that stand up from them.
for i, (y, reach, lift) in enumerate(((1.470, .265, .070), (1.405, .235, .020))):
    m.add(flare(V(.235, y, -.012), X, Z, reach, 1.0, 1.35, .070, lift, .050, 3 + i, 7), lambda i, j, p: (CHEST, ARM_L, .60), steel(rivets=((.18, 9),)), 1.3, mirror=True, name='pauldron flare', crease=26)
for x, z, up, side in ((.350, .080, .150, .050), (.390, -.012, .200, .075), (.350, -.105, .150, .050)):
    m.add(thorn(V(x, 1.450, z), V(x + side, 1.450 + up, z * 1.5), .026), lambda i, j, p: (CHEST, ARM_L, .60), steel(), 1.1, mirror=True, name='pauldron spike', crease=26)

# --- hands: plates on the back, four fingers and a thumb round what they hold
ax, up_ = d2, unit(np.cross(d2, V(0, 0, 1)))  # up_ : out of the back of the hand
if up_[0] < 0: up_ = -up_
fw = unit(np.cross(up_, ax)); fw = fw if fw[2] > 0 else -fw
at = lambda a, o, f: wrist + ax * a + up_ * o + fw * f
GRIP = at(.088, -.020, 0); glove = leather(rgb(40, 30, 28))
for t in (.090, .140, .190):
    m.add(thorn(elbow + d2 * t + up_ * .062, elbow + d2 * (t - .050) + up_ * (.150 - .1 * t), .017), one(FORE_L), steel(), 1.0, mirror=True, name='bracer spike', key='bracer spike', crease=26)
def palm(a, w, t, o): return (at(a, o, 0), w, t, ax)
m.add(tube([palm(-.02, .040, .034, 0), palm(.01, .044, .031, .003), palm(.05, .054, .028, .006), palm(.083, .055, .025, .008), palm(.094, .050, .018, .006)], 8, side=fw, power=3.4, turn=np.pi / 8), one(HAND_L), glove, 1.5, mirror=True, name='palm', crease=30)
m.add(tube([(at(.020, .034, 0), .040, .010, ax), (at(.028, .038, 0), .050, .012, ax), (at(.074, .037, 0), .054, .012, ax), (at(.088, .031, 0), .050, .009, ax)], 8, side=fw, power=4, turn=np.pi / 8), one(HAND_L), steel(trims=(.80,), trim_w=.006), 1.7, mirror=True, name='back plate', crease=25)
for k, (f, l, r) in enumerate(((-.0405, .90, .0122), (-.0140, 1.0, .0134), (.0130, 1.04, .0138), (.0395, .97, .0132))):
    q = [at(.078, .010, f), at(.106 + .008 * l, .006, f), at(.120 + .007 * l, -.024, f), at(.098, -.050, f), at(.070, -.046, f)]
    pts = [(q[0], r, r), (mix(q[0], q[1], .8), r * 1.10, r * 1.08), (q[1], r * 1.02, r), (mix(q[1], q[2], .55), r * .92, r * .92), (q[2], r * 1.04, r), (mix(q[2], q[3], .55), r * .9, r * .88), (q[3], r * .92, r * .9), (q[4], r * .62, r * .6)]
    m.add(tube(pts, 6, side=fw, power=2.6, turn=np.pi / 6), one(HAND_L), leather(rgb(40, 30, 28), rims=(.42, .66)), 2.0, mirror=True, name='finger', key='finger', crease=35)
q = [at(.020, -.008, .040), at(.052, -.022, .064), at(.082, -.044, .058), at(.100, -.062, .030)]
m.add(tube([(q[0], .0170, .0170), (q[1], .0165, .0160), (q[2], .0145, .0140), (q[3], .0100, .0095)], 6, side=fw, power=2.4), one(HAND_L), leather(rgb(40, 30, 28), rims=(.5,)), 1.9, mirror=True, name='thumb', crease=35)

# --- sword, held in the right hand
R = V(-1, 1, 1); G = GRIP * R; fwR = fw * R; axR = ax * R; upR = up_ * R
def blade_(c):
    P, v, x = c['P'], c['v'], c['u']; s = fbm(P * V(20, 20, 6) + 3, 91); L = .62 + .50 * s; col = np.broadcast_to(rgb(84, 86, 94), P.shape) * 1.0
    e = np.abs((x * 2) % 1 - .5) * 2  # 1 at the ridge, 0 at the edge ... twice round
    L = L * mix(.70, 1.25, step(.45, .55, (x * 4) % 2 / 2)) ; edge = step(.80, .90, np.abs(((x + .25) * 2) % 1 - .5) * 2)
    L = mix(L, 1.55, edge * .8); full = step(.16, .10, 1 - e) * step(.70, .60, v); L = L * mix(1, .45, full)
    nick = step(.60, .68, fbm(P * V(60, 60, 60), 93)); return col, L * mix(1, .5, nick), np.where((edge > .75) & (fbm(P * 34, 95) > .60), -1.0, .95), np.broadcast_to(rgb(236, 244, 255), P.shape) * 1.0
sw = lambda z, w, t: (G + fwR * z, w, t, fwR)
m.add(tube([sw(.090, .034, .0120), sw(.16, .040, .0125), sw(.55, .037, .0110), sw(.86, .034, .0095), sw(.93, .022, .0070), sw(1.0, .003, .0020)], 8, side=axR, power=1.15, cap=True), one(HAND_R), blade_, 1.0, name='blade', crease=12)
m.add(tube([(G + fwR * .078 + axR * a, w, w * .8, axR) for a, w in ((-.128, .012), (-.118, .021), (-.085, .015), (-.030, .017), (0, .026), (.030, .017), (.085, .015), (.118, .021), (.128, .012))], 6, side=fwR), one(HAND_R), gold(), 1.5, name='guard', crease=30)
m.add(tube([sw(-.105, .014, .014), sw(-.06, .0165, .0165), sw(.02, .0170, .0170), sw(.072, .0150, .0150)], 6, side=axR), one(HAND_R), leather(rgb(60, 30, 28), rims=(.2, .35, .5, .65, .8)), 1.2, name='grip')
m.add(tube([sw(-.155, .010, .010), sw(-.148, .026, .022), sw(-.128, .032, .026), sw(-.108, .024, .020), sw(-.100, .014, .014)], 8, side=axR), one(HAND_R), gold(), 1.5, name='pommel', crease=25)

# --- neck and head
hy = 1.545; hz = -.005   # the chin
SKIN = rgb(170, 124, 100)
def face(c):
    P = c['P']; x = P[..., 0]; ax_ = np.abs(x); y = P[..., 1] - hy; z = P[..., 2] - hz; f = step(.0, .05, z)
    s = fbm(P * 30, 101); col = np.broadcast_to(SKIN, P.shape) * 1.0; L = .84 + .34 * (s - .5)
    def put(k, c2, a=1.0):
        nonlocal col; col = mix(col, np.broadcast_to(c2, P.shape), np.clip(k * a, 0, 1)[..., None])
    put(bands(np.hypot((ax_ - .058) / .040, (y - .098) / .026), 0, 1) * f, rgb(196, 92, 68), .75)        # cheeks
    put(step(.150, .185, y) * 1.0, rgb(206, 150, 112), .5)
    put(step(.085, .060, y + .3 * (ax_ - .04)), rgb(120, 92, 78), .55)                                           # a shaved shadow
    # Hollows: beside the nose, under the cheekbone, round the eyes, the temples.
    L = L * (1 - .40 * bands(np.hypot((ax_ - .036) / .036, (y - .132) / .022), 0, 1) ** .7 * f)
    L = L * (1 - .34 * bands(y + .55 * ax_, .106, .016) * step(.045, .065, ax_) * f); L = L + .26 * bands(y + .35 * ax_, .134, .013) * step(.040, .055, ax_) * f
    L = L * (1 - .30 * step(.070, .088, ax_) * step(.12, .16, y) * f)
    for k, yy in enumerate((.176, .189)): L = L * (1 - .30 * bands(y - .004 * np.cos(x * 70), yy, .0030) * step(.050, .030, ax_) * f)   # lines in the forehead
    L = L * (1 - .40 * bands(ax_, .0075 + .1 * (y - .160), .0028) * bands(y, .162, .012) * f)
    # Eyes: a dark rim, the white, the iris, a spark; heavy lids.
    ex, ey = (ax_ - .0350) / .0190, (y - .1290) / .0098; lid = ey + .16 * ex; r = np.hypot(ex, ey * (1 + .25 * ex * ex)); eye = step(1.0, .92, r) * f
    put(step(1.45, 1.0, r) * f, rgb(74, 34, 28), .95); L = mix(L, .72, step(1.45, 1.0, r) * f)
    put(eye, rgb(224, 214, 200)); L = mix(L, .92 - .30 * ey, eye)
    ir = np.hypot((ax_ - .0338) / .0084, (y - .1290) / .0084); i_ = step(1.0, .86, ir) * eye; put(i_, rgb(58, 118, 168)); L = mix(L, 1.0 - .45 * (y - .1290) / .0084, i_)
    put(step(1.0, .8, ir) * step(.72, .86, ir) * eye, rgb(20, 34, 54)); put(step(.48, .36, ir) * eye, rgb(8, 8, 12))
    sp = np.hypot(x - np.sign(x) * .0338 - .0026, y - .1322); k = step(.0024, .0014, sp) * eye; put(k, rgb(255, 255, 255)); L = mix(L, 1.3, k)
    top = bands(ey - .1 * ex, .92, .34) * step(1.25, 1.05, np.abs(ex)) * f; put(top, rgb(28, 16, 16)); L = mix(L, .6, top)
    # Brows.
    by = y - .1500 - .16 * (ax_ - .012) + 7.5 * np.maximum(ax_ - .044, 0) ** 2 * 6; bw = .0078 * step(.074, .050, ax_) * step(.006, .013, ax_); k = step(bw, bw * .55, np.abs(by) + .0030 * noise(P * V(420, 120, 200), 7)) * f * (bw > 0)
    put(k, rgb(86, 68, 56)); L = mix(L, .75 + .6 * noise(P * V(300, 80, 200), 9), k)
    # A scar over the left eye, for he has been in fights.
    sc = np.abs(x - (.050 - .22 * (y - .13))) ; k = step(.0032, .0012, sc) * step(.092, .100, y) * step(.180, .170, y) * f * (1 - eye); put(k, rgb(226, 158, 136), .9); L = mix(L, 1.05, k * .7)
    # The mouth, half in the beard.
    k = step(.0058, .0040, np.abs(y - .0600)) * step(.030, .024, ax_) * f; put(k, rgb(140, 62, 52)); L = L * (1 - .7 * step(.0018, .0008, np.abs(y - .0608)) * step(.031, .026, ax_) * f)
    return col, L, np.full(L.shape, .10), np.broadcast_to(rgb(240, 186, 148), P.shape) * 1.0
ang = np.radians([180, 145, 112, 86, 66, 47, 30, 14, 0, -14, -30, -47, -66, -86, -112, -145, -180])
#        y     back  side  cheek  front at: 47    30    14     0
prof = [(-.055, .062, .058, .058, .046, .040, .036, .034), (-.020, .066, .062, .064, .060, .058, .056, .056), (.000, .070, .070, .078, .086, .092, .094, .095), (.030, .078, .080, .088, .096, .101, .105, .106), (.060, .086, .086, .092, .098, .103, .108, .110),
        (.090, .096, .089, .096, .102, .104, .108, .110), (.112, .102, .090, .098, .1055, .102, .104, .109), (.130, .106, .091, .096, .098, .0935, .1000, .110), (.148, .108, .092, .097, .1035, .1060, .1100, .113), (.175, .108, .092, .096, .102, .107, .110, .111), (.215, .100, .086, .090, .093, .096, .098, .099), (.250, .070, .064, .064, .066, .068, .069, .070), (.264, .020, .02, .02, .02, .02, .02, .02)]
g = []
for y, back, side, ch, f47, f30, f14, f0 in prof:
    r = np.array([back, back * .98, side * 1.03, side, ch, f47, f30, f14, f0]); r = np.r_[r, r[-2::-1]]
    g.append(np.c_[np.sin(ang) * r * .98, np.full(17, hy + y), hz + np.cos(ang) * r])
g[-1] = g[-1] * .0 + V(0, hy + .266, hz)
m.add(np.array(g), between(CHEST, HEAD, hy - .06, hy - .01), face, 3.4, name='head', crease=55, edge=.0)
# Nose: a wedge with wings.
def nose(c):
    P = c['P']; s = fbm(P * 40, 103); y = P[..., 1] - hy; col = mix(np.broadcast_to(SKIN, P.shape), np.broadcast_to(rgb(204, 96, 72), P.shape), step(.125, .088, y)[..., None] * .7)
    L = .94 + .3 * (s - .5) + .22 * step(.006, .002, np.abs(P[..., 0])); L = L * (1 - .75 * step(.084, .080, y) * step(.004, .007, np.abs(P[..., 0])))
    return col, L, np.full(L.shape, .16), np.broadcast_to(rgb(250, 204, 168), P.shape) * 1.0
nr = lambda y, z, w, dp: (V(0, hy + y, hz + z), w, dp, unit(V(0, 1, -.30)))
m.add(tube([nr(.160, .1060, .0090, .0070), nr(.140, .1140, .0095, .0125), nr(.115, .1240, .0125, .0170), nr(.098, .1290, .0185, .0195), nr(.086, .1240, .0190, .0170), nr(.080, .1160, .0130, .0110)], 8, power=1.7), one(HEAD), nose, 3.0, name='nose', crease=40, edge=.5)
for_ear = lambda c: (np.broadcast_to(SKIN * .92, c['P'].shape) * 1.0, .85 - .4 * bands(c['v'], .5, .2), np.full(c['v'].shape, .1), np.broadcast_to(SKIN * 1.2, c['P'].shape) * 1.0)
# Hair and beard: locks, each a wedge that bends.
HAIR = hair(rgb(92, 74, 62), rgb(168, 160, 152)); BEARD = hair(rgb(104, 82, 66), rgb(196, 188, 178), 110)
def lock(pts, w, t, name, paint, side=X, bone=HEAD, mirror=False, n=6, dens=1.7, low=None):
    pts = [np.asarray(p, float) for p in pts]; k = np.linspace(0, 1, len(pts)); wd = np.interp(k, (0, .35, .75, 1), (.72, 1, .72, .06))
    bones = one(bone) if low is None else between(HEAD, CHEST, low + .08, low - .06)
    m.add(tube([(p, w * a, t * a) for p, a in zip(pts, wd)], n, side=side, power=1.5), bones, paint, dens, mirror=mirror, name=name, crease=48, edge=.5)
H = lambda x, y, z: V(x, hy + y, hz + z)
m.add(np.array([ring(H(0, y, -.012), Y, a, b, 14) for y, a, b in ((.278, .004, .004), (.272, .050, .056), (.245, .086, .094), (.200, .1015, .110), (.165, .100, .108), (.130, .085, .090))]) * 1.0, one(HEAD), HAIR, 1.6, name='scalp', crease=60, edge=0)
for k, a in enumerate(np.radians([180, 154, 129, 106, 86])):
    s_, c_ = np.sin(a), np.cos(a); ln = (1.0, .98, .95, .9, .66)[k]
    base = H(s_ * .092, .190, c_ * .098 - .012); out = V(s_, 0, c_)
    pts = [base, base + out * .022 + V(0, -.06, 0), base + out * .034 + V(0, -.14 * ln, 0), base + out * .050 + V(s_ * .012, -.205 * ln, 0), base + out * .062 + V(s_ * .015, -.265 * ln, -.004)]
    lock(pts, .034, .017, 'hair', HAIR, side=np.cross(Y, out), mirror=0 < k, low=hy + .02)
def beard(x, z0, y0, ln, w, t=.020, curl=.02, bend=0, mirror=False):
    pts = [H(x * .82, y0 + .02, z0 - .024), H(x, y0 - .010, z0), H(x * 1.02 + bend * .3, y0 - ln * .45, z0 + curl * .8), H(x * .92 + bend * .7, y0 - ln * .8, z0 + curl), H(x * .72 + bend, y0 - ln, z0 + curl * .5)]
    lock(pts, w, t, 'beard', BEARD, mirror=mirror, dens=2.3)
beard(.074, .036, .078, .100, .024, .022, .012, mirror=True); beard(.058, .070, .052, .118, .025, .022, .020, mirror=True); beard(.031, .092, .040, .140, .024, .021, .022, mirror=True); beard(0, .102, .034, .172, .026, .022, .024)
m.add(tube([(H(.002, .080, .112), .0060, .0060), (H(.020, .0755, .114), .0110, .0100), (H(.042, .062, .103), .0105, .0095), (H(.058, .040, .092), .0070, .0070), (H(.063, .022, .090), .001, .001)], 6, side=Y, power=1.6), one(HEAD), BEARD, 2.4, mirror=True, name='moustache', crease=50, edge=.5)

# --- crown: a band of black iron, eight long nails and eight short ones, stones
n = 16; a = np.linspace(0, 2 * np.pi, n * 2 + 1); g = []
cy = hy + .178; tilt = lambda q: np.c_[q[:, 0], q[:, 1] + (q[:, 2] - hz) * -.10, q[:, 2]]
def hoop(y, r, wave=None):
    q = np.c_[np.sin(a) * r * .97, np.full(len(a), cy + y), hz - .006 - np.cos(a) * r * 1.03]
    if wave is not None: q[:, 1] += wave
    return tilt(q)
long_ = (.150, .105, .165, .090, .135, .115, .160, .095); pt = np.array([(.034, .004, long_[i // 4 % 8], .004)[i % 4] for i in range(n * 2)]); pt = np.r_[pt, pt[0]]
fl = np.array([.016 * (i % 4 == 2) * (1.6 if i % 8 == 2 else 1) for i in range(n * 2 + 1)])
def crown(c):
    col, L, g_, s = steel(base=rgb(66, 62, 60))(c); v, u = c['v'], c['u']; d = c['t']; P = c['P']
    y = P[..., 1] + (P[..., 2] - hz) * .10 - cy; k = bands(y, .006, .0045) + bands(y, .030, .0045); L = L * (1 - .45 * bands(y, .018, .013)) + .5 * k; col = mix(col, GOLD, step(0, .5, k)[..., None] * .7); return col, L, g_, s
g = [hoop(0, .108), hoop(-.002, .1155), hoop(.006, .1175), hoop(.034, .1185), hoop(.036, .121 + fl * 1.0, pt), hoop(.036, .115 + fl, pt), hoop(.030, .1105), hoop(0, .108)]
m.add(np.array(g), one(HEAD), crown, 2.2, name='crown', crease=30)
def stone(col):
    def paint(c):
        P = c['P']; L = .75 + .9 * bands(c['v'], .55, .25) * noise(P * 90, 5) ; return np.broadcast_to(col, P.shape) * 1.0, L, np.full(L.shape, 1.0), np.broadcast_to(rgb(255, 210, 210), P.shape) * 1.0
    return paint
for k in range(8):
    b = k / 8 * 2 * np.pi; o = V(np.sin(b), 0, np.cos(b)); c0 = V(o[0] * .1175 * .97, cy + .018, hz - .006 + o[2] * .1175 * 1.03); c0[1] -= (c0[2] - hz) * .10; big = 1.25 if k % 2 == 0 else .85
    m.add(tube([(c0 - o * .003, .0125 * big, .0125 * big, o), (c0 + o * .005, .0110 * big, .0110 * big, o), (c0 + o * .0095, .0050 * big, .0050 * big, o)], 6), one(HEAD), stone(rgb(196, 22, 34) if k % 2 == 0 else rgb(40, 84, 176)), 2.6, name='stone', key='stone%d' % (k % 2), crease=10)

# --- mantle of fur
ROOT, TIP = rgb(20, 19, 24), rgb(104, 106, 122)
m.add(np.array([ring(V(0, y, z), Y, rx, rz, 18, power=2.2) for y, rx, rz, z in ((1.530, .078, .080, -.020), (1.560, .108, .110, -.020), (1.555, .160, .148, -.020), (1.515, .215, .180, -.012), (1.455, .238, .198, -.004), (1.425, .215, .180, -.004), (1.43, .15, .12, 0))]), one(CHEST), pelt(ROOT, rgb(60, 60, 70)), 1.0, name='mantle', crease=60, edge=0)
def tufts(n, y, rx, rz, ln, wd, down, seed, z=-.012):
    """A row of locks round the shoulders, from a black wolf."""
    r = np.random.default_rng(seed)
    for k in range(n):
        b = (k + .5 * (seed % 2) + .3 * (r.random() - .5)) / n * 2 * np.pi; o = unit(V(np.sin(b) * rz, 0, np.cos(b) * rx)); p = V(np.sin(b) * rx, y, z + np.cos(b) * rz); l = ln * (.85 + .4 * r.random()) * (.70 if abs((b + np.pi) % (2 * np.pi) - np.pi) < .5 else 1)
        # In front the beard has the place.
        if abs((b + np.pi) % (2 * np.pi) - np.pi) < (0, 0, .30, .62, .95)[seed]: continue
        d = unit(o * (1 - .45 * down) + V(.35 * (r.random() - .5), -down * .9, 0)); s_ = unit(np.cross(d, Y)); u = np.cross(s_, d); u = u if u[1] > 0 else -u; g = []; q = int(r.integers(5)); tw = .6 * (r.random() - .5)
        for t in (0, .25, .5, .78, 1):
            c0 = p - d * .02 + d * l * t + u * l * .16 * np.sin(np.pi * t) - Y * .30 * l * t * t; w_ = unit(s_ + u * tw * t); g.append([c0 + w_ * wd * x * (1 + .15 * t) + u * wd * .40 * (1 - abs(x) * 1.3) for x in (-1, 0, 1)])
        m.add(np.array(g), one(CHEST), lock_paint(q, ROOT, TIP), 1.0, round_=False, name='lock', key='lock%d' % q, crease=80, edge=0, soft=1.0)
tufts(30, 1.440, .225, .186, .150, .044, .85, 1); tufts(28, 1.475, .212, .176, .150, .043, .72, 2); tufts(26, 1.510, .188, .160, .145, .042, .55, 3); tufts(20, 1.545, .145, .135, .120, .038, .30, 4)
# A clasp and its chain on the breast.
m.add(tube([(V(0, 1.400, .200), .034, .034, Z), (V(0, 1.400, .222), .036, .036, Z), (V(0, 1.400, .234), .024, .024, Z), (V(0, 1.400, .228), .016, .016, Z)], 8), one(CHEST), gold(), 1.6, name='clasp', crease=22)
m.add(tube([(V(0, 1.400, .226), .017, .017, Z), (V(0, 1.400, .240), .013, .013, Z), (V(0, 1.400, .246), .005, .005, Z)], 6), one(CHEST), stone(rgb(196, 22, 34)), 2.4, name='clasp stone', crease=10)

# --- cape: long folds, a torn edge. It hangs straight here; the shader lays it down (scene/shader/figure.blood, CLOTH).
rows, cols = 13, 21; TOP = 1.47; g = np.zeros((rows, cols, 3)); r = np.random.default_rng(5); rag_ = r.random(cols) * .22
for i in range(rows):
    t = i / (rows - 1)
    for j in range(cols):
        s = j / (cols - 1) * 2 - 1; w = mix(.235, .440, t ** .8); fold = np.cos(s * 4.5 * np.pi) * mix(.004, .050, t)
        g[i, j] = V(s * w, mix(TOP, -.06, t) + (rag_[j] if i == rows - 1 else 0), -.170 - .07 * t + .16 * s * s * (1 - .45 * t) - fold)
def cape_bones(i, j, p): return (CHEST, CLOTH, float(max(TOP - p[1], 0) / LONG), j)
def cape(c):
    col, L, g_, s = tattered(cloth(RED * .80, folds=0, worn=1.1), .66, 237, 11, .33)(c); f = np.cos((c['u'] * 2 - 1) * 3.5 * np.pi); t = c['v']
    L = L * mix(1, mix(.42, 1.26, step(-.9, .9, f)), step(.0, .35, t)) + .16 * np.clip(f, 0, 1) ** 8 * step(.05, .4, t); return col, L, g_, s
m.add(g, cape_bones, cape, .80, round_=False, name='cape', crease=60, edge=.5); m.add(g + V(0, 0, .014), cape_bones, tattered(cloth(rgb(46, 24, 27), folds=0, worn=.8), .66, 237, 11, .33), .35, round_=False, flip=True, name='cape in', crease=60, edge=.3)

def light(P, N):
    # From above and a little from the front, and less toward the ground, so that the eye goes to the face.
    return (.70 + .34 * N[..., 1] + .13 * N[..., 2]) * mix(.76, 1.22, step(.0, 1.65, P[..., 1])) * 1.12
LEAN_LEGS, LEAN_ARMS = {'thigh', 'greave', 'knee', 'knee spike'}, {'upper arm', 'bracer', 'bracer spike', 'elbow', 'elbow spike', 'shoulder', 'sleeve'}
def lean(m):
    """Slimmer: less round the trunk and the limbs, small shoulder plates that lie close, the arms nearer the body. Done to
    what is painted already, so that the paint, which knows its place in space, stays where it was."""
    P = m.V[:, :3]; side = np.where(P[:, 0] < 0, -1.0, 1.0); L = P.copy(); L[:, 0] *= side; arms = np.isin(np.round(m.V[:, 8:10]), (ARM_L, FORE_L, HAND_L, ARM_R, FORE_R, HAND_R)); y = L[:, 1]
    def round_(q, a, b, k):
        ax_ = unit(b - a); c = a + ((L[q] - a) @ ax_)[:, None] * ax_; L[q] = c + (L[q] - c) * k
    for k, p in enumerate(m.parts):
        q = m.vown == k; n = p.name
        if not q.any(): continue
        if n in LEAN_LEGS:
            for up, a, b in ((True, hip, knee), (False, knee, ankle)): round_(q & ((y > knee[1]) == up), a, b, .80 if up else .84)
        elif n.startswith('boot'): L[q] = V(.121, 0, 0) + (L[q] - V(.121, 0, 0)) * V(.80, .94, .94)
        elif n in LEAN_ARMS:
            for up, a, b in ((True, sh, elbow), (False, elbow, wrist)): round_(q & ((y > elbow[1]) == up), a, b, .78 if up else .82)
        elif n.startswith('pauldron'): c = sh + V(-.030, -.015, 0); L[q] = c + (L[q] - c) * V(.70, .74, .76)
        elif not arms[q].all():
            # The trunk and what hangs from it: a waist, and a chest over it; the head keeps its size.
            w = np.interp(y[q], (.40, .95, 1.08, 1.34, 1.46, 1.56, 1.60), (.88, .84, .78, .87, .88, .97, 1.0)); L[q, 0] *= w; L[q, 2] *= np.interp(y[q], (.40, .95, 1.34, 1.56, 1.60), (.88, .86, .88, .97, 1.0))
    # The arms come in with the shoulders, and all that the hands hold.
    much = np.where(arms[:, 1], np.where(arms[:, 0], 1.0, m.V[:, 10]), np.where(arms[:, 0], 1 - m.V[:, 10], 0)); much[np.isin(m.vown, [k for k, p in enumerate(m.parts) if p.name.startswith('pauldron')])] = 1
    own = np.where(np.isin(np.round(m.V[:, 8]), (ARM_R, FORE_R, HAND_R)) | np.isin(np.round(m.V[:, 9]), (ARM_R, FORE_R, HAND_R)), -1.0, 1.0)
    L[:, 0] *= side; m.V[:, :3] = L - V(.034, 0, 0) * (own * much)[:, None]
if __name__ == "__main__":
    m.pack(float(sys.argv[2]) if len(sys.argv) > 2 else 1000); m.build(); m.bake({'of': light}); lean(m); m.save(sys.argv[1])
    for n_, v_ in dict(hip=hip, knee=knee, ankle=ankle, sh=sh, elbow=elbow, wrist=wrist, grip=GRIP, fw=fw, ax=ax, up=up_).items(): print(n_, np.round(v_, 4).tolist())
