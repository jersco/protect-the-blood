"""The sorcerers of the towns: robes, cowls, staffs and what burns on them, for the same bones as the rest of `folk.py`.

    python3 mages.py PICTURE     shows the four of them

There is one shape for all four, as with everybody else, and a person's record says which of the pieces they have on."""
import sys

import numpy as np

from folk import (ALWAYS, CHEST, CLOAK, CLOTH, FLESH, FUR, HAND, HEAD, HIDE, HIP, HIPS, LARM, LEATHER, LFORE, MAIN, METAL,
                  ONE, OTHER, RARM, RAW, RFORE, SKIRT, STEEL, TOOL, TOWN, WOOD, WRAPPED, Folk, bends, blouse, body, over,
                  trunk)
from iron import lame, spike
from life import V, rgb, step

# A dye and stuffs that only they have: the colour of their craft, what shines by itself, cloth that smoulders at its hem,
# and iron with runes in it.
CRAFT = 11
LIGHT, SMOULDER, RUNED = 10, 12, 13

(ROBE, SLEEVES, COWL, DARK, TATTERS, STAFF, BOWL, LANTERN, RING, SKULL, STOLE, HORNS, PLATES, ANTLERS, SUN, POWER, BOOK, BONES, BURNT, MANTLE) = range(20)
BONE, GILT, GNARLED, IRON = rgb(206, 194, 164), rgb(196, 152, 74), rgb(70, 52, 40), rgb(74, 74, 82)


def torn(k, seed, deep):
    """How far each of `k` places round a hem is torn off."""
    r = np.random.default_rng(seed)
    x = np.arange(k)
    saw = np.abs((x * .5) % 1 - .5) * 2
    return deep * (.25 + .75 * r.random(k)) * (.35 + .65 * saw)


def robe(f):
    f.tube(blouse(.474, .826, .018), 20, ROBE, HIPS, MAIN, CLOTH, bend=bends, shut=(False, False), folds='coat', deep=1.1, shade=24)
    n, m = (32, 8) if f.near else (12, 4)
    a = np.linspace(0, 2 * np.pi, n + 1)
    tear = torn(n + 1, 3, .110)
    tear[-1] = tear[0]
    g, flow, tone = np.zeros((m, n + 1, 3)), np.zeros((m, n + 1)), np.ones((m, n + 1))
    for i, s in enumerate(np.linspace(0, 1, m)):
        fold = 1 + ((.11 * s ** .8 * np.cos(a * 7 + .6 * np.sin(a * 2)) + .04 * s * np.cos(a * 13)) if f.near else 0)
        y = HIP[1] + .010 + (.022 + tear - HIP[1] - .010) * s
        g[i] = np.stack([np.cos(a) * (.086 + .080 * s ** .9) * fold - .006 * s, y, np.sin(a) * (.106 + .070 * s ** .9) * fold], 1)
        flow[i] = s
        tone[i] = (1 - .20 * s ** .6 * (1 - np.cos(a * 7 + .6 * np.sin(a * 2)))) * (1 - .4 * s ** 5)
    f.sheet(g, ROBE, SKIRT, MAIN, CLOTH, tone, flow=flow, toward=(0, .3, 0))
    # Ribs that are not theirs, bound over the breast, and an iron spike on each shoulder.
    for z in (1, -1):
        for i, y in enumerate((.765, .728, .691, .654)):
            a = np.linspace(.12, 1.25, 5)
            q, p = .124 - .005 * abs(i - 1), .144 - .008 * abs(i - 1)
            f.tube([(np.cos(x) * q + .012, y + .020 * np.sin(x * 2) - .012 * k, z * np.sin(x) * p, .0075 - .001 * k, .0075 - .001 * k) for k, x in enumerate(a)], 5, ROBE, HIPS, RAW, FLESH, BONE * .62, dense=1, bend=bends)
        lame(f, z, ROBE, RARM if z > 0 else LARM, .842, .822, .020, .098, .040, 1.6, lift=.030, jag=.020, tone=.55, seed=5 + int(z))
        spike(f, (0, .836, z * .136), (-.016, .920, z * .178), .014, ROBE, RARM if z > 0 else LARM)
    # A broad belt with a buckle, and the ends of it.
    f.tube([(x, y, z, p, q) for x, y, z, p, q in trunk(.532, .586, .036)], 14, ROBE, HIPS, HIDE, LEATHER, dense=1, shut=(False, False), bend=bends)
    f.orb((.098, .560, 0), (.008, .022, .020), ROBE, HIPS, RAW, METAL, sides=8, rows=5, tone=GILT)


