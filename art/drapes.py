"""How cloth lies on a body: folds that a cloth simulation made, for whatever garment of `folk.py` wants them.

    python3 drapes.py FOLDER     reads what `drape/drape.js` wrote there (Blender's cloth, through baku) into `folds.npz`

A garment was let fall over a body and gathered at belt and cuffs. What is kept is how far each place of it stands off or
sinks in, against the smooth shape it began as: a small table by height and by the way round, in heights of a person."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
KEPT = None
ROWS, ROUND = 48, 64


def folds(name):
    global KEPT
    if KEPT is None:
        KEPT = {k: v for k, v in np.load(os.path.join(HERE, 'folds.npz')).items()}
    return KEPT[name].astype(float), KEPT[name + '_y'].astype(float)


def blurred(t, down, across):
    """Without what is finer than the corners that will show it stand apart."""
    for axis, much in ((0, down), (1, across)):
        r = int(np.ceil(much * 2))
        if much < .3:
            continue
        w = np.exp(-.5 * (np.arange(-r, r + 1) / much) ** 2)
        w /= w.sum()
        q = np.pad(t, [(r, r), (0, 0)], 'edge') if axis == 0 else np.pad(t, [(0, 0), (r, r)], 'wrap')
        t = np.apply_along_axis(lambda x: np.convolve(x, w, 'valid'), axis, q)
    return t


def off(name, angle, y, sides=24, step=.02, mirrored=False):
    """How far the cloth stands off at the way `angle` round and the height `y`, seen by corners `sides` to a round and `step` apart."""
    t, (top, low) = folds(name)
    t = blurred(t, .42 * step / (abs(top - low) / (len(t) - 1)), .38 * ROUND / sides)
    a = (-angle if mirrored else angle) / (2 * np.pi) * ROUND
    b = np.clip((y - top) / (low - top), 0, 1) * (len(t) - 1)
    i, j = np.minimum(b.astype(int), len(t) - 2), np.floor(a).astype(int)
    u, v = b - i, a - j
    g = lambda r, c: t[r, c % ROUND]
    return (g(i, j) * (1 - v) + g(i, j + 1) * v) * (1 - u) + (g(i + 1, j) * (1 - v) + g(i + 1, j + 1) * v) * u


def hanging(rows, cols, step=1.0):
    """The cloak as it came to hang: `rows` by `cols` places of it, and how deep in a fold each lies, -1 to 1."""
    if KEPT is None:
        folds('coat')
    g = KEPT['cloak'].astype(float)
    m, n = g.shape[:2]
    for axis, much in ((0, .40 * m / rows), (1, .36 * n / cols)):
        r = int(np.ceil(much * 2))
        w = np.exp(-.5 * (np.arange(-r, r + 1) / much) ** 2)
        w /= w.sum()
        pad = [(0, 0)] * 3
        pad[axis] = (r, r)
        g = np.apply_along_axis(lambda x: np.convolve(x, w, 'valid'), axis, np.pad(g, pad, 'reflect', reflect_type='odd'))
    a, b = np.linspace(0, m - 1, rows), np.linspace(0, n - 1, cols)
    i, j = np.minimum(a.astype(int), m - 2), np.minimum(b.astype(int), n - 2)
    u, v = (a - i)[:, None, None], (b - j)[None, :, None]
    q = (g[i][:, j] * (1 - v) + g[i][:, j + 1] * v) * (1 - u) + (g[i + 1][:, j] * (1 - v) + g[i + 1][:, j + 1] * v) * u
    r = np.hypot(q[..., 0], q[..., 2])
    k = max(3, cols // 5) | 1
    mean = np.apply_along_axis(lambda x: np.convolve(np.pad(x, k // 2, 'edge'), np.ones(k) / k, 'valid'), 1, r)
    return q, np.clip((r - mean) / .012, -1, 1)


def main():
    folder = sys.argv[1]
    spec = json.load(open(os.path.join(folder, 'spec.json')))['cloth']
    out = {}
    for name in ('coat', 'gown', 'breech', 'sleeve'):
        g = np.array(spec[name]['g'])
        m, n = g.shape[:2]
        p = np.array(json.load(open(os.path.join(folder, name + '.json')))).reshape(m, n, 3)
        mid = g.mean(1)
        table, ways = np.zeros((m, ROUND)), 2 * np.pi * np.arange(ROUND) / ROUND
        for i in range(m):
            # Against the smooth shape at the height where the place has come to lie.
            y = p[i, :, 1]
            c = np.stack([np.interp(-y, -mid[:, 1], mid[:, k]) for k in (0, 2)], 1)
            o = p[i][:, [0, 2]] - c
            a = np.arctan2(o[:, 1], o[:, 0])
            q = np.arange(n) * 2 * np.pi / n
            r0 = np.array([np.interp(-y[j], -mid[:, 1], np.hypot(g[:, j, 0] - mid[:, 0], g[:, j, 2] - mid[:, 2])) for j in range(n)])
            d = np.hypot(o[:, 0], o[:, 1]) - r0
            table[i] = np.interp(ways, np.append(q, 2 * np.pi), np.append(d, d[0]))
        rows = np.linspace(0, m - 1, ROWS)
        k = np.minimum(rows.astype(int), m - 2)
        table = table[k] * (1 - (rows - k))[:, None] + table[k + 1] * (rows - k)[:, None]
        # The folds, and only a little of how the whole of it was drawn in.
        broad_ = blurred(table, 0, 9)
        table = table - broad_ + np.clip(.35 * (broad_ - broad_.mean(1)[:, None]), -.006, .006)
        out[name] = np.clip(table, -.03, .03).astype(np.float16)
        out[name + '_y'] = np.array([mid[0, 1], mid[-1, 1]], np.float32)
        print(name, table.min().round(4), table.max().round(4), table.std().round(4))
    g = np.array(spec['cloak']['g'])
    out['cloak'] = np.array(json.load(open(os.path.join(folder, 'cloak.json')))).reshape(g.shape).astype(np.float16)
    np.savez_compressed(os.path.join(HERE, 'folds.npz'), **out)


if __name__ == '__main__':
    main()
