"""The pieces that lie flat or float, painted without the renderer: yards and paths, mist, the light round a window,
arrows and dust.

A picture here is (rgb, alpha) with the point that stands on the map at (ax, ay); tiles are `TILE` pixels wide."""
import numpy as np

import ground
import noise

# The sheet must stay within 4096 pixels a side: phones and the web shrink a larger picture.
TILE = 116
HW, HH = TILE // 2, TILE // 4
FRAME = 384
AX, AY = 192, 192
# Painted pixels to a tile before they are laid on the diamond.
FINE = 128


def sample(img, x, z, x0, z0, px):
    """Bilinear look into a painting that begins at x0, z0 with `px` pixels to a tile."""
    fx = np.clip((x - x0) * px - 0.5, 0, img.shape[1] - 1.001)
    fz = np.clip((z - z0) * px - 0.5, 0, img.shape[0] - 1.001)
    ix, iz = fx.astype(np.int64), fz.astype(np.int64)
    tx, tz = (fx - ix)[..., None], (fz - iz)[..., None]
    a = img[iz, ix] * (1 - tx) + img[iz, ix + 1] * tx
    b = img[iz + 1, ix] * (1 - tx) + img[iz + 1, ix + 1] * tx
    return a * (1 - tz) + b * tz


def _flat(colour):
    return np.ones((FRAME, FRAME, 3), np.float32) * (np.array(colour, np.float32) / 255)


def yards():
    """The trodden earth round a building of 1 to 4 tiles a side, and a road to each set of neighbours (bit 1 toward
    +tx, 2 +ty, 4 -tx, 8 -ty)."""
    out = {}
    for cells in (1, 2, 3, 4):
        half = cells / 2 + 0.6
        c = ground.Canvas(-half, -half, half * 2, half * 2, FINE, period=8, seed=21 + cells)
        rgb, _ = ground.paint(c, aprons=[(0, 0, cells - 0.9, cells - 0.9)])
        d = c.near_box([(0, 0, cells - 0.9, cells - 0.9)], 1.6) + (c.noise(2.4, 3) - 0.5) * 1.1 + (c.noise(8, 4) - 0.5) * 0.5
        out['yard.%d' % cells] = (rgb, (1 - noise.ramp(d, 0.1, 0.75)) * 0.95, half)
    ends = ((0.5, 0), (0, 0.5), (-0.5, 0), (0, -0.5))
    for mask in range(16):
        c = ground.Canvas(-1, -1, 2, 2, FINE, period=8, seed=31)
        lines = [([(0, 0), (ex * 1.15, ez * 1.15)], 0.17) for k, (ex, ez) in enumerate(ends) if mask >> k & 1]
        lines = lines or [([(0, 0), (0.001, 0)], 0.17)]
        rgb, _ = ground.paint(c, lines)
        d = np.full((c.h, c.w), 2.0, np.float32)
        for points, _ in lines:
            d = np.minimum(d, c.near_line(points, 1.0))
        d = d + (c.noise(3, 9) - 0.5) * 0.24 + (c.noise(9, 10) - 0.5) * 0.12
        keep = np.clip((0.56 - np.maximum(np.abs(c.gx), np.abs(c.gz))) / 0.05, 0, 1)
        out['path.%d' % mask] = (rgb, (1 - noise.ramp(d, 0.09, 0.27)) * 0.92 * keep, 1.0)
    return out


def laid(name, rgb, alpha, half):
    """A square painting of the ground round a point, laid flat as the map sees it: (rgb, alpha, ax, ay)."""
    wide = int(half * 2 * TILE) + 4
    high = wide // 2 + 4
    y, x = np.mgrid[0:high, 0:wide].astype(np.float32)
    ax, ay = wide // 2, high // 2
    dx, dy = (x + 0.5 - ax) / HW, (y + 0.5 - ay) / HH
    u, v = (dx + dy) / 2, (dy - dx) / 2
    inside = ((np.abs(u) < half) & (np.abs(v) < half)).astype(np.float32)
    a = sample(alpha[..., None], u, v, -half, -half, FINE)[..., 0] * inside
    return name, sample(rgb, u, v, -half, -half, FINE), a, ax, ay


def air():
    """The warm light round a lit window, drifting mist, dust, smoke and arrows: soft, and drawn by hand."""
    y, x = np.mgrid[0:FRAME, 0:FRAME].astype(np.float32)
    k = TILE / 128
    dx, dy = (x - AX) / k, (y - AY) * 2 / k
    r = np.hypot(dx, dy) / 120
    out = {'pool': (_flat((255, 179, 92)), np.clip(1 - r * r, 0, 1) ** 2 * 0.8)}
    grain = np.random.default_rng(7)
    for i in range(2):
        soft = np.zeros_like(r)
        for _ in range(9):
            cx, cy = grain.uniform(-90, 90), grain.uniform(-50, 50)
            soft += np.exp(-(((dx - cx) / 52) ** 2 + ((dy - cy) / 52) ** 2))
        a = np.clip(soft * 0.55, 0, 0.92) * np.clip((1 - np.hypot(dx / 180, dy / 130)) * 2.5, 0, 1)
        out['mist.%d' % i] = (_flat((143, 161, 186)), a)
    puff = np.zeros_like(r)
    for _ in range(14):
        cx, cy = grain.uniform(-44, 44), grain.uniform(-18, 18)
        puff += np.exp(-(((dx - cx) / 24) ** 2 + ((dy - cy * 2) / 30) ** 2))
    out['dust'] = (_flat((196, 176, 142)), np.clip(puff * 0.35, 0, 0.75) * np.clip((1 - np.hypot(dx / 90, dy / 90)) * 2.5, 0, 1))
    lumps = noise.fbm(x / FRAME, y / FRAME, 14, 91, 4)
    for i in range(4):
        # smoke as it rises: a small dark ball that swells, pales and thins
        t = i / 3
        rad = (13 + 30 * t) * k
        px, py = x - AX, y - AY
        d = np.hypot(px, py) / rad + (noise.fbm(x / FRAME + i * 0.13, y / FRAME, 18, 92 + i, 3) - 0.5) * 1.1
        a = np.clip((1.05 - d) * 2.2, 0, 1) * (0.78 - 0.5 * t)
        shade = np.clip(0.5 - (px - py) / (rad * 3), 0, 1)
        grey = 0.24 + 0.34 * t + 0.2 * (1 - shade) + (lumps - 0.5) * 0.3
        out['smoke.%d' % i] = (np.dstack([grey * 1.02, grey, grey * 0.96]).astype(np.float32), a)
    for i in range(4):
        # An arrow in flight: down-right, down-left, up-left, up-right.
        ux, uy = ((0.894, 0.447), (-0.894, 0.447), (-0.894, -0.447), (0.894, -0.447))[i]
        fx, fy = (x - AX) / k, (y - AY) / k
        along, off = fx * ux + fy * uy, np.abs(fy * ux - fx * uy)
        shaft = np.clip(1.6 - off, 0, 1) * np.clip(20 - np.abs(along), 0, 1)
        head = np.clip(4.5 - off - (along - 14) * 0.5, 0, 1) * ((along > 14) & (along < 23))
        fletch = np.clip(4 - off, 0, 1) * ((along < -13) & (along > -20))
        a = np.maximum(np.maximum(shaft, head), fletch)
        rgb = _flat((86, 62, 40))
        rgb[fletch > 0.3] = np.array((222, 214, 190), np.float32) / 255
        rgb[head > 0.3] = np.array((160, 166, 176), np.float32) / 255
        out['arrow.%d' % i] = (rgb, a)
    return out
