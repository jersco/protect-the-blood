"""Those who fight in armour: swordsmen, knights, pikemen and crossbowmen, for the same bones as the rest of `folk.py`.

    python3 heavies.py PICTURE     shows some of them

As with everybody else there is one shape with all that any of them has on, and a person's record says which pieces they
wear (`scene/folk.blood`, `in_harness`). The plate is late and gothic: fluted, pointed, narrow at the waist."""
import sys

import numpy as np

from folk import (ALWAYS, AVENTAIL, CHEST, CLOAK, CLOTH, FLESH, HAIR, HAND, HEAD, HIDE, HIPS, LARM, LEATHER, LFORE, LFOOT, LSHIN, LTHIGH, MAIL, METAL, OTHER, QUILT, RARM, RAW, RFOOT, RFORE, RSHIN,
                  RTHIGH, SHIELD, SKIRT, STEEL, STRANDS, TOOL, TOWN, WOOD, WRAPPED, belt, bends, body, both, cloak, joint, over, skirt, sleeves, trunk)
from life import V, normals, rgb, step

(QUILTED, MAILED, SURCOAT, CUIRASS, SHOULDERS, ARMS, LEGS, HOUNDSKULL, SALLET, GREAT, POT, CAMAIL, CREST, WINGS, MANTLE, SWORD, GREATSWORD, MACE, HEATER, PIKE, CROSSBOW, BOLTS, PAVISE, SCABBARD, BEVOR, CHIN,
 TASSETS, SASH) = range(28)
GILT, DARK, BLADE, GRIP, SABLE = rgb(168, 128, 66), rgb(58, 58, 64), rgb(196, 200, 208), rgb(46, 32, 26), rgb(30, 26, 30)


def flutes(k, deep):
    """Plate is stiffer for the ridges beaten into it."""
    return lambda a, s: 1 + deep * np.cos(a * k) * np.sin(np.pi * np.clip(s, 0, 1))


def cuirass(f):
    ridge = lambda a, s: 1 + .13 * np.maximum(np.cos(a), 0) ** 8 + .012 * np.cos(a * 12) * (.3 + .7 * s)
    f.tube([(.004, .552, 0, .070, .084), (.004, .580, 0, .068, .078), (.012, .635, 0, .085, .096), (.018, .700, 0, .098, .113), (.010, .755, 0, .090, .113), (.000, .792, 0, .072, .088), (-.002, .810, 0, .059, .067)], 18, CUIRASS, HIPS,
           STEEL, METAL, bend=bends, shut=(False, False), wave=ridge)
    # A gilt edge at the neck and the waist.
    for y, a, b in ((.806, .062, .071), (.560, .074, .088)):
        f.tube([(.001, y - .005, 0, a, b), (.001, y + .005, 0, a, b)], 16, CUIRASS, HIPS, RAW, METAL, GILT, dense=1, bend=bends, shut=(False, False), thin=True)
    # Lames below the belt that open over the hips.
    for i, (y, a) in enumerate(((.546, .088), (.518, .100), (.490, .111), (.462, .121))):
        f.tube([(.002, y + .017, 0, a - .008, a + .008), (.002, y - .013, 0, a, a + .017)], 16, CUIRASS, HIPS, STEEL, METAL, .94 - .05 * i, dense=1, shut=(False, False), thin=True, wave=lambda x, s: 1 + .035 * np.maximum(np.cos(x), 0) ** 6)
    # Two long plates that hang from them before the thighs.
    m = 6 if f.near else 3
    for z in (1, -1):
        g = V([[(.106 + .016 * s + .020 * np.cos(u * 1.4), .470 - .125 * s, z * .052 + u * .040 * (1 - .55 * s ** 3)) for u in np.linspace(-1, 1, m)] for s in np.linspace(0, 1, m)])
        f.sheet(g, TASSETS, SKIRT, STEEL, METAL, .96, thick=.007, toward=(-1, .4, z * .05))


