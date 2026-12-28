"""Takes out of a shape every corner that nobody would miss: a chip works on all of them, however small they are seen.

    python3 fewer.py ASSETS [--only PREFIX]
    python3 fewer.py ASSETS --between

`solid.py` and `folk.py` call this for what they make: what is built loses what does not show from the nearest view, and
people get a third shape, `.2`, for when they are small. The command does the same to files that were made without it, and to
nothing twice: people who have a `.2` are left alone, and of what is built only what `--only` names is done.

What is built is made for near and for far off. `--between` gives it a third shape for all that lies between them, so that
nobody sees one take the place of the other: it becomes `.1`, and the one for far off `.2`."""
import ctypes
import glob
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
D = 12
LIB = None
WOODS = ('tree', 'bush', 'berry', 'berry_picked')
# How far anything may move: in tiles for what is built; in heights of a person for people, who are seen up to 100 pixels high
# with `.1` and up to 45 with `.2`.
BUILT, PEOPLE = 0.0045, (0.005, 0.011)
# How many triangles at most a chest of people's pieces may have in `.1` and `.2`: two hundred of them are seen at once.
ROOM = {'worker': (2830, 2030), 'fighter': (3680, 2620), 'heavy': (4500, 3200), 'mage': (5190, 3610)}
# A part of a building of which so few pixels show, at 72 to a tile, is left out.
SPECK = 9
CLOAK = 17
# The shape between near and far: how far anything in it may move, in tiles, and the pixels a part must show.
BETWEEN, MOTE = 0.035, 30

SOLID = np.dtype([('p', '<i2', 4), ('n', 'i1', 4), ('uv', '<i2', 2), ('b', 'u1', 4)])
FOLK = np.dtype([('p', '<i2', 4), ('n', 'i1', 4), ('c', 'u1', 4), ('b', 'u1', 4), ('d', 'u1', 4)])


def library():
    global LIB
    if LIB:
        return LIB
    so = os.path.join(tempfile.gettempdir(), 'realm_fewer_%d.so' % os.getuid())
    src = os.path.join(HERE, 'fewer.c')
    if not os.path.exists(so) or os.path.getmtime(so) < os.path.getmtime(src):
        new = so + '.%d' % os.getpid()
        subprocess.run(['cc', '-O3', '-shared', '-fPIC', '-o', new, src], check=True)
        os.replace(new, so)
    LIB = ctypes.CDLL(so)
    LIB.fewer.argtypes = [ctypes.c_void_p] * 3 + [ctypes.c_int] * 2 + [ctypes.c_void_p, ctypes.c_int, ctypes.c_double, ctypes.c_int]
    return LIB


def collapse(what, kind, tri, most, room=0):
    v = np.zeros((len(what), D))
    v[:, :what.shape[1]] = what
    v = np.ascontiguousarray(v)
    _, place = np.unique(np.round(what[:, :3] * 8192).astype(np.int64), axis=0, return_inverse=True)
    place = np.ascontiguousarray(place.reshape(-1).astype(np.int32))
    kind = np.ascontiguousarray(kind.astype(np.int32))
    # Without triangles that are none already.
    p = place[tri]
    tri = tri[(p[:, 0] != p[:, 1]) & (p[:, 1] != p[:, 2]) & (p[:, 2] != p[:, 0])]
    t = np.ascontiguousarray(tri.astype(np.int32))
    at = lambda a: a.ctypes.data_as(ctypes.c_void_p)
    left = library().fewer(at(v), at(place), at(kind), len(v), int(place.max()) + 1, at(t), len(t), most, room)
    return t[:left]


def compact(corners, tri):
    """Only the corners that are used, in the order they first are."""
    flat = tri.reshape(-1)
    used, at, back = np.unique(flat, return_index=True, return_inverse=True)
    order = np.argsort(at)
    place = np.empty(len(used), np.int64)
    place[order] = np.arange(len(used))
    return corners[used[order]], place[back.reshape(-1)].reshape(-1, 3).astype('<u2')


def numbers(o):
    """Which corners have the same whole numbers."""
    return np.unique(o, axis=0, return_inverse=True)[1].reshape(-1)


def built(name, a, t, most=BUILT, speck=SPECK):
    """Corners and triangles of what is built, as `solid.packed` leaves them, with fewer of both."""
    if name.startswith('farm'):
        # Its grain is thinner than anything may move here: it would all go.
        return a, t, len(a) // 20, len(t) // 6
    import solid
    a, t = np.frombuffer(a, SOLID), np.frombuffer(t, '<u2').reshape(-1, 3).astype(np.int64)
    pos = a['p'][:, :3] / 4096.0
    piece = solid.together(pos, t)
    t = t[np.bincount(piece, solid.shown(pos, t))[piece] >= speck]
    uv = a['uv'] / 2048.0
    # A repeat of a stuff in tiles, by its median edge: a texture may slide as far as an edge may move.
    d, w = np.linalg.norm(pos[t[:, 0]] - pos[t[:, 1]], axis=1), np.linalg.norm(uv[t[:, 0]] - uv[t[:, 1]], axis=1)
    m = a['b'][t[:, 0], 0]
    long = np.ones(256)
    for k in np.unique(m):
        ok = (m == k) & (w > 1e-4) & (d > 1e-4)
        long[k] = np.median(d[ok] / w[ok]) if ok.any() else 0.5
    what = np.concatenate([pos, a['n'][:, :3] / 127.0 * 0.03, uv * long[a['b'][:, 0]][:, None] * 0.5, a['n'][:, 3:] / 127.0 * 0.06, a['b'][:, 1:2] / 255.0 * 0.05], 1)
    t = collapse(what, numbers(np.stack([a['b'][:, 0], a['b'][:, 2], a['b'][:, 3], a['p'][:, 3]], 1)), t, most)
    out, t = compact(a, t)
    return out.tobytes(), t.tobytes(), len(out), len(t)


