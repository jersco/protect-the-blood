"""Those who fight in armour: swordsmen, knights, pikemen and crossbowmen, for the same bones as the rest of `folk.py`.

    python3 heavies.py PICTURE     shows some of them

As with everybody else there is one shape with all that any of them has on, and a person's record says which pieces they
wear (`scene/folk.blood`, `in_harness`). The plate is black, crude and jagged (`iron.py`): made to
frighten, by people who had little time."""
import sys

import numpy as np

from folk import (FUR, ALWAYS, CHEST, CLOTH, HAIR, HAND, HEAD, HIDE, HIPS, LEATHER, LTHIGH, MAIL, METAL, OTHER, QUILT, RAW,
                  RTHIGH, SHIELD, STEEL, STRANDS, TOOL, TOWN, WOOD, WRAPPED, HIP, bearded, belt, bends, blouse, body, both,
                  cloak, over, skirt, sleeves, trunk)
from iron import SOOT, bands, horn, panel, shoulder, some, spike, strap, strips, studs
from life import V, normals, rgb, step

(QUILTED, MAILED, SURCOAT, CUIRASS, SHOULDERS, ARMS, LEGS, HOUNDSKULL, SALLET, GREAT, POT, CAMAIL, CREST, WINGS, MANTLE, SWORD, GREATSWORD, MACE, HEATER, PIKE, CROSSBOW, BOLTS, PAVISE, SCABBARD, BEVOR, CHIN,
 TASSETS, SASH) = range(28)
GILT, DARK, BLADE, GRIP, SABLE = rgb(122, 92, 52), rgb(58, 58, 64), rgb(104, 104, 108), rgb(46, 32, 26), rgb(30, 26, 30)


def cuirass(f):
    """Black plates one over the other, each with teeth at its lower edge, and a keel down the middle to turn a point."""
    keel = lambda a, s: 1 + .15 * np.maximum(np.cos(a), 0) ** 10
    bands(f, [(.812, .690, .070, .086, .122, .140, .012), (.712, .628, .110, .122, .108, .118, .012), (.650, .556, .096, .106, .084, .096, .005)], CUIRASS, HIPS, sides=20, jag=.014, wave=keel, bend=bends)
    # Lames below the belt that open over the hips, longer at the sides.
    bands(f, [(.566, .522, .084, .100, .108, .132, .002), (.536, .486, .098, .118, .124, .152, .002)], CUIRASS, HIPS, jag=.020, tone=.56)
    for q in (((.030, .806, .078), (.118, .745, .040), (.140, .700, .004), (.124, .640, -.040), (.090, .580, -.084)), ((-.060, .806, .078), (-.106, .745, .040), (-.122, .700, .004), (-.108, .640, -.040), (-.080, .580, -.084))):
        strap(f, q, CUIRASS, HIPS)
    studs(f, [(np.cos(a) * c + x, y, np.sin(a) * d) for y, c, d, x in ((.706, .118, .137, .012), (.640, .112, .125, .012), (.570, .098, .112, .004)) for a in np.arange(-1.3, 1.4, .43)], .0065, CUIRASS, HIPS, look=(0, .66, 0))
    # Two plates strapped to the thighs: they go where the thigh goes.
    m = 5 if f.near else 3
    for z, thigh in ((1, RTHIGH), (-1, LTHIGH)):
        s = np.linspace(0, 1, m)
        for k, (top, low, out) in enumerate(((.478, .385, .092), (.408, .300, .084))):
            u = np.linspace(-1, 1, 5)
            end = low + .018 * np.array([1, -.6, .5, -1.1, .9])
            g = V([[(out * np.cos(q * 1.1) + .010 * t, top + (e - top) * t, z * (.048 + q * .062)) for q, e in zip(u, end)] for t in s])
            f.sheet(g, TASSETS, thigh, STEEL, METAL, (.48 + .20 * s + .7 * s ** 6)[:, None] * np.ones(5), thick=.006, toward=(-1, .4, z * .05), bone2=HIPS, w=((1 - s) * .5 * (k == 0))[:, None] * np.ones(5), beat=.004)


