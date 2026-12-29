"""What `sculpt.film` modelled with bloodshot, as models of the game: `sculpts/NAME.LEVEL.glb`, level 0 for near by and
every further one with fewer triangles. A stuff lies on each face along the axis it faces most."""
import json
import os
import struct

import numpy as np

from mesh import Model

HERE = os.path.dirname(os.path.abspath(__file__))
# What stands in the land: the name, the stuff of its first material, how far it is turned toward whoever looks, and its
# size in tiles.
STANDING = (('saint', 'rock', 45, 1.0), ('gargoyle', 'rock', 45, 1.0), ('hand', 'rock', 38, 1.0),
            ('ruin', 'ashlar', 40, 1.0), ('basin', 'rock', 45, 1.0))
# By the number in a material's red, in sixteenths.
STUFF = {1: 'ashlar', 2: 'iron', 3: 'blood', 4: 'blood', 5: 'timber_dark', 6: 'tiles_dark', 7: 'daub'}
DEAD = 3


def read(path):
    """The meshes of a GLB as (number of its material, places, normals, triangles)."""
    raw = open(path, 'rb').read()
    long = struct.unpack('<I', raw[12:16])[0]
    what, data = json.loads(raw[20:20 + long]), raw[28 + long:]

    def part(i):
        a = what['accessors'][i]
        view = what['bufferViews'][a['bufferView']]
        kind = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']]
        wide = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        at = view.get('byteOffset', 0) + a.get('byteOffset', 0)
        step = view.get('byteStride', 0) or wide * int(kind[2])
        rows = np.frombuffer(data, np.uint8)[at:at + step * a['count']] if step * a['count'] + at <= len(data) else np.frombuffer(data, np.uint8)[at:]
        if step == wide * int(kind[2]):
            return np.frombuffer(rows.tobytes(), kind).reshape(-1, wide)
        rows = np.pad(rows, (0, step * a['count'] - len(rows))).reshape(-1, step)[:, :wide * int(kind[2])]
        return np.frombuffer(rows.tobytes(), kind).reshape(-1, wide)

    for node in what['nodes']:
        if 'mesh' not in node:
            continue
        for p in what['meshes'][node['mesh']]['primitives']:
            stuff = what['materials'][p['material']] if 'material' in p else {}
            red = stuff.get('pbrMetallicRoughness', {}).get('baseColorFactor', [0])[0]
            pos, nrm = part(p['attributes']['POSITION']), part(p['attributes']['NORMAL'])
            tri = part(p['indices']).reshape(-1, 3) if 'indices' in p else np.arange(len(pos)).reshape(-1, 3)
            yield int(round(red * 16)), pos.astype(np.float64), nrm.astype(np.float64), tri.astype(np.int64)


def add(m, stuff, pos, nrm, tri):
    face = np.abs(np.cross(pos[tri[:, 1]] - pos[tri[:, 0]], pos[tri[:, 2]] - pos[tri[:, 0]]))
    axis = np.argmax(face * [1.0, 0.8, 1.0], 1)
    for k, (a, b) in enumerate(((2, 1), (0, 2), (0, 1))):
        mine = tri[axis == k]
        if not len(mine):
            continue
        used, back = np.unique(mine, return_inverse=True)
        m.add(stuff, pos[used], nrm[used], pos[used][:, [a, b]], back.reshape(-1, 3))


def model(name, first, turn=0.0, size=1.0, level=0):
    """A sculpture whose first material is `first`, turned by `turn` degrees. Every triangle of it is meant."""
    out = Model()
    out.whole = True
    a = np.radians(turn)
    way = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    for number, pos, nrm, tri in read(os.path.join(HERE, 'sculpts', '%s.%d.glb' % (name, level))):
        if name == 'basin' and STUFF.get(number, first) == 'blood':
            # The pool in the basin is the game's own shape (`bloodpool`), raised and sunk as it fills: the runs stay.
            sunk = np.max(pos[tri][:, :, 1], axis=1) < 0.26
            round_ = np.max(np.hypot(pos[tri][:, :, 0], pos[tri][:, :, 2]), axis=1) < 0.58
            tri = tri[~(sunk & round_)]
            if not len(tri):
                continue
        add(out, STUFF.get(number, first), pos @ way.T * size, nrm @ way.T, tri)
    return out


def standing(n, level=0):
    return model(*STANDING[n], level=level)


def beast(m, stuff, at, turn=0.0, size=0.5):
    """Sets the gargoyle without its pillar on a parapet or a corner of `m`, looking to +z turned by `turn` degrees."""
    a = np.radians(turn)
    way = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    for number, pos, nrm, tri in read(os.path.join(HERE, 'sculpts', 'beast.1.glb')):
        if number == 0:
            add(m, stuff, ((pos - [0, 1.10, 0]) @ way.T) * size + np.asarray(at, np.float64), nrm @ way.T, tri)


def dead(n, level=0):
    """A dead tree at each of the levels `woods.LEVELS` has."""
    return model('dead_%d' % n, 'bark', level=level)
