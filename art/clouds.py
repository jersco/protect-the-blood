"""Clouds seen from where the game looks down: a field of heads upon heads that repeats, lit by the land's sun.

    python3 art/clouds.py          writes assets/clouds.webp

Red is how bright the cloud is there, green how early it is there when clouds gather (0 last, 1 first, spread evenly),
blue a fine wisp to tear their edges with.
"""
import numpy as np
from PIL import Image

N = 1024            # of the picture; the ground under it is N wide and 2 N deep
DEEP = 2 * N
UP = 0.866          # how much of a height the eye sees, at thirty degrees
rng = np.random.default_rng(11)


def wave(shape, power, low, high, seed):
    """Noise that repeats, from the frequencies between `low` and `high`, as it falls off by `power`."""
    r = np.random.default_rng(seed)
    fy = np.fft.fftfreq(shape[0]) * shape[0] * (N / shape[0])
    fx = np.fft.fftfreq(shape[1]) * shape[1]
    f = np.hypot(*np.meshgrid(fx, fy))
    a = np.where((f >= low) & (f <= high), 1.0 / np.maximum(f, 1.0) ** power, 0.0)
    w = np.fft.ifft2(a * np.exp(2j * np.pi * r.random(shape))).real
    return (w - w.mean()) / w.std()


def blur(a, s):
    fy, fx = np.fft.fftfreq(a.shape[0]), np.fft.fftfreq(a.shape[1])
    g = np.exp(-2 * (np.pi * s) ** 2 * (fy[:, None] ** 2 + fx[None, :] ** 2))
    return np.fft.ifft2(np.fft.fft2(a) * g).real


sun = np.array([-0.66, -0.28, 0.70])       # to the left, a little behind, and up
sun /= np.linalg.norm(sun)

# Heads in space, each upon the skin of a larger one: x to the right, y toward who looks, z up.
at, size, out, kin = [], [], [], []


def head(p, r, n, depth):
    at.append(p)
    size.append(r)
    out.append(n)
    if depth == 0:
        return
    count = {3: 24, 2: 14, 1: 5}[depth]
    for _ in range(count):
        d = rng.normal(size=3)
        d[2] = abs(d[2]) * 0.9 + 0.12
        d[1] += 0.75
        d /= np.linalg.norm(d)
        q = r * (0.30 + 0.17 * rng.random())
        head(p + d * (r - q * 0.35) * np.array([1.0, 1.0, 0.80]), q, 0.55 * n + 0.45 * d, depth - 1)


swell = wave((DEEP, N), 1.4, 1, 4, 3)
for k in range(150):
    x, y = rng.random() * N, rng.random() * DEEP
    r = 52.0 + 66.0 * rng.random() ** 1.8
    head(np.array([x, y, 26.0 * swell[int(y), int(x)] - 0.35 * r]), r, np.array([0.0, 0.0, 1.0]), 3 if r > 84 else 2)
print(len(at), 'heads')

near = np.full((N, N), -1e9)
form = np.zeros((N, N, 3))
tall = np.full((N, N), -60.0)
for p, r, n in zip(at, size, out):
    cx, cy = p[0], p[1] * 0.5 - p[2] * UP
    k = int(r) + 2
    xs, ys = np.arange(int(np.floor(cx)) - k, int(np.floor(cx)) + k + 1), np.arange(int(np.floor(cy)) - k, int(np.floor(cy)) + k + 1)
    dx, dy = np.meshgrid(xs + 0.5 - cx, ys + 0.5 - cy)
    dd = r * r - dx * dx - dy * dy
    d = np.sqrt(np.maximum(dd, 0.0))
    # Nearness is measured from the picture's own plane, so that it goes on over the seam.
    lies = p[2] * 2.0 + d
    g = np.ix_(ys % N, xs % N)
    front = (dd > 0.0) & (lies > near[g])
    own = np.stack([dx / r, 0.5 * dy / r + UP * d / r, -UP * dy / r + 0.5 * d / r], -1)
    near[g] = np.where(front, lies, near[g])
    f = form[g]
    f[front] = (own * 0.62 + n * 0.38)[front]
    form[g] = f
    t = tall[g]
    t[front] = (p[2] + (-UP * dy + 0.5 * d))[front]
    tall[g] = t

form = np.stack([blur(form[..., i], 1.6) * 0.30 + blur(form[..., i], 5.0) * 0.38 + blur(form[..., i], 14.0) * 0.32 for i in range(3)], -1)
form /= np.linalg.norm(form, axis=-1, keepdims=True) * 0.8 + 0.2
light = np.clip(np.einsum('ijk,k->ij', form, sun) * 0.72 + 0.28, 0.0, 1.0) ** 1.15
hollow = 0.55 * np.clip((blur(near, 22.0) - near) / 90.0, -0.7, 1.0) + 0.45 * np.clip((blur(near, 7.0) - near) / 34.0, -0.7, 1.0)
# What stands toward the sun takes it from what is behind.
block = np.zeros((N, N))
lean = np.array([sun[0], sun[1] * 0.5 - sun[2] * UP])
smooth = blur(tall, 2.0)
for step in range(6, 150, 6):
    over = np.roll(smooth, (-int(round(lean[1] * step)), -int(round(lean[0] * step))), (0, 1)) - smooth - step * sun[2]
    block = np.maximum(block, np.clip(over / (8.0 + step * 0.3), 0.0, 1.0))
block = blur(block, 3.0)
sky = np.clip(0.66 + 0.34 * form[..., 2] - hollow * 0.55, 0.0, 1.0)
b = 0.42 * sky + 0.62 * light * (1.0 - 0.6 * block) * (1.0 - 0.35 * np.clip(hollow, 0.0, 1.0))
b = blur(b, 1.2) * 0.45 + blur(b, 4.0) * 0.55
height = tall
low, high = np.percentile(b, 1.5) - 0.06, np.percentile(b, 99.8)
b = np.clip((b - low) / (high - low), 0.0, 1.0)


def even(a):
    order = np.empty(a.size)
    order[np.argsort(a, axis=None)] = np.linspace(0.0, 1.0, a.size)
    return order.reshape(a.shape)


first = even(blur(height, 3.0) + 10.0 * wave((N, N), 1.2, 8, 60, 8))
wisp = even(wave((N, N), 1.15, 6, 256, 9) + 0.6 * np.abs(wave((N, N), 1.0, 10, 90, 10)))
out = (np.stack([b, first, wisp], -1) * 255 + 0.5).astype(np.uint8)
import sys
from pathlib import Path
to = Path(__file__).resolve().parent.parent / 'assets/clouds.webp'
Image.fromarray(out).save(to, quality=88, method=6)
if len(sys.argv) > 1:
    Image.fromarray(np.tile(out[..., 0], (1, 2))).save(sys.argv[1])
print(to.stat().st_size)
