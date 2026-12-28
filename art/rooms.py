"""Draws the rooms inside the houses, one picture each, and those who may stand in them, and packs them into a sheet of
their own, which the game holds only while it looks into a house.

    python3 rooms.py RENDERER WORK SHEET_WEBP TABLE_BLOOD [--reuse]

The rooms are `interior.py`'s, lit by their own fires. The people are the map's, larger and with their cloaks on."""
import os
import sys

import numpy as np
from PIL import Image

import interior
import job
import mats
import people
from mesh import Model, unit, v

PI = np.pi
PPU = 280
# The pale cold light that falls in from above, under which the flames read warm.
LIGHT = {'sun': mats.SUN, 'radius': 9.0, 'color': (0.42, 0.45, 0.60), 'env': (0.10, 0.11, 0.17),
         'zenith': (0.03, 0.045, 0.10)}
# People are lit a little more: they are what is looked for.
FOLK = {'sun': mats.SUN, 'radius': 6.0, 'color': (1.25, 1.0, 0.76), 'env': (0.30, 0.26, 0.26), 'zenith': (0.10, 0.10, 0.16)}
CLOTH = (128, 26, 32)
WIDE = 2048
YAW = {'r': 0.0, 'l': -PI / 2}


def cloak(m, mat, low=0.05, high=0.405, gap=0.95, wide=0.125, collar=None):
    """A cloak that hangs from the shoulders and is open in front (+x) by `gap` radians to each side."""
    rings = [(high, 0.052, 0.062), (high - 0.05, 0.078, 0.108), (0.24, 0.094, 0.120), (low, wide, wide + 0.02)]
    turns = np.linspace(gap, 2 * PI - gap, 15)
    def at(ring, a, i):
        y, rx, rz = ring
        fold = 1 + (0.055 if i % 2 else -0.03) * (high - y) / high
        return v(np.cos(a) * rx * fold - 0.012, y, np.sin(a) * rz * fold)
    for top, foot in zip(rings, rings[1:]):
        for i in range(len(turns) - 1):
            a, b = turns[i], turns[i + 1]
            pts = [at(foot, a, i), at(foot, b, i + 1), at(top, b, i + 1), at(top, a, i)]
            mid = (a + b) / 2
            m.poly(mat, pts, out=v(np.cos(mid), 0.15, np.sin(mid)))
            m.poly(mat, pts, out=-v(np.cos(mid), 0.15, np.sin(mid)))
    if collar:
        for i in range(12):
            a = gap * 0.6 + (2 * PI - gap * 1.2) * i / 11
            m.ball(collar, v(np.cos(a) * 0.066 - 0.012, high - 0.012, np.sin(a) * 0.088), 0.026, 0.024, 0.026, sides=7, rings=5)


def crown(m, y, x=0.0, r=0.05):
    m.lathe('gilt', v(x, y, 0), [(r, 0), (r + 0.003, 0.03)], 12, False)
    for i in range(8):
        a = i * PI / 4
        m.cone('gilt', (x + np.cos(a) * r, y + 0.028, np.sin(a) * r), 0.012, 0.034, 5)
        m.ball('berry', (x + np.cos(a) * (r + 0.004), y + 0.014, np.sin(a) * (r + 0.004)), 0.007, sides=5, rings=4)


def king():
    m = people.man('idle', 0, seed=0)
    top = m.bounds()[1][1]
    m.ball('wool', v(0.036, top - 0.092, 0), 0.026, 0.036, 0.03, sides=9, rings=7)
    crown(m, top - 0.026)
    cloak(m, 'own', collar='fleece')
    return m


def seated():
    m = people.man('sit', 0, seed=0)
    top = m.bounds()[1][1]
    m.ball('wool', v(0.036, top - 0.092, 0), 0.026, 0.036, 0.03, sides=9, rings=7)
    crown(m, top - 0.026)
    for i in range(9):
        a = 0.6 + (2 * PI - 1.2) * i / 8
        m.ball('fleece', v(np.cos(a) * 0.06 - 0.01, top - 0.128, np.sin(a) * 0.084), 0.024, 0.022, 0.024, sides=7, rings=5)
    return m


def asleep():
    m = people.man('lie', 0, seed=0)
    return m


def taster():
    m = Model()
    m.merge(people.man('idle', 0, seed=2), rename=lambda n: 'wool' if n == 'own' else n)
    for a, b in ((0.10, 0.24), (0.24, 0.36)):
        m.poly('linen', [v(0.072, a, -0.045), v(0.072, a, 0.045), v(0.07, b, 0.04), v(0.07, b, -0.04)], out=(1, 0, 0))
    m.lathe('copper', v(0.09, 0.2, 0.06), [(0.0, 0), (0.026, 0.004), (0.034, 0.03), (0.028, 0.034)], 9)
    return m


def spearman():
    m = people.man('guard', 0)
    cloak(m, 'own', low=0.10, gap=1.5, wide=0.105)
    return m


def archer():
    return people.man('bow', 0)


def rider():
    m = people.man('guard', 0)
    top = m.bounds()[1][1]
    cloak(m, 'own', low=0.05, gap=1.2, wide=0.125, collar='wool_dark')
    return m


