"""What is drawn: every building, wild thing and person, with the room its picture needs.

A `Thing` is a name, what builds its model, and how far the picture reaches from the foot in world units: left, right,
up and down on the screen."""
from collections import namedtuple

import numpy as np

import arcane
import castle
import forge
import clutter as clutter_art
import gloom as gloom_art
import hearth
import homes
import larder
import mountain
import nature
import people
import props as R
import relics
import scatter
import sculpt
import sites
import spans
import stairs
import walls
import works
from mesh import Model

# `baked`: its shadow is in its own picture, as for all that is low or walks; else the shadow is a picture of its own,
# which the game lays on the ground under everything that stands.
Thing = namedtuple('Thing', 'name make reach night own baked look', defaults=(False, False, False, False))

AGES = (1, 2, 3)
# The footprints, cells wide and deep, as the rules have them (rules); a test compares.
CELLS = {'hall': 4, 'barracks': 3, 'stable': 3, 'farm': 3, 'market': 3, 'archery': 3, 'temple': 3, 'shrine': 3,
         'house': 2, 'camp': 2, 'quarry': 2, 'mine': 2, 'mill': 2, 'store': 2, 'wall': 1, 'gate': 1, 'tower': 1,
         'smelter': 2, 'smithy': 2, 'orchard': 3, 'piggery': 2, 'bakery': 2, 'granary': 2, 'armoury': 2, 'sanctum': 2}
HOUSES = 4
# Modelled, and left out of the sheet, of which they would take a fifth: the rules do not have them yet, or, as the tower, they
# are only drawn as shapes.
LATER = ('temple', 'market', 'archery', 'mine', 'mill', 'tower', 'smelter', 'smithy', 'orchard', 'piggery', 'bakery', 'granary', 'armoury',
         'sanctum')
# Mountains for squares of 2, 3 and 4 tiles a side, two each, that overlap into ranges: their summits as
# (x, z, radius, height) in tiles. One of each larger size has two summits.
PEAKS = [[(0.0, 0.0, 1.7, 1.55)], [(0.0, 0.0, 1.75, 1.8)],
         [(0.0, 0.0, 2.4, 2.45)], [(-0.55, 0.3, 2.0, 2.2), (0.75, -0.45, 1.7, 1.75)],
         [(0.0, 0.0, 3.0, 3.2)], [(-0.8, 0.5, 2.6, 2.9), (0.9, -0.6, 2.2, 2.35)],
         # a long crest of four uneven tops, and a broad bare shoulder with a saddle
         [(-2.1, 1.7, 1.7, 2.1), (-0.8, 0.5, 2.0, 2.75), (0.6, -0.7, 1.9, 2.35), (1.9, -1.9, 1.6, 2.0)],
         [(-1.1, 0.8, 2.3, 1.55), (1.0, -0.9, 2.1, 1.3)]]
CRESTS, SHOULDERS = (6,), (7,)
# And for the single tiles left over.
FOOTHILLS = [[(0.0, 0.0, 1.05, 0.75)], [(-0.3, 0.1, 0.85, 0.55), (0.4, -0.2, 0.7, 0.4)]]


def mountain_piece(summits, seed, winter=False, joined=False, bare=False):
    return mountain.Range(summits, seed, joined, bare).model(winter)


def _mountain_reach(summits):
    """Room for a mountain and its shadow, as `_reach` gives it."""
    left = right = up = down = 0.0
    for x, z, radius, high in summits:
        across, deep = (x - z) * 0.7071, (x + z) * 0.3536
        wide = radius * 1.35 + 0.3
        left, right = max(left, wide - across), max(right, wide + across + high * 0.9)
        up, down = max(up, wide * 0.5 - deep + high * 0.87), max(down, wide * 0.5 + deep + 0.2)
    return (left, right, up, down)


FIRE_STEPS = 8


def _reach(cells, height):
    """Room for a footprint of `cells` with something `height` high and its shadow, which falls to the right."""
    half = cells * 0.72 + 0.15
    return (half, half + height * 0.85, cells * 0.36 + height * 0.9 + 0.2, cells * 0.38 + 0.2)


# What walls are made of: the collar goes round these, not round fences and stacks.
WALLING = ('daub', 'plaster', 'plaster_ochre', 'plaster_rose', 'plaster_white', 'fieldstone', 'fieldstone_dark', 'ashlar',
           'limestone')


