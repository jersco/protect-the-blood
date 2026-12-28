"""Hands the models of the buildings and the single pieces they are built from to the forge (`workshop/forge`), as they are
before anybody has looked at which of their triangles show.

    python3 raw.py FOLDER [NAME ...]      # house.2.0, smithy.1, kit.spire; without names, the list of all as list.json

A file is how long its heading is (u32), the heading as JSON, filled up to a multiple of four, then places and ways of the
corners (3 f32 each), where they are on their stuff (2 f32), their stuff by its number in the heading, their mark (u8 each,
filled up), and three corners (u32) for each triangle."""
import json
import os
import sys

import numpy as np

import arcane
import gloom
import gothic as G
import mats
import parts as P
import props as R
import relics
import roster
import sculpt
import solid
from mesh import Model, v

PI = np.pi
# A wall a tile wide whose face is at z = 0, looking toward +z: what hangs on a wall is modelled there.
WALL = P.Face('+z', 0, -0.5, 1.0, 1.0)


def made(fn):
    m = Model()
    fn(m)
    return m


def turret(m, stone='fieldstone', roof='slate', hung=False):
    low = 0.42 if hung else 0.0
    rings = [(0.02, low), (0.16, low + 0.2), (0.16, 1.1)] if hung else [(0.19, 0.0), (0.17, 0.12), (0.16, 1.1)]
    m.lathe(stone, v(0, 0, 0), rings, 8, False, PI / 8)
    m.lathe('rock_pale', v(0, 1.08, 0), [(0.16, 0), (0.2, 0.03), (0.17, 0.07)], 8, False, PI / 8)
    m.box('window', v(0, 0.8, 0.152), (0.05, 0.17, 0.014))
    m.box('window', v(0.152, 0.62, 0), (0.014, 0.15, 0.05))
    G.spire(m, (0, 1.14, 0), 0.19, 0.72, roof, 8, crockets=False, top=0.1)


def lantern(m):
    m.beam('iron', v(0, 0.02, 0), v(0, 0.02, 0.15), 0.014)
    m.beam('iron', v(0, -0.06, 0), v(0, 0.02, 0.1), 0.01)
    x, y, z = 0, -0.02, 0.14
    m.box('iron', v(x, y - 0.01, z), (0.05, 0.012, 0.05))
    m.box('window', v(x, y - 0.055, z), (0.034, 0.075, 0.034))
    m.box('iron', v(x, y - 0.1, z), (0.05, 0.012, 0.05))


def chains(m):
    for x, long in ((-0.1, 0.42), (0.02, 0.6), (0.13, 0.36)):
        arcane._chain(m, (x, 0, 0.03), (x + 0.02, -long, 0.05), sag=0.01, n=max(5, int(long * 18)), r=0.013)


def skull(m):
    gloom._skull(m, (0, 0, 0.05), 0.055)
    m.beam('timber_dark', v(0, -0.02, 0), v(0, -0.02, 0.05), 0.02)


def rag(m):
    gloom._rag(m, 'own', v(0, 0, 0.02), v(0, 0, 1), 0.2, 0.5, 3)


def dormer(m, roof='slate'):
    P.walls(m, 0, 0, 0.22, 0.24, -0.25, 0.14, 'plaster')
    G.lancet(m, P.Face('+z', 0, 0, 0.22, 0.24), 0.0, -0.06, 0.09, 0.13, 'timber_dark')
    P.gable_roof(m, 0, -0.04, 0.22, 0.32, 0.14, 0.26, roof, 'z', 0.04, 0.04, 9, gable='plaster', ridge='lead')


def shed(m, roof='shingles'):
    P.walls(m, 0, 0.16, 0.5, 0.32, 0.0, 0.3, 'planks_dark')
    P.slope(m, roof, v(-0.29, 0.3, 0.36), v(0.29, 0.3, 0.36), v(-0.29, 0.52, 0.0), v(0.29, 0.52, 0.0))
    P.door(m, P.Face('+z', 0, 0.16, 0.5, 0.32), 0.0, 0.17, 0.25)


def headstones(m):
    for k, (x, z) in enumerate(((-0.18, 0), (0.02, 0.05), (0.2, -0.03))):
        gloom._headstone(m, (x, 0, z), 0.1, 0.16 + 0.03 * k, 0.035, k % 3, (0.08, 0.06), 0.1 * k, 40 + k)


def beast(m):
    sculpt.beast(m, 'rock', (0, 0, 0.06), 0.0, 0.42)