def harness(f):
    """What goes on the arms and legs."""
    def side(z, thigh, shin, foot, arm, fore):
        # Three broken lames on each shoulder, spiked; the right one is the larger, as nobody made them for one another.
        shoulder(f, z, SHOULDERS, arm, large=1.14 if z > 0 else .96, spikes=3 if z > 0 else 2, seed=3 + int(z), hooked=z > 0)
        f.tube([(0, .730, z * .108, .044, .041), (0, .645, z * .106, .046, .043)], 10, ARMS, arm, STEEL, METAL, lambda p, s: .62 + .7 * s ** 5, shut=(False, False), jag=.012, beat=.003)
        # A cop with a spike on the elbow, a splinted cuff that flares over the hand, and plates on the knuckles.
        f.orb((-.008, .628, z * .110), (.050, .034, .044), ARMS, arm, STEEL, METAL, sides=9, rows=6, tone=.7, bone2=fore, w=.5, beat=.004)
        spike(f, (-.030, .628, z * .124), (-.100, .640, z * .162), .017, ARMS, arm)
        f.tube([(.005, .500, z * .106, .036, .033), (.004, .540, z * .106, .042, .039), (.002, .600, z * .106, .056, .052)], 11, ARMS, fore, STEEL, METAL, lambda p, s: .62 + .85 * s ** 5, shut=(False, False), dense=1, jag=.018, beat=.003, thin=True)
        f.tube([(.004, .500, z * .106, .040, .036), (.012, .468, z * .106, .040, .031), (.012, .440, z * .105, .034, .026)], 9, ARMS, fore, STEEL, METAL, .66, dense=1, jag=.008, beat=.003)
        for h in (.560, .530):
            spike(f, (.000, h, z * .142), (-.030, h + .030, z * .182), .010, ARMS, fore)
        # Thigh, a cop with a spike, a greave with teeth over the knee, and a shoe that ends in claws.
        f.tube([(.006, .465, z * .046, .062, .054), (.006, .390, z * .046, .064, .056), (.006, .305, z * .044, .058, .053)], 12, LEGS, thigh, STEEL, METAL, lambda p, s: .60 + .75 * s ** 6, shut=(False, False), dense=1, jag=.012, beat=.003, wave=lambda a, s: 1 + .08 * np.maximum(np.cos(a), 0) ** 6)
        f.orb((.020, .266, z * .043), (.048, .042, .049), LEGS, thigh, STEEL, METAL, sides=9, rows=6, tone=.76, bone2=shin, w=.5, beat=.004)
        spike(f, (.052, .272, z * .044), (.104, .306, z * .050), .017, LEGS, thigh, bend=lambda p: (shin, .5))
        f.tube([(.000, .052, z * .042, .044, .040), (-.002, .085, z * .042, .040, .037), (-.006, .155, z * .042, .052, .047), (.000, .232, z * .043, .064, .056)], 12, LEGS, shin, STEEL, METAL, lambda p, s: .62 + .8 * s ** 6, shut=(False, False), dense=1, jag=.020, beat=.003, thin=True, wave=lambda a, s: 1 + .14 * np.maximum(np.cos(a), 0) ** 6)
        f.tube([(-.046, .008, z * .042, .022, .024), (-.034, .012, z * .042, .034, .033), (.004, .018, z * .042, .040, .036), (.040, .004, z * .046, .027, .038), (.078, -.006, z * .048, .016, .034)], 9, LEGS, foot, STEEL, METAL, .66, front=(0, 1.0, 0), dense=1, beat=.003)
        for k in (-1, 0, 1):
            spike(f, (.066, -.004, z * .047 + k * .020), (.120 - .012 * abs(k), -.014, z * .049 + k * .029), .012, LEGS, foot, sides=4)
    both(side)


SKULL = (.066, .080, .0585)


