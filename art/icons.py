"""The small pictures of the panels: goods and houses cut out of the map's own sheet and graded to stand on black iron,
and emblems of cast brass drawn here for people, weapons and the buttons along the foot.

    python3 icons.py .. [NAME ...]        # all, or only these; reads ../show/pieces/sheet.blood and ../assets/sheet.webp, writes ../assets/pictures
"""
import math
import os
import re
import sys

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter

ROOT = sys.argv[1]
OUT = os.path.join(ROOT, 'assets', 'pictures')
NUM = r'x: (\d+)u16, y: (\d+)u16, w: (\d+)u16, h: (\d+)u16, foot_x: (-?\d+)i16, foot_y: (-?\d+)i16'
src = open(os.path.join(ROOT, 'show/pieces/sheet.blood')).read()
sheet = Image.open(os.path.join(ROOT, 'assets', 'sheet.webp')).convert('RGBA')
BLUE = (0.10, 0.26, 0.55)


def srgb(c):
    return tuple(1.055 * v ** (1 / 2.4) - 0.055 for v in c)


def cut(c, tint=(1, 1, 1)):
    a = np.asarray(sheet.crop((c[0], c[1], c[0] + c[2], c[1] + c[3]))).astype(float)
    a[..., :3] = np.clip(a[..., :3] * np.array(tint), 0, 255)
    return Image.fromarray(a.astype('uint8'))


def table(name):
    body = src[src.index('const ' + name + ':'):]
    return [tuple(map(int, m)) for m in re.findall(NUM, body[:body.index(']\n', body.index('= ['))])]


def laid(parts):
    """Pictures over each other by their feet."""
    out = Image.new('RGBA', (900, 900))
    for c, tint in parts:
        if c[2] > 2:
            out.alpha_composite(cut(c, tint), (450 - c[4], 600 - c[5]))
    return out.crop(out.getbbox())


def house(kind):
    looks, owns = table(kind + '_AGED_LOOKS'), table(kind + '_AGED_OWNS')
    return laid([(looks[0], (1, 1, 1)), (owns[0], srgb(BLUE))])


def graded(im):
    """Less colour, deeper shade, a cold light: for a dark ground."""
    a = np.asarray(im).astype(float) / 255
    rgb = a[..., :3]
    grey = (rgb @ np.array([0.3, 0.59, 0.11]))[..., None]
    rgb = grey + (rgb - grey) * 0.78
    rgb = np.clip((rgb - 0.03) * np.array([1.0, 0.97, 0.98]), 0, 1) ** 1.06
    a[..., :3] = rgb
    return Image.fromarray((a * 255).astype('uint8'))


def brass(mask, stones=(), metal=(196, 160, 98)):
    """A silhouette as a piece of cast metal: its edge rounded, lit from the upper left, darker at the foot."""
    m = np.asarray(mask).astype(float) / 255
    high = sum(np.asarray(mask.filter(ImageFilter.GaussianBlur(r))).astype(float) / 255 for r in (6, 14, 26)) / 3 * m
    gy, gx = np.gradient(high * 60)
    lit = np.clip(0.80 - 0.62 * (gx * 0.6 + gy * 0.9), 0.22, 1.7)
    fall = np.linspace(1.08, 0.78, m.shape[0])[:, None]
    rng = np.random.default_rng(4)
    grain = np.asarray(Image.fromarray((rng.random((128, 128)) * 255).astype('uint8')).resize(mask.size, Image.BICUBIC)).astype(float) / 255
    rgb = np.array(metal)[None, None, :] * (lit * fall * (0.90 + 0.16 * grain))[..., None]
    im = Image.fromarray(np.dstack([np.clip(rgb, 0, 255), m * 255]).astype('uint8'))
    d = ImageDraw.Draw(im)
    for x, y, r in stones:
        x, y, r = x * K, y * K, r * K
        d.polygon([(x - r, y), (x, y - r), (x + r, y), (x, y + r)], fill=(118, 14, 18, 255))
        d.polygon([(x - r, y), (x, y - r), (x, y)], fill=(204, 52, 44, 255))
    return im.resize((128, 128), Image.LANCZOS)


