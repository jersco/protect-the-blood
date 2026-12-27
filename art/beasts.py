"""Draws what is met on the open land: wolves, outlaws, the dead of the barrows and the troll, in the same poses and the
same five ways round as those who fight inside the houses (fighters.py). A sheet of their own.

    python3 beasts.py RENDERER WORK SHEET_WEBP TABLE_BLOOD [--reuse] [--few]"""
import os
import sys

import numpy as np
from PIL import Image

import fighters as F
import job
import mats
import people
import rooms
from mesh import Model, v

PI = np.pi
CAST = ['wolf', 'outlaw', 'dead', 'troll']
OPEN = dict(rooms.FOLK, color=(1.55, 1.36, 1.2), env=(0.40, 0.42, 0.50), zenith=(0.18, 0.20, 0.30))
MORE = {
    'pelt': mats.M((mats.T.mottled, dict(tone=(84, 82, 84), seed=121, freq=12, strength=0.6)), 2.4, bump=1.2),
    'pelt_dark': mats.M((mats.T.mottled, dict(tone=(44, 43, 48), seed=122, freq=12, strength=0.5)), 2.4, bump=1.2),
    'pelt_pale': mats.M((mats.T.mottled, dict(tone=(142, 134, 122), seed=123, freq=12, strength=0.4)), 2.4, bump=1.0),
    'grave': mats.M((mats.T.mottled, dict(tone=(126, 138, 122), seed=124, freq=9, strength=0.5)), 2.6, bump=0.8),
    'bone': mats.M((mats.T.mottled, dict(tone=(196, 186, 158), seed=125, freq=9, strength=0.4)), 2.6),
    'rust': mats.M((mats.T.mottled, dict(tone=(82, 62, 50), seed=126, freq=14, strength=0.7)), 3.0, rough=0.7),
    'shroud': mats.M((mats.T.cloth, dict(seed=127)), 3.0, tint=(74, 78, 74)),
    'stoneskin': mats.M((mats.T.mottled, dict(tone=(104, 108, 98), seed=128, freq=6, strength=0.6)), 1.6, bump=1.8),
    'ember': mats.M(mats.FLAT, tint=(255, 150, 40), glow=2.4),
    'cold': mats.M(mats.FLAT, tint=(120, 196, 255), glow=2.8),
}


def limb(q, mat, root, angle, bend, long, thick):
    """A leg of a beast: down, and forward by `angle`; the lower half goes back by `bend`."""
    knee = root + v(np.sin(angle), -np.cos(angle), 0) * long * 0.5
    foot = knee + v(np.sin(angle - bend), -np.cos(angle - bend), 0) * long * 0.5
    q.capsule(mat, root, knee, thick, thick * 0.6)
    q.capsule(mat, knee, foot, thick * 0.55, thick * 0.42)
    q.capsule('pelt_dark', foot, foot + v(0.026, -0.003, 0), thick * 0.5, thick * 0.36)


