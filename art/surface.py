"""The textures of the continuous ground: each a square seen straight from above that repeats over 7 by 7 tiles.

    python3 surface.py [ASSETS]        writes ground.webp, all of them, three to a row, into ../assets

Light comes from the left edge. Alpha is not how clear a pixel is: it is which parts of a layer show first where it
fades in, tufts and pebbles before the soil between them, spread evenly from 0 to 255. So a picture must be loaded
without its colour being multiplied by alpha."""
import os
import sys

import numpy as np
from PIL import Image

import ground
import noise

SIZE = 512
X, Y = noise.grid(SIZE)


def rgb(c):
    return np.array(c, np.float32) / 255


def flat(c):
    return noise.colour(c, X.shape)


def fbm(freq, seed, octaves=4, gain=0.55):
    return noise.fbm(X, Y, freq, seed, octaves, gain)


def tones(colours, seed, freq=7):
    """A ground of these colours, drifting from one to the next in patches too small to be told apart again."""
    mean = np.mean([rgb(c) for c in colours], axis=0)
    out = flat(colours[0])
    for i, c in enumerate(colours[1:]):
        out = noise.mix(out, rgb(c), noise.ramp(fbm(freq + i * 2, seed + i), 0.42, 0.64))
    return mean + (out - mean) * 0.65


def strokes(img, height, seed, count, length, colours, lift, lean=(-0.5, 0.5), rise=1.0, wide=1, under=0.84):
    """Short strokes strewn about, wrapping at the edges: blades, twigs. Each casts a darker line to its right, away
    from the light (`under` of what lay there), and lifts the height where it lies."""
    g = np.random.default_rng(seed)
    x, y = g.random(count) * SIZE, g.random(count) * SIZE
    n = length * g.uniform(0.6, 1.4, count)
    a = g.uniform(lean[0], lean[1], count)
    pick = g.integers(0, len(colours), count)
    steps = int(length * 1.5) + 2
    for t in np.linspace(0, 1, steps):
        for dx in range(wide):
            px = np.round(x + np.sin(a) * n * t + dx).astype(np.int64) % SIZE
            py = np.round(y - np.cos(a) * n * t * rise).astype(np.int64) % SIZE
            img[py, (px + 2) % SIZE] *= under
            tip = 0.82 + 0.3 * t
            img[py, px] = np.array([rgb(c) for c in colours], np.float32)[pick] * tip
            height[py, px] = np.maximum(height[py, px], lift * (0.5 + 0.5 * t))


def stones(img, height, seed, count, size, colours, lift=1.0, flatten=0.75, crowd=None):
    """Pebbles, chips, dead leaves: each a small dome, lit on its left, with its shadow to the right."""
    g = np.random.default_rng(seed)
    x, y = g.integers(0, SIZE, count), g.integers(0, SIZE, count)
    if crowd is not None:
        keep = g.random(count) < crowd[y, x]
        x, y = x[keep], y[keep]
    r = size * g.uniform(0.55, 1.5, len(x)) ** 1.6
    cols = np.array([rgb(c) for c in colours], np.float32)[g.integers(0, len(colours), len(x))]
    for i in range(len(x)):
        m = int(r[i] * 2) + 2
        v, u = np.mgrid[-m:m + 1, -m:m + 1].astype(np.float32)
        iy, ix = (v.astype(np.int64) + y[i]) % SIZE, (u.astype(np.int64) + x[i]) % SIZE
        q = np.hypot(u / r[i], v / (r[i] * flatten))
        shadow = np.clip(1.4 - np.hypot((u - r[i] * 0.7) / r[i], (v - r[i] * 0.2) / (r[i] * flatten)), 0, 1)
        img[iy, ix] *= (1 - 0.34 * shadow * (q > 1))[..., None]
        on = np.clip((1.12 - q) * r[i] * 0.8, 0, 1)
        dome = np.sqrt(np.clip(1 - q * q, 0, 1))
        lit = 0.86 + 0.3 * np.clip(-u / r[i] * 0.8 + dome * 0.4, -0.7, 1)
        img[iy, ix] += (cols[i] * lit[..., None] - img[iy, ix]) * on[..., None]
        height[iy, ix] = np.maximum(height[iy, ix], on * lift * (0.6 + 0.4 * dome))


def relief(img, height, strength):
    """Lights the rises from the left: warm where they face the sun, cool where they turn from it."""
    n = noise.normals(height, strength) * 2 - 1
    d = (-n[..., 0] + n[..., 2]) / np.sqrt(2) - 1 / np.sqrt(2)
    sun, shade = np.clip(d, 0, 1)[..., None], np.clip(-d, 0, 1)[..., None]
    return img * (1 + sun * np.array([0.75, 0.66, 0.42], np.float32) - shade * np.array([0.7, 0.62, 0.45], np.float32))