def wide_sleeves(f):
    """Narrow at the shoulder, and a hand's breadth of cloth hangs from the wrist."""
    for z, arm, fore in ((1, RARM, RFORE), (-1, LARM, LFORE)):
        turn = lambda p: (fore, step(.652, .602, p[:, 1]))
        f.tube([(0, .808, z * .086, .030, .026), (0, .786, z * .110, .044, .038), (0, .705, z * .109, .042, .038), (-.002, .640, z * .107, .042, .038), (-.008, .590, z * .106, .050, .041), (-.020, .530, z * .106, .066, .045), (-.030, .486, z * .106, .078, .049)],
               12, SLEEVES, arm, MAIN, CLOTH, shut=(False, False), bend=turn, thin=True, folds='sleeve', shade=20, tone=lambda p, s: 1 - .22 * s)
        f.tube([(-.029, .498, z * .106, .078, .049), (-.031, .480, z * .106, .080, .051)], 11, SLEEVES, fore, OTHER, CLOTH, shut=(False, False), dense=1, thin=True)


def cowl(f):
    """Deep enough that nobody sees who is in it."""
    tip = lambda d: 1.00 * step(.45, 1, d[:, 1] * .62 - d[:, 0] * .78)
    f.orb((-.002, .942, 0), (.066, .080, .0585), COWL, HEAD, OTHER, CLOTH, sides=18, rows=14, shape=lambda d: over(WRAPPED, .42 + tip(d) + .22 * step(.2, .55, d[:, 0]))(d))
    # The hem of it, rolled, round the opening.
    a = np.linspace(-2.35, 2.35, 15 if f.near else 7)
    f.tube([(.078 + .012 * np.cos(x), .944 + .092 * np.cos(x), .066 * np.sin(x), .010, .009) for x in a], 6, COWL, HEAD, OTHER, CLOTH, .82, dense=1)
    f.tube([(.006, .888, 0, .062, .062), (.000, .856, 0, .072, .092), (-.004, .812, 0, .098, .148), (-.006, .760, 0, .114, .174), (-.006, .700, 0, .122, .184)], 20, COWL, CHEST, OTHER, CLOTH, shut=(False, False), thin=True,
           torn=.034, tone=lambda p, s: 1 - .24 * s * (np.cos(np.arctan2(p[:, 2], p[:, 0]) * 8) < -.2) - .25 * s ** 4, wave=lambda a, s: 1 + .07 * s * np.cos(a * 8), bend=lambda p: (HEAD, step(.85, .89, p[:, 1])))


def dark(f):
    """What looks out of the cowl: nothing, and two eyes."""
    f.orb((.020, .934, 0), (.071, .076, .054), DARK, HEAD, RAW, CLOTH, sides=12, rows=9, tone=rgb(7, 6, 8))
    for z in (1, -1):
        f.orb((.0865, .945, z * .0215), (.009, .0068, .0130), DARK, HEAD, CRAFT, LIGHT, sides=7, rows=5, up=(0, 1, z * .35))


def tatters(f, piece, dye, stuff, low, wide, deep, seed):
    """A cloak that has been through more than its bearer."""
    m, n = (10, 25) if f.near else (8, 13)
    tear = torn(n, seed, deep)
    g, flow, tone = np.zeros((m, n, 3)), np.zeros((m, n)), np.ones((m, n))
    for i, s in enumerate(np.linspace(0, 1, m)):
        for j in range(n):
            a = np.pi + (j / (n - 1) * 2 - 1) * (1.95 - .45 * s)
            r = np.interp(s, [0, .12, .3, 1], [.060, .136, .162, wide])
            fold = 1 + .085 * s * np.cos(a * 9)
            y = np.interp(s, [0, .12, .3, 1], [.846, .812, .700, low + tear[j]])
            g[i, j] = (np.cos(a) * r * (.64 + .30 * s) * fold - .006 - .050 * s, y, np.sin(a) * r * 1.04 * fold)
            flow[i, j] = s * 1.15
            tone[i, j] = 1 - .28 * s * (np.cos(a * 9) < 0)
    f.sheet(g, piece, CLOAK, dye, stuff, tone, flow=flow, toward=(.02, .6, 0))


