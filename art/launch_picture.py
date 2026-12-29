#!/usr/bin/env python3
"""The launch picture and the emblem the title shows.

`launch.png` beside app.json (device and name on #0B0A0E), its web twin
`launch.webp`, and `assets/pictures/emblem.webp` for the title screen.
The emblem itself comes from ../pics/emblem*.png when the lead's finished
picture is there; until then a drawn stand-in (crown over a blood drop,
brass and red, warmed from below) is made here. Re-run after replacing it.
"""
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
PICS = ROOT.parent / "pics"
GROUND = (11, 10, 14)


def lerp(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def gradient(size, top, mid, foot):
    img = Image.new("RGB", size)
    px = img.load()
    w, h = size
    for y in range(h):
        t = y / max(h - 1, 1)
        c = lerp(top, mid, t * 2) if t < 0.5 else lerp(mid, foot, (t - 0.5) * 2)
        for x in range(w):
            px[x, y] = c
    return img


def standin_emblem():
    """A crown over a blood drop, brass worn dark at the foot, lit from below."""
    S = 1024
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r in range(330, 0, -20):
        a = int(70 * (1 - r / 330))
        gd.ellipse([512 - r, 700 - r, 512 + r, 700 + r], fill=(255, 140, 50, a))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))

    crown = [(205, 320), (365, 485), (512, 245), (659, 485), (819, 320), (850, 615), (174, 615)]
    band = [(174, 615), (850, 615), (850, 765), (174, 765)]

    def shade(poly, top, foot, alpha=255):
        mask = Image.new("L", (S, S), 0)
        ImageDraw.Draw(mask).polygon(poly, fill=255)
        grad = gradient((S, S), top, top, foot).convert("RGBA")
        grad.putalpha(mask.point(lambda v: v * alpha // 255))
        return grad

    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).polygon(crown + band, fill=(0, 0, 0, 120))
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(18)).crop((0, 0, S, S)))
    moved = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    md = ImageDraw.Draw(moved)
    md.polygon([(x, y + 22) for x, y in crown + band], fill=(0, 0, 0, 110))
    img.alpha_composite(moved.filter(ImageFilter.GaussianBlur(14)))

    img.alpha_composite(shade(crown, (238, 205, 130), (122, 94, 50)))
    img.alpha_composite(shade(band, (150, 116, 64), (74, 54, 28)))
    d = ImageDraw.Draw(img)
    # Balls on the spike tips.
    for x, y in [(205, 318), (512, 240), (819, 318)]:
        d.ellipse([x - 42, y - 42, x + 42, y + 42], fill=(232, 200, 126, 255), outline=(26, 18, 10, 255), width=9)
        d.ellipse([x - 20, y - 24, x + 4, y - 2], fill=(255, 240, 200, 160))
    # The drop of blood hanging from the band.
    drop_top, drop_c, drop_r = 650, (512, 812), 118
    pts = []
    for i in range(41):
        t = i / 40.0
        y = drop_top + t * (drop_c[1] + drop_r - drop_top)
        half = drop_r * (t ** 0.55) * (1 - 0.25 * t * t) if t < 0.45 else drop_r * (1 - ((t - 0.45) / 0.55) ** 2) ** 0.5
        pts.append((drop_c[0] - half, y))
    for i in range(40, -1, -1):
        t = i / 40.0
        y = drop_top + t * (drop_c[1] + drop_r - drop_top)
        half = drop_r * (t ** 0.55) * (1 - 0.25 * t * t) if t < 0.45 else drop_r * (1 - ((t - 0.45) / 0.55) ** 2) ** 0.5
        pts.append((drop_c[0] + half, y))
    img.alpha_composite(shade(pts, (216, 54, 44), (96, 10, 16)))
    d = ImageDraw.Draw(img)
    d.ellipse([drop_c[0] - 52, drop_c[1] - 66, drop_c[0] - 8, drop_c[1] - 6], fill=(255, 205, 170, 130))
    d.line(pts + [pts[0]], fill=(20, 4, 6, 220), width=7)
    # Rivets and worn edges.
    for x in range(250, 800, 92):
        d.ellipse([x - 13, 682 - 13, x + 13, 682 + 13], fill=(216, 184, 112, 255), outline=(30, 20, 10, 255), width=5)
    d.line(crown + [crown[0]], fill=(24, 16, 8, 255), width=10)
    d.line(band + [band[0]], fill=(24, 16, 8, 255), width=10)
    d.line([(185, 628), (839, 628)], fill=(255, 232, 170, 140), width=6)
    rnd = random.Random(7)
    for _ in range(34):
        x = rnd.randint(190, 830)
        y = rnd.randint(300, 750)
        ln = rnd.randint(8, 42)
        d.line([(x, y), (x + ln, y + rnd.randint(-9, 3))], fill=(40, 28, 14, rnd.randint(18, 52)), width=2)
    d.line([(215, 330), (360, 480), (505, 260)], fill=(255, 240, 195, 90), width=7)
    return img


def emblem_source():
    found = [PICS / "emblem.png"] if (PICS / "emblem.png").exists() else (sorted(PICS.glob("emblem*.png")) if PICS.exists() else [])
    if not found:
        return standin_emblem()
    img = Image.open(found[0]).convert("RGBA")
    if img.getchannel("A").getextrema()[0] > 10:
        return img
    # An opaque emblem on a dark ground: let the dark fall away, keep the metal.
    lum = img.convert("L").point(lambda v: max(0, min(255, (v - 18) * 4)))
    img.putalpha(lum)
    return img


def main():
    emblem = emblem_source()
    emblem = emblem.resize((768, 768), Image.LANCZOS)
    emblem.save(ROOT / "assets/pictures/emblem.webp", quality=88, method=6)

    W = H = 1080
    pic = Image.new("RGB", (W, H), GROUND)
    # Warm firelight from below, and ash in the air.
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    for r in range(560, 0, -14):
        a = int(90 * (1 - r / 560) ** 1.5)
        gd.ellipse([W // 2 - r, 820 - r * 0.72, W // 2 + r, 820 + r * 0.72], fill=(255, 132, 44, a))
    pic.paste(glow.filter(ImageFilter.GaussianBlur(50)), (0, 0), glow.filter(ImageFilter.GaussianBlur(50)))
    rnd = random.Random(11)
    od = ImageDraw.Draw(pic, "RGBA")
    for _ in range(700):
        x, y = rnd.randint(0, W), rnd.randint(0, H)
        od.ellipse([x, y, x + 2, y + 2], fill=(200, 190, 170, rnd.randint(8, 36)))
    big = emblem.resize((620, 620), Image.LANCZOS)
    pic.paste(big, ((W - 620) // 2, 120), big)
    font = ImageFont.truetype(str(ROOT / "assets/fonts/GrenzeGotisch.ttf"), 104)
    words = "Protect the Blood"
    box = od.textbbox((0, 0), words, font=font)
    tw = box[2] - box[0]
    x = (W - tw) // 2 - box[0]
    od.text((x + 3, 793), words, font=font, fill=(255, 154, 60, 28))
    od.text((x, 788), words, font=font, fill=(0, 0, 0, 200))
    od.text((x, 785), words, font=font, fill=(230, 220, 198, 255))
    pic.save(ROOT / "launch.png")
    pic.save(ROOT / "launch.webp", quality=82, method=6)
    print("launch.png", (ROOT / "launch.png").stat().st_size, "launch.webp", (ROOT / "launch.webp").stat().st_size)


if __name__ == "__main__":
    main()