def first(height, seed):
    """Alpha: each pixel's place among all of them by height, so that the values are spread evenly."""
    g = np.random.default_rng(seed)
    order = np.argsort((height + g.random(height.shape) * 0.02).ravel(), kind='stable')
    place = np.empty(order.size, np.float32)
    place[order] = np.arange(order.size, dtype=np.float32)
    return (place / (order.size - 1)).reshape(height.shape)


def grain(img, amount, seed, freq=256):
    return img * (1 + (noise.value(X, Y, freq, freq, seed) - 0.5) * amount)[..., None]


def grass(colours=((74, 82, 50), (94, 96, 58), (112, 104, 66)), blades=((108, 112, 68), (72, 80, 46), (92, 96, 56), (128, 118, 80)), seed=11, keep=0.84):
    """Calm short turf, half moss and half dead: fine blades close to the ground's own colour, hardly any relief, so that
    people and houses stand out from it."""
    img = tones(colours, seed)
    img = grain(img, 0.14, seed + 1)
    height = fbm(24, seed + 2) * 0.35
    strokes(img, height, seed + 3, 9000, 4, blades, 0.75, under=0.95)
    strokes(img, height, seed + 4, 1500, 6, blades, 1.0, under=0.93)
    img = img * 0.5 + tones(colours, seed) * 0.5
    # the drifts of tone held back, or the same ones are seen again every seven tiles
    img = img * 0.5 + img.reshape(-1, 3).mean(0) * 0.5
    img = grain(img, 0.1, seed + 5)
    grey = img @ np.array([0.3, 0.6, 0.1], np.float32)
    img = grey[..., None] + (img - grey[..., None]) * keep
    return relief(img * np.array([1.14, 1.19, 1.14], np.float32), height, 0.12), height


def dry_grass():
    return grass([(136, 126, 98), (148, 138, 110), (118, 110, 88)],
                 ((154, 146, 118), (120, 112, 88), (138, 130, 104), (166, 156, 130)), 21, 1.0)


def wood():
    """The floor of a wood: fallen leaves and twigs, few and close in tone, so that what walks over it is seen."""
    img = tones([(68, 60, 46), (80, 66, 50), (54, 54, 40)], 31, 9)
    img = grain(img, 0.2, 32, 192)
    height = fbm(20, 33) * 0.4
    stones(img, height, 34, 1300, 3.2, [(96, 76, 54), (82, 64, 46), (104, 72, 50), (70, 62, 44), (78, 76, 52)],
           0.7, 0.55)
    strokes(img, height, 35, 220, 14, ((74, 58, 38), (104, 86, 58)), 0.85, (-1.6, 1.6))
    strokes(img, height, 36, 420, 8, ((76, 82, 50), (60, 68, 42)), 0.9)
    img = img * 0.65 + img.reshape(-1, 3).mean(0) * 0.35
    return relief(img, height, 0.45), height


def hills():
    img = tones([(108, 92, 76), (92, 80, 68), (122, 104, 86)], 41, 8)
    img = grain(img, 0.28, 42)
    height = fbm(16, 43, 5) * 0.6
    patchy = 0.35 + 0.65 * noise.ramp(fbm(9, 44), 0.35, 0.7)
    stones(img, height, 45, 1700, 3.0, [(132, 126, 116), (106, 98, 90), (150, 142, 130), (92, 82, 72)], 1.0, 0.7,
           patchy)
    stones(img, height, 46, 110, 7.5, [(146, 136, 118), (128, 118, 102)], 1.0, 0.7)
    strokes(img, height, 47, 700, 7, ((96, 98, 62), (126, 116, 80)), 0.6)
    return relief(img, height, 0.7), height


def sand():
    img = tones([(160, 152, 130), (174, 166, 142), (144, 136, 116)], 51, 8)
    img = grain(img, 0.16, 52)
    warp = fbm(6, 53) * 2.2
    ripple = (np.sin((X * 17 + Y * 5 + warp) * 2 * np.pi) * 0.5 + 0.5) * noise.ramp(fbm(5, 54), 0.35, 0.65)
    height = ripple * 0.16 + fbm(32, 55) * 0.18
    stones(img, height, 56, 420, 1.8, [(150, 134, 108), (206, 190, 156), (130, 112, 86)], 0.8)
    return relief(img, height, 0.8), height