def stole(f):
    """Their town's colour, down the front to the knees and over the shoulders."""
    m = 8 if f.near else 4
    for z in (1, -1):
        g = V([[(.104 + .090 * max(s - .42, 0) + .012 * np.sin(np.clip(s / .4, 0, 1) * np.pi), .806 - .566 * s, z * (.034 + .020 * s) + w * .024) for w in (-1, 1)] for s in np.linspace(0, 1, m)])
        up = g[:, 0, 1] > .53
        f.sheet(g, STOLE, SKIRT, TOWN, CLOTH, flow=np.repeat(np.linspace(0, 1, m)[:, None], 2, 1), bone2=CHEST, w=np.repeat(up[:, None], 2, 1) * 1.0, toward=(-1, .5, 0))
        f.orb((.160, .236, z * .054), (.006, .010, .022), STOLE, SKIRT, RAW, METAL, sides=6, rows=4, tone=GILT)
    f.tube([(.004, .800, 0, .096, .142), (.002, .824, 0, .086, .112), (.004, .848, 0, .066, .076)], 14, STOLE, CHEST, TOWN, CLOTH, .9, shut=(False, False), dense=1)


def skull(f, at, r, piece, bone, look=(1.0, 0, 0), jaw=True):
    """A death's head of the size `r` that looks along x."""
    x, y, z = at
    f.orb((x - .1 * r, y + .15 * r, z), (r * .95, r * .85, r * .78), piece, bone, RAW, FLESH, sides=11, rows=9, tone=BONE, shape=lambda d: 1 - .22 * step(.1, -.8, d[:, 1]) * (d[:, 0] > 0))
    f.tube([(x + .30 * r, y - .20 * r, z, r * .50, r * .52), (x + .34 * r, y - .72 * r, z, r * .42, r * .42)], 8, piece, bone, RAW, FLESH, BONE * .88, dense=1)
    if jaw and f.near:
        f.tube([(x + .28 * r, y - .80 * r, z, r * .44, r * .40), (x + .34 * r, y - 1.05 * r, z, r * .34, r * .30)], 7, piece, bone, RAW, FLESH, BONE * .75, dense=1)
    for s in (1, -1):
        f.orb((x + .74 * r, y + .10 * r, z + s * .33 * r), (r * .16, r * .22, r * .22), piece, bone, CRAFT, LIGHT, sides=7, rows=5)


def horn(f, line, r, piece, bone, tone, stuff=FLESH):
    q = V(line, float)
    k = len(q)
    f.tube([(*p, r * (1 - i / k), r * (1 - i / k)) for i, p in enumerate(q)], 7, piece, bone, RAW, stuff, tone=lambda p, s: (1 - .25 * (np.sin(s * 40) > .3))[:, None] * tone)