def harness(f):
    """What goes on the arms and legs."""
    def side(z, thigh, shin, foot, arm, fore):
        # One great plate over the shoulder with a raised edge toward the neck, and three under it.
        for i, (y, r, x) in enumerate(((.794, .062, .000), (.764, .055, .000), (.738, .048, .000), (.714, .042, .000))):
            f.orb((x - .002, y, z * (.110 + .005 * i)), (r, .038 - .003 * i, r * .95), SHOULDERS, arm, STEEL, METAL, sides=13, rows=8, tone=1.02 - .06 * i, shape=lambda d: np.where(d[:, 1] > -.30, 1 + .05 * np.maximum(d[:, 0], 0), .72), up=(0, 1, z * .55))
        f.tube([(.030, .812, z * .074, .006, .018), (.004, .834, z * .070, .006, .022), (-.030, .816, z * .074, .006, .016)], 6, SHOULDERS, arm, RAW, METAL, GILT, front=(0, 1, 0))
        # The arm in its tube, a winged cop on the elbow, a long cuff and a hand of plates.
        f.tube([(0, .720, z * .108, .036, .034), (0, .650, z * .106, .032, .031)], 10, ARMS, arm, STEEL, METAL, .92, shut=(False, False))
        f.orb((-.008, .628, z * .110), (.040, .030, .036), ARMS, arm, STEEL, METAL, sides=10, rows=7, bone2=fore, w=.5)
        f.tube([(-.030, .632, z * .130, .004, .012), (-.012, .628, z * .152, .005, .024), (.018, .630, z * .134, .004, .010)], 5, ARMS, arm, STEEL, METAL, 1.05, front=(0, 1, 0)) if f.near else None
        f.tube([(.002, .606, z * .106, .034, .032), (.002, .560, z * .106, .035, .032), (.004, .520, z * .106, .029, .027), (.005, .498, z * .106, .038, .035)], 11, ARMS, fore, STEEL, METAL, shut=(False, False), wave=lambda a, s: 1 + .06 * np.maximum(np.cos(a), 0) ** 6)
        f.tube([(.006, .490, z * .106, .027, .020), (.012, .462, z * .105, .029, .021), (.018, .432, z * .102, .021, .018)], 8, ARMS, fore, STEEL, METAL, .86)
        # Thigh, a cop with a fin outward, a greave, and a pointed shoe of lames.
        f.tube([(.006, .455, z * .044, .054, .049), (.006, .390, z * .044, .051, .046), (.005, .310, z * .043, .043, .040)], 11, LEGS, thigh, STEEL, METAL, .95, shut=(False, False), wave=lambda a, s: 1 + .07 * np.maximum(np.cos(a), 0) ** 6)
        f.orb((.018, .266, z * .042), (.037, .038, .040), LEGS, thigh, STEEL, METAL, sides=10, rows=7, bone2=shin, w=.5, shape=lambda d: 1 + .12 * np.maximum(d[:, 0], 0) ** 6)
        if f.near:
            f.tube([(-.026, .270, z * .074, .004, .010), (.000, .266, z * .092, .004, .022), (.026, .270, z * .076, .004, .009)], 5, LEGS, thigh, STEEL, METAL, 1.05, bend=lambda p: (shin, .5), front=(0, 1, 0))
        f.tube([(.004, .248, z * .042, .043, .040), (-.004, .205, z * .042, .047, .043), (-.006, .150, z * .042, .040, .037), (-.002, .080, z * .042, .032, .031), (.000, .058, z * .042, .037, .035)], 11, LEGS, shin, STEEL, METAL,
               shut=(False, False), wave=lambda a, s: 1 + .10 * np.maximum(np.cos(a), 0) ** 6)
        f.tube([(-.034, .012, z * .042, .020, .022), (-.022, .016, z * .042, .030, .027), (.014, .012, z * .043, .027, .029), (.056, .002, z * .046, .018, .026), (.104, -.008, z * .047, .006, .008)], 9, LEGS, foot, STEEL, METAL, .88, front=(0, 1.0, 0))
    both(side)


SKULL = (.066, .080, .0585)


