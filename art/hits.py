"""What is written over a fight: the numbers of a blow, a few words, the splash behind them, the beam across a barred
door and the ring where a great club comes down. Letters are Grenze Gotisch, which the app has already.

    python3 hits.py ../assets ../show/pieces/hits.blood"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

UP = 4
WORDS = ['Ambush', 'Unseen', 'Blocked', 'Opening', 'Riposte']
BONE, DARK = (246, 238, 218), (16, 10, 10)


def shrunk(image):
    a = np.asarray(image, np.float32) / 255
    a = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
    size = (image.width // UP, image.height // UP)
    b = np.stack([np.asarray(Image.fromarray(a[..., k]).resize(size, Image.LANCZOS)) for k in range(4)], -1)
    cover = np.clip(b[..., 3], 0, 1)
    rgb = np.clip(b[..., :3] / np.maximum(cover[..., None], 1e-3), 0, 1)
    return Image.fromarray((np.dstack([rgb, cover]) * 255 + 0.5).astype(np.uint8))


def letters(font, text, edge=3.2, gap=0):
    wide, high = round(font.getlength(text)) + 14 * UP, round(font.size * 1.25)
    high += -high % UP
    wide += -wide % UP
    ink = Image.new('L', (wide, high))
    ImageDraw.Draw(ink).text((7 * UP, high * 0.76), text, font=font, fill=255, anchor='ls')
    round_ = ink.filter(ImageFilter.GaussianBlur(edge * UP / 2)).point(lambda a: min(255, a * 5))
    out = Image.new('RGBA', ink.size, DARK + (0,))
    out.putalpha(round_)
    face = Image.new('RGBA', ink.size, BONE + (255,))
    face.putalpha(ink)
    out.alpha_composite(face)
    return shrunk(out)


def splash(seed):
    """Grey, for the game to colour: a blot with drops flung from it."""
    r = np.random.default_rng(seed)
    w, h = 96 * UP, 72 * UP
    m = Image.new('L', (w, h))
    d = ImageDraw.Draw(m)
    turns = np.linspace(0, 2 * np.pi, 26, endpoint=False)
    long = np.where(np.arange(26) % 2 == 0, 1.0, 0.66) * r.uniform(0.82, 1.1, 26)
    d.polygon([(w / 2 + np.cos(t) * k * w * 0.41, h / 2 + np.sin(t) * k * h * 0.42) for t, k in zip(turns, long)], fill=255)
    for _ in range(9):
        t, k, s = r.uniform(0, 6.28), r.uniform(0.40, 0.47), r.uniform(1.2, 3.2) * UP
        x, y = w / 2 + np.cos(t) * k * w, h / 2 + np.sin(t) * k * h
        d.ellipse([x - s, y - s, x + s, y + s], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.4 * UP)).point(lambda a: 255 if a > 128 else a * a // 128)
    shade = np.linspace(255, 170, h)[:, None] * np.ones((1, w))
    core = np.asarray(m.filter(ImageFilter.GaussianBlur(5 * UP)), np.float32) / 255
    grey = np.clip(shade * (0.5 + 0.5 * core), 0, 255).astype(np.uint8)
    return shrunk(Image.merge('RGBA', [Image.fromarray(grey)] * 3 + [m]))


def beam():
    """Two rough boards nailed across a door."""
    image = Image.new('RGBA', (120 * UP, 96 * UP))
    r = np.random.default_rng(5)
    for turn, y in ((17, 48), (-15, 48)):
        board = Image.new('RGBA', image.size)
        d = ImageDraw.Draw(board)
        d.rectangle([6 * UP, (y - 9) * UP, 114 * UP, (y + 9) * UP], fill=(24, 15, 11, 255))
        for k in range(16):
            tone = 0.72 + 0.4 * r.random()
            top = y - 7.5 + k * 15 / 16
            d.rectangle([8 * UP, top * UP, 112 * UP, (top + 1) * UP], fill=tuple(int(c * tone) for c in (122, 82, 52)) + (255,))
        for x in (17, 103):
            d.ellipse([(x - 3) * UP, (y - 3) * UP, (x + 3) * UP, (y + 3) * UP], fill=(40, 38, 40, 255))
            d.ellipse([(x - 2) * UP, (y - 2.4) * UP, (x + 1) * UP, (y + 0.4) * UP], fill=(150, 146, 144, 255))
        image.alpha_composite(board.rotate(turn, Image.BICUBIC))
    return shrunk(image)


def ring():
    """Lies on the ground, twice as wide as high: an even glow with a hard edge."""
    h, w = 100, 200
    y, x = np.mgrid[0:h, 0:w]
    k = np.hypot((x - w / 2 + 0.5) / (w / 2 - 3), (y - h / 2 + 0.5) / (h / 2 - 2))
    a = np.clip((1 - k) * 40, 0, 1) * (0.34 + 0.2 * k ** 3) + np.exp(-((k - 0.97) / 0.03) ** 2) * 0.6
    return Image.fromarray(np.dstack([np.full((h, w, 3), 255), np.clip(a, 0, 1) * 255]).astype(np.uint8))


def main(assets, table):
    here = os.path.join(assets, 'fonts', 'GrenzeGotisch.ttf')

    def font(size):
        f = ImageFont.truetype(here, size * UP)
        try:
            f.set_variation_by_axes([700])
        except OSError:
            pass
        return f
    cells = {'digit%d' % n: letters(font(50), str(n)) for n in range(10)}
    cells.update({'word%d' % i: letters(font(38), w) for i, w in enumerate(WORDS)})
    cells.update(splash0=splash(3), splash1=splash(8), beam=beam(), ring=ring())
    x = y = 2
    row, places = 0, {}
    for name, im in sorted(cells.items(), key=lambda c: (-c[1].height, c[0])):
        if x + im.width + 2 > 512:
            x, y, row = 2, y + row + 3, 0
        places[name] = (x, y, im.width, im.height)
        x += im.width + 3
        row = max(row, im.height)
    sheet = Image.new('RGBA', (512, y + row + 2))
    for name, (px, py, _, _) in places.items():
        sheet.paste(cells[name], (px, py))
    sheet.save(os.path.join(assets, 'hits.webp'), 'WEBP', quality=92, method=6)

    def cut(name):
        px, py, w, h = places[name]
        return 'scene.Cut { x: %du16, y: %du16, w: %du16, h: %du16, foot_x: %di16, foot_y: %di16 }' % (px, py, w, h, w // 2, h // 2)
    out = ['/// Made by art/hits.py: what is written over a fight, cut from assets/hits.webp. Each stands by its middle.', 'namespace realm.show', '',
           'fn hits_sheet() -> scene.Sheet { scene.Sheet { source: "asset:hits.webp", wide: %du32, high: %du32, px: 0.25f32 } }' % sheet.size, '',
           'const DIGITS: [scene.Cut; 10] = [', *['    %s,' % cut('digit%d' % n) for n in range(10)], ']', '',
           '/// ' + ', '.join(WORDS) + '.', 'const HIT_WORDS: [scene.Cut; %d] = [' % len(WORDS), *['    %s,' % cut('word%d' % i) for i in range(len(WORDS))], ']', '',
           'const SPLASHES: [scene.Cut; 2] = [', *['    %s,' % cut('splash%d' % i) for i in range(2)], ']', '',
           'fn beam_cut() -> scene.Cut { %s }' % cut('beam'), 'fn danger_cut() -> scene.Cut { %s }' % cut('ring'), '']
    with open(table, 'w') as f:
        f.write('\n'.join(out))


main(*sys.argv[1:3])