def staffs(f):
    x, y, z = HAND
    at = lambda a, b=0.0, c=0.0: (x + b, y + a, z + c)
    r = np.random.default_rng(9)
    line = [at(-.44)] + [at(h, *(r.uniform(-.007, .007, 2))) for h in np.linspace(-.30, .60, 7)] + [at(.68)]
    f.tube([(*p, .0105 + .003 * (i % 2), .0105 + .003 * (i % 2)) for i, p in enumerate(line)], 7, STAFF, TOOL, RAW, WOOD, GNARLED)
    for h in (.10, -.10, .56):
        f.tube([(*at(h - .012), .015, .015), (*at(h + .012), .015, .015)], 8, STAFF, TOOL, RAW, METAL, IRON, dense=1, shut=(False, False))
    f.tube([(*at(-.45), .003, .003), (*at(-.41), .013, .013)], 6, STAFF, TOOL, RAW, METAL, IRON, dense=1)

    # A bowl of iron claws with a fire in it, over a ram's skull.
    skull(f, at(.665, .012), .040, BOWL, TOOL)
    for s in (1, -1):
        horn(f, [at(.690, -.010, s * .026), at(.725, -.030, s * .070), at(.700, -.050, s * .108), at(.650, -.030, s * .112), at(.630, .010, s * .096)], .017, BOWL, TOOL, rgb(82, 66, 54))
    for a in np.arange(5) * 2 * np.pi / 5 + .3:
        c, s = np.cos(a), np.sin(a)
        horn(f, [at(.700, c * .012, s * .012), at(.725, c * .050, s * .050), at(.775, c * .062, s * .062), at(.830, c * .040, s * .040)], .0085, BOWL, TOOL, IRON, METAL)
    f.orb(at(.775), (.044, .052, .044), BOWL, TOOL, CRAFT, LIGHT, sides=9, rows=7, flow=.6)
    f.tube([(*at(.795), .040, .040), (*at(.850, -.006), .026, .026), (*at(.905, -.014), .010, .010), (*at(.940, -.020), .001, .001)], 7, BOWL, TOOL, CRAFT, LIGHT, .85, flow=lambda p, s: .6 + s)

    # A crook, and a lantern hung in it.
    horn(f, [at(.66), at(.76, -.030), at(.86, -.020), at(.920, .040), at(.905, .110), at(.850, .135), at(.815, .115)], .0145, LANTERN, TOOL, rgb(150, 124, 84), WOOD)
    c = V(at(.735, .118))
    for h, k in ((.062, .022), (-.062, .026)):
        f.tube([(*(c + [0, h - .006, 0]), k, k), (*(c + [0, h + .006, 0]), k, k)], 8, LANTERN, TOOL, RAW, METAL, GILT, dense=1)
    f.tube([(*(c + [0, .066, 0]), .020, .020), (*(c + [0, .092, 0]), .004, .004)], 8, LANTERN, TOOL, RAW, METAL, GILT, dense=1)
    for a in np.arange(4) * np.pi / 2 + .4:
        o = V([np.cos(a) * .026, 0, np.sin(a) * .026])
        f.rod(c + o - [0, .060, 0], c + o + [0, .060, 0], .0032, LANTERN, TOOL, RAW, METAL, GILT, sides=4)
    f.orb(c, (.021, .046, .021), LANTERN, TOOL, CRAFT, LIGHT, sides=8, rows=7)

    # A ring of iron with a stone that hangs in the middle of it.
    k = 20 if f.near else 10
    f.tube([(*at(.790 + np.cos(a) * .098, 0, np.sin(a) * .098), .010, .013) for a in np.linspace(0, 2 * np.pi, k + 1)], 6, RING, TOOL, STEEL, RUNED, dense=1, shut=(False, False), front=(1.0, 0, 0))
    for a in np.arange(4) * np.pi / 2 + np.pi / 4:
        horn(f, [at(.790 + np.cos(a) * .096, 0, np.sin(a) * .096), at(.790 + np.cos(a) * .128, 0, np.sin(a) * .128), at(.790 + np.cos(a) * .150, 0, np.sin(a) * .150)], .012, RING, TOOL, IRON * 1.4, METAL)
    f.tube([(*at(.725), .001, .001), (*at(.775), .026, .026), (*at(.805), .028, .028), (*at(.860), .001, .001)], 5, RING, TOOL, CRAFT, LIGHT, dense=1)

    # Somebody's head with a stag's antlers, and the bones of their back under it.
    skull(f, at(.760, .010), .058, SKULL, TOOL)
    for i in range(6 if f.near else 3):
        f.orb(at(.690 - i * (.024 if f.near else .048), -.004), (.018, .009, .021), SKULL, TOOL, RAW, FLESH, sides=7, rows=5, tone=BONE * .8)
    for s in (1, -1):
        antler(f, V(at(.800, -.010, s * .030)), s, .78, SKULL, TOOL)
    for i, a in enumerate((-.7, .1, .9)):
        # Rags tied to it.
        q = V([[at(.650 - .13 * t, -.012 - .035 * t + .010 * np.sin(t * 5 + i), .022 * a + w * .010 + .05 * a * t) for w in (-1, 1)] for t in (0, .35, .7, 1)])
        f.sheet(q, SKULL, TOOL, TOWN if i == 1 else OTHER, CLOTH, toward=(1, .5, 0))


