"""Fur for the models: locks of hair and a square of short coat, grown and lit by bloodshot (realm_fur.film).
`python3 fur.py RENDERER WORK OUT.png` writes one picture: five locks in a row, each hanging from its root with its cover as alpha, and
beside them the coat, which repeats."""
import os, struct, subprocess, sys
import numpy as np
from PIL import Image
import job

RIGHT, UP, OUT = np.array([.70710678, 0, -.70710678]), np.array([-.35355339, .8660254, -.35355339]), np.array([.61237244, .5, .61237244])

def write(path, wide, high, ppu, anchor, grooms, mats, stands, sun, spp=160):
    b = b'RLM1' + struct.pack('<II', wide, high) + struct.pack('<I', 0)
    # Under everything a dark sheet, so that short fur does not show the sky.
    sheet = [(-9, -9, -.03), (9, -9, -.03), (9, 9, -.03), (-9, 9, -.03)]
    b += struct.pack('<I', 1) + struct.pack('<II', 4, 6) + b''.join(struct.pack('<8f', *p, 0, 0, 1, 0, 0) for p in sheet) + struct.pack('<6I', 0, 1, 2, 0, 2, 3)
    b += struct.pack('<I', len(grooms))
    for breakup, guides in grooms:
        b += struct.pack('<fI', breakup, len(guides))
        for (seed, count, radius, clump, frizz, fly, taper, trim), knots in guides:
            b += struct.pack('<II6f', seed, count, radius, clump, frizz, fly, taper, trim) + struct.pack('<I', len(knots)) + b''.join(struct.pack('<10f', *c, *n, *s, v) for c, n, s, v in knots)
    b += struct.pack('<I', len(mats))
    for tint, rough, group, fiber in mats: b += struct.pack('<3ff3f3IfIfI', *tint, rough, 0, 0, 0, 0, 0, 0, 1.0, group, 0.0, fiber)
    s = RIGHT * sun[0] + UP * sun[1] + OUT * sun[2]
    b += struct.pack('<I', 1) + struct.pack('<3f3f3f3ff3fIIII', ppu, *anchor, .42, .42, .42, .5, .5, .5, *s, .35, 2.6, 2.6, 2.6, spp, 0, len(stands), 0)
    for mesh, mat in stands: b += struct.pack('<II12f', mesh, mat, *RIGHT, *UP, *OUT, 0, 0, 0)
    open(path, 'wb').write(b)

def draw(binary, work, name, *a, **k):
    out = os.path.join(work, name); os.makedirs(out + '/frames', exist_ok=True); os.makedirs(out + '/aov', exist_ok=True); write(out + '/job.bin', *a, **k)
    env = dict(os.environ, REALM_JOB=out + '/job.bin', BLOODSHOT_AOV='matte', BLOODSHOT_AOV_DIR=out + '/aov')
    subprocess.run([binary, '--stills', out + '/frames', '--at', 'f0', '--size', '%dx%d' % (a[0], a[1]), '--scale', '1'], env=env, check=True, stdout=subprocess.DEVNULL)
    return job.picture(out, 0), job.matte(out, 0)[0]

def strand(r, root, tip, lift, wide, sway):
    """A guide from root to tip in the picture's plane, bowing `lift` toward the viewer."""
    n = 9; knots = []
    side = np.array([tip[1] - root[1], root[0] - tip[0], 0.0]); side = side / np.linalg.norm(side); ph = r.random() * 6
    for i in range(n):
        t = i / (n - 1); c = root + (tip - root) * t + side * sway * np.sin(t * 3.4 + ph) * t + np.array([0, 0, lift * np.sin(np.pi * min(1, .15 + t * .85))])
        w = wide * (1 - .80 * t ** 1.3); knots.append((c, side * w, np.array([0, 0, w * .45]), t))
    return knots

def main(binary, work):
    r = np.random.default_rng(4); locks = 5; W, H = 1280, 640; guides = []
    for k in range(locks):
        x0 = k + .5
        for g in range(17):
            f = (g + .5) / 17 * 2 - 1; root = np.array([x0 + f * .24, 1.96, 0]); long = (1.90 - .85 * abs(f) ** 1.3) * (.60 + .40 * r.random()); tip = np.array([x0 + f * (.10 + .34 * r.random()) + .16 * (r.random() - .5), 1.96 - long, 0])
            guides.append(((r.integers(1 << 30), 90, .0040, .74, .07, .12, .6, .30), strand(r, root, tip, .04 + .16 * r.random(), .074, .055)))
    pic, cover = draw(binary, work, 'locks', W, H, 256.0, (0.0, H - 64.0), [(.12, guides)], [((.62, .62, .62), .42, 1, 1)], [(1, 0)], (-.45, .75, .55))
    # The coat repeats: what grows near an edge grows beyond the other one too.
    guides = []; n = 34
    for i in range(n):
        for j in range(n):
            x, y = (i + r.random()) / n, (j + r.random()) / n; ln = .13 + .07 * r.random(); a = .35 * np.sin(x * 2 * np.pi) * np.cos(y * 2 * np.pi) + .5 * (r.random() - .5); seed = r.integers(1 << 30); z = .02 * r.random(); st = r.bit_generator.state
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if not (-.25 < x + dx < 1.25 and -.05 < y + dy < 1.25): continue
                    r.bit_generator.state = st; root = np.array([x + dx, y + dy, 0]); guides.append(((seed, 46, .0016, .55, .06, .10, .6, .2), strand(r, root, root + np.array([np.sin(a) * ln, -np.cos(a) * ln, 0]), .030 + z, .026, .012)))
    coat, _ = draw(binary, work, 'coat', 640, 640, 640.0, (0.0, 640.0), [(.12, guides)], [((.62, .62, .62), .42, 1, 1), ((.03, .03, .03), 1.0, 1, 0)], [(1, 0), (0, 1)], (-.35, .80, .50))
    a = np.zeros((640, 1920, 4), np.float32); sky = np.median(pic[cover < .01], 0); a[:, :1280, :3] = np.where(cover[..., None] > .02, (pic - sky * (1 - cover[..., None])) / np.maximum(cover[..., None], .02), .2); a[:, :1280, 3] = cover; a[:, 1280:, :3] = coat; a[:, 1280:, 3] = 1
    a[..., :3] = job.srgb(np.clip(a[..., :3], 0, 1)); Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(sys.argv[3])
main(sys.argv[1], sys.argv[2])