def helmets(f):
    # Mail about face and neck, under all but the closed ones.
    f.orb((.006, .937, 0), SKULL, CAMAIL, HEAD, STEEL, MAIL, sides=14, rows=11, tone=.60, shape=over(WRAPPED, .12))
    f.tube([(.004, .885, 0, .055, .055), (.000, .850, 0, .068, .080), (-.002, .812, 0, .096, .138), (0, .764, 0, .118, .166)], 18, CAMAIL, CHEST, STEEL, MAIL, .60, shut=(False, False), thin=True, torn=.014, bend=lambda p: (HEAD, step(.835, .88, p[:, 1])))
    dent = .0028
    slit = lambda piece, y, x, wide=.046, r=.0062: f.tube([(x - .040, y + .008, -wide, r, r), (x, y - .002, -.012, r, r), (x + .002, y - .006, 0, r * .3, r * .3), (x, y - .002, .012, r, r), (x - .040, y + .008, wide, r, r)], 4, piece, HEAD, RAW, LEATHER, SOOT * .5, dense=1, front=(0, 1, 0))
    # A skull that is drawn out before into a hooked beak, with a broken comb over it.
    f.orb((.002, .946, 0), SKULL, HOUNDSKULL, HEAD, STEEL, METAL, sides=16, rows=11, tone=.72, beat=dent, shape=lambda d: over(lambda e: np.ones(len(e)), .17 + .20 * step(.80, 1, d[:, 1]))(d))
    f.tube([(.030, .940, 0, .058, .069), (.070, .936, 0, .046, .056), (.108, .918, 0, .030, .034), (.136, .884, 0, .018, .019), (.146, .842, 0, .003, .003)], 11, HOUNDSKULL, HEAD, STEEL, METAL, lambda p, s: .62 + .9 * s ** 2, front=(0, 1, 0), beat=dent)
    slit(HOUNDSKULL, .966, .078)
    for i, (x, y) in enumerate(((.050, 1.010), (.010, 1.032), (-.032, 1.022), (-.066, .990))):
        spike(f, (x, y, 0), (x - .040 - .010 * i, y + .062 - .014 * i, 0), .013, HOUNDSKULL, HEAD)
    # A deep bowl with a grate of bars before the face, and lames down the neck.
    f.orb((.000, .950, 0), SKULL, SALLET, HEAD, STEEL, METAL, sides=16, rows=11, tone=.74, beat=dent, shape=lambda d: over(lambda e: 1 - step(.34, .50, e[:, 0]) * step(.34, .18, e[:, 1]), .22 + .08 * step(.5, 1, d[:, 1]))(d))
    f.tube([(-.004, .930, 0, .080, .074), (-.034, .892, 0, .074, .086), (-.050, .850, 0, .074, .098)], 14, SALLET, HEAD, STEEL, METAL, lambda p, s: .58 + .8 * s ** 5, dense=1, shut=(False, False), jag=.016, beat=dent, thin=True, wave=lambda a, s: 1 - .62 * np.maximum(np.cos(a), 0) ** 1.5)
    f.tube([(.030, .974, -.072, .010, .007), (.086, .972, 0, .012, .007), (.030, .974, .072, .010, .007)], 5, SALLET, HEAD, STEEL, METAL, .95, front=(0, 1, 0), beat=dent)
    f.orb((.012, .930, 0), SKULL, SALLET, HEAD, RAW, LEATHER, sides=10, rows=8, tone=SOOT, shape=lambda d: over(lambda e: step(-.50, -.25, e[:, 0]), .17 + .10 * step(.7, 1, d[:, 0]))(d))
    for z in (-.044, -.022, 0, .022, .044):
        x = .100 - 9 * z * z
        f.rod((x - .004, .974, z), (x - .006 - .2 * abs(z), .880 + abs(z) * .5, z * .86), .0055, SALLET, HEAD, STEEL, METAL, 1.0, sides=4)
    spike(f, (-.010, 1.030, 0), (-.040, 1.110, 0), .016, SALLET, HEAD)
    # A collar of iron to the mouth, that ends in teeth.
    f.tube([(.004, .812, 0, .090, .100), (.014, .846, 0, .078, .080), (.026, .884, 0, .072, .072)], 14, BEVOR, HEAD, STEEL, METAL, lambda p, s: .58 + .9 * s ** 5, dense=1, shut=(False, False), jag=.020, beat=dent, thin=True)
    # A face of iron: a wedge with two narrow slits, breaths punched in it, and a rim broken off below.
    wedge = lambda a, s: 1 + .20 * np.maximum(np.cos(a), 0) ** 4
    f.tube([(-.002, 1.034, 0, .042, .040), (.000, 1.008, 0, .076, .070), (.004, .960, 0, .086, .076), (.006, .900, 0, .084, .072), (.010, .846, 0, .072, .062)], 16, GREAT, HEAD, STEEL, METAL, lambda p, s: .70 + .75 * s ** 7, dense=1, shut=(True, False), jag=.022, beat=dent, wave=wedge, thin=True)
    slit(GREAT, .960, .102, wide=.056, r=.0068)
    f.tube([(.070, 1.012, 0, .006, .009), (.108, .960, 0, .006, .008), (.110, .900, 0, .006, .008), (.098, .846, 0, .003, .003)], 4, GREAT, HEAD, STEEL, METAL, 1.05, dense=1)
    studs(f, [(.094 - 10 * z * z, y, z) for z in (-.040, -.022, .022, .040) for y in (.925, .895)], .006, GREAT, HEAD, look=(0, .91, 0))
    # An iron hat, its brim hacked, with a plate that hangs from it before the mouth.
    y = .966
    f.tube([(.004, y - .006, 0, .080, .073), (.002, y + .030, 0, .074, .067), (-.006, y + .062, 0, .046, .042)], 14, POT, HEAD, STEEL, METAL, .72, shut=(False, True), beat=dent, dense=1)
    n = 16 if f.near else 9
    a = 2 * np.pi * np.arange(n + 1) / n
    hack = .012 * (np.arange(n + 1) % 2) * some(n + 1, 5)
    hack[-1] = hack[0]
    g = V([[(np.cos(x) * (r - k * c) * 1.08 + .004, h - .010 * k * np.cos(2 * x), np.sin(x) * (r - k * c)) for x, c in zip(a, hack)] for r, h, k in ((.066, y + .002, 0), (.094, y - .012, .3), (.124, y - .034, 1))])
    f.sheet(g, POT, HEAD, STEEL, METAL, V([.60, .72, 1.15])[:, None] * np.ones(n + 1), thick=.007, toward=(0, y - .5, 0), beat=dent)
    g = V([[(.092 - 8 * z * z + .004 * t, .926 - .070 * t - .012 * (k % 2) * (t > .9), z) for k, z in enumerate(np.linspace(-.054, .054, 6))] for t in (0, .5, 1)])
    f.sheet(g, POT, HEAD, STEEL, METAL, V([.95, .66, 1.1])[:, None] * np.ones(6), thick=.005, toward=(0, .9, 0), beat=dent)
    # What tells a knight from far: a crown of spikes with a rag of horsehair in their town's colour, or two horns.
    for i, x in enumerate(np.arange(9) * 2 * np.pi / 9 + .35):
        c, q, high = np.cos(x), np.sin(x), .066 + .030 * (i % 2)
        spike(f, (c * .074, 1.004, q * .066), (c * .102, 1.004 + high, q * .094), .0135, CREST, HEAD)
    f.tube([(.002, 1.000, 0, .083, .076), (.002, 1.020, 0, .080, .073)], 14, CREST, HEAD, STEEL, METAL, .95, dense=1, shut=(False, False), beat=dent, jag=.006)
    f.tube([(-.060, 1.030, 0, .012, .014), (-.110, 1.010, 0, .020, .026), (-.140, .930, 0, .016, .030), (-.150, .840, 0, .008, .024), (-.152, .760, 0, .001, .006)], 8, CREST, HEAD, TOWN, STRANDS, tone=lambda p, s: 1 - .3 * s, flow=0.0)
    for z in (1, -1):
        horn(f, [(.004, .985, z * .060), (.000, 1.000, z * .112), (.006, 1.040, z * .152), (.024, 1.100, z * .160), (.050, 1.160, z * .140)], .027, WINGS, HEAD, .62)
    chin = bearded
    f.orb((.012, .935, 0), SKULL, CHIN, HEAD, HAIR, STRANDS, sides=14, rows=12, shape=over(chin, .10))


