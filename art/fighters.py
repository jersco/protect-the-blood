"""Draws those who fight inside the houses, as large as the rooms: walking, striking and falling, five ways round (the
game turns three of them over for the other three). They are a sheet of their own, held only while there is a fight.

    python3 fighters.py RENDERER WORK SHEET_WEBP TABLE_BLOOD [--reuse] [--few]"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

import job
import mats
import people
import rooms
from mesh import Model, v

PI = np.pi
PPU = rooms.PPU
WIDE = 4096
# South, south-east, east, north-east, north, as the screen shows them.
WAYS = [PI / 4 - k * PI / 4 for k in range(5)]
STRIKE = (1, 2, 3, 4, 6)
FALL = (0.42, 0.8, 1.0)
# Dark cloth in a dark house: the assassin gets a colder and brighter light than the others.
MOON = dict(rooms.FOLK, color=(2.0, 1.95, 2.1), env=(0.52, 0.56, 0.78), zenith=(0.3, 0.34, 0.5))
CAST = ['assassin', 'king', 'spearman', 'archer', 'servant']
# Idle, eight steps, the five of a blow, the three of a fall.
POSES = 17


def swayed(m, lean, hip=0.235):
    """What hangs from the shoulders goes with a body that leans."""
    for mat, (verts, _, _) in m.parts.items():
        for k, vs in enumerate(verts):
            vs = vs.copy()
            vs[:, 0] += -np.tan(lean) * np.maximum(vs[:, 1] - hip, 0)
            verts[k] = vs
    return m


def tipped(m, angle):
    """Turned about the heels, onto the back."""
    c, s = np.cos(angle), np.sin(angle)
    rot = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
    for mat, (verts, _, _) in m.parts.items():
        for k, vs in enumerate(verts):
            vs = vs.copy()
            pos = vs[:, 0:3] @ rot.T
            pos[:, 1] += 0.06 * np.sin(angle)
            vs[:, 0:3], vs[:, 3:6] = pos, vs[:, 3:6] @ rot.T
            verts[k] = vs
    return m


def blade(m, man, long, wide=0.012, guard=None):
    """Something with an edge in the right hand, as it points."""
    a = man.points + 0.5
    d = v(np.sin(a), -np.cos(a), 0)
    h = man.hands[1]
    m.beam('leather', h - d * 0.03, h + d * 0.02, 0.014)
    if guard:
        side = v(-d[1], d[0], 0)
        m.beam(guard, h + d * 0.022 - side * 0.034, h + d * 0.022 + side * 0.034, 0.011)
    m.capsule('steel', h + d * 0.02, h + d * long, wide, 0.002)


def body(who, pose, step):
    """One of the cast; `pose` is idle, walk or slash."""
    m = Model()
    if who == 'assassin':
        dark = lambda n: 'night_cloth' if n in ('own', 'linen', 'wool_dark', 'leather') else n
        man = people.man(pose, step, seed=0)
        m.merge(man, rename=dark)
        cloth = Model()
        rooms.cloak(cloth, 'night_cloth', low=0.05, gap=0.8, wide=0.13)
        m.merge(swayed(cloth, man.lean))
        x, y, _ = man.head
        m.ball('night_cloth', v(x - 0.014, y + 0.008, 0), 0.062, 0.062, 0.058, sides=12, rings=9)
        m.cone('night_cloth', v(x - 0.045, y + 0.022, 0), 0.036, 0.06, 8)
        m.ball('void', v(x + 0.024, y - 0.002, 0), 0.034, 0.036, 0.032, sides=10, rings=7)
        blade(m, man, 0.15)
        # a scarf, the one thing of colour on them, that flies behind
        for i in range(9):
            a = 2 * PI * i / 9
            m.ball('own', v(x - 0.006 + np.cos(a) * 0.045, y - 0.05, np.sin(a) * 0.05), 0.022, 0.018, 0.022, sides=7, rings=5)
        back = 0.10 if pose == 'idle' else 0.17
        for side in (-0.02, 0.03):
            m.poly('own', [v(x - 0.05, y - 0.04, side - 0.02), v(x - 0.05, y - 0.04, side + 0.02), v(x - 0.05 - back, y - 0.24 + back * 0.7, side * 2.4 + 0.02), v(x - 0.05 - back, y - 0.24 + back * 0.7, side * 2.4 - 0.02)], out=v(-1, 0.6, 0))
            m.poly('own', [v(x - 0.05, y - 0.04, side - 0.02), v(x - 0.05, y - 0.04, side + 0.02), v(x - 0.05 - back, y - 0.24 + back * 0.7, side * 2.4 + 0.02), v(x - 0.05 - back, y - 0.24 + back * 0.7, side * 2.4 - 0.02)], out=v(1, -0.6, 0))
        # the other knife
        h = man.hands[-1]
        m.capsule('steel', h, h + v(0.1, -0.02, 0), 0.01, 0.002)
        return m
    if who == 'king':
        man = people.man(pose, step, seed=0)
        m.merge(man)
        x, y, _ = man.head
        m.ball('wool', v(x + 0.034, y - 0.034, 0), 0.026, 0.036, 0.03, sides=9, rings=7)
        rooms.crown(m, y + 0.03, x)
        cloth = Model()
        rooms.cloak(cloth, 'own', collar='fleece')
        m.merge(swayed(cloth, man.lean))
        blade(m, man, 0.3, 0.014, 'gilt')
        return m
    if who == 'spearman':
        man = people.man({'idle': 'guard', 'walk': 'spear', 'slash': 'stab'}[pose], step)
        m.merge(man)
        cloth = Model()
        rooms.cloak(cloth, 'own', low=0.10, gap=1.5, wide=0.105)
        m.merge(swayed(cloth, man.lean))
        return m
    if who == 'archer':
        m.merge(people.man({'idle': 'bow', 'walk': 'bow', 'slash': 'shoot'}[pose], step))
        return m
    m.merge(people.man('idle' if pose == 'slash' else pose, 0 if pose == 'slash' else step, seed=2), rename=lambda n: 'wool' if n == 'own' else n)
    if pose != 'walk':
        for a, b in ((0.10, 0.24), (0.24, 0.36)):
            m.poly('linen', [v(0.072, a, -0.045), v(0.072, a, 0.045), v(0.07, b, 0.04), v(0.07, b, -0.04)], out=(1, 0, 0))
    return m


def picture(who, n):
    if n == 0: return body(who, 'idle', 0)
    if n < 9: return body(who, 'walk', n - 1)
    if n < 14: return body(who, 'slash', STRIKE[n - 9])
    return tipped(body(who, 'idle', 0), FALL[n - 14] * PI / 2)


def drawn():
    """What is painted and not modelled, by name: straight picture and foot."""
    out = {}
    big = 4

    def of(name, wide, high, foot, paint):
        im = Image.new('RGBA', (wide * big, high * big), (0, 0, 0, 0))
        paint(ImageDraw.Draw(im), big)
        out[name] = (np.asarray(im.resize((wide, high), Image.LANCZOS)), foot[0], foot[1])

    of('bar', 60, 10, (30, 5), lambda d, k: (d.rounded_rectangle([0, 0, 60 * k - 1, 10 * k - 1], 3 * k, fill=(10, 8, 10, 215))))
    for i in range(1, 13):
        of('life%d' % i, 58, 6, (29, 3), lambda d, k, i=i: d.rounded_rectangle([1 * k, 0, (1 + 56 * i / 12) * k, 6 * k - 1], 2 * k, fill=(255, 255, 255, 255)))
    of('seen', 16, 40, (8, 39), lambda d, k: (d.polygon([(2 * k, 1 * k), (14 * k, 1 * k), (10 * k, 25 * k), (6 * k, 25 * k)], fill=(255, 255, 255, 255)),
                                              d.ellipse([4 * k, 29 * k, 12 * k, 37 * k], fill=(255, 255, 255, 255))))
    yy, xx = np.mgrid[0:80, 0:160]
    turn = np.arctan2((yy - 40) * 2.0, xx - 80.0)
    d = np.hypot((xx - 80) / 70.0, (yy - 40) / 35.0)
    edge = 0.62 + 0.10 * np.sin(turn * 3 + 1) + 0.07 * np.sin(turn * 7 + 2) + 0.04 * np.sin(turn * 13)
    a = np.clip((edge - d) * 9, 0, 1) * 0.86
    red = np.zeros((80, 160, 4)); red[..., 0], red[..., 1], red[..., 2], red[..., 3] = 70, 8, 10, a * 255
    out['blood'] = (red.astype(np.uint8), 80, 40)
    # a blow through the air, one for each way: a crescent on the floor's slant, waist high
    side = 240
    yy, xx = np.mgrid[0:side, 0:side]
    # back to the floor's own axes
    sx, sy = (xx - side / 2) / (PPU * 0.70710678), (yy - side / 2) * 2 / (PPU * 0.70710678)
    fx, fz = (sx + sy) / 2, (sy - sx) / 2
    r, th = np.hypot(fx, fz), np.arctan2(fz, fx)
    for k, way in enumerate(WAYS):
        off = (th - way + PI) % (2 * PI) - PI
        a = np.exp(-((r - 0.30) / 0.045) ** 2) * np.clip((1.05 - np.abs(off)) * 1.6, 0, 1) * np.clip(0.35 + (off + 1.05) / 2.1, 0, 1)
        px = np.zeros((side, side, 4)); px[..., :3] = 255; px[..., 3] = a * 225
        out['arc%d' % k] = (px.astype(np.uint8), side // 2, side // 2)
        # what a guard looks over, kept at a quarter of its size
        big_side = 330
        yy2, xx2 = np.mgrid[0:big_side, 0:big_side]
        sx2, sy2 = (xx2 - big_side / 2) * 4 / (PPU * 0.70710678), (yy2 - big_side / 2) * 8 / (PPU * 0.70710678)
        gx, gz = (sx2 + sy2) / 2, (sy2 - sx2) / 2
        r2, off2 = np.hypot(gx, gz), (np.arctan2(gz, gx) - way + PI) % (2 * PI) - PI
        # nine cells of 0.14
        a = np.clip((1.26 - r2) * 6, 0, 1) * np.clip((PI / 3 - np.abs(off2)) * 12, 0, 1) * (0.34 - 0.16 * r2)
        px = np.zeros((big_side, big_side, 4)); px[..., :3] = 255; px[..., 3] = np.clip(a, 0, 1) * 255
        out['cone%d' % k] = (px.astype(np.uint8), big_side // 2, big_side // 2)
        # an arrow in the air
        im = Image.new('RGBA', (90 * big, 90 * big), (0, 0, 0, 0))
        q = ImageDraw.Draw(im)
        ux, uy = np.cos(way) - np.sin(way), (np.cos(way) + np.sin(way)) / 2
        n = np.hypot(ux, uy) or 1
        far = 36 * n / 1.42
        ux, uy = ux / n * far, uy / n * far
        c = 45
        q.line([((c - ux) * big, (c - uy) * big), ((c + ux) * big, (c + uy) * big)], fill=(214, 190, 150, 255), width=3 * big)
        q.line([((c - ux) * big, (c - uy) * big), ((c - ux * 0.7) * big, (c - uy * 0.7) * big)], fill=(240, 236, 226, 255), width=6 * big)
        q.line([((c + ux * 0.8) * big, (c + uy * 0.8) * big), ((c + ux) * big, (c + uy) * big)], fill=(225, 230, 240, 255), width=5 * big)
        out['arrow%d' % k] = (np.asarray(im.resize((90, 90), Image.LANCZOS)), 45, 45)
    return out


def tight(px, ox, oy):
    ys, xs = np.nonzero(px[..., 3] > 2)
    x0, x1, y0, y1 = max(xs.min() - 1, 0), xs.max() + 2, max(ys.min() - 1, 0), ys.max() + 2
    return px[y0:y1, x0:x1], int(ox - x0), int(oy - y0)


def table(places, size):
    cut = lambda n, grow=1: 'life.Cut { x: %du16, y: %du16, w: %du16, h: %du16, foot_x: %di16, foot_y: %di16%s }' % (*places[n], ', grow: %du8' % grow if grow > 1 else '')
    def many(name, doc, cuts):
        return ['/// ' + doc, 'pub const %s: [life.Cut; %d] = [' % (name, len(cuts))] + ['    ' + c for c in cuts] + [']', '']
    out = ['/// Made by art/fighters.py: those who fight inside the houses, cut from assets/fighters.webp.', 'namespace realm', '',
           'pub fn fighters_sheet() -> life.Sheet { life.Sheet { source: "asset:fighters.webp", wide: %du32, high: %du32, px: 0.5f32 } }' % size, '',
           '/// How many pictures there are of somebody looking one way: standing, eight steps, five of a blow, three of a fall.',
           'pub const POSES: u64 = %du64' % POSES, '']
    out += many('FIGHTERS', 'Assassin, king, spearman, archer, servant; each looking south, south-east, east, north-east and north.',
                [cut('%s.%d.%d' % (w, k, n)) for w in CAST for k in range(5) for n in range(POSES)])
    out += many('ARCS', 'A blow through the air, for the same five ways.', [cut('arc%d' % k) for k in range(5)])
    out += many('CONES', 'What a guard looks over.', [cut('cone%d' % k, 4) for k in range(5)])
    out += many('ARROWS', 'An arrow on its way.', [cut('arrow%d' % k) for k in range(5)])
    out += many('LIVES', 'What is left of somebody\'s life, in twelfths.', [cut('life%d' % k) for k in range(1, 13)])
    out += ['pub fn bar_cut() -> life.Cut { %s }' % cut('bar'), 'pub fn blood_cut() -> life.Cut { %s }' % cut('blood'),
            '/// Over whoever has seen something.', 'pub fn seen_cut() -> life.Cut { %s }' % cut('seen'), '']
    return '\n'.join(out)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    reuse, few = '--reuse' in sys.argv, '--few' in sys.argv
    renderer, work, sheet_path, table_path = args[:4]
    os.makedirs(work, exist_ok=True)
    library = mats.Library(mats.CHOSEN, os.path.join(work, 'tex'))
    library.made['own'] = dict(library.material('own'), tint=rooms.CLOTH)
    size, foot = 400, (200, 270)
    names = [(w, k, n) for w in CAST for k in range(5) for n in range(POSES)]
    if few:
        names = [(w, k, n) for w in CAST for k, n in ((0, 0), (1, 3), (1, 10), (1, 12), (2, 12), (3, 6), (4, 0), (1, 14), (1, 16))]
    cells = {}
    for w in CAST:
        mine = [(k, n) for x, k, n in names if x == w]
        shots = []
        models = {}
        for k, n in mine:
            if n not in models: models[n] = picture(w, n)
            shots.append(job.Shot(size, size, foot, PPU, MOON if w == 'assassin' else rooms.FOLK, spp=64, denoise=2).add(models[n], (0, 0, 0), -WAYS[k]))
        if not (reuse and os.path.exists(os.path.join(work, w, 'frames/f%d.png' % (len(shots) - 1)))):
            job.render(renderer, work, w, shots, library)
        yy, xx = np.mgrid[0:size, 0:size]
        for i, (k, n) in enumerate(mine):
            rgb, a = rooms.shot_of(os.path.join(work, w), i)
            d = np.hypot((xx - foot[0]) / 44.0, (yy - foot[1]) / 22.0)
            under = np.clip(1.15 - d, 0, 1) ** 1.4 * (0.62 if n < 14 else 0.0)
            both = a + under * (1 - a)
            rgb = rgb * (a / np.maximum(both, 1e-4))[..., None]
            cells['%s.%d.%d' % (w, k, n)] = rooms.trim(rgb, both, *foot)
    if few:
        wide = max(c[0].shape[1] for c in cells.values()); high = max(c[0].shape[0] for c in cells.values())
        back = Image.new('RGBA', (wide * 9, high * len(CAST)), (52, 46, 44, 255))
        for i, (w, k, n) in enumerate(names):
            px, ox, oy = cells['%s.%d.%d' % (w, k, n)]
            back.alpha_composite(Image.fromarray(px), ((i % 9) * wide, (i // 9) * high + high - px.shape[0]))
        back.convert('RGB').save(os.path.join(work, 'few.png'))
        return
    for name, (px, ox, oy) in drawn().items(): cells[name] = tight(px, ox, oy)
    x = y = 2
    row, places = 0, {}
    for name, (px, ox, oy) in sorted(cells.items(), key=lambda c: (-c[1][0].shape[0], c[0])):
        h, w = px.shape[:2]
        if x + w + 2 > WIDE:
            x, y, row = 2, y + row + 3, 0
        places[name] = (x, y, w, h, ox, oy)
        x += w + 3
        row = max(row, h)
    image = np.zeros((y + row + 2, WIDE, 4), np.uint8)
    for name, (px, _, _) in cells.items():
        x, y, w, h, _, _ = places[name]
        image[y:y + h, x:x + w] = px
    image = Image.fromarray(image)
    image.save(sheet_path, 'WEBP', quality=88, method=6)
    back = Image.new('RGBA', image.size, (52, 46, 44, 255))
    back.alpha_composite(image)
    back.convert('RGB').save(os.path.join(work, 'fighters.png'))
    open(table_path, 'w').write(table(places, image.size))
    print('%d pictures in %dx%d, %.2f MB file' % (len(places), *image.size, os.path.getsize(sheet_path) / 1e6))


if __name__ == '__main__':
    main()