K = 5


class Shape:
    """A silhouette in a square of 128."""

    def __init__(self):
        self.im = Image.new('L', (128 * K, 128 * K))
        self.d = ImageDraw.Draw(self.im)

    def poly(self, *xy, on=255):
        self.d.polygon([(x * K, y * K) for x, y in xy], fill=on)
        return self

    def oval(self, x, y, rx, ry, on=255):
        self.d.ellipse([(x - rx) * K, (y - ry) * K, (x + rx) * K, (y + ry) * K], fill=on)
        return self

    def line(self, *xy, w=6, on=255):
        self.d.line([(x * K, y * K) for x, y in xy], fill=on, width=round(w * K), joint='curve')
        return self

    def curve(self, a, c, b, w=6, on=255):
        at = [i / 40 for i in range(41)]
        return self.line(*[tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * c[i] + t * t * b[i] for i in (0, 1)) for t in at], w=w, on=on)

    def turned(self, by):
        self.im = self.im.rotate(by, Image.BICUBIC)
        self.d = ImageDraw.Draw(self.im)
        return self

    def over(self, other, gap=4):
        """This one with `other` before it and a dark seam between them."""
        hole = other.im.filter(ImageFilter.MaxFilter(2 * gap * K // 2 + 1))
        self.im = ImageChops.lighter(ImageChops.subtract(self.im, hole), other.im)
        self.d = ImageDraw.Draw(self.im)
        return self


def shield(x, y, w, h):
    pts = []
    for i in range(41):
        t = i / 40
        half = w / 2 * (1 if t < 0.45 else 1 - ((t - 0.45) / 0.55) ** 1.9)
        pts.append((half, y + h * t))
    return Shape().poly(*[(x - a, b) for a, b in pts], *[(x + a, b) for a, b in reversed(pts)])


def hood():
    s = Shape()
    left = [(64, 6), (52, 14), (42, 28), (36, 46), (35, 64), (26, 74), (17, 90), (12, 120)]
    s.poly(*left, *[(128 - x, y) for x, y in reversed(left)])
    return s.oval(64, 52, 15, 21, on=0).poly((49, 56), (79, 56), (72, 76), (64, 84), (56, 76), on=0)


def emblems():
    out = {}
    s = Shape().poly((59, 38), (69, 38), (71, 120), (57, 120)).poly((30, 14), (84, 14), (102, 27), (84, 42), (30, 42)).poly((22, 10), (34, 10), (34, 46), (22, 46))
    out['build'] = brass(s.turned(-38).im)
    out['villager'] = brass(hood().im, metal=(170, 146, 108))
    out['folk'] = brass(hood().im, [(64, 104, 6)])
    s = Shape().line((26, 8), (26, 122), w=6).oval(26, 9, 6, 6)
    s.poly((32, 18), (108, 18), (108, 92), (89, 76), (70, 96), (51, 76), (32, 92))
    out['realm'] = brass(s.poly((70, 32), (84, 47), (70, 62), (56, 47), on=0).im, [(70, 47, 9)])
    s = Shape().poly((22, 100), (8, 34), (36, 64), (46, 18), (64, 60), (82, 18), (92, 64), (120, 34), (106, 100))
    for x, y in ((9, 32), (46, 16), (82, 16), (119, 32)):
        s.oval(x, y, 7, 7)
    s.line((20, 88), (108, 88), w=3, on=90)
    out['crown'] = brass(s.poly((24, 104), (104, 104), (102, 114), (26, 114)).im, [(40, 80, 6), (64, 78, 9), (88, 80, 6)])
    s = Shape().poly((54, 46), (74, 46), (71, 96), (64, 124), (57, 96)).line((64, 50), (64, 108), w=2.4, on=60)
    s.poly((30, 38), (98, 38), (94, 47), (34, 47)).poly((59, 16), (69, 16), (70, 38), (58, 38)).oval(64, 11, 8, 8)
    out['assassin'] = brass(s.im, [(64, 11, 4.5)], metal=(170, 164, 158))
    s = Shape().line((110, 12), (22, 122), w=5).poly((122, 0), (116, 24), (100, 11))
    boss = shield(58, 26, 70, 84)
    boss.line((58, 32), (58, 100), w=3, on=100).line((28, 52), (88, 52), w=3, on=100).oval(58, 52, 9, 9)
    out['spearman'] = brass(s.over(boss).im)
    s = Shape().curve((34, 8), (118, 64), (34, 120), w=8).line((34, 8), (34, 120), w=2)
    s.line((14, 64), (112, 64), w=4).poly((122, 64), (104, 54), (104, 74)).poly((8, 56), (22, 64), (8, 72), (16, 64))
    out['archer'] = brass(s.im)
    s = Shape().oval(64, 58, 48, 50).oval(64, 58, 25, 29, on=0).poly((44, 58), (84, 58), (80, 128), (48, 128), on=0).poly((18, 70), (42, 74), (50, 116), (26, 118)).poly((110, 70), (86, 74), (78, 116), (102, 118))
    for x, y in ((29, 52), (40, 30), (64, 20), (88, 30), (99, 52), (33, 82), (95, 82)):
        s.oval(x, y, 3.4, 3.4, on=0)
    out['rider'] = brass(s.im, metal=(172, 160, 146))
    s = Shape().oval(64, 64, 56, 56).oval(64, 64, 43, 43, on=0)
    for i in range(4):
        a = math.pi * i / 4
        s.line((64 - 48 * math.cos(a), 64 - 48 * math.sin(a)), (64 + 48 * math.cos(a), 64 + 48 * math.sin(a)), w=6)
    out['cart'] = brass(s.oval(64, 64, 14, 14).oval(64, 64, 5, 5, on=0).im, metal=(168, 128, 82))
    s = Shape().curve((6, 64), (64, 4), (122, 64), w=8).curve((6, 64), (64, 124), (122, 64), w=8).oval(64, 64, 21, 21).oval(64, 64, 8, 12, on=0)
    out['scout'] = brass(s.im)
    s = Shape().poly((22, 122), (28, 48), (100, 48), (106, 122))
    s.poly((18, 12), (36, 12), (36, 26), (46, 26), (46, 12), (82, 12), (82, 26), (92, 26), (92, 12), (110, 12), (110, 44), (18, 44))
    out['wall'] = brass(s.poly((50, 122), (50, 88), (64, 68), (78, 88), (78, 122), on=0).im, metal=(158, 152, 146))
    # What one does in a fight.
    steel = (176, 170, 164)
    s = Shape().poly((55, 40), (73, 40), (76, 6), (64, -4), (52, 6)).poly((34, 40), (94, 40), (90, 50), (38, 50)).poly((59, 50), (69, 50), (70, 72), (58, 72)).oval(64, 77, 8, 8)
    s.curve((14, 98), (64, 132), (114, 98), w=9).curve((30, 84), (64, 106), (98, 84), w=5)
    out['heavy'] = brass(s.turned(-20).im, [(64, 77, 4)], metal=(206, 150, 84))
    s = Shape().poly((58, 6), (70, 24), (69, 74), (57, 74)).poly((48, 72), (80, 72), (78, 80), (50, 80)).poly((58, 80), (69, 80), (68, 110), (59, 110)).oval(63.5, 115, 7, 7).oval(63.5, 115, 3, 3, on=0).turned(-45)
    s.line((14, 74), (40, 48), w=4).line((26, 92), (48, 70), w=4).line((52, 104), (70, 86), w=4)
    out['knife'] = brass(s.im, metal=steel)
    s = shield(64, 8, 96, 114)
    s.line((64, 14), (64, 116), w=4, on=90).line((20, 46), (108, 46), w=4, on=90).oval(64, 46, 15, 15).oval(64, 46, 15, 15, on=200)
    out['guard'] = brass(s.im, [(64, 46, 8)], metal=(168, 150, 120))
    s = hood()
    for y in (74, 90, 106):
        s.line((0, y + 6), (54, y - 6), w=5, on=0).line((128, y - 4), (82, y + 4), w=5, on=0)
    out['vanish'] = brass(s.im, metal=(128, 124, 150))
    s = Shape().curve((14, 40), (30, 112), (112, 84), w=9).curve((18, 38), (40, 104), (112, 90), w=13).poly((92, 62), (124, 58), (126, 116), (94, 104)).oval(13, 36, 8, 6)
    s.curve((44, 36), (62, 26), (80, 36), w=5).curve((36, 18), (62, 4), (88, 18), w=5)
    out['horn'] = brass(s.im, metal=(196, 156, 92))
    s = Shape().poly((26, 124), (26, 46), (102, 46), (102, 124)).oval(64, 46, 38, 38)
    for x in (45, 64, 83):
        s.line((x, 14), (x, 124), w=2.4, on=60)
    bar = Shape().poly((4, 66), (124, 54), (124, 76), (4, 88)).oval(20, 76, 4, 4, on=60).oval(108, 65, 4, 4, on=60)
    out['bar'] = brass(s.over(bar).im, metal=(166, 124, 82))
    s = Shape().oval(64, 84, 38, 38).poly((52, 24), (76, 24), (78, 54), (50, 54)).poly((46, 18), (82, 18), (82, 28), (46, 28)).poly((54, 4), (74, 4), (72, 18), (56, 18))
    s.poly((34, 76), (94, 76), (92, 80), (36, 80), on=80)
    out['drink'] = brass(s.im, [(64, 96, 13)], metal=(150, 156, 132))
    s = Shape().poly((40, 10), (72, 10), (72, 62), (100, 76), (116, 90), (116, 104), (40, 104)).poly((40, 104), (116, 104), (116, 114), (64, 114), (62, 108), (56, 116), (38, 116))
    s.line((40, 24), (72, 24), w=4, on=80).line((4, 40), (30, 40), w=5).line((10, 62), (30, 62), w=5).line((4, 84), (30, 84), w=5)
    out['leap'] = brass(s.im, metal=(158, 116, 76))
    # Iron: three cast bars in a stack, so that it reads as metal and not as anything rolled.
    def bar(x, y):
        s = Shape().poly((x - 31, y + 18), (x - 24, y - 3), (x + 24, y - 3), (x + 31, y + 18))
        return s.poly((x - 23, y - 7), (x - 13, y - 21), (x + 13, y - 21), (x + 23, y - 7))
    stack = bar(33, 96).over(bar(95, 96)).over(bar(64, 52))
    out['iron'] = brass(stack.im, metal=(196, 204, 218))
    # Arms on the racks, and who bears them.
    out['spear'] = brass(Shape().line((64, 34), (64, 126), w=6).poly((64, 0), (76, 24), (68, 42), (60, 42), (52, 24)).line((54, 46), (74, 46), w=5).turned(-35).im)
    out['bow'] = brass(Shape().curve((40, 4), (122, 64), (40, 124), w=9).line((40, 4), (40, 124), w=2.4).im)
    s = Shape().poly((61, 22), (67, 22), (70, 128), (58, 128)).poly((64, -4), (72, 24), (56, 24)).poly((50, 96), (78, 96), (72, 108), (56, 108))
    out['lance'] = brass(s.poly((68, 30), (112, 38), (88, 48), (112, 60), (68, 58)).turned(-20).im)
    s = Shape().line((64, 30), (64, 128), w=5).poly((64, -6), (70, 14), (68, 38), (60, 38), (58, 14)).poly((60, 40), (40, 26), (46, 46)).poly((68, 40), (88, 26), (82, 46))
    out['pike'] = brass(s.turned(-35).im, metal=(182, 168, 140))
    def crossbow():
        return Shape().line((64, 8), (64, 122), w=11).curve((6, 46), (64, 2), (122, 46), w=9).line((6, 46), (64, 66), (122, 46), w=2.4).poly((58, 98), (40, 118), (48, 122), (64, 106)).oval(64, 12, 9, 6)
    out['crossbow'] = brass(crossbow().turned(-20).im, metal=(178, 132, 84))
    def sword():
        s = Shape().poly((57, 84), (71, 84), (71, 16), (64, -2), (57, 16)).poly((36, 82), (92, 82), (90, 91), (38, 91)).poly((60, 91), (68, 91), (68, 114), (60, 114)).oval(64, 119, 7, 7)
        return s.line((64, 14), (64, 80), w=2, on=90)
    out['sword'] = brass(sword().turned(-40).im, metal=steel)
    def harness():
        s = Shape().poly((42, 14), (54, 22), (74, 22), (86, 14), (104, 26), (98, 58), (92, 74), (94, 84), (34, 84), (36, 74), (30, 58), (24, 26))
        s.poly((32, 88), (96, 88), (104, 116), (72, 106), (64, 120), (56, 106), (24, 116))
        return s.line((64, 26), (64, 82), w=3, on=100).line((40, 46), (62, 60), w=2.4, on=110).line((88, 46), (66, 60), w=2.4, on=110).line((30, 98), (98, 98), w=2, on=90)
    out['armour'] = brass(harness().im, metal=(182, 178, 174))
    def helm(plume=False):
        s = Shape()
        if plume:
            s.curve((64, 18), (108, 4), (118, 54), w=13).curve((68, 18), (98, 10), (108, 44), w=10)
        t = Shape().poly((32, 30), (46, 12), (82, 12), (96, 30), (98, 78), (88, 104), (64, 118), (40, 104), (30, 78))
        t.line((34, 50), (94, 50), w=5, on=0).line((64, 20), (64, 112), w=3, on=110)
        for x in (50, 57, 71, 78):
            for y in (72, 82, 92):
                t.oval(x, y, 1.9, 1.9, on=0)
        return s.over(t) if plume else t
    out['knight'] = brass(helm(True).im, metal=(184, 180, 176))
    a, b = Shape().poly((58, 88), (70, 88), (70, 10), (64, -4), (58, 10)).poly((40, 86), (88, 86), (86, 94), (42, 94)).line((64, 94), (64, 122), w=8).turned(40), shield(60, 44, 58, 74)
    b.line((60, 48), (60, 112), w=3, on=100).poly((60, 58), (69, 72), (60, 86), (51, 72), on=110)
    out['swordsman'] = brass(a.over(b).im, metal=(180, 172, 162))
    # A brimmed helmet before two crossed pikes.
    s = Shape()
    for k in (-1, 1):
        s.line((64 - 46 * k, 126), (64 + 40 * k, 14), w=5).poly((64 + 50 * k, -6), (64 + 46 * k, 20), (64 + 34 * k, 12))
    pot = Shape().poly((36, 76), (40, 54), (52, 42), (64, 38), (76, 42), (88, 54), (92, 76)).poly((14, 88), (32, 74), (96, 74), (114, 88), (92, 94), (36, 94)).line((64, 40), (64, 74), w=3, on=110)
    out['pikeman'] = brass(s.over(pot).im, metal=(182, 160, 122))
    s = crossbow().turned(0)
    out['crossbowman'] = brass(s.over(Shape().poly((44, 128), (46, 104), (52, 90), (64, 84), (76, 90), (82, 104), (84, 128)).poly((54, 104), (74, 104), (72, 120), (56, 120), on=0)).im, metal=(178, 140, 96))
    # The four crafts: a hand's light, a flame, a dome, a skull.
    s = Shape().poly((56, 128), (56, 70), (72, 70), (72, 128))
    for i in range(12):
        t = math.pi * i / 6
        s.line((64 + 26 * math.cos(t), 42 + 26 * math.sin(t)), (64 + (40 if i % 2 else 34) * math.cos(t), 42 + (40 if i % 2 else 34) * math.sin(t)), w=5)
    out['mender'] = brass(s.oval(64, 42, 20, 20).oval(64, 42, 10, 10, on=120).im, [(64, 42, 7)], metal=(206, 170, 96))
    s = Shape().poly((64, 0), (82, 28), (98, 48), (104, 78), (92, 106), (64, 122), (36, 106), (24, 78), (34, 52), (46, 58), (50, 30))
    out['pyromancer'] = brass(s.poly((66, 56), (80, 80), (78, 102), (64, 112), (50, 102), (48, 84), (58, 78), on=0).poly((64, 82), (71, 95), (64, 107), (57, 95)).im, metal=(206, 104, 58))
    s = Shape().oval(64, 74, 58, 58).oval(64, 74, 47, 47, on=0).poly((0, 98), (128, 98), (128, 140), (0, 140), on=0).poly((2, 92), (126, 92), (126, 104), (2, 104))
    out['warder'] = brass(s.oval(64, 52, 9, 9).poly((52, 92), (56, 62), (72, 62), (76, 92)).im, [(64, 24, 7)], metal=(130, 142, 176))
    s = Shape().oval(64, 50, 44, 44).poly((40, 78), (88, 78), (84, 114), (44, 114)).oval(46, 54, 11, 13, on=0).oval(82, 54, 11, 13, on=0).poly((64, 68), (71, 82), (57, 82), on=0)
    for x in (54, 64, 74):
        s.line((x, 92), (x, 114), w=3, on=0)
    out['gravecaller'] = brass(s.im, metal=(170, 176, 148))
    # Cold: a flake. Lightning: a bolt out of a claw.
    s = Shape()
    for i in range(6):
        t = math.pi * i / 3 + math.pi / 6
        at = lambda r, a=0.0: (64 + r * math.cos(t) + a * math.sin(t), 64 + r * math.sin(t) - a * math.cos(t))
        s.line(at(0), at(60), w=8)
        for r, long in ((26, 15), (42, 12)):
            s.line(at(r), at(r + long, long), w=6).line(at(r), at(r + long, -long), w=6)
    out['cryomancer'] = brass(s.oval(64, 64, 13, 13).im, [(64, 64, 6)], metal=(150, 190, 214))
    s = Shape().poly((78, 0), (30, 70), (58, 70), (44, 128), (100, 50), (70, 50), (92, 0))
    out['stormcaller'] = brass(s.im, metal=(170, 156, 216))
    # Against walls: a ladder over battlements, a ram's head on its log, a tower on wheels, a catapult about to throw.
    wall = Shape().poly((0, 128), (0, 66), (22, 66), (22, 82), (42, 82), (42, 66), (64, 66), (64, 82), (86, 82), (86, 66), (106, 66), (106, 82), (128, 82), (128, 128))
    s = Shape().line((44, 134), (58, -4), w=8).line((84, 134), (86, -4), w=8)
    for y in range(8, 130, 17):
        s.line((57 - y * .1, y), (86, y), w=6)
    out['ladder'] = brass(wall.over(s).im, metal=(180, 146, 98))
    s = Shape().line((-4, 34), (74, 58), w=30).oval(84, 62, 27, 25).poly((90, 44), (122, 66), (124, 84), (108, 90), (84, 84))
    s.line((16, 26), (10, 52), w=5, on=0).line((44, 34), (38, 62), w=5, on=0).oval(100, 64, 4, 4, on=0)
    horn = Shape().curve((74, 44), (40, 58), (62, 92), w=15).curve((62, 92), (84, 106), (92, 84), w=11)
    out['ram'] = brass(s.over(horn).im, metal=(150, 146, 148))
    s = Shape().poly((28, 112), (36, 20), (92, 20), (100, 112)).poly((30, 26), (30, 2), (44, 2), (44, 12), (57, 12), (57, 2), (71, 2), (71, 12), (84, 12), (84, 2), (98, 2), (98, 26))
    s.line((34, 48), (94, 48), w=4, on=0).line((31, 78), (97, 78), w=4, on=0).poly((54, 104), (54, 88), (64, 82), (74, 88), (74, 104), on=0)
    s.line((94, 48), (130, 40), w=8).oval(40, 118, 13, 13).oval(88, 118, 13, 13).oval(40, 118, 4, 4, on=0).oval(88, 118, 4, 4, on=0)
    out['siegetower'] = brass(s.im, metal=(172, 134, 92))
    s = Shape().line((4, 96), (124, 96), w=13).line((78, 92), (78, 34), w=11).line((78, 40), (22, 90), w=7).line((78, 44), (112, 92), w=7)
    s.line((62, 92), (16, 36), w=9).oval(12, 28, 17, 17).oval(28, 112, 14, 14).oval(100, 112, 14, 14).oval(28, 112, 4, 4, on=0).oval(100, 112, 4, 4, on=0).oval(12, 28, 9, 9, on=0)
    out['catapult'] = brass(s.im, metal=(168, 138, 100))
    return out


def middled(im):
    """In a square, its ink in the middle whatever empty room its drawing has round it."""
    side = max(im.size)
    l, t, r, b = im.getchannel('A').point(lambda a: 255 * (a > 40)).getbbox()
    square = Image.new('RGBA', (side, side))
    square.paste(im, ((side - l - r) // 2, (side - t - b) // 2))
    return square


def lit(im, by):
    """Lighter by so much: what is dark on the map must not be the weakest in a row of goods."""
    a = np.asarray(im).astype(float)
    a[..., :3] = np.clip(a[..., :3] * by, 0, 255)
    return Image.fromarray(a.astype('uint8'))


def save(name, im):
    """In a square of 192 at most, so that a frame round it cuts nothing off."""
    if sys.argv[2:] and name not in sys.argv[2:]:
        return
    square = middled(im)
    side = square.width
    if side > 192:
        square = square.resize((192, 192), Image.LANCZOS)
    square.save(os.path.join(OUT, name + '.webp'), quality=88, method=6)


os.makedirs(OUT, exist_ok=True)
for name, kind in (('house', 'HOUSE'), ('hall', 'HALL'), ('barracks', 'BARRACKS'), ('stable', 'STABLE'), ('camp', 'CAMP'),
                   ('quarry', 'QUARRY'), ('store', 'STORE')):
    save(name, graded(house(kind)))
farm = tuple(map(int, re.search(r'farm_cut\(\) -> \w+\.Cut \{ \w+\.Cut \{ ' + NUM, src).groups()))
save('farm', graded(cut(farm)))
for name, kind, i in (('wood', 'FELLED_CUTS', 0), ('gold', 'GOLD_CUTS', 3), ('stone', 'STONE_CUTS', 0), ('food', 'BERRY_CUTS', 0)):
    save(name, lit(graded(cut(table(kind)[i])), {'wood': 1.4, 'food': 1.7}.get(name, 1)))
shrine = tuple(map(int, re.search(r'fn shrine_cut\(\) -> \w+\.Cut \{ \w+\.Cut \{ ' + NUM, src).groups()))
save('shrine', graded(cut(shrine)))
for name, im in emblems().items():
    save(name, im)