def assassin(crouched=False):
    m = Model()
    dark = lambda n: 'night_cloth' if n in ('own', 'linen', 'wool_dark', 'leather') else n
    m.merge(people.man('stab' if crouched else 'idle', 4 if crouched else 0, seed=0), rename=dark)
    if crouched:
        m = Model()
        m.merge(people.man('idle', 0, seed=0), rename=dark)
    top = m.bounds()[1][1]
    cloak(m, 'night_cloth', low=0.03, gap=0.7, wide=0.13)
    # the hood, its opening dark
    m.ball('night_cloth', v(-0.012, top - 0.046, 0), 0.062, 0.062, 0.058, sides=12, rings=9)
    m.cone('night_cloth', v(-0.045, top - 0.03, 0), 0.036, 0.06, 8)
    m.ball('void', v(0.026, top - 0.056, 0), 0.034, 0.036, 0.032, sides=10, rings=7)
    # the knife, low in the hand
    a = v(0.075, 0.2, 0.085)
    m.beam('leather', a, a + v(0.03, -0.004, 0), 0.014)
    m.capsule('steel', a + v(0.03, -0.004, 0), a + v(0.125, -0.02, 0), 0.011, 0.001)
    return m


# Name, model, the ways it is drawn.
WHO = [('king', king, 'rl'), ('taster', taster, 'rl'), ('spearman', spearman, 'rl'), ('archer', archer, 'rl'),
       ('rider', rider, 'rl'), ('assassin', assassin, 'rl'), ('king_lie', asleep, 'r'), ('king_sit', seated, 'r')]


def at_px(x, y, z):
    """Where a point of the world lies from 0, 0, 0 of its picture, in pixels."""
    return (x - z) / np.sqrt(2) * PPU, ((x + z) / np.sqrt(2) * 0.5 - y * 0.8660254) * PPU


def trim(rgb, a, ax, ay):
    ys, xs = np.nonzero(a > 0.012)
    x0, x1, y0, y1 = xs.min() - 1, xs.max() + 2, ys.min() - 1, ys.max() + 2
    px = np.dstack([np.clip(rgb[y0:y1, x0:x1], 0, 1), np.clip(a[y0:y1, x0:x1], 0, 1)])
    return (px * 255 + 0.5).astype(np.uint8), int(ax - x0), int(ay - y0)


def shot_of(out, i):
    obj, _, own = job.matte(out, i)
    a = np.clip(obj + own, 0, 1)
    rgb = job.srgb(job.picture(out, i))
    # drawn on nothing, which is not black: what is half there is brought back to its own colour
    return mats.grade(np.clip(rgb, 0, 1).astype(np.float32), mats.CHOSEN), a


def table(rooms, names, places, size):
    """What the game knows of the sheet, in Blood."""
    cut = lambda n: 'life.Cut { x: %du16, y: %du16, w: %du16, h: %du16, foot_x: %di16, foot_y: %di16 }' % places[n]
    out = ['/// Made by art/rooms.py: the rooms inside the houses and those in them, cut from assets/rooms.webp.', 'namespace realm.show', '',
           '/// A picture of a room to a point of the world the sheet lies in: two pixels.',
           'fn rooms_sheet() -> life.Sheet { life.Sheet { source: "asset:rooms.webp", wide: %du32, high: %du32, px: 0.5f32 } }' % size, '',
           '/// The rooms, in the order of `rules.Room`-pictures: gate, hall, kitchen, stair, guards, chamber, cellar, room, loft, hut.',
           'fn room_cut(n: u64) -> life.Cut {', '    match n {']
    for i, r in enumerate(rooms):
        out.append('        %s => %s' % ('%du64' % i if i < len(rooms) - 1 else '_', cut('room.' + r.name)))
    out += ['    }', '}', '']
    out += ['/// King, taster, spearman, archer, rider, assassin, by twos: facing right, facing left. Then the king asleep and seated.',
            'fn who_cut(n: u64) -> life.Cut {', '    match n {']
    for i, name in enumerate(names):
        out.append('        %s => %s' % ('%du64' % i if i < len(names) - 1 else '_', cut('who.' + name)))
    out += ['    }', '}', '']
    out += ['/// A ring of light round a place on the floor.', 'fn ring_cut() -> life.Cut { %s }' % cut('ring'), '']
    out += ['/// A speck of light on the floor, where somebody may be put.', 'fn dot_cut() -> life.Cut { %s }' % cut('dot'), '']
    out += ['/// How far a floor reaches, to the right and to the left, in points: `floor_point` in keep.blood lays its cells out.',
            'fn room_floor(n: u64) -> (f32, f32) {', '    match n {']
    for i, r in enumerate(rooms):
        out.append('        %s => (%.1f, %.1f)' % ('%du64' % i if i < len(rooms) - 1 else '_', r.wx * PPU / 2, r.wz * PPU / 2))
    out += ['    }', '}', '']
    say = lambda x, y, z: '%.1f, %.1f' % tuple(c / 2 for c in at_px(x, y, z))
    out += ['/// Where a king lies in the bed of a room or sits on its high seat, in points from its middle, and which picture of',
            '/// `who_cut` he is there.', 'fn rest_spot(n: u64) -> Option<(f32, f32, u64)> {', '    match n {']
    index = {name: i for i, name in enumerate(names)}
    for i, r in enumerate(rooms):
        for _, (pose, x, y, z) in r.crowned.items():
            out.append('        %du64 => .Some((%s, %du64))' % (i, say(x, y, z), index['king_%s.r' % pose]))
    out += ['        _ => .None', '    }', '}', '']
    return '\n'.join(out)


