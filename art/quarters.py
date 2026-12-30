"""Fits the shapes of buildings to their lots and tells each how it is lit when it is turned.

    python3 -B art/quarters.py assets/solids [NAME...]

A building fills the tiles it stands on, so that a row of them has no gaps, and may be turned by quarters. How high the sun
must stand to reach a corner is known for the shape as it was made (byte 17); here it is worked out for the other three quarters
too, each as one of six steps, all three in the last byte: `quarter_sun` in life's shader/shapes.blood reads them. Run it after
solid.py and after the forge has made its kept shapes; run again it fits nothing twice.
"""
import glob
import json
import os
import sys

import numpy as np

import solid

CORNER = np.dtype([('p', '<i2', 3), ('part', '<u2'), ('n', 'i1', 4), ('uv', '<i2', 2), ('b', 'u1', 4)])
# How many tiles the lots of the kinds that may be turned are wide: `Kind.cells`.
WIDE = {'house': 2, 'barracks': 3, 'stable': 3, 'camp': 2, 'quarry': 2, 'store': 2, 'smelter': 2, 'smithy': 2, 'orchard': 3, 'piggery': 2,
        'bakery': 2, 'granary': 2, 'market': 3, 'armoury': 2, 'sanctum': 2, 'tower': 1, 'stair': 1, 'wall': 1, 'farm': 3, 'site.1': 1, 'site.2': 2, 'site.3': 3}
# Those whose walls are stretched to the edge of the lot: the others are fields, or fill theirs already.
FITS = ('house', 'barracks', 'stable', 'store', 'smithy', 'bakery', 'granary', 'armoury')
RIM = 0.05
MOST, LEAST = 1.60, 0.80
# Six steps of how high the sun must stand, as tangents; the shader has them too.
STEPS = np.array([0.0, 0.36, 0.65, 1.1, 1.8, 2.5])


def lot_of(name):
    """The kind of a shape's name, and how wide its lot is; none when it is not turned."""
    kind = name.split('.')[0] if not name.startswith('site') else name.rsplit('.', 1)[0]
    return kind, WIDE.get(kind)


def box(p):
    """From where to where its walls stand, but for a pole or a barrel beside them."""
    walls = p[p[:, 1] > 0.12]
    return np.percentile(walls[:, [0, 2]], 2, axis=0), np.percentile(walls[:, [0, 2]], 98, axis=0)


def fitted(near, far, wide):
    """Both levels of a shape moved to the middle of its lot and stretched to its edges, each way for itself."""
    p = near['p'] / 4096.0
    lo, hi = box(p)
    grow = np.clip((wide - 2 * RIM) / (hi - lo), LEAST, MOST)
    # Not out of all shape: a round tower stays nearly round.
    grow = np.minimum(grow, grow.min() * 1.35)
    mid = (lo + hi) / 2
    if (np.abs(grow - 1) < 0.02).all() and (np.abs(mid) < 0.02).all():
        return
    for v in (near, far):
        q, n = v['p'] / 4096.0, v['n'][:, :3] / 127.0
        for k, axis in enumerate((0, 2)):
            q[:, axis] = (q[:, axis] - mid[k]) * grow[k]
            n[:, axis] /= grow[k]
        n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        v['p'] = np.clip(np.round(q * 4096), -32767, 32767)
        v['n'][:, :3] = np.round(n * 127)


def sun_from(pos, nrm, tri):
    """For each corner the tangent above which the sun reaches it."""
    both = np.concatenate([pos, pos + nrm * 0.02])
    ends, shut = np.full(len(pos), 2.5), np.zeros(len(pos), bool)
    for s in solid.STEPS[::-1]:
        deep, _, p = solid.seen(both, tri, np.array([solid.SUN[0], s, solid.SUN[1]]), 54.0)
        q = p[len(pos):]
        x, z = q[:, 0].astype(int), q[:, 1].astype(int)
        free = sum((deep[np.clip(z + j, 0, deep.shape[0] - 1), np.clip(x + i, 0, deep.shape[1] - 1)] > q[:, 2] - 0.04).astype(int)
                   for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)))
        shut |= free < 3
        ends = np.where(shut, ends, s)
    return np.where(ends <= solid.STEPS[0], 0.0, ends)


def turned(p, quarters):
    """As `turned_quarters` in life turns it."""
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    return np.stack([(x, y, z), (z, y, -x), (-x, y, -z), (-z, y, x)][quarters], 1)


def light(v, tri):
    """Writes how the sun reaches it at each quarter."""
    pos, nrm = v['p'] / 4096.0, v['n'][:, :3] / 127.0
    pos[:, 1] = np.maximum(pos[:, 1], 0.0)
    steps = []
    for q in (0, 1, 2, 3):
        sun = sun_from(turned(pos, q), turned(nrm, q), tri)
        if q == 0:
            v['b'][:, 1] = np.round(np.clip(sun / 2.5, 0, 1) * 255)
        else:
            steps.append(np.abs(sun[:, None] - STEPS).argmin(1))
    # A stalk keeps its own number there.
    crop = (v['b'][:, 2] & 0xF0) != 0
    v['b'][:, 3] = np.where(crop, v['b'][:, 3], steps[0] + 6 * steps[1] + 36 * steps[2])


def main():
    folder, only = sys.argv[1], sys.argv[2:]
    kept = {'kept.%d' % b['id']: b['of'] for b in json.load(open(os.path.join(solid.HERE, 'adaptions.json')))['buildings']}
    for file in sorted(glob.glob(os.path.join(folder, '*.0.v'))):
        name = os.path.basename(file)[:-4]
        kind, wide = lot_of(kept.get(name, name))
        if wide is None or only and name not in only:
            continue
        levels = [np.fromfile(os.path.join(folder, '%s.%d.v' % (name, k)), CORNER) for k in (0, 1)]
        # What was fitted before has its light in the last byte already.
        near = levels[0]['b']
        if kind in FITS and not near[(near[:, 2] & 0xF0) == 0, 3].any():
            fitted(*levels, wide)
        for k, v in enumerate(levels):
            light(v, np.fromfile(os.path.join(folder, '%s.%d.i' % (name, k)), '<u2').reshape(-1, 3))
            v.tofile(os.path.join(folder, '%s.%d.v' % (name, k)))
        print(name, len(levels[0]), flush=True)


if __name__ == '__main__':
    main()