def _collar(m, seed):
    """A little earth and stone against the foot of the walls, so that a building sits in the ground, sloped or not."""
    walls = [v[:, :3] for mat, v, _ in m.meshes() if mat in WALLING]
    if not walls:
        return m
    walls = np.concatenate(walls)
    walls = walls[(walls[:, 1] > 0.02) & (walls[:, 1] < 0.3)]
    if len(walls) == 0:
        return m
    (x0, z0), (x1, z1) = walls[:, (0, 2)].min(0), walls[:, (0, 2)].max(0)
    g = np.random.default_rng(seed)
    corners = [(x0, z0, 0, -1), (x1, z0, 1, 0), (x1, z1, 0, 1), (x0, z1, -1, 0)]
    for i, (ax, az, nx, nz) in enumerate(corners):
        bx, bz = corners[(i + 1) % 4][:2]
        for t in np.arange(0.0, 1.0, 0.075 / max(np.hypot(bx - ax, bz - az), 0.075)):
            out = g.uniform(-0.01, 0.045)
            at = (ax + (bx - ax) * t + nx * out, 0.0, az + (bz - az) * t + nz * out)
            size = g.uniform(0.018, 0.04)
            if g.random() < 0.45:
                m.rock('fieldstone' if g.random() < 0.6 else 'rock_brown', at, size, size * 0.7, size,
                       int(g.integers(1 << 30)), 0.25)
            elif g.random() < 0.5:
                m.rock('soil', at, size * 1.3, 0.012, size * 1.3, int(g.integers(1 << 30)), 0.3)
    return m


def buildings(solid=False):
    """All that is built; with `solid` those too that are only drawn as shapes and have no room in the sheet."""
    out = []

    def add(name, make, cells, high, **kw):
        if name.split('.')[0] in LATER:
            return
        if not name.startswith(('farm', 'site', 'rubble')):
            make = lambda make=make, seed=len(out): _collar(make(), seed)
        out.append(Thing(name, make, _reach(cells, high), **kw))

    for age in AGES:
        add('hall.%d' % age, lambda age=age: castle.castle(age, 'lime'), 4, 5.2, night=True, own=True)
        # The same in red sandstone, for the land that has it: only the picture, as its shadow, colours and lamps are
        # those of the limestone one.
        add('hall_sand.%d' % age, lambda age=age: castle.castle(age, 'sand'), 4, 5.2, look=True)
        for n in range(HOUSES):
            add('house.%d.%d' % (age, n), lambda age=age, n=n: homes.house(age, n), 2, 2.0, night=True, own=True)
        add('temple.%d' % age, lambda age=age: homes.temple(age), 3, 3.2, night=True, own=True)
        add('tower.%d' % age, lambda age=age: homes.tower(age), 1, 2.8, night=True, own=True)
        for name, fn, high in (('barracks', works.barracks, 2.9), ('stable', works.stable, 2.4), ('archery', works.archery, 1.6),
                               ('market', works.market, 1.6)):
            add('%s.%d' % (name, age), lambda age=age, fn=fn: fn(age), 3, high, night=name == 'barracks', own=True)
        for name, fn, high in (('camp', works.lumber, 1.1), ('quarry', works.quarry, 1.7), ('mine', works.mine, 1.1),
                               ('store', works.storehouse, 1.8)):
            add('%s.%d' % (name, age), lambda age=age, fn=fn: fn(age), 2, high, own=True)
        add('mill.%d' % age, lambda age=age: works.mill(age), 2, 2.2, own=True)
    for stage in range(4):
        add('farm.%d' % stage, lambda stage=stage: works.farm(stage), 3, 0.67)
    add('shrine', lambda: works.shrine(2), 3, 1.9, night=True, own=True)
    for cells in (1, 2, 3, 4):
        for stage in range(sites.STAGES):
            add('site.%d.%d' % (cells, stage), lambda cells=cells, stage=stage: sites.site(cells, 2, stage), cells,
                0.5 + 0.28 * cells, baked=True)
        add('rubble.%d' % cells, lambda cells=cells: sites.rubble(cells), cells, 0.3, baked=True)
    for age in (1, 2):
        for n, kind in enumerate(walls.KINDS):
            # The elbow is 10 in wood and 11 in stone, after the stones: the others keep their numbers. The
            # great gates are 12 and 13 in wood, 14 and 15 in stone.
            number = (age - 1) * 5 + n if n < 5 else 10 + age - 1 if n == 5 else 12 + (age - 1) + (n - 6) * 2
            out.append(Thing('wall.%d' % number, lambda age=age, n=n: walls.piece(age, n),
                             _reach(1, 3.35 if 2 <= n < 5 or n >= 6 else 1.65), own=2 <= n < 5 or n >= 6))
    if solid:
        out.append(Thing('gateleaf', lambda: walls.gate_leaf(), _reach(1, 1.4)))
        out.append(Thing('portcullis', lambda: walls.portcullis(), _reach(2, 1.6)))
        for n in range(len(spans.KINDS)):
            out.append(Thing('span.%d' % n, lambda n=n: spans.piece(n), _reach(1, 1.0)))
        for n in range(len(stairs.KINDS)):
            out.append(Thing('stair.%d' % n, lambda n=n: stairs.piece(n), _reach(2, 1.65)))
        for age in AGES:
            out.append(Thing('tower.%d' % age, lambda age=age: _collar(homes.tower(age), 900 + age), _reach(1, 3.2), own=True))
            out.append(Thing('smelter.%d' % age, lambda age=age: _collar(forge.smelter(age), 1100 + age), _reach(2, 2.4), own=True))
            out.append(Thing('smithy.%d' % age, lambda age=age: _collar(forge.smithy(age), 1200 + age), _reach(2, 2.1), own=True))
            out.append(Thing('orchard.%d' % age, lambda age=age: larder.orchard(age), _reach(3, 1.5)))
            out.append(Thing('piggery.%d' % age, lambda age=age: _collar(larder.piggery(age), 2100 + age), _reach(2, 1.5), own=True))
            out.append(Thing('bakery.%d' % age, lambda age=age: _collar(larder.bakery(age), 2200 + age), _reach(2, 2.3), own=True))
            out.append(Thing('granary.%d' % age, lambda age=age: _collar(larder.granary(age), 2300 + age), _reach(2, 2.4), own=True))
            out.append(Thing('market.%d' % age, lambda age=age: larder.market(age), _reach(3, 1.9), own=True))
            out.append(Thing('armoury.%d' % age, lambda age=age: _collar(larder.armoury(age), 2400 + age), _reach(2, 2.1), own=True))
            out.append(Thing('sanctum.%d' % age, lambda age=age: _collar(arcane.sanctum(age), 2500 + age), _reach(2, 4.7), own=True))
    return out