def wolf(pose, step):
    m = Model()
    phase = 2 * PI * step / 8
    # crouched, sprung, jaws shut on it, and back: height, how far forward, how the body tips, how wide the jaws are
    low, far, tip, jaws = 0.0, 0.0, 0.0, 0.12
    if pose == 'walk':
        low, tip = 0.014 * np.sin(phase * 2), 0.10 * np.sin(phase)
    if pose == 'slash':
        low, far, tip, jaws = {1: (-0.05, -0.04, -0.12, 0.3), 2: (-0.075, -0.07, -0.2, 0.55), 3: (0.05, 0.1, 0.34, 0.75), 4: (0.03, 0.15, 0.16, 0.05), 6: (0.0, 0.05, 0.05, 0.2)}[step]
    body = v(far, 0.215 + low, 0)
    ahead = v(np.cos(tip), np.sin(tip), 0)
    front, back = body + ahead * 0.12, body - ahead * 0.13
    m.capsule('pelt', back, front + v(0, 0.006, 0), 0.058, 0.076, sides=14)
    m.ball('pelt', front + v(0.014, 0.012, 0), 0.082, 0.088, 0.072, sides=14, rings=10, lumpy=0.12, seed=3)
    m.ball('pelt_pale', front + v(0.03, -0.038, 0), 0.05, 0.05, 0.046, sides=10, rings=8, lumpy=0.1, seed=4)
    # the ruff and the ridge of the back, on end
    for i in range(11):
        t = i / 10
        p = back + (front - back) * t + v(0, 0.052 + 0.03 * t, 0)
        m.cone('pelt_dark', p, 0.026 + 0.010 * t, 0.034 + 0.016 * t, 6)
    for x, (at, lag) in enumerate(((front, 0.0), (back, PI * 0.8))):
        for side, shift in ((-1, 0.0), (1, 0.7)):
            if pose == 'walk':
                a, b = 0.95 * np.sin(phase + lag + shift), 1.2 * max(0.0, np.cos(phase + lag + shift))
            elif pose == 'slash' and step in (3, 4):
                a, b = (1.15, 0.5) if x == 0 else (-0.7, 0.1)
            else:
                a, b = (0.12 * side, 0.1) if x == 0 else (0.3, 0.62)
            limb(m, 'pelt', at + v(-0.01, -0.02, side * 0.045), a, b if x == 0 else -b * 0.6, 0.19 + min(low, 0), 0.032)
    # neck, skull, jaws
    nod = -0.03 if pose == 'walk' else 0.0
    neck = front + v(0.11, 0.075 + nod + 0.06 * tip, 0)
    m.capsule('pelt', front + v(0.02, 0.03, 0), neck, 0.062, 0.046, sides=12)
    m.ball('pelt', neck + v(0.012, 0.004, 0), 0.05, 0.045, 0.045, sides=12, rings=9)
    snout = neck + v(0.112, -0.022 + 0.02 * jaws, 0)
    m.capsule('pelt', neck + v(0.03, 0, 0), snout, 0.032, 0.017)
    m.ball('void', snout + v(0.014, 0.006, 0), 0.010, 0.009, 0.010, sides=6, rings=5)
    m.capsule('pelt_dark', neck + v(0.026, -0.02, 0), neck + v(0.026 + 0.075 * np.cos(jaws), -0.026 - 0.085 * np.sin(jaws), 0), 0.02, 0.010)
    for s in (-1, 1):
        for k in range(3):
            m.cone('bone', snout + v(-0.004 - k * 0.018, -0.028, s * 0.011), 0.004, 0.016, 4)
        m.cone('pelt_dark', neck + v(-0.012, 0.032, s * 0.026), 0.018, 0.052, 6)
        m.ball('ember', neck + v(0.044, 0.018, s * 0.026), 0.008, 0.007, 0.007, sides=6, rings=5)
    tail = back + v(-0.05, 0.02, 0)
    wag = 0.05 * np.sin(phase) if pose == 'walk' else 0.0
    m.capsule('pelt', tail, tail + v(-0.10, -0.035 + wag, 0), 0.024, 0.036)
    m.capsule('pelt_dark', tail + v(-0.10, -0.035 + wag, 0), tail + v(-0.17, -0.07 + wag * 2, 0), 0.034, 0.008)
    return m


def axe(m, man, long, edge='steel'):
    a = man.points + 0.5
    d = v(np.sin(a), -np.cos(a), 0)
    side = v(-d[1], d[0], 0)
    h = man.hands[1]
    m.beam('timber_dark', h - d * 0.06, h + d * long, 0.014)
    m.poly(edge, [h + d * (long - 0.05), h + d * (long - 0.07) + side * 0.065, h + d * (long + 0.02) + side * 0.075, h + d * long], out=v(0, 0, 1))
    m.poly(edge, [h + d * (long - 0.05), h + d * (long - 0.07) + side * 0.065, h + d * (long + 0.02) + side * 0.075, h + d * long], out=v(0, 0, -1))