def rock():
    """Broken bedrock: slanting slabs and ledges, cracked, with a little moss in the cracks."""
    u = X + (fbm(5, 61, 5) - 0.5) * 0.22
    v = Y + (fbm(5, 62, 5) - 0.5) * 0.22
    f1, f2, which = noise.cells(u % 1, v % 1, 6, 11, 63)
    g1, g2, small = noise.cells((u + v) % 1, v % 1, 17, 21, 64)
    crack = 1 - noise.ramp(f2 - f1, 0.0, 0.1)
    fine = 1 - noise.ramp(g2 - g1, 0.0, 0.09)
    ridges = 1 - np.abs(fbm(11, 65, 5) - 0.5) * 4
    height = which * 0.34 + small * 0.1 + np.clip(ridges, 0, 1) * 0.22 + fbm(20, 66, 5, 0.65) * 0.42 - crack * 0.16 - fine * 0.05
    img = tones([(136, 126, 112), (154, 142, 122), (112, 108, 102)], 67, 6)
    img *= (0.92 + 0.16 * which)[..., None]
    img *= (1 - crack * 0.26 * noise.ramp(fbm(9, 69), 0.3, 0.6))[..., None]
    img = grain(img, 0.3, 70)
    moss = noise.ramp(fbm(12, 68), 0.56, 0.72) * (0.4 + 0.6 * crack)
    img = noise.mix(img, rgb((78, 86, 54)), moss * 0.75)
    return relief(img, height, 1.0), height


def snow():
    height = fbm(7, 71, 5, 0.5) * 0.55 + fbm(48, 72) * 0.1
    img = tones([(228, 232, 236), (236, 236, 232), (218, 226, 236)], 73, 8)
    img = relief(img, height, 0.55)
    g = np.random.default_rng(74)
    img[g.integers(0, SIZE, 900), g.integers(0, SIZE, 900)] = 1.0
    return img, height


def water():
    """Pale, near white: the game colours it. A few glints, long ones and short ones, whose spacing shares no
    measure, so that no streak is seen again beside itself."""
    warp = (fbm(5, 81) - 0.5) * 0.1 + (fbm(11, 82) - 0.5) * 0.04
    v = (Y + warp) % 1
    long = noise.fbm(X, v, 3, 83, 3, fy=17)
    short = noise.fbm((X + 0.37) % 1, v, 7, 87, 3, fy=29)
    height = long * 0.3 + short * 0.16 + fbm(24, 84) * 0.22
    img = flat((226, 232, 234)) * (0.96 + 0.07 * fbm(6, 85))[..., None]
    img = relief(img, height, 0.22)
    glint = np.maximum(noise.ramp(long, 0.64, 0.76) * noise.ramp(fbm(4, 86), 0.45, 0.62),
                       noise.ramp(short, 0.68, 0.8) * noise.ramp(fbm(5, 88), 0.55, 0.7) * 0.7)
    return noise.mix(img, rgb((255, 255, 255)), glint), height


def cobbles():
    """The streets of a town: round stones set close in dark earth, worn smooth on top, no two of a size, a little moss
    between them. Where the street ends it ends stone by stone."""
    u = X + (fbm(7, 101, 3) - 0.5) * 0.035
    v = Y + (fbm(7, 102, 3) - 0.5) * 0.035
    f1, f2, own = noise.cells(u % 1, v % 1, 19, 23, 103, 0.62, 0.5)
    gap = f2 - f1
    stone = noise.ramp(gap, 0.10, 0.24)
    dome = np.sqrt(np.clip(noise.ramp(gap, 0.06, 0.75), 0, 1))
    sunk = (own * 13.7) % 1.0
    height = stone * (0.45 + dome * 0.45 + sunk * 0.12) + fbm(40, 104, 3) * 0.10
    img = flat((112, 106, 102)) * (0.74 + 0.46 * own)[..., None]
    img = noise.mix(img, img * rgb((255, 226, 196)) * 1.06, noise.ramp((own * 7.7) % 1.0, 0.62, 0.9))
    img = noise.mix(img, img * rgb((206, 216, 240)) * 1.06, noise.ramp((own * 5.3) % 1.0, 0.7, 0.95))
    img = grain(img, 0.26, 105, 128)
    img *= (0.9 + 0.2 * fbm(5, 106))[..., None]
    earth = tones([(66, 54, 42), (56, 48, 38)], 107, 8)
    img = noise.mix(earth, img, stone)
    moss = noise.ramp(fbm(9, 108), 0.56, 0.72) * (1 - stone * 0.8)
    img = noise.mix(img, rgb((74, 82, 44)), moss * 0.7)
    return relief(img, height, 1.15), height