def main():
    args = [a for a in sys.argv[1:] if a != '--reuse']
    reuse = '--reuse' in sys.argv
    renderer, work, sheet_path, table_path = args[:4]
    os.makedirs(work, exist_ok=True)
    library = mats.Library(mats.CHOSEN, os.path.join(work, 'tex'))
    library.made['own'] = dict(library.material('own'), tint=CLOTH)
    rooms = interior.rooms()
    cells = {}

    wide, high, anchor = 960, 900, (480, 560)
    shots = []
    for r in rooms:
        s = job.Shot(wide, high, anchor, PPU, LIGHT, spp=96, denoise=2).add(r.model)
        for at, color, soft in r.lamps:
            s.lamp(at, color, soft)
        shots.append(s)
    if not (reuse and os.path.exists(os.path.join(work, 'rooms/frames/f%d.png' % (len(shots) - 1)))):
        job.render(renderer, work, 'rooms', shots, library)
    for i, r in enumerate(rooms):
        cells['room.' + r.name] = trim(*shot_of(os.path.join(work, 'rooms'), i), *anchor)

    size, foot = 320, (160, 230)
    poses = [(name + '.' + way, make(), YAW[way]) for name, make, ways in WHO for way in ways]
    shots = [job.Shot(size, size, foot, PPU, FOLK, spp=96, denoise=2).add(m, (0, 0, 0), yaw) for _, m, yaw in poses]
    if not (reuse and os.path.exists(os.path.join(work, 'who/frames/f%d.png' % (len(shots) - 1)))):
        job.render(renderer, work, 'who', shots, library)
    yy, xx = np.mgrid[0:size, 0:size]
    for i, (name, _, _) in enumerate(poses):
        rgb, a = shot_of(os.path.join(work, 'who'), i)
        if 'lie' not in name and 'sit' not in name:
            # the shadow at the feet
            d = np.hypot((xx - foot[0]) / 44.0, (yy - foot[1]) / 22.0)
            under = np.clip(1.15 - d, 0, 1) ** 1.4 * 0.62
            both = a + under * (1 - a)
            rgb = rgb * (a / np.maximum(both, 1e-4))[..., None]
            a = both
        cells['who.' + name] = trim(rgb, a, *foot)

    # where somebody can be put: a ring of light on the floor
    yy, xx = np.mgrid[0:88, 0:160]
    d = np.hypot((xx - 80) / 58.0, (yy - 44) / 29.0)
    line = np.clip(1 - np.abs(d - 1) * 14, 0, 1)
    glow = np.exp(-((d - 1) / 0.2) ** 2) * 0.42 + np.clip(1 - d, 0, 1) * 0.12
    a = np.clip(line + glow * np.clip((1.36 - d) * 6, 0, 1), 0, 1)
    rgb = np.array([1.0, 0.80, 0.42]) * (0.86 + 0.14 * line[..., None])
    cells['ring'] = trim(rgb.astype(np.float32), a, 80, 44)
    yy, xx = np.mgrid[0:16, 0:28]
    a = np.clip(1.25 - np.hypot((xx - 14) / 8.0, (yy - 8) / 4.0), 0, 1) * 0.85
    cells['dot'] = trim(np.broadcast_to(np.float32([1.0, 0.80, 0.42]), a.shape + (3,)).copy(), a, 14, 8)

    x = y = 2
    row, places = 0, {}
    for name, (px, ox, oy) in sorted(cells.items(), key=lambda c: (-c[1][0].shape[0], c[0])):
        h, w = px.shape[:2]
        if x + w + 2 > WIDE:
            x, y, row = 2, y + row + 3, 0
        places[name] = (x, y, w, h, ox, oy)
        x += w + 3
        row = max(row, h)
    tall = y + row + 2
    image = np.zeros((tall, WIDE, 4), np.uint8)
    for name, (px, _, _) in cells.items():
        x, y, w, h, _, _ = places[name]
        image[y:y + h, x:x + w] = px
    image = Image.fromarray(image)
    image.save(sheet_path, 'WEBP', quality=90, method=6)
    back = Image.new('RGBA', image.size, (16, 14, 18, 255))
    back.alpha_composite(image)
    back.convert('RGB').save(os.path.join(work, 'rooms.png'))

    open(table_path, 'w').write(table(rooms, [name for name, _, _ in poses], places, image.size))
    print('%d pictures in %dx%d, %.2f MB file' % (len(places), *image.size, os.path.getsize(sheet_path) / 1e6))


if __name__ == '__main__':
    main()