# How much larger a tree stands than nature.py makes it, across and up: four men high and more.
TREES_GROWN = (1.36, 1.55, 1.36)


def _grown(tree):
    m = Model()
    m.merge(tree, scale=np.array(TREES_GROWN))
    return m


def _with(fn, *args):
    m = Model()
    fn(m, *args)
    return m


# What comes and goes as the land is used: name, how many, what builds number `i`, and its reach.
SMALL = (
    ('stump', 3, scatter.stump, (0.5, 0.6, 0.45, 0.35)),
    ('felled', 2, scatter.felled, (1.0, 1.1, 0.8, 0.7)),
    ('sapling', 4, scatter.sapling, (0.7, 1.1, 1.4, 0.45)),
    ('berry', 2, lambda i: scatter.berry_bush(i, False), (0.5, 0.7, 0.55, 0.35)),
    ('berry_picked', 2, lambda i: scatter.berry_bush(i, True), (0.5, 0.7, 0.55, 0.35)),
    ('boulder', 3, scatter.boulders, (0.6, 0.7, 0.45, 0.4)),
    ('ford', 2, scatter.ford, (1.0, 1.0, 0.6, 0.6)),
    ('pit', 2, scatter.pit, (1.6, 1.8, 1.1, 1.0)),
    ('deer', 12, lambda i: scatter.deer(i // 4, i % 4), (0.5, 0.65, 0.75, 0.35)),
    ('fish', 4, scatter.fish, (0.6, 0.6, 0.4, 0.4)),
)


def gloom():
    """The twelve sombre things of `gloom.py` and the sculptures after them: drawn as shapes only, with no picture in the sheet."""
    return [Thing('gloom.%d' % n, lambda n=n: gloom_art.gloom(n), (1.0, 1.5, 1.4, 0.7), baked=True)
            for n in range(gloom_art.MANY)] + [
                Thing('gloom.%d' % (gloom_art.MANY + n), lambda level=0, n=n: sculpt.standing(n, level), (2.0, 4.2, 2.0, 1.6), baked=True)
                for n in range(len(sculpt.STANDING))] + [
                Thing('bloodpool', lambda level=0: sculpt.pool_model(level), (0.6, 0.3, 0.6, 0.3), baked=True),
                Thing('bloodstream', gloom_art.bloodstream, (0.6, 1.4, 0.6, 0.3), baked=True)]


def clutter():
    """What stands about in a street (`clutter.py`), drawn as shapes only."""
    return [Thing('clutter.%d' % n, lambda n=n: clutter_art.clutter(n), (0.8, 1.2, 0.8, 0.5), baked=True) for n in range(clutter_art.MANY)]


def camp_fire():
    """The fire of a town and the trunks round it: shapes only."""
    return [Thing('hearth', hearth.hearth, (0.5, 0.6, 0.5, 0.4), baked=True)] + [
        Thing('bench.%d' % n, lambda n=n: hearth.bench(n), (0.5, 0.6, 0.4, 0.4), baked=True) for n in range(2)]


def wild():
    out = []
    for i in range(nature.TREES):
        out.append(Thing('tree.%d' % i, lambda i=i: _grown(nature.tree(i)), (1.3, 2.8, 3.0, 0.85)))
    for kind, many, seed in (('peak', PEAKS, 40), ('foothill', FOOTHILLS, 80)):
        for i, summits in enumerate(many):
            reach = _mountain_reach(summits)
            how = dict(joined=kind == 'peak' and i in CRESTS, bare=kind == 'peak' and i in SHOULDERS)
            for name, winter in (('%s.%d', False), ('%s_snow.%d', True)):
                out.append(Thing(name % (kind, i), lambda summits=summits, seed=seed + i * 3, winter=winter, how=how:
                                 mountain_piece(summits, seed, winter, **how), reach))
    for i in range(4):
        out.append(Thing('gold.%d' % i, lambda i=i: nature.gold_deposit(i + 1), (0.7, 0.9, 0.7, 0.45), baked=True))
        out.append(Thing('stone.%d' % i, lambda i=i: nature.stone_deposit(i + 1), (0.7, 0.9, 0.7, 0.45), baked=True))
    for i in range(3):
        out.append(Thing('crag.%d' % i, lambda i=i: nature.crag(i + 2), (0.9, 1.3, 0.9, 0.5), baked=True))
        out.append(Thing('bush.%d' % i, lambda i=i: nature.bush(i + 3), (0.5, 0.7, 0.5, 0.3), baked=True))
        out.append(Thing('tufts.%d' % i, lambda i=i: nature.meadow(i + 2), (0.6, 0.7, 0.4, 0.4), baked=True))
    for i in range(relics.MANY):
        out.append(Thing('relic.%d' % i, lambda i=i: relics.relic(i), (0.95, 1.5, 1.35, 0.6), baked=True))
    out.append(Thing('reeds.0', lambda: nature.reeds(6), (0.7, 0.8, 0.5, 0.4), baked=True))
    for name, many, make, reach in SMALL:
        for i in range(many):
            out.append(Thing('%s.%d' % (name, i), lambda i=i, make=make: make(i), reach, baked=True))
    for n, mat in enumerate(('hide', 'fleece')):
        out.append(Thing('sheep.%d' % n, lambda n=n: _with(people.sheep, (0, 0, 0), 0.6 + n * 2.4, n == 0, n),
                         (0.4, 0.5, 0.45, 0.25), baked=True))
        out.append(Thing('cow.%d' % n, lambda n=n: _with(people.cow, (0, 0, 0), 2.2 + n * 2.0, n == 0, n),
                         (0.5, 0.6, 0.55, 0.3), baked=True))
    for step in range(FIRE_STEPS):
        out.append(Thing('fire.%d' % step, lambda step=step: sites.fire(Model(), (0, 0, 0), 0.13, step), (0.4, 0.5, 0.6, 0.2),
                         baked=True))
    return out


# The poses the game asks for, in the order of the table, each from eight sides in eight steps.
POSES = ('walk', 'logs', 'sack', 'chop', 'hoe', 'spear', 'stab', 'bow', 'shoot', 'ride', 'charge', 'push', 'idle', 'fall')
SIDES, STEPS = 8, 8
REACH = {'ride': (0.6, 0.75, 1.0, 0.35), 'charge': (0.7, 0.85, 0.95, 0.4), 'push': (1.1, 1.2, 0.7, 0.6),
         'fall': (0.6, 0.7, 0.7, 0.4), 'stab': (0.7, 0.8, 0.75, 0.4), 'hoe': (0.55, 0.65, 0.7, 0.35)}
MAN = (0.42, 0.6, 0.85, 0.3)
# The fallen lie as the last step of a fall: a spearman, an archer and two villagers.
FALLEN = ('walk', 'walk', 'walk', 'walk')