def coats(f):
    f.tube(blouse(.474, .822, .015), 16, QUILTED, HIPS, OTHER, QUILT, .9, bend=bends, shut=(False, False), folds='coat', deep=.3)
    skirt(f, QUILTED, OTHER, QUILT, .552, .345, .015, .014, .35, .9)
    sleeves(f, QUILTED, OTHER, QUILT, .006, .505, .9, cuff=.002, folds=.6)
    f.tube(blouse(.474, .826, .021), 16, MAILED, HIPS, STEEL, MAIL, .62, bend=bends, shut=(False, False), folds='coat', deep=.3)
    skirt(f, MAILED, STEEL, MAIL, .552, .300, .024, .026, .45, .62, torn=.020)
    sleeves(f, MAILED, STEEL, MAIL, .012, .560, .62, cuff=.008, folds=.4)
    # The town's colour over it all, split before and behind to ride, dark at its torn hem.
    for way in (1, -1):
        panel(f, SURCOAT, TOWN, [(.000, .808, 0, .088, .120), (.010, .766, 0, .132, .158), (.018, .706, 0, .146, .160), (.012, .645, 0, .134, .146), (.004, .590, 0, .120, .134), (.004, .530, 0, .120, .140), (.004, .480, 0, .128, .146)], .80, 41 + way, way, bend=bends)
    for way, low in ((1, .200), (-1, .160)):
        strips(f, SURCOAT, TOWN, way, .122, .140, HIP[1] + .012, low, 6, 31 + way, spread=.064, uneven=.120)
    f.tube([(x, y, z, a, b) for x, y, z, a, b in trunk(.534, .574, .062)], 18, SURCOAT, HIPS, HIDE, LEATHER, .8, dense=1, shut=(False, False), bend=bends)
    f.orb((.126, .554, 0), (.008, .021, .020), SURCOAT, HIPS, RAW, METAL, sides=8, rows=5, tone=GILT)
    # Or only a band of it from the shoulder to the hip.
    f.tube([(.082, .812, .078, .009, .028), (.134, .770, .056, .009, .034), (.153, .705, .020, .009, .038), (.141, .645, -.020, .009, .038), (.118, .600, -.058, .009, .036), (.094, .560, -.090, .009, .032)], 6, SASH, CHEST, TOWN, CLOTH, tone=lambda p, s: .80 - .30 * (np.sin(s * 23) > .3), front=(1, 0, 0), wave=lambda a, s: 1 + .28 * np.sin(s * 31 + 2 * np.sign(np.sin(a))))
    f.tube([(-.082, .812, .078, .009, .028), (-.112, .770, .056, .009, .034), (-.116, .705, .020, .009, .038), (-.110, .645, -.020, .009, .038), (-.100, .600, -.058, .009, .036), (-.084, .560, -.090, .009, .032)], 6, SASH, CHEST, TOWN, CLOTH, tone=lambda p, s: .80 - .30 * (np.sin(s * 23) > .3), front=(1, 0, 0), wave=lambda a, s: 1 + .28 * np.sin(s * 31 + 2 * np.sign(np.sin(a))))
    for piece, more in ((QUILTED, .021), (MAILED, .027)):
        belt(f, piece, more)
    cloak(f, MANTLE, TOWN, .070, tone=.80, wide=.235, torn=.150)
    f.tube([(-.014, .846, 0, .078, .098), (-.010, .826, 0, .106, .142), (-.010, .796, 0, .108, .150), (-.008, .776, 0, .092, .134)], 16, MANTLE, CHEST, RAW, FUR, rgb(52, 46, 44), shut=(False, False), thin=True, jag=.030, beat=.007, wave=lambda a, s: 1 + .09 * np.cos(a * 11))