def setts():
    """The streets under the dark tale: setts of dressed stone, laid in courses, worn flat and hollow, chipped at their corners, some cracked,
    some sunk, with black mud in the joints. Nothing of the light is painted in: their height is for the lamps."""
    rows, g = 34, np.random.default_rng(311)
    u = (X + (fbm(5, 311, 3) - 0.5) * 0.012) % 1
    v = (Y + (fbm(4, 312, 3) - 0.5) * 0.016) % 1
    row = np.floor(v * rows).astype(np.int64) % rows
    down = v * rows % 1
    gap, own, tilt = np.zeros_like(X), np.zeros_like(X), np.zeros_like(X)
    for r in range(rows):
        wide = g.uniform(0.65, 1.5, 22); ends = np.cumsum(wide) / wide.sum()
        at = (u[row == r] + g.random()) % 1
        k = np.searchsorted(ends, at, 'right') % 22
        lo = np.concatenate([[0], ends])[k]
        w = ends[k] - lo
        gap[row == r] = np.minimum(at - lo, w - (at - lo)) * SIZE
        own[row == r] = g.random(22)[k]
        tilt[row == r] = ((at - lo) / w - 0.5) * g.uniform(-1, 1, 22)[k] + (down[row == r] - 0.5) * g.uniform(-1, 1, 22)[k]
    side = np.minimum(down, 1 - down) * SIZE / rows
    # Rounded at the corners, and frayed.
    soft = 2.6
    q = np.hypot(np.maximum(soft - gap, 0), np.maximum(soft - side, 0))
    edge = soft - q + (fbm(48, 313, 3) - 0.5) * 1.7 + (fbm(14, 314, 2) - 0.5) * 1.4
    stone = noise.ramp(edge, 0.3, 1.3)
    worn = noise.ramp(edge, 0.3, 2.7)
    broken = noise.ramp((own * 9.1) % 1, 0.90, 0.95)
    crack = noise.ramp(1 - np.abs(fbm(9, 315, 3) - 0.5) * 34, 0.0, 0.8) * noise.ramp((own * 5.7) % 1, 0.60, 0.75)
    pits = noise.ramp(fbm(60, 316, 2), 0.60, 0.80)
    height = stone * (0.52 + 0.24 * worn + 0.15 * own + 0.12 * tilt - 0.28 * broken) + fbm(36, 317, 3) * 0.08 - crack * 0.20 * stone - pits * 0.05
    # Their paint is even, or by day a street is all patches.
    img = flat((104, 101, 98)) * (0.80 + 0.28 * own)[..., None]
    img = noise.mix(img, img * rgb((244, 220, 198)), noise.ramp((own * 7.7) % 1.0, 0.60, 0.9))
    img = noise.mix(img, img * rgb((222, 230, 240)), noise.ramp((own * 3.3) % 1.0, 0.66, 0.95))
    img *= (0.88 + 0.24 * fbm(30, 318, 4))[..., None] * (0.92 + 0.16 * fbm(5, 319))[..., None]
    img *= (1 - 0.45 * crack - 0.18 * pits)[..., None]
    img *= (0.84 + 0.16 * worn)[..., None]
    mud = tones([(52, 45, 38), (44, 40, 35)], 320, 8)
    return noise.mix(mud, img, stone * (1 - 0.55 * broken)), height


# The order in ground.webp, row by row; the engine takes a mesh's textures as one picture, and a phone takes none
# over 4096 pixels a side.
KINDS = {'grass': grass, 'drygrass': dry_grass, 'wood': wood, 'hills': hills, 'sand': sand, 'rock': rock, 'snow': snow,
         'water': water, 'cobbles': cobbles, 'setts': setts}


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    assets = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, '..', 'assets')
    squares = []
    for n, (name, make) in enumerate(KINDS.items()):
        img, height = make()
        px = np.dstack([np.clip(img, 0, 1), first(height, n)])
        px = (px * 255 + 0.5).astype(np.uint8)
        # steps of four in colour, as the sheet has them: a much smaller file
        px[..., :3] = np.minimum((px[..., :3].astype(np.uint16) + 2) // 4 * 4, 255)
        squares.append(px)
    whole = os.path.join(assets, 'ground.webp')
    while len(squares) % 3:
        squares.append(np.zeros_like(squares[0]))
    rows = [np.concatenate(squares[i:i + 3], 1) for i in range(0, len(squares), 3)]
    # `exact` keeps the colour where alpha is nought: here alpha says what shows first, not what is clear
    Image.fromarray(np.concatenate(rows)).save(whole, 'WEBP', quality=92, method=6, exact=True, alpha_quality=100)
    print('%d textures in %s, %.1f MB' % (len(KINDS), os.path.normpath(whole), os.path.getsize(whole) / 1e6))


if __name__ == '__main__':
    main()