def between(name, a, t):
    """The shape between near and far, from the one for near; none of a farm, whose grain is seen until it is far off."""
    return None if name.startswith('farm') else built(name, a, t, BETWEEN, MOTE)


def three_of(base):
    a, t = (open('%s.0.%s' % (base, end), 'rb').read() for end in 'vi')
    out = between(os.path.basename(base), a, t)
    if out is None or os.path.exists(base + '.2.v'):
        return base, 0, 0
    for end, data in zip('vi', out):
        os.rename('%s.1.%s' % (base, end), '%s.2.%s' % (base, end))
        with open('%s.1.%s' % (base, end), 'wb') as f:
            f.write(data)
    return base, len(t) // 6, out[3]


def in_file(base):
    a, t = (open('%s.0.%s' % (base, end), 'rb').read() for end in 'vi')
    out = built(os.path.basename(base), a, t)
    for end, data in zip('vi', out):
        with open('%s.0.%s' % (base, end), 'wb') as f:
            f.write(data)
    return base, len(t) // 6, out[3], len(a) // 20, out[2]


def person(name):
    folder, one = name
    a = np.fromfile(os.path.join(folder, one + '.1.v'), FOLK)
    t = np.fromfile(os.path.join(folder, one + '.1.i'), '<u2').reshape(-1, 3).astype(np.int64)
    out = []
    kind = numbers(np.stack([a['b'][:, 0], a['b'][:, 1], a['b'][:, 3], a['d'][:, 0], a['d'][:, 1]], 1))
    what = np.concatenate([a['p'] / 16384.0 * [1, 1, 1, .1], a['n'][:, :3] / 127.0 * 0.03, a['c'][:, :3] / 127.5 * 0.05, a['b'][:, 2:3] / 255.0 * 0.05], 1)
    # What a cloak has is there for it to bend: seen from near none of that goes.
    cloth = a['b'][t[:, 0], 0] == CLOAK
    for level, most in enumerate(PEOPLE):
        s = np.concatenate([collapse(what, kind, t[~cloth], most), t[cloth]]) if level == 0 else collapse(what, kind, t, most)
        while len(s) + 2 > ROOM.get(one, (1e9, 1e9))[level]:
            most *= 1.04
            s = np.concatenate([collapse(what, kind, t[~cloth], most), t[cloth]]) if level == 0 else collapse(what, kind, t, most)
        # The four corners of the shadow stay the first.
        b, s = compact(a, np.concatenate([[(0, 2, 1), (0, 3, 2)], s]))
        out.append((b, s))
    return one, len(t), len(a), out


def people(folder, only=''):
    names = [f[:-len('.0.v')] for f in sorted(os.listdir(folder)) if f.endswith('.0.v') and f.startswith(only) and not os.path.exists(os.path.join(folder, f[:-len('.0.v')] + '.2.v'))]
    for name in names:
        one, was, had, out = person((folder, name))
        for level, (corners, tri) in enumerate(out):
            base = os.path.join(folder, '%s.%d' % (one, level + 1))
            corners.tofile(base + '.v')
            tri[:2].tofile(base + '.s.i')
            tri[2:].tofile(base + '.i')
        print('%-14s triangles %5d -> %s  corners %5d -> %s' % (one, was, [len(t) - 2 for _, t in out], had, [len(c) for c, _ in out]))


def all_between(assets):
    import solid
    solid.LIB = solid.library()
    bases = [f[:-len('.0.v')] for f in sorted(glob.glob(os.path.join(assets, 'solids', '*.0.v'))) if os.path.basename(f).split('.')[0] not in WOODS + ('dead',)]
    with ProcessPoolExecutor(4) as pool:
        for base, was, now in pool.map(three_of, bases):
            print('%-14s triangles %5d -> %5d' % (os.path.basename(base), was, now))


def main():
    if '--between' in sys.argv:
        library()
        return all_between(sys.argv[1])
    only = sys.argv[3] if len(sys.argv) > 3 else None
    library()
    people(os.path.join(sys.argv[1], 'folk'), only or '')
    if only is None:
        return
    import solid
    solid.LIB = solid.library()
    bases = [f[:-len('.0.v')] for f in sorted(glob.glob(os.path.join(sys.argv[1], 'solids', '*.0.v'))) if os.path.basename(f).split('.')[0] not in WOODS and os.path.basename(f).startswith(only)]
    sums = np.zeros(4, int)
    with ProcessPoolExecutor(4) as pool:
        for base, *n in pool.map(in_file, bases):
            sums += n
            print('%-14s triangles %5d -> %5d  corners %5d -> %5d' % (os.path.basename(base), *n))
    print('together', sums)


if __name__ == '__main__':
    main()