# What may be put to a building: where it goes (`top` stands on whatever is highest, `wall` hangs on one, `foot` stands on the
# ground against it, `yard` on the ground beside it, `corner` where two walls meet), how it is made, and what it is called.
KIT = {
    'spire': ('top', lambda m: G.spire(m, (0, -0.06, 0), 0.17, 0.95, 'slate', 8), 'Needle spire'),
    'pinnacle': ('top', lambda m: G.pinnacle(m, (0, -0.05, 0), 0.1, 0.18, 0.3), 'Pinnacle'),
    'chimney': ('top', lambda m: P.chimney(m, (0, -0.25, 0), 0.62, 'fieldstone', 0.13), 'Chimney'),
    'flag': ('top', lambda m: P.flag(m, (0, -0.05, 0), 0.55), 'Flag'),
    'cross': ('top', lambda m: G.cross(m, (0, -0.02, 0), 0.24), 'Iron cross'),
    'dormer': ('top', dormer, 'Loft window'),
    'gargoyle': ('wall', beast, 'Gargoyle'),
    'banner': ('wall', lambda m: P.banner(m, WALL, 0.0, 0.0, 0.17, 0.42), 'Long banner'),
    'shield': ('wall', lambda m: P.shield(m, (0, 0, 0.015), v(0, 0, 1), 0.09), 'Shield'),
    'rag': ('wall', rag, 'Torn cloth'),
    'lantern': ('wall', lantern, 'Lantern'),
    'chains': ('wall', chains, 'Chains'),
    'skull': ('wall', skull, 'Skull'),
    'lancet': ('wall', lambda m: G.lancet(m, WALL, 0.0, -0.14, 0.13, 0.26), 'Pointed window'),
    'rose': ('wall', lambda m: G.rose(m, WALL, 0.0, 0.0, 0.15), 'Rose window'),
    'buttress': ('foot', lambda m: G.buttress(m, WALL, 0.0, 0.62), 'Buttress'),
    'shed': ('foot', shed, 'Lean-to'),
    'barrels': ('foot', lambda m: (R.barrel(m, (-0.09, 0, 0.09)), R.barrel(m, (0.08, 0, 0.1), 0.058, 0.14), R.crate(m, (0.24, 0, 0.11))), 'Barrels'),
    'wood': ('foot', lambda m: R.woodstack(m, (0, 0, 0.1), 6, 4), 'Firewood'),
    'turret': ('corner', turret, 'Corner tower'),
    'hung': ('corner', lambda m: turret(m, 'fieldstone', 'slate', True), 'Hung turret'),
    'graves': ('yard', headstones, 'Graves'),
    'brazier': ('yard', lambda m: arcane._brazier(m, (0, 0)), 'Brazier'),
    'cage': ('yard', lambda m: m.merge(relics.gibbet(), scale=0.62), 'Gallows'),
    'post': ('yard', lambda m: m.merge(gloom.lantern(), scale=0.8), 'Lantern post'),
    'cart': ('yard', lambda m: R.cart(m, (0, 0, 0), 0.4), 'Cart'),
    'well': ('yard', lambda m: R.well(m, (0, 0, 0)), 'Well'),
    'tree': ('yard', lambda m: m.merge(sculpt.dead(0, 1), scale=0.8), 'Dead tree'),
}


def thing(name):
    if name.startswith('kit.'):
        where, fn, _ = KIT[name[4:]]
        return roster.Thing(name, lambda: made(fn), (1, 1, 1, 1))
    return solid.THINGS[name]


def write(folder, name):
    pos, nrm, uv, mat, tri, tag = solid.gather(thing(name))
    if name.startswith('kit.'):
        # In a yard it is a common fire that burns, not a sorcerer's.
        mat = np.array([{'hexfire': 'flame', 'hexcore': 'fire'}.get(str(m), str(m)) for m in mat])
    names, stuff = np.unique(mat, return_inverse=True)
    head = json.dumps({'name': name, 'corners': len(pos), 'triangles': len(tri), 'stuffs': [str(n) for n in names]}).encode()
    head += b' ' * (-len(head) % 4)
    bytes_ = lambda a: (lambda b: b + b'\0' * (-len(b) % 4))(np.asarray(a, np.uint8).tobytes())
    path = os.path.join(folder, name + '.raw')
    with open(path + '.new', 'wb') as f:
        f.write(np.uint32(len(head)).tobytes() + head)
        for a in (pos, nrm, uv):
            f.write(np.asarray(a, '<f4').tobytes())
        f.write(bytes_(stuff) + bytes_(tag) + np.asarray(tri, '<u4').tobytes())
    os.replace(path + '.new', path)


def main():
    folder, names = sys.argv[1], sys.argv[2:]
    os.makedirs(folder, exist_ok=True)
    if not names:
        kinds = [k for k in solid.KINDS if k not in ('site', 'rubble', 'boulder', 'gold', 'stone', 'span', 'relic')]
        things = [n for n in solid.THINGS if n.split('.')[0] in kinds]
        with open(os.path.join(folder, 'list.json'), 'w') as f:
            json.dump({'things': {n: list(solid.GLOOM.get(n, solid.MOST[n.split('.')[0]])) for n in things},
                       'kit': {k: [where, said] for k, (where, _, said) in KIT.items()},
                       'dense': {k: m['dense'] for k, m in mats.MATERIALS.items()}}, f)
        return
    for name in names:
        write(folder, name)
        print(name, flush=True)


if __name__ == '__main__':
    main()