def weapons(f):
    x, y, z = HAND
    at = lambda a, b=0.0, c=0.0: (x + b, y + a, z + c)

    def blade(piece, grip, long, wide, guard):
        f.rod(at(-grip), at(.034), .0085, piece, TOOL, RAW, LEATHER, GRIP, .0095)
        f.orb(at(-grip - .012), (.015, .015, .011), piece, TOOL, RAW, METAL, sides=8, rows=6, tone=GILT)
        f.tube([(*at(.046, -guard), .006, .006), (*at(.038, -guard * .5), .007, .007), (*at(.036), .010, .010), (*at(.038, guard * .5), .007, .007), (*at(.046, guard), .006, .006)], 6, piece, TOOL, RAW, METAL, GILT, dense=1, front=(0, 1, 0))
        # Notched by what it met, and broader before its point.
        f.tube([(*at(k * long + .040 * (1 - k), .004 * (i % 3 - 1)), wide * w, .0055 * (1 - .4 * k)) for i, (k, w) in enumerate(zip([0, .16, .20, .24, .44, .47, .50, .70, .84, 1], [.95, .95, .62, .98, .90, .60, .95, .92, 1.15, .03]))], 4, piece, TOOL, RAW, METAL, BLADE, dense=1, shut=(True, False))
    blade(SWORD, .055, .560, .0200, .070)
    blade(GREATSWORD, .150, .790, .0250, .100)
    f.rod(at(-.09), at(.300), .0095, MACE, TOOL, RAW, WOOD, GRIP)
    spike(f, at(.36), at(.47), .014, MACE, TOOL)
    for k in range(6):
        t = k * np.pi / 3
        o = V([np.cos(t), 0, np.sin(t)])
        c = V(at(.330))
        g = V([[c + o * r + V([0, h, 0]) for r, h in zip((.006, w), (h0, h1))] for w, h0, h1 in ((.008, -.050, -.050), (.050, -.020, -.012), (.046, .018, .024), (.008, .056, .056))])
        f.sheet(g, MACE, TOOL, STEEL, METAL, 1.0, thick=.006, toward=c + np.cross(o, [0, 1.0, 0]) * 3)
    # Five paces of ash with a long narrow point.
    f.rod(at(-.42), at(1.36), .0094, PIKE, TOOL, RAW, WOOD, rgb(62, 48, 36), .0072)
    f.tube([(*at(1.18, .008), .003, .004), (*at(1.35, .008), .003, .004)], 4, PIKE, TOOL, STEEL, METAL, .8, dense=1) if f.near else None
    f.tube([(*at(1.34), .010, .012), (*at(1.40), .005, .026), (*at(1.44), .004, .015), (*at(1.56), .001, .001)], 6, PIKE, TOOL, RAW, METAL, BLADE, dense=1)
    for k in (1, -1):
        spike(f, at(1.41, 0, k * .012), at(1.345, 0, k * .062), .009, PIKE, TOOL, sides=4)
    # Held as a tool is, its stock up along the hand, the bow across the far end.
    f.tube([(*at(-.155), .021, .010), (*at(-.090), .017, .012), (*at(.040), .013, .012), (*at(.300), .012, .011)], 7, CROSSBOW, TOOL, RAW, WOOD, rgb(64, 46, 32), dense=1)
    bow = [(.232, -.205), (.268, -.135), (.292, -.060), (.298, 0), (.292, .060), (.268, .135), (.232, .205)]
    f.tube([(*at(a, .010, c), .009 - .020 * abs(c), .0075) for a, c in bow], 6, CROSSBOW, TOOL, STEEL, METAL, .8, front=(1, 0, 0))
    f.tube([(*at(.232, .012, -.205), .0022, .0022), (*at(.120, .014, 0), .0022, .0022), (*at(.232, .012, .205), .0022, .0022)], 4, CROSSBOW, TOOL, RAW, CLOTH, rgb(196, 186, 156), dense=1)
    f.tube([(*at(.300, 0, -.030), .004, .004), (*at(.350, 0, -.026), .004, .004), (*at(.362, 0, 0), .004, .004), (*at(.350, 0, .026), .004, .004), (*at(.300, 0, .030), .004, .004)], 5, CROSSBOW, TOOL, RAW, METAL, DARK, front=(1, 0, 0))
    f.rod(at(.110, .018), at(.310, .018), .0035, CROSSBOW, TOOL, RAW, WOOD, rgb(170, 146, 104))
    f.tube([(.010, .560, .122, .024, .018), (.004, .500, .136, .032, .022), (.000, .430, .146, .038, .024)], 8, BOLTS, HIPS, HIDE, LEATHER, dense=1)
    for i in range(5 if f.near else 2):
        f.rod((-.012 + i * .010, .555, .124), (-.014 + i * .011, .606, .118), .0035, BOLTS, HIPS, RAW, CLOTH, rgb(190, 180, 160) if i % 2 else rgb(130, 44, 38), sides=4)
    # An empty sheath at the left hip.
    a, b = V([.034, .560, -.126]), V([-.170, .235, -.176])
    f.tube([(*a, .016, .007), (*(a + (b - a) * .8), .012, .006), (*b, .006, .005)], 6, SCABBARD, HIPS, HIDE, LEATHER, .6, dense=1)
    f.tube([(*(a + (b - a) * .94), .012, .008), (*(b + (b - a) * .02), .005, .005)], 6, SCABBARD, HIPS, RAW, METAL, GILT, dense=1)