def antler(f, o, s, k, piece, bone):
    main = [(0, 0, 0), (-.030, .050, .050), (-.030, .110, .090), (.000, .170, .100), (.030, .215, .080)]
    horn(f, [o + V([x, y, z * s]) * k for x, y, z in main], .0125 * k, piece, bone, BONE * .62)
    for a, b in (((-.030, .050, .050), (.045, .085, .060)), ((-.030, .110, .090), (.030, .135, .130)), ((-.030, .110, .090), (-.075, .165, .120))):
        a, b = V([a[0], a[1], a[2] * s]) * k, V([b[0], b[1], b[2] * s]) * k
        horn(f, [o + a, o + (a + b) / 2 + V([0, -.008, 0]), o + b], .0085 * k, piece, bone, BONE * .62)


def signs(f):
    """What tells the four of them apart from far away."""
    # Fire: a ram's horns out of the cowl.
    for s in (1, -1):
        horn(f, [(.010, .990, s * .058), (-.020, 1.040, s * .108), (-.060, 1.050, s * .150), (-.085, 1.000, s * .172), (-.060, .945, s * .176), (-.015, .930, s * .164)], .026, HORNS, HEAD, rgb(58, 46, 42))
    # The shield: an iron collar, plates on the shoulders that stand up, a plate on the chest, all with runes.
    for z, arm in ((1, RARM), (-1, LARM)):
        for i in range(3):
            lame(f, z, PLATES, arm, .862 - .030 * i, .838 - .034 * i, .024, .132 - .014 * i, .036, 1.8, lift=.060 if i == 0 else .014, jag=.020, tone=.72, seed=61 + i, stuff=RUNED if i == 0 else METAL)
        horn(f, [(-.004, .842, z * .130), (-.012, .905, z * .168), (-.020, .985, z * .170), (-.012, 1.040, z * .140)], .020, PLATES, CHEST, IRON * 1.2, METAL)
    f.tube([(.004, .600, 0, .092, .106), (.013, .660, 0, .110, .124), (.019, .720, 0, .122, .142), (.008, .780, 0, .108, .136), (-.002, .814, 0, .086, .112)], 16, PLATES, HIPS, STEEL, RUNED, bend=bends, shut=(False, False), wave=lambda a, s: 1 + .12 * np.maximum(np.cos(a), 0) ** 6)
    f.tube([(-.004, .812, 0, .092, .116), (-.012, .862, 0, .096, .110), (-.028, .920, 0, .116, .124)], 14, PLATES, CHEST, STEEL, METAL, .9, dense=1, shut=(False, False), thin=True)
    # The dead: a stag's antlers, a collar of bones and heads at the belt.
    for s in (1, -1):
        antler(f, V([-.004, 1.005, s * .034]), s, 1.05, ANTLERS, HEAD)
    k = 11 if f.near else 6
    for a in np.linspace(-1.5, 1.5, k):
        horn(f, [(np.cos(a) * .100, .800, np.sin(a) * .146), (np.cos(a) * .126, .752, np.sin(a) * .176), (np.cos(a) * .126, .686 - .02 * np.cos(a * 5), np.sin(a) * .180)], .0085, BONES, CHEST, BONE * .85)
    for a in (.9, -.9, 2.4):
        skull(f, (np.cos(a) * .116, .500, np.sin(a) * .136), .031, BONES, HIPS, jaw=False)
    # The healer: a sun of gilt behind the head.
    k = 24 if f.near else 12
    a = np.linspace(0, 2 * np.pi, k + 1)
    f.tube([(-.082, .975 + np.cos(q) * .128, np.sin(q) * .128, .0045, .010) for q in a], 5, SUN, HEAD, RAW, METAL, GILT, dense=1, shut=(False, False), front=(1.0, 0, 0))
    for i, q in enumerate(np.arange(12) * np.pi / 6):
        far = .200 if i % 2 == 0 else .168
        f.tube([(-.082, .975 + np.cos(q) * .124, np.sin(q) * .124, .004, .013), (-.082, .975 + np.cos(q) * far, np.sin(q) * far, .001, .001)], 4, SUN, HEAD, RAW, METAL, GILT, dense=1, front=(1.0, 0, 0))
    # A book on a chain at the hip.
    b = V([[(.050 + u * .060, .470 + v * .040, -.146 - .010 * u) for u in (-.5, .5)] for v in (-1, 1)])
    f.sheet(b, BOOK, HIPS, HIDE, LEATHER, thick=.026, toward=(0, .47, 0))
    # A fur about the shoulders.
    f.tube([(.000, .850, 0, .078, .092), (-.004, .817, 0, .112, .158), (-.006, .775, 0, .122, .182), (-.006, .738, 0, .108, .172)], 15, MANTLE, CHEST, RAW, FUR, rgb(58, 52, 50), dense=1, shut=(False, False), wave=lambda a, s: 1 + .05 * np.sin(a * 11 + s * 9))
    # What gathers in the left hand when they cast: a kernel, and the air about it.
    x, y, z = HAND
    f.orb((x + .030, y - .030, -z), .024, POWER, LFORE, CRAFT, LIGHT, sides=9, rows=7)