def helmets(f):
    # Mail about face and neck, under all but the closed ones.
    f.orb((.006, .937, 0), SKULL, CAMAIL, HEAD, STEEL, MAIL, sides=14, rows=11, tone=.60, shape=over(WRAPPED, .12))
    f.tube([(.004, .885, 0, .050, .050), (.000, .850, 0, .060, .068), (-.002, .812, 0, .080, .112), (0, .775, 0, .092, .134)], 14, CAMAIL, CHEST, STEEL, MAIL, .60, shut=(False, False), thin=True, bend=lambda p: (HEAD, step(.835, .88, p[:, 1])))
    # A pointed skull with a snout: air for a man, and nothing for a point.
    f.orb((.002, .946, 0), SKULL, HOUNDSKULL, HEAD, STEEL, METAL, sides=16, rows=12, shape=lambda d: over(lambda e: np.ones(len(e)), .16 + .42 * step(.80, 1, d[:, 1]))(d))
    snout = lambda a, s: 1 + .06 * np.maximum(np.cos(a), 0) ** 4
    f.tube([(.030, .932, 0, .056, .066), (.064, .930, 0, .047, .056), (.100, .922, 0, .030, .036), (.138, .908, 0, .009, .011)], 12, HOUNDSKULL, HEAD, STEEL, METAL, 1.04, front=(0, 1, 0), wave=snout)
    for z in (1, -1):
        f.tube([(.052, .966, z * .046, .004, .003), (.078, .962, z * .032, .005, .004), (.090, .958, z * .014, .004, .003)], 4, HOUNDSKULL, HEAD, RAW, LEATHER, SABLE * .4, dense=1, front=(0, 1, 0))
        f.orb((.018, .950, z * .072), (.012, .012, .006), HOUNDSKULL, HEAD, RAW, METAL, sides=7, rows=5, tone=GILT)
    # A deep bowl drawn out to a tail over the neck, a slit before the eyes.
    f.orb((.000, .948, 0), SKULL, SALLET, HEAD, STEEL, METAL, sides=16, rows=12, shape=lambda d: over(lambda e: step(-.42, -.30, e[:, 1] - .30 * np.maximum(e[:, 0], 0)), .24 + .10 * step(.5, 1, d[:, 1]))(d))
    f.tube([(-.030, .930, 0, .024, .070), (-.074, .905, 0, .018, .068), (-.116, .876, 0, .012, .050), (-.146, .858, 0, .004, .014)], 9, SALLET, HEAD, STEEL, METAL, .95, front=(0, 1, 0))
    f.tube([(.050, .944, -.058, .004, .005), (.090, .944, 0, .004, .006), (.050, .944, .058, .004, .005)], 4, SALLET, HEAD, RAW, LEATHER, SABLE * .35, dense=1, front=(0, 1, 0))
    f.tube([(-.070, .990, 0, .004, .005), (-.020, 1.052, 0, .006, .005), (.050, 1.022, 0, .005, .005), (.084, .966, 0, .003, .004)], 5, SALLET, HEAD, STEEL, METAL, 1.05)
    f.tube([(.010, .842, 0, .066, .064), (.022, .870, 0, .068, .062), (.030, .900, 0, .060, .056), (.032, .916, 0, .058, .054)], 12, BEVOR, HEAD, STEEL, METAL, .92, shut=(False, False), wave=snout, thin=True)
    # A closed pot with a cross of brass and breaths in it.
    f.tube([(.004, .858, 0, .074, .066), (.006, .900, 0, .084, .070), (.004, .960, 0, .084, .072), (.002, 1.000, 0, .078, .069), (0, 1.028, 0, .054, .050)], 16, GREAT, HEAD, STEEL, METAL, shut=(False, True), dense=1, wave=lambda a, s: 1 + .11 * np.maximum(np.cos(a), 0) ** 5)
    f.tube([(.048, .956, -.058, .005, .005), (.098, .956, 0, .005, .0055), (.048, .956, .058, .005, .005)], 4, GREAT, HEAD, RAW, LEATHER, SABLE * .3, dense=1, front=(0, 1, 0))
    f.tube([(.090, 1.006, 0, .004, .008), (.099, .956, 0, .004, .007), (.088, .868, 0, .004, .008)], 4, GREAT, HEAD, RAW, METAL, GILT, dense=1)
    f.tube([(.050, .942, -.062, .004, .006), (.100, .942, 0, .004, .006), (.050, .942, .062, .004, .006)], 4, GREAT, HEAD, RAW, METAL, GILT, dense=1, front=(0, 1, 0))
    # A broad iron hat.
    y = .966
    f.tube([(.004, y - .006, 0, .079, .072), (.002, y + .030, 0, .074, .067), (.000, y + .058, 0, .050, .046), (0, y + .070, 0, .014, .012)], 14, POT, HEAD, STEEL, METAL, shut=(False, True), wave=lambda a, s: 1 + .06 * np.maximum(np.abs(np.cos(a)), 0) ** 10)
    n = 16 if f.near else 8
    a = 2 * np.pi * np.arange(n + 1) / n
    g = V([[(np.cos(x) * r * 1.10 + .004, h, np.sin(x) * r) for x in a] for r, h in ((.066, y + .002), (.092, y - .012), (.120, y - .036))])
    f.sheet(g, POT, HEAD, STEEL, METAL, .95, thick=.006, toward=(0, y - .5, 0))
    # What tells a knight from far: horsehair in their town's colour, or two black wings.
    f.tube([(.012, 1.040, 0, .007, .007), (-.010, 1.108, 0, .020, .013), (-.062, 1.112, 0, .026, .016), (-.112, 1.052, 0, .023, .015), (-.136, .960, 0, .015, .011), (-.140, .880, 0, .004, .004)], 8, CREST, HEAD, TOWN, STRANDS, flow=0.0)
    for z in (1, -1):
        g = V([[(.004 - .070 * t - .085 * u * (.45 + .55 * t), .996 + .150 * t ** .8 - .055 * u + .030 * u * t, z * (.058 + .062 * t ** 1.5 + .040 * u)) for u in np.linspace(0, 1, 5)] for t in np.linspace(0, 1, 6)])
        # Every other feather ends lower.
        g[-1, 1::2, 1] -= .022
        g[-1, 0::2, 1] += .010
        f.sheet(g, WINGS, HEAD, RAW, STRANDS, SABLE * 1.5, thick=.008, toward=(0, 1.0, z * 3))
    chin = lambda d: step(-.02, -.22, d[:, 1] + .10 * step(.7, .95, d[:, 0])) * step(-.15, .15, d[:, 0])
    f.orb((.012, .935, 0), SKULL, CHIN, HEAD, HAIR, STRANDS, sides=14, rows=12, shape=over(chin, .10))