def body(who, pose, step):
    if who == 'wolf': return wolf(pose, step)
    m = Model()
    if who == 'outlaw':
        worn = {'own': 'leather', 'linen': 'wool_dark', 'wool_dark': 'hide_dark'}
        man = people.man(pose, step, seed=0)
        m.merge(man, rename=lambda n: worn.get(n, n))
        x, y, _ = man.head
        # a hood of wolfskin and a rag over the mouth
        m.ball('pelt_dark', v(x - 0.012, y + 0.012, 0), 0.06, 0.056, 0.056, sides=12, rings=9)
        m.ball('own', v(x + 0.018, y - 0.022, 0), 0.036, 0.026, 0.038, sides=10, rings=7)
        cloth = Model()
        rooms.cloak(cloth, 'pelt', low=0.17, gap=1.15, wide=0.115)
        m.merge(F.swayed(cloth, man.lean))
        axe(m, man, 0.21)
        h = man.hands[-1]
        m.cylinder('planks_dark', h + v(0.02, -0.055, -0.012), 0.062, 0.11, 10)
        return m
    if who == 'dead':
        worn = {'own': 'shroud', 'linen': 'grave', 'wool_dark': 'shroud', 'skin': 'grave', 'hair': 'grave', 'leather': 'rust'}
        man = people.man(pose, step, seed=0)
        m.merge(man, rename=lambda n: worn.get(n, n))
        x, y, _ = man.head
        for s in (-1, 1):
            m.ball('pelt_dark', v(x + 0.033, y + 0.002, s * 0.016), 0.014, 0.013, 0.013, sides=8, rings=6)
            m.ball('cold', v(x + 0.045, y + 0.002, s * 0.016), 0.005, 0.005, 0.005, sides=6, rings=5)
        # an old helm with a broken rim, ribs under rags
        m.ball('rust', v(x - 0.004, y + 0.022, 0), 0.052, 0.040, 0.050, sides=12, rings=8)
        cloth = Model()
        for k in range(4):
            low = 0.29 + k * 0.022
            cloth.capsule('bone', v(0.054, low, -0.034), v(0.054, low + 0.004, 0.034), 0.006, 0.006)
        rooms.cloak(cloth, 'shroud', low=0.09, gap=1.35, wide=0.12)
        m.merge(F.swayed(cloth, man.lean))
        a = man.points + 0.5
        d, h = v(np.sin(a), -np.cos(a), 0), man.hands[1]
        side = v(-d[1], d[0], 0)
        m.beam('rust', h + d * 0.02 - side * 0.035, h + d * 0.02 + side * 0.035, 0.011)
        m.capsule('rust', h - d * 0.03, h + d * 0.27, 0.014, 0.004)
        return m
    # The troll: broad, bent, grown over with moss, with half a tree for a club.
    q = Model()
    man = people.man(pose, step, seed=0)
    q.merge(man, rename=lambda n: 'hide_dark' if n in ('wool_dark',) else 'stoneskin')
    x, y, _ = man.head
    for s in (-1, 1):
        q.ball('stoneskin', v(x - 0.06, y - 0.075, s * 0.075), 0.066, 0.058, 0.056, sides=12, rings=8, lumpy=0.2, seed=7 + s)
        q.ball('turf', v(x - 0.07, y - 0.035, s * 0.07), 0.046, 0.024, 0.044, sides=10, rings=7, lumpy=0.2, seed=9 + s)
        q.capsule('stoneskin', v(x + 0.018, y - 0.022, s * 0.02), v(x + 0.05, y + 0.012, s * 0.028), 0.010, 0.003)
        q.ball('ember', v(x + 0.038, y + 0.008, s * 0.016), 0.006, 0.005, 0.006, sides=6, rings=5)
        q.capsule('stoneskin', man.hands[s] + v(-0.02, 0.05, 0), man.hands[s], 0.032, 0.030)
    q.ball('stoneskin', v(x - 0.10, y - 0.13, 0), 0.09, 0.105, 0.10, sides=14, rings=10, lumpy=0.12, seed=5)
    q.ball('turf', v(x - 0.13, y - 0.07, 0), 0.062, 0.04, 0.075, sides=12, rings=8, lumpy=0.25, seed=6)
    q.ball('stoneskin', v(0.02, 0.245, 0), 0.085, 0.082, 0.088, sides=14, rings=10)
    for mat, (verts, _, _) in list(q.parts.items()):
        # legs like pillars: whatever is low is thicker
        for k, vs in enumerate(verts):
            low = vs[:, 1] < 0.17
            vs[low, 2] = vs[low, 2] * 1.0 + np.sign(vs[low, 2]) * 0.012
    for s, x in ((-1, 0.0), (1, 0.0)):
        q.capsule('stoneskin', v(x, 0.24, s * 0.05), v(x, 0.13, s * 0.055), 0.05, 0.042)
    a = man.points + 0.5
    d, h = v(np.sin(a), -np.cos(a), 0), man.hands[1]
    q.capsule('bark', h - d * 0.05, h + d * 0.24, 0.018, 0.042)
    for k in range(3):
        t = 0.14 + 0.04 * k
        turn = k * 2.1
        q.capsule('bark', h + d * t, h + d * (t + 0.03) + v(0, np.sin(turn) * 0.03, np.cos(turn)) * 0.06, 0.012, 0.004)
    m.merge(q, scale=1.7)
    return m


def fallen(m, angle, who):
    if who != 'wolf': return F.tipped(m, angle)
    # a beast goes over on its side
    c, s = np.cos(angle * 0.96), np.sin(angle * 0.96)
    rot = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    for mat, (verts, _, _) in m.parts.items():
        for k, vs in enumerate(verts):
            vs = vs.copy()
            pos = vs[:, 0:3] @ rot.T
            pos[:, 1] += 0.05 * np.sin(angle)
            vs[:, 0:3], vs[:, 3:6] = pos, vs[:, 3:6] @ rot.T
            verts[k] = vs
    return m