def mage(f):
    body(f, gloved=True)
    robe(f)
    wide_sleeves(f)
    cowl(f)
    dark(f)
    tatters(f, TATTERS, OTHER, CLOTH, .040, .205, .210, 11)
    tatters(f, BURNT, OTHER, SMOULDER, .040, .215, .230, 23)
    stole(f)
    staffs(f)
    signs(f)


# The four: what they wear, and the colours that a picture shows them in.
FOUR = [('mender', [ROBE, SLEEVES, COWL, DARK, TATTERS, STAFF, LANTERN, STOLE, SUN, BOOK, POWER], rgb(206, 196, 172), rgb(168, 150, 118), rgb(255, 214, 128)),
        ('pyromancer', [ROBE, SLEEVES, COWL, DARK, BURNT, STAFF, BOWL, STOLE, HORNS, POWER], rgb(70, 30, 26), rgb(40, 30, 30), rgb(255, 104, 24)),
        ('warder', [ROBE, SLEEVES, COWL, DARK, TATTERS, STAFF, RING, STOLE, PLATES, POWER], rgb(56, 66, 88), rgb(38, 44, 60), rgb(104, 164, 255)),
        ('gravecaller', [ROBE, SLEEVES, COWL, DARK, TATTERS, STAFF, SKULL, STOLE, ANTLERS, BONES, MANTLE, POWER], rgb(44, 48, 42), rgb(28, 30, 28), rgb(112, 255, 120))]


def picture(path):
    from PIL import Image
    import solid
    from folk import HAIR, HOSE, SKIN
    tiles = []
    made = []
    for near in (True, False):
        f = Folk(near)
        mage(f)
        made.append(f.packed())
        print(near, len(made[-1][0]), len(made[-1][1]))
    for name, wears, main, other, craft in FOUR:
        dyes = {MAIN: main, OTHER: other, CRAFT: craft, HAIR: rgb(90, 58, 36), SKIN: rgb(206, 156, 122), HOSE: rgb(60, 52, 46), HIDE: rgb(74, 50, 34), STEEL: rgb(110, 114, 124), TOWN: rgb(140, 40, 44)}
        for level, angles in ((0, (.5, 2.6)), (1, (.5,))):
            out, t = made[level]
            on = np.isin(out['b'][:, 3], wears + [ALWAYS])
            on[:4] = False
            t = t.astype(int)
            t = t[on[t].all(1)]
            p, n, c = out['p'][:, :3] / ONE, out['n'][:, :3] / 127.0, out['c'][:, :3] / 127.5
            c = c * V([dyes.get(d, V([1.0, 1, 1])) for d in out['d'][:, 0]])
            for a in angles:
                d = V([np.cos(a) * .92, .38, np.sin(a) * .92])
                _, who, _ = solid.seen(p, t, d, 480)
                sun = V([d[0] * .8 - d[2] * .5, .7, d[2] * .8 + d[0] * .5])
                sun /= np.linalg.norm(sun)
                l = np.maximum(n @ sun, 0) * .95 + .42 * out['n'][:, 3] / 127.0
                l = np.where(out['d'][:, 1] == LIGHT, 1.4, l)
                col = (c * l[:, None])[t].mean(1)
                im = np.full(who.shape + (3,), .30)
                im[who >= 0] = col[who[who >= 0]]
                im = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
                box = Image.new('RGB', (330, 700), (77, 77, 77))
                box.paste(im, ((330 - im.width) // 2, max(0, 696 - im.height)))
                tiles.append(box)
    out = Image.new('RGB', (330 * 6, 1400))
    for i, im in enumerate(tiles):
        out.paste(im, (i % 6 * 330, i // 6 * 700))
    out.save(path)


if __name__ == '__main__':
    picture(sys.argv[1])