def coats(f):
    f.tube(trunk(.530, .822, .014), 14, QUILTED, HIPS, OTHER, QUILT, bend=bends, shut=(False, False))
    skirt(f, QUILTED, OTHER, QUILT, .545, .350, .014, .028, .026)
    sleeves(f, QUILTED, OTHER, QUILT, .009, .505, cuff=.002)
    f.tube(trunk(.530, .826, .018), 14, MAILED, HIPS, STEEL, MAIL, .62, bend=bends, shut=(False, False))
    skirt(f, MAILED, STEEL, MAIL, .545, .325, .024, .040, .022, .62)
    sleeves(f, MAILED, STEEL, MAIL, .011, .560, .62, cuff=.004)
    # The town's colour over it all, split before and behind to ride, dark at its torn hem.
    f.tube([(.004, .545, 0, .092, .104), (.004, .585, 0, .080, .090), (.012, .635, 0, .097, .108), (.018, .700, 0, .112, .125), (.010, .755, 0, .104, .124), (.000, .794, 0, .084, .096)], 18, SURCOAT, HIPS, TOWN, CLOTH, bend=bends, shut=(False, False),
           wave=lambda a, s: 1 + .09 * np.maximum(np.cos(a), 0) ** 8 + .02 * np.cos(a * 9) * (1 - s))
    m = 9 if f.near else 4
    for way, low in ((1, .215), (-1, .200)):
        for z in (1, -1):
            u = np.linspace(.04, 1, m)
            s = np.linspace(0, 1, m)
            tear = .020 * np.abs(np.sin(u * 19 + z))
            g = V([[(way * (.096 * np.cos(q * 1.25) + .060 * t ** .8 + .008 * t * np.cos(q * 9)), .556 + (low + k - .556) * t, z * (np.sin(q * 1.25) * .118 + .010 * t + .036 * t * q)) for q, k in zip(u, tear)] for t in s])
            f.sheet(g, SURCOAT, SKIRT, TOWN, CLOTH, (1 - .45 * s ** 3)[:, None] * np.ones(m), flow=s[:, None] * np.ones(m), toward=(-way, .5, 0))
    f.tube([(x, y, z, a, b) for x, y, z, a, b in trunk(.538, .570, .048)], 16, SURCOAT, HIPS, HIDE, LEATHER, .8, dense=1, shut=(False, False), bend=bends)
    f.orb((.098, .554, 0), (.007, .017, .016), SURCOAT, HIPS, RAW, METAL, sides=8, rows=5, tone=GILT)
    # Or only a band of it from the shoulder to the hip.
    f.tube([(.066, .800, .062, .006, .022), (.118, .715, .026, .007, .027), (.108, .640, -.020, .007, .027), (.084, .572, -.066, .007, .024)], 6, SASH, CHEST, TOWN, CLOTH, front=(1, 0, 0))
    f.tube([(-.070, .800, .062, .006, .022), (-.098, .715, .026, .007, .027), (-.090, .640, -.020, .007, .027), (-.078, .572, -.066, .007, .024)], 6, SASH, CHEST, TOWN, CLOTH, front=(1, 0, 0))
    for piece, more in ((QUILTED, .020), (MAILED, .025)):
        belt(f, piece, more)
    cloak(f, MANTLE, TOWN, .105, tone=.62, wide=.205)
    f.tube([(-.010, .826, 0, .074, .100), (-.004, .808, 0, .086, .120), (-.004, .788, 0, .078, .112)], 14, MANTLE, CHEST, RAW, STRANDS, rgb(70, 60, 54), shut=(False, False), thin=True, wave=lambda a, s: 1 + .05 * np.cos(a * 11))