def picture(who, n):
    if n == 0: return body(who, 'idle', 0)
    if n < 9: return body(who, 'walk', n - 1)
    if n < 14: return body(who, 'slash', F.STRIKE[n - 9])
    return fallen(body(who, 'idle', 0), F.FALL[n - 14] * PI / 2, who)


def table(places, size):
    cut = lambda n: 'life.Cut { x: %du16, y: %du16, w: %du16, h: %du16, foot_x: %di16, foot_y: %di16 }' % places[n]
    out = ['/// Made by art/beasts.py: what is met on the open land, cut from assets/beasts.webp.', 'namespace realm', '',
           'pub const BEASTS_WIDE: u32 = %du32' % size[0], 'pub const BEASTS_HIGH: u32 = %du32' % size[1], '',
           '/// Wolf, outlaw, barrow-dead, troll; each looking south, south-east, east, north-east and north, in the `POSES` of',
           '/// the fighters.', 'pub const BEASTS: [life.Cut; %d] = [' % (len(CAST) * 5 * F.POSES)]
    out += ['    ' + cut('%s.%d.%d' % (w, k, n)) for w in CAST for k in range(5) for n in range(F.POSES)] + [']', '']
    return '\n'.join(out)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    reuse, few = '--reuse' in sys.argv, '--few' in sys.argv
    renderer, work, sheet_path, table_path = args[:4]
    os.makedirs(work, exist_ok=True)
    mats.MATERIALS.update(MORE)
    library = mats.Library(mats.CHOSEN, os.path.join(work, 'tex'))
    library.made['own'] = dict(library.material('own'), tint=(96, 30, 30))
    size, foot = 480, (240, 320)
    names = [(w, k, n) for w in CAST for k in range(5) for n in range(F.POSES)]
    if few: names = [(w, k, n) for w in CAST for k, n in ((0, 0), (1, 3), (1, 10), (1, 11), (2, 12), (3, 6), (4, 0), (1, 14), (1, 16))]
    cells = {}
    yy, xx = np.mgrid[0:size, 0:size]
    for w in CAST:
        mine = [(k, n) for x, k, n in names if x == w]
        shots, models = [], {}
        for k, n in mine:
            if n not in models: models[n] = picture(w, n)
            shots.append(job.Shot(size, size, foot, F.PPU, OPEN, spp=64, denoise=2).add(models[n], (0, 0, 0), -F.WAYS[k]))
        if not (reuse and os.path.exists(os.path.join(work, w, 'frames/f%d.png' % (len(shots) - 1)))):
            job.render(renderer, work, w, shots, library)
        broad = {'wolf': 1.25, 'troll': 1.8}.get(w, 1.0)
        for i, (k, n) in enumerate(mine):
            rgb, a = rooms.shot_of(os.path.join(work, w), i)
            d = np.hypot((xx - foot[0]) / (44.0 * broad), (yy - foot[1]) / (22.0 * broad))
            under = np.clip(1.15 - d, 0, 1) ** 1.4 * (0.62 if n < 14 else 0.0)
            both = a + under * (1 - a)
            cells['%s.%d.%d' % (w, k, n)] = rooms.trim(rgb * (a / np.maximum(both, 1e-4))[..., None], both, *foot)
    if few:
        wide = max(c[0].shape[1] for c in cells.values()); high = max(c[0].shape[0] for c in cells.values())
        back = Image.new('RGBA', (wide * 9, high * len(CAST)), (74, 80, 58, 255))
        for i, name in enumerate(names):
            px, _, _ = cells['%s.%d.%d' % name]
            back.alpha_composite(Image.fromarray(px), ((i % 9) * wide, (i // 9) * high + high - px.shape[0]))
        back.convert('RGB').save(os.path.join(work, 'few.png'))
        return
    x = y = 2
    row, places = 0, {}
    for name, (px, ox, oy) in sorted(cells.items(), key=lambda c: (-c[1][0].shape[0], c[0])):
        h, w = px.shape[:2]
        if x + w + 2 > F.WIDE: x, y, row = 2, y + row + 3, 0
        places[name] = (x, y, w, h, ox, oy)
        x += w + 3
        row = max(row, h)
    image = np.zeros((y + row + 2, F.WIDE, 4), np.uint8)
    for name, (px, _, _) in cells.items():
        x, y, w, h, _, _ = places[name]
        image[y:y + h, x:x + w] = px
    image = Image.fromarray(image)
    image.save(sheet_path, 'WEBP', quality=88, method=6)
    open(table_path, 'w').write(table(places, image.size))
    print('%d pictures in %dx%d, %.2f MB file' % (len(places), *image.size, os.path.getsize(sheet_path) / 1e6))


if __name__ == '__main__':
    main()
