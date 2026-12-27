"""Paints the banner that is carried over a company of soldiers, in the pixels of the map's sheet: the pole with the
cloth's dark edge, the cloth in grey for the town's colour, and in front of it the hem and a sign of who they are."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

UP = 8
WIDE, HIGH = 72, 136
# Where the pole stands, and the cloth's sides, its top and where its two tails end.
FOOT = (36, 130)
LEFT, RIGHT, TOP, TAIL, FORK = 12, 60, 17, 84, 70
GILT, DARK, BONE = (212, 168, 92), (20, 15, 14), (240, 231, 208)
SIGNS = ('spear', 'bow', 'horse')


def _canvas():
    image = Image.new('RGBA', (WIDE * UP, HIGH * UP), (0, 0, 0, 0))
    return image, ImageDraw.Draw(image)


def _up(points):
    return [(x * UP, y * UP) for x, y in points]


def _cloth(by=0.0):
    mid = (LEFT + RIGHT) / 2
    return [(LEFT - by, TOP - by), (RIGHT + by, TOP - by), (RIGHT + by, TAIL + by * 1.6), (mid, FORK + by * 1.2),
            (LEFT - by, TAIL + by * 1.6)]


def _line(d, points, width, ink):
    d.line(_up(points), fill=ink, width=round(width * UP), joint='curve')
    r = width * UP / 2
    for x, y in _up(points):
        d.ellipse((x - r, y - r, x + r, y + r), fill=ink)


def _pole():
    image, d = _canvas()
    x, y = FOOT
    _line(d, [(x, 8), (x, y)], 5.6, DARK + (255,))
    d.polygon(_up(_cloth(2.6)), fill=DARK + (255,))
    _line(d, [(x, 8), (x, y - 1)], 2.8, (112, 82, 54, 255))
    _line(d, [(x - 0.7, 8), (x - 0.7, y - 1)], 0.9, (168, 130, 88, 255))
    return image


def _own():
    """The cloth hangs in folds: lit from the left, darker toward its foot."""
    mask = Image.new('L', (WIDE * UP, HIGH * UP), 0)
    ImageDraw.Draw(mask).polygon(_up(_cloth()), fill=255)
    yy, xx = np.mgrid[0:HIGH * UP, 0:WIDE * UP] / UP
    u = (xx - LEFT) / (RIGHT - LEFT)
    down = np.clip((yy - TOP) / (TAIL - TOP), 0, 1)
    folds = np.sin(u * 15.0 + 0.7 * np.sin(down * 3.0)) * (0.05 + 0.10 * down)
    shade = np.clip(0.97 - 0.10 * u - 0.16 * down + folds - 0.22 * np.exp(-(yy - TOP) / 2.5), 0, 1)
    grey = (shade * 255).astype(np.uint8)
    return Image.merge('RGBA', [Image.fromarray(grey)] * 3 + [mask])


def _sign(kind):
    """The sign alone, white on nothing: a spear with its head, a drawn bow, a horseshoe."""
    mask = Image.new('L', (WIDE * UP, HIGH * UP), 0)
    d = ImageDraw.Draw(mask)
    x, y = (LEFT + RIGHT) / 2, 45
    if kind == 'spear':
        for s in (-1, 1):
            _line(d, [(x - s * 11, y + 15), (x + s * 9, y - 11)], 3.2, 255)
            tip, back = np.array([x + s * 14.5, y - 18.0]), np.array([x + s * 7.5, y - 8.8])
            along = (tip - back) / np.linalg.norm(tip - back)
            side = np.array([-along[1], along[0]]) * 4.6
            d.polygon(_up([tip, back + along * 3.5 + side, back, back + along * 3.5 - side]), fill=255)
    elif kind == 'bow':
        turn = np.linspace(-1.12, 1.12, 40)
        arc = [(x - 8 + 17 * np.cos(t), y + 19 * np.sin(t)) for t in turn]
        _line(d, arc, 3.6, 255)
        _line(d, [arc[0], (x - 9, y), arc[-1]], 1.7, 255)
        _line(d, [(x - 13, y), (x + 11, y)], 2.4, 255)
        d.polygon(_up([(x + 18, y), (x + 9, y - 5), (x + 9, y + 5)]), fill=255)
    else:
        turn = np.linspace(np.pi * 0.74, np.pi * 2.26, 60)
        shoe = [(x + 11.5 * np.cos(t), y - 2 + 13 * np.sin(t)) for t in turn]
        _line(d, shoe, 7.4, 255)
        for i in (0, -1):
            sx, sy = shoe[i]
            d.rectangle([(sx - 5) * UP, (sy + 0.5) * UP, (sx + 5) * UP, (sy + 5) * UP], fill=255)
        for t in (1.0, 1.22, 1.78, 2.0):
            px, py = x + 11.5 * np.cos(np.pi * t), y - 2 + 13 * np.sin(np.pi * t)
            d.ellipse([(px - 1.2) * UP, (py - 1.2) * UP, (px + 1.2) * UP, (py + 1.2) * UP], fill=0)
    return mask


def _front(kind):
    image, d = _canvas()
    hem = _cloth(-1.6)
    _line(d, [hem[4], hem[0], hem[1], hem[2], hem[3], hem[4]], 1.7, GILT + (255,))
    # the bar the cloth hangs from, with a knob at each end, and the point of the pole
    for grow, ink in ((1.5, DARK), (0.0, GILT)):
        _line(d, [(LEFT - 4, TOP - 1), (RIGHT + 4, TOP - 1)], 3.4 + 2 * grow, ink + (255,))
        x = FOOT[0]
        d.polygon(_up([(x, 1 - grow * 0.6), (x + 5 + grow, 9), (x, 16 + grow), (x - 5 - grow, 9)]), fill=ink + (255,))
    sign = _sign(kind)
    edge = sign.filter(ImageFilter.GaussianBlur(1.0 * UP)).point(lambda a: min(255, a * 4))
    for mask, ink in ((edge, DARK), (sign, BONE)):
        layer = Image.new('RGBA', image.size, ink + (255,))
        layer.putalpha(mask if ink is BONE else mask.point(lambda a: a * 200 // 255))
        image.alpha_composite(layer)
    return image


def cells():
    """name -> (rgb 0..1, cover, foot x, foot y)."""
    out = {}
    for name, image in [('banner.pole', _pole()), ('banner.own', _own())] + [('banner.' + k, _front(k)) for k in SIGNS]:
        # Shrunk with its colour weighed by its cover, so that no dark comes in from outside.
        a = np.asarray(image, np.float32) / 255
        a[..., :3] *= a[..., 3:]
        small = np.stack([np.asarray(Image.fromarray(a[..., k]).resize((WIDE, HIGH), Image.LANCZOS)) for k in range(4)], -1)
        cover = np.clip(small[..., 3], 0, 1)
        out[name] = (np.clip(small[..., :3] / np.maximum(cover[..., None], 1e-3), 0, 1), cover, *FOOT)
    return out


if __name__ == '__main__':
    import sys
    # A proof to look at: the three signs in a few colours on grass.
    all_, back = cells(), Image.new('RGBA', (WIDE * 6, HIGH), (92, 98, 52, 255))
    for i, own in enumerate([(90, 140, 196), (184, 52, 48), (236, 230, 212), (50, 52, 64), (236, 204, 64), (110, 160, 60)]):
        for name in ('banner.pole', 'banner.own', 'banner.' + SIGNS[i % 3]):
            rgb, a, _, _ = all_[name]
            if name == 'banner.own':
                rgb = rgb * np.array(own) / 255
            back.alpha_composite(Image.fromarray((np.dstack([rgb, a]) * 255 + 0.5).astype(np.uint8)), (i * WIDE, 0))
    back.convert('RGB').resize((WIDE * 12, HIGH * 2), Image.LANCZOS).save(sys.argv[1])