def weapons(f):
    x, y, z = HAND
    at = lambda a, b=0.0, c=0.0: (x + b, y + a, z + c)

    def blade(piece, grip, long, wide, guard):
        f.rod(at(-grip), at(.034), .0085, piece, TOOL, RAW, LEATHER, GRIP, .0095)
        f.orb(at(-grip - .012), (.015, .015, .011), piece, TOOL, RAW, METAL, sides=8, rows=6, tone=GILT)
        f.tube([(*at(.046, -guard), .006, .006), (*at(.038, -guard * .5), .007, .007), (*at(.036), .010, .010), (*at(.038, guard * .5), .007, .007), (*at(.046, guard), .006, .006)], 6, piece, TOOL, RAW, METAL, GILT, dense=1, front=(0, 1, 0))
        f.tube([(*at(.040), wide, .0055), (*at(long * .55), wide * .84, .0050), (*at(long * .90), wide * .60, .0040), (*at(long), .001, .001)], 6, piece, TOOL, RAW, METAL, BLADE, dense=1, shut=(True, False))
    blade(SWORD, .055, .560, .0200, .070)
    blade(GREATSWORD, .150, .790, .0250, .100)
    f.rod(at(-.09), at(.300), .0095, MACE, TOOL, RAW, WOOD, GRIP)
    for k in range(6):
        t = k * np.pi / 3
        o = V([np.cos(t), 0, np.sin(t)])
        c = V(at(.330))
        g = V([[c + o * r + V([0, h, 0]) for r, h in zip((.006, w), (h0, h1))] for w, h0, h1 in ((.008, -.050, -.050), (.050, -.020, -.012), (.046, .018, .024), (.008, .056, .056))])
        f.sheet(g, MACE, TOOL, STEEL, METAL, 1.0, thick=.006, toward=c + np.cross(o, [0, 1.0, 0]) * 3)
    # Five paces of ash with a long narrow point.
    f.rod(at(-.42), at(1.36), .0094, PIKE, TOOL, RAW, WOOD, rgb(112, 84, 56), .0072)
    f.tube([(*at(1.18, .008), .003, .004), (*at(1.35, .008), .003, .004)], 4, PIKE, TOOL, STEEL, METAL, .8, dense=1) if f.near else None
    f.tube([(*at(1.34), .010, .010), (*at(1.375), .007, .010), (*at(1.395), .005, .021), (*at(1.44), .003, .013), (*at(1.515), .001, .001)], 6, PIKE, TOOL, RAW, METAL, BLADE, dense=1)
    # Held as a tool is, its stock up along the hand, the bow across the far end.
    f.tube([(*at(-.155), .021, .010), (*at(-.090), .017, .012), (*at(.040), .013, .012), (*at(.300), .012, .011)], 7, CROSSBOW, TOOL, RAW, WOOD, rgb(104, 68, 42), dense=1)
    bow = [(.232, -.205), (.268, -.135), (.292, -.060), (.298, 0), (.292, .060), (.268, .135), (.232, .205)]
    f.tube([(*at(a, .010, c), .009 - .020 * abs(c), .0075) for a, c in bow], 6, CROSSBOW, TOOL, STEEL, METAL, .8, front=(1, 0, 0))
    f.tube([(*at(.232, .012, -.205), .0022, .0022), (*at(.120, .014, 0), .0022, .0022), (*at(.232, .012, .205), .0022, .0022)], 4, CROSSBOW, TOOL, RAW, CLOTH, rgb(196, 186, 156), dense=1)
    f.tube([(*at(.300, 0, -.030), .004, .004), (*at(.350, 0, -.026), .004, .004), (*at(.362, 0, 0), .004, .004), (*at(.350, 0, .026), .004, .004), (*at(.300, 0, .030), .004, .004)], 5, CROSSBOW, TOOL, RAW, METAL, DARK, front=(1, 0, 0))
    f.rod(at(.110, .018), at(.310, .018), .0035, CROSSBOW, TOOL, RAW, WOOD, rgb(170, 146, 104))
    f.tube([(.010, .560, .102, .022, .016), (.004, .500, .116, .030, .020), (.000, .430, .124, .036, .022)], 8, BOLTS, HIPS, HIDE, LEATHER, dense=1)
    for i in range(5 if f.near else 2):
        f.rod((-.012 + i * .010, .555, .104), (-.014 + i * .011, .606, .098), .0035, BOLTS, HIPS, RAW, CLOTH, rgb(190, 180, 160) if i % 2 else rgb(130, 44, 38), sides=4)
    # An empty sheath at the left hip.
    a, b = V([.030, .560, -.104]), V([-.170, .235, -.142])
    f.tube([(*a, .016, .007), (*(a + (b - a) * .8), .012, .006), (*b, .006, .005)], 6, SCABBARD, HIPS, HIDE, LEATHER, .6, dense=1)
    f.tube([(*(a + (b - a) * .94), .012, .008), (*(b + (b - a) * .02), .005, .005)], 6, SCABBARD, HIPS, RAW, METAL, GILT, dense=1)


