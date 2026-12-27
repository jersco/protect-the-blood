"""Paints what grows on open ground, in the pixels of the map's sheet: clumps of tall grass, the same in flower, and
heather. Blade by blade, the far ones first and darker, so that a clump has a shape and no outline."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

UP = 6
WIDE, HIGH = 96, 72
FOOT = (48, 54)
GRASS = [(116, 124, 56), (98, 110, 46), (132, 134, 66), (146, 140, 78), (84, 98, 42)]
HEATHER = [(96, 60, 82), (112, 74, 94), (82, 54, 68), (126, 90, 104)]
BLOOMS = [(228, 222, 204), (206, 170, 74), (132, 104, 164)]


def _mix(a, b, k):
    return tuple(int(round(x + (y - x) * k)) for x, y in zip(a, b))


def _blade(d, x, y, long, lean, width, ink):
    """A blade that bends as it rises, drawn in short pieces: dark at its foot, light at its point."""
    n = 7
    px, py = x, y
    for i in range(1, n + 1):
        t = i / n
        qx, qy = x + lean * long * t * t, y - long * (t - 0.18 * abs(lean) * t * t)
        w = max(width * (1 - t * 0.85), 0.35)
        shade = _mix(_mix(ink, (30, 32, 18), 0.55), _mix(ink, (214, 204, 140), 0.16), t)
        d.line([(px * UP, py * UP), (qx * UP, qy * UP)], fill=shade + (255,), width=max(1, round(w * UP)))
        px, py = qx, qy
    return px, py


def _shadow(rx, ry, dark):
    """The ground is darker under it, and more so away from the sun."""
    image = Image.new('RGBA', (WIDE * UP, HIGH * UP), (0, 0, 0, 0))
    x, y = FOOT
    ImageDraw.Draw(image).ellipse([(x - rx + 4) * UP, (y - ry) * UP, (x + rx + 7) * UP, (y + ry + 1) * UP], fill=(22, 20, 14, dark))
    return image.filter(ImageFilter.GaussianBlur(3.2 * UP))


def _places(r, many, rx, ry):
    """Places in an oval, the far ones first."""
    a, k = r.uniform(0, 2 * np.pi, many), np.sqrt(r.uniform(0, 1, many))
    out = np.stack([FOOT[0] + np.cos(a) * k * rx, FOOT[1] + np.sin(a) * k * ry, k], -1)
    return out[np.argsort(out[:, 1])]


def clump(seed, rx, ry, many, tall, colours=GRASS, blooms=None, count=0, width=1.5):
    r = np.random.default_rng(seed)
    image = _shadow(rx, ry, 120)
    d = ImageDraw.Draw(image)
    tips = []
    for x, y, k in _places(r, many, rx, ry):
        long = tall * (1.1 - 0.5 * k) * r.uniform(0.6, 1.15)
        ink = _mix(colours[r.integers(len(colours))], (40, 44, 24), 0.25 * (1 - (y - FOOT[1] + ry) / (2 * ry)))
        tips.append(_blade(d, x, y, long, (x - FOOT[0]) / rx * 0.5 + r.normal(0.1, 0.22), width, ink))
    if blooms:
        for i in r.permutation(len(tips))[:count]:
            x, y = tips[i]
            ink = blooms[r.integers(len(blooms))]
            s = r.uniform(1.2, 2.0)
            d.ellipse([(x - s) * UP, (y - s * 0.8) * UP, (x + s) * UP, (y + s * 0.8) * UP], fill=_mix(ink, (40, 34, 26), 0.35) + (255,))
            d.ellipse([(x - s) * UP, (y - s) * UP, (x + s * 0.6) * UP, (y + s * 0.4) * UP], fill=ink + (255,))
    return image


def heather(seed):
    image = clump(seed, 24, 9, 150, 13, colours=[(70, 74, 44), (84, 82, 50), (62, 60, 42)], width=1.3)
    r = np.random.default_rng(seed + 1)
    d = ImageDraw.Draw(image)
    for x, y, k in _places(r, 190, 24, 9):
        y -= 13 * (1.05 - 0.5 * k) * r.uniform(0.55, 1.05)
        s = r.uniform(0.7, 1.3)
        d.ellipse([(x - s) * UP, (y - s * 1.3) * UP, (x + s) * UP, (y + s * 1.3) * UP], fill=HEATHER[r.integers(len(HEATHER))] + (235,))
    return image


SEVERAL = {'grass': 5, 'bloom': 3, 'heather': 2}


def cells():
    """name -> (rgb 0..1, cover, foot x, foot y)."""
    images = {
        'grass.0': clump(1, 25, 9, 170, 19), 'grass.1': clump(2, 17, 7, 100, 16), 'grass.2': clump(3, 30, 8, 170, 14),
        'grass.3': clump(4, 11, 5, 50, 20), 'grass.4': clump(5, 21, 10, 130, 23),
        'heather.0': heather(21), 'heather.1': heather(22),
    }
    for i, bloom in enumerate(BLOOMS):
        images['bloom.%d' % i] = clump(11 + i, 22, 8, 120, 14, blooms=[bloom], count=26)
    out = {}
    for name, image in images.items():
        a = np.asarray(image, np.float32) / 255
        a = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
        small = np.stack([np.asarray(Image.fromarray(a[..., k]).resize((WIDE, HIGH), Image.LANCZOS)) for k in range(4)], -1)
        cover = np.clip(small[..., 3], 0, 1)
        out[name] = (np.clip(small[..., :3] / np.maximum(cover[..., None], 1e-3), 0, 1), cover, *FOOT)
    return out


if __name__ == '__main__':
    import sys
    all_ = cells()
    back = Image.new('RGBA', (WIDE * 6, HIGH * 2), (92, 94, 48, 255))
    for i, (rgb, a, _, _) in enumerate(all_.values()):
        back.alpha_composite(Image.fromarray((np.dstack([rgb, a]) * 255 + 0.5).astype(np.uint8)), (i % 6 * WIDE, i // 6 * HIGH))
    back.convert('RGB').resize((WIDE * 12, HIGH * 4), Image.LANCZOS).save(sys.argv[1])