def shields(f):
    x, y, z = HAND
    lx, ly, lz = x, y, -z - .034

    def field(p, u, w):
        """Boards, some still in the town's colour and some black, split along their seams and raked by claws."""
        seam = np.abs((u * 18.5 + .5) % 1 - .5) < .10
        claw = (np.abs((w + u * .55 - .010) * 24 % 1 - .5) < .13) & (np.abs(w - .010) < .062) & (np.abs(u) < .075)
        bare = seam | claw
        dye = np.where(bare | (u <= -.028), RAW, TOWN)
        tone = np.where(bare[:, None], SOOT * 1.4, np.where((u > -.028)[:, None], V([.92, .92, .92]), SABLE * 1.7))
        return dye, tone
    outline = [(-.110, .140), (-.055, .152), (0, .155), (.055, .152), (.110, .140), (.114, .040), (.096, -.050), (.060, -.130), (0, -.200), (-.060, -.130), (-.096, -.050), (-.114, .040)]
    o = V(outline)
    n = 9 if f.near else 4
    s = np.linspace(-1, 1, 2 * n + 1)
    rows = np.linspace(.150, -.200, 2 * n + 1)

    def half(h):
        """How wide it is at a height."""
        r = o[(o[:, 0] >= 0)]
        r = r[np.argsort(r[:, 1])]
        return np.interp(h, r[:, 1], r[:, 0])
    g = V([[(lx + half(h) * u, ly + h, lz - .034 * (1 - u * u) - .008 * (abs(u) < .05)) for u in s] for h in rows])
    p = g.reshape(-1, 3)
    k = len(s)
    t = V([q for i in range(len(rows) - 1) for j in range(k - 1) for q in ((i * k + j, i * k + j + 1, i * k + k + j), (i * k + j + 1, i * k + k + j + 1, i * k + k + j))]).astype(int)
    if normals(p, t)[len(p) // 2, 2] > 0:
        t = t[:, ::-1]
    dye, tone = field(p, p[:, 0] - lx, p[:, 1] - ly)
    # Corners between two colours would blend: each face takes its own.
    q = t.ravel()
    mid = np.repeat(p[t].mean(1), 3, 0)
    dye, tone = field(mid, mid[:, 0] - lx, mid[:, 1] - ly)
    f.add(p[q], np.arange(len(q)).reshape(-1, 3), HEATER, SHIELD, dye, CLOTH, tone)
    f.add(p + [0, 0, .010], t[:, ::-1], HEATER, SHIELD, RAW, WOOD, rgb(46, 36, 28))
    ring = V([(lx + a, ly + b, lz - .004) for a, b in outline + [outline[0]]])
    f.tube([(*c, .0085, .0085) for c in ring], 5, HEATER, SHIELD, STEEL, METAL, .8, dense=1, shut=(False, False), front=(0, 0, 1), beat=.004)
    for i, (a, b) in enumerate(outline):
        q = V([a, b]) / np.hypot(a, b)
        spike(f, (lx + a, ly + b, lz - .004), (lx + a + q[0] * .036, ly + b + q[1] * .036, lz - .016), .012, HEATER, SHIELD, sides=4)
    spike(f, (lx, ly + .010, lz - .036), (lx, ly + .010, lz - .100), .022, HEATER, SHIELD, sides=6)
    # The great shield a crossbowman carries on the back and loads behind.
    m = 7 if f.near else 3
    g = V([[(-.146 - .034 * np.cos(u * 1.35) - .014 * (abs(u) < .2), .900 - .640 * s_ + (.034 * np.cos(u * 7 + 1) if s_ in (0, 1) else 0), u * .160) for u in np.linspace(-1, 1, m)] for s_ in np.linspace(0, 1, m)])
    f.sheet(g, PAVISE, CHEST, TOWN, WOOD, .92, thick=.014, toward=(1, .6, 0))
    f.tube([(-.196, .900, 0, .008, .026), (-.198, .600, 0, .010, .028), (-.196, .262, 0, .008, .026)], 6, PAVISE, CHEST, RAW, WOOD, SABLE * 2.0, dense=1)
    for s_ in (.780, .420):
        f.tube([(-.156, s_, -.158, .005, .012), (-.198, s_, 0, .005, .012), (-.156, s_, .158, .005, .012)], 5, PAVISE, CHEST, STEEL, METAL, .8, dense=1, front=(1, 0, 0))


def heavy(f):
    body(f, gloved=True)
    coats(f)
    cuirass(f)
    harness(f)
    helmets(f)
    weapons(f)
    shields(f)


LOOKS = [
    [QUILTED, MAILED, CUIRASS, TASSETS, SHOULDERS, ARMS, LEGS, SURCOAT, HOUNDSKULL, CAMAIL, SWORD, HEATER, SCABBARD],
    [QUILTED, MAILED, CUIRASS, SHOULDERS, ARMS, LEGS, SALLET, BEVOR, SASH, SWORD, HEATER, SCABBARD, TASSETS],
    [QUILTED, MAILED, CUIRASS, TASSETS, SHOULDERS, ARMS, LEGS, GREAT, CREST, MANTLE, GREATSWORD],
    [QUILTED, MAILED, CUIRASS, TASSETS, SHOULDERS, ARMS, LEGS, SURCOAT, SALLET, BEVOR, WINGS, MANTLE, MACE, HEATER],
    [QUILTED, CUIRASS, POT, CAMAIL, PIKE, LEGS, SASH],
    [QUILTED, MAILED, POT, CAMAIL, CHIN, CROSSBOW, BOLTS, PAVISE],
]


def main():
    from PIL import Image
    import folk
    import solid
    dyes = {OTHER: rgb(150, 130, 100), HAIR: rgb(90, 58, 36), folk.SKIN: rgb(206, 156, 122), folk.HOSE: rgb(92, 78, 64), HIDE: rgb(104, 68, 42), STEEL: rgb(150, 153, 162), TOWN: rgb(120, 32, 38)}
    tiles = []
    for near in (True, False):
        f = folk.Folk(near)
        heavy(f)
        out, tri = f.packed()
        print('near' if near else 'far', len(out), len(tri))
        for wears in LOOKS:
            for turn in ((.7, 2.6) if near else (.7,)):
                piece = out['b'][:, 3]
                on = np.isin(piece, wears + [ALWAYS])
                on[:4] = False
                t = tri.astype(int)
                t = t[on[t].all(1)]
                p, n, c = out['p'][:, :3] / folk.ONE, out['n'][:, :3] / 127.0, out['c'][:, :3] / 127.5
                c = c * V([dyes.get(d, V([1.0, 1, 1])) for d in out['d'][:, 0]])
                d = V([np.cos(turn) * .92, .38, np.sin(turn) * .92])
                _, who, _ = solid.seen(p, t, d, 330)
                sun = V([d[0] * .8 - d[2] * .5, .7, d[2] * .8 + d[0] * .5])
                sun /= np.linalg.norm(sun)
                shine = (out['d'][:, 1] == METAL) * np.maximum(n @ ((sun + d) / np.linalg.norm(sun + d)), 0) ** 24 * .7
                l = np.maximum(n @ sun, 0) * .85 + .38 * out['n'][:, 3] / 127.0
                face = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]) @ d
                col = (c * l[:, None] + shine[:, None])[t].mean(1)
                col[face < 0] = (1, 0, 1)
                im = np.full(who.shape + (3,), .42)
                im[who >= 0] = col[who[who >= 0]]
                im = Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8))
                box = Image.new('RGB', (250, 470), (107, 107, 107))
                box.paste(im, ((250 - im.width) // 2, max(0, 466 - im.height)))
                tiles.append(box)
    n = 6
    out = Image.new('RGB', (250 * n, 470 * ((len(tiles) + n - 1) // n)))
    for i, im in enumerate(tiles):
        out.paste(im, (i % n * 250, i // n * 470))
    out.save(sys.argv[1])


if __name__ == '__main__':
    main()