def shields(f):
    x, y, z = HAND
    lx, ly, lz = x, y, -z - .034

    def field(p, u, w):
        """Parted down the middle in the town's colour and sable, with a gilt cross."""
        cross = (np.abs(u) < .012) | (np.abs(w - .045) < .012)
        dye = np.where(cross, RAW, np.where(u > 0, TOWN, RAW))
        tone = np.where(cross[:, None], GILT, np.where((u > 0)[:, None], V([1.0, 1.0, 1.0]), SABLE * 1.7))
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
    f.add(p + [0, 0, .010], t[:, ::-1], HEATER, SHIELD, RAW, WOOD, rgb(92, 66, 44))
    ring = V([(lx + a, ly + b, lz - .004) for a, b in outline + [outline[0]]])
    f.tube([(*c, .0085, .0085) for c in ring], 5, HEATER, SHIELD, STEEL, METAL, .95, dense=1, shut=(False, False), front=(0, 0, 1))
    # The great shield a crossbowman carries on the back and loads behind.
    m = 7 if f.near else 3
    g = V([[(-.120 - .034 * np.cos(u * 1.35) - .014 * (abs(u) < .2), .880 - .620 * s_, u * .138) for u in np.linspace(-1, 1, m)] for s_ in np.linspace(0, 1, m)])
    f.sheet(g, PAVISE, CHEST, TOWN, WOOD, .92, thick=.014, toward=(1, .6, 0))
    f.tube([(-.170, .880, 0, .008, .024), (-.172, .600, 0, .010, .026), (-.170, .262, 0, .008, .024)], 6, PAVISE, CHEST, RAW, WOOD, SABLE * 2.0, dense=1)
    for s_ in (.780, .420):
        f.tube([(-.128, s_, -.136, .005, .012), (-.172, s_, 0, .005, .012), (-.128, s_, .136, .005, .012)], 5, PAVISE, CHEST, STEEL, METAL, .8, dense=1, front=(1, 0, 0))


def heavy(f):
    body(f)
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
