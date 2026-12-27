"""The picture in the panels of something that is only drawn as a shape, and so has no place in the sheet:

    python3 portrait.py WORK NAME OUT.webp        # NAME as in `solid.THINGS`, such as tower.1

From the same side as the map shows it, with the textures `solid.py` has put into WORK."""
import sys

import numpy as np
from PIL import Image

import mats
import solid

SIZE = 768


def main():
    work, name, out = sys.argv[1:4]
    pos, nrm, uv, mat, tri, _tag = solid.gather(solid.THINGS[name])
    toward = np.array([0.7071 * 0.8660254, 0.5, 0.7071 * 0.8660254])
    fine = SIZE * 0.94 / max(np.ptp(pos[:, 1]) * 0.8660254 + 1.0, 1.0)
    _, who, at = solid.seen(pos, tri, toward, fine)
    y, x = np.nonzero(who >= 0)
    t = tri[who[y, x]]
    a, b, c = at[t[:, 0], :2], at[t[:, 1], :2], at[t[:, 2], :2]
    p = np.stack([x + 0.5, y + 0.5], 1)
    d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
    d = np.where(np.abs(d) < 1e-9, 1e-9, d)
    v = ((p[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (p[:, 1] - a[:, 1])) / d
    w = ((b[:, 0] - a[:, 0]) * (p[:, 1] - a[:, 1]) - (p[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])) / d
    v, w = np.clip(v, 0, 1), np.clip(w, 0, 1)
    mix = lambda q: q[t[:, 0]] * (1 - v - w)[:, None] + q[t[:, 1]] * v[:, None] + q[t[:, 2]] * w[:, None]
    sky, _ = solid.lit(pos, nrm, tri, (pos, tri))
    n, place, open_ = mix(nrm), mix(uv), mix(sky[:, None])[:, 0]
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-6)[:, None]
    lib = mats.Library(mats.CHOSEN, work)
    own = np.ones((len(x), 3)) * 0.5
    kind = mat[t[:, 0]]
    for m in np.unique(kind):
        k = kind == m
        spec = mats.MATERIALS[m]
        lin = (np.array(spec['tint']) / 255.0) ** 2.2
        if spec['tex']:
            art = (np.asarray(Image.open(lib.material(m)['albedo']).convert('RGB'), np.float64) / 255) ** 2.2
            h, l = art.shape[:2]
            own[k] = art[(place[k, 1] * h).astype(int) % h, (place[k, 0] * l).astype(int) % l] * lin
        else:
            own[k] = lin
    own[kind == "own"] = (0.09, 0.22, 0.48)
    sun = np.array([-0.35, 0.8, 0.75])
    sun /= np.linalg.norm(sun)
    light = 0.42 * open_[:, None] * np.array([0.8, 0.95, 1.2]) + 1.55 * np.maximum(n @ sun, 0)[:, None] * np.array([1.1, 1.0, 0.82])
    light[np.isin(kind, ['fire', 'flame'])] = 2.4
    rgb = np.clip(own * light, 0, 1) ** (1 / 2.2)
    art = np.zeros(who.shape + (4,), np.uint8)
    art[y, x, :3] = np.round(rgb * 255)
    art[y, x, 3] = 255
    im = Image.fromarray(art)
    im = im.crop(im.getbbox())
    side = max(im.size)
    square = Image.new('RGBA', (side, side))
    square.alpha_composite(im, ((side - im.width) // 2, (side - im.height) // 2))
    square.resize((192, 192), Image.LANCZOS).save(out, quality=88, method=6)


if __name__ == '__main__':
    main()
