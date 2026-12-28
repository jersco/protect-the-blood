"""What each material name is: its texture, tint and grain size, in one of the two looks.

`crisp`, the one the game is drawn in: fine grain, a warm evening sun and cool shade. `painterly`: warm, softly
brushed surfaces, a soft sun and much fill light."""
import os
import numpy as np
from PIL import Image, ImageFilter

import noise
import textures as T

# The sun stands over the -x, +z side: this is the way its light travels.
SUN = (0.46, -0.70, -0.50)

# The look the sheet is drawn in.
CHOSEN = 'crisp'

STYLES = {
    'painterly': {
        'paint': True, 'saturation': 1.04, 'contrast': 1.0, 'bump': 0.8,
        'day': {'sun': SUN, 'radius': 2.6, 'color': (3.55, 3.0, 2.2), 'env': (0.52, 0.55, 0.66), 'zenith': (0.10, 0.14, 0.22)},
    },
    'crisp': {
        'paint': False, 'saturation': 0.9, 'contrast': 1.12, 'bump': 1.35,
        'day': {'sun': SUN, 'radius': 0.8, 'color': (4.25, 3.5, 2.45), 'env': (0.29, 0.38, 0.57), 'zenith': (0.06, 0.12, 0.25)},
    },
}
NIGHT = {'sun': SUN, 'radius': 1.0, 'color': (0.0, 0.0, 0.0), 'env': (0.0, 0.0, 0.0), 'zenith': (0.0, 0.0, 0.0)}


def brush(rgb, radius):
    """A painter's eye: each pixel takes the mean of whichever quarter round it is the most even (Kuwahara)."""
    a = rgb.astype(np.float32)
    lum = a @ np.array([0.3, 0.6, 0.1], np.float32)

    def box(img, dy, dx):
        r = radius
        pad = np.pad(img, ((r, r), (r, r)) + ((0, 0),) * (img.ndim - 2), mode='wrap')
        c = np.cumsum(np.cumsum(pad, 0, dtype=np.float64), 1)
        c = np.pad(c, ((1, 0), (1, 0)) + ((0, 0),) * (img.ndim - 2))
        k = r + 1
        s = (c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]) / (k * k)
        s = s[:img.shape[0] + r, :img.shape[1] + r]
        return s[dy:dy + img.shape[0], dx:dx + img.shape[1]].astype(np.float32)

    means, spreads = [], []
    for dy, dx in ((0, 0), (0, radius), (radius, 0), (radius, radius)):
        m = box(lum, dy, dx)
        spreads.append(box(lum * lum, dy, dx) - m * m)
        means.append(box(a, dy, dx))
    pick = np.argmin(np.stack(spreads), axis=0)
    return np.take_along_axis(np.stack(means), pick[None, ..., None], 0)[0]


def finish(rgb, style, neutral=False):
    s = STYLES[style]
    out = rgb
    if s['paint']:
        x, y = noise.grid(out.shape[0])
        out = brush(out, 4)
        # broad dabs of warmer and cooler paint, as a brush loaded twice
        warm = noise.fbm(x, y, 9, 77, 3) - 0.5
        if not neutral:
            out = out * (1 + warm[..., None] * np.array([0.22, 0.05, -0.2], np.float32))
        stroke = noise.fbm(x, y, 70, 78, 2, fy=18) - 0.5
        out = out * (1 + stroke[..., None] * 0.14)
    lum = (out @ np.array([0.3, 0.6, 0.1], np.float32))[..., None]
    out = lum + (out - lum) * s['saturation']
    out = 0.5 + (out - 0.5) * s['contrast']
    im = Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8))
    if not s['paint']:
        im = im.filter(ImageFilter.UnsharpMask(radius=2, percent=80, threshold=1))
    return im


def grade(rgb, style):
    """The last pass over a drawn picture: the painterly look dabs and warms it."""
    if style != 'painterly':
        return rgb
    out = rgb * 0.45 + brush(rgb, 2) * 0.55
    return np.clip(out * np.array([1.035, 1.0, 0.94], np.float32) + np.array([0.012, 0.006, 0.0], np.float32), 0, 1)


def M(tex=None, dense=1.0, tint=(255, 255, 255), bump=0.0, rough=0.9, group=1, through=0.0, glow=0.0, cut=False):
    return dict(tex=tex, dense=dense, tint=tint, bump=bump, rough=rough, group=group, through=through, glow=glow, cut=cut)


FLAT = None
MATERIALS = {
    'plaster': M((T.plaster, dict(tone=(168, 156, 138))), 1.3, bump=0.5),
    'plaster_ochre': M((T.plaster, dict(tone=(140, 120, 94), seed=31)), 1.3, bump=0.5),
    'plaster_rose': M((T.plaster, dict(tone=(134, 106, 96), seed=32)), 1.3, bump=0.5),
    'plaster_white': M((T.plaster, dict(tone=(178, 170, 156), seed=33)), 1.3, bump=0.4),
    'daub': M((T.plaster, dict(tone=(132, 114, 92), seed=34)), 1.5, bump=0.8),
    'timber': M((T.timber, dict(tone=(84, 64, 48))), 1.6, bump=0.6),
    'timber_dark': M((T.timber, dict(tone=(50, 39, 33), seed=40)), 1.6, bump=0.6),
    'timber_pale': M((T.timber, dict(tone=(124, 100, 74), seed=41)), 1.6, bump=0.6),
    'logs': M((T.bark, dict(tone=(92, 74, 58), seed=42)), 2.0, bump=0.9),
    'planks': M((T.planks, dict(tone=(108, 84, 62))), 1.3, bump=0.8),
    'planks_pale': M((T.planks, dict(tone=(132, 108, 80), seed=43)), 1.3, bump=0.8),
    'planks_dark': M((T.planks, dict(tone=(68, 52, 42), seed=44)), 1.3, bump=0.8),
    'endgrain': M((T.endgrain, {}), 1.0),
    'fieldstone': M((T.stonework, dict(tone=(126, 120, 112))), 1.5, bump=1.3),
    'fieldstone_dark': M((T.stonework, dict(tone=(98, 94, 88), seed=45, moss=0.55)), 1.5, bump=1.3),
    'ashlar': M((T.stonework, dict(tone=(138, 133, 126), rows=8, cols=4, seed=46, rounded=False, moss=0.22)), 1.3, bump=1.2),
    'limestone': M((T.stonework, dict(tone=(150, 145, 136), mortar=(104, 98, 90), rows=9, cols=4, seed=47, rounded=False, moss=0.1)), 1.3, bump=1.0),
    'cobble': M((T.stonework, dict(tone=(108, 101, 92), mortar=(70, 62, 52), rows=12, cols=12, seed=48, moss=0.45)), 1.0, bump=1.2),
    'thatch': M((T.thatch, dict(tone=(136, 114, 80))), 1.1, bump=1.4),
    'thatch_old': M((T.thatch, dict(tone=(104, 90, 68), seed=49)), 1.1, bump=1.4),
    'tiles': M((T.rooftiles, dict(tone=(108, 56, 44))), 1.4, bump=1.3, rough=0.75),
    'tiles_dark': M((T.rooftiles, dict(tone=(80, 48, 43), seed=50, moss=0.45)), 1.4, bump=1.3, rough=0.75),
    'slate': M((T.rooftiles, dict(tone=(62, 67, 80), seed=51, moss=0.2, flat=True, rows=10, cols=12)), 1.3, bump=1.0, rough=0.6),
    'shingles': M((T.rooftiles, dict(tone=(82, 69, 58), seed=52, moss=0.45, flat=True, rows=9, cols=11)), 1.4, bump=1.2),
    'lead': M((T.mottled, dict(tone=(74, 80, 90), seed=53)), 1.0, rough=0.5),
    'gilt': M((T.mottled, dict(tone=(196, 152, 66), seed=54, strength=0.2)), 1.0, rough=0.35),
    'copper': M((T.mottled, dict(tone=(98, 148, 128), seed=55)), 1.5, rough=0.55),
    'iron': M((T.mottled, dict(tone=(104, 106, 112), seed=56)), 3.0, rough=0.4),
    'steel': M((T.mottled, dict(tone=(188, 192, 200), seed=57, strength=0.2)), 3.0, rough=0.3),
    'rock': M((T.mottled, dict(tone=(146, 138, 124), seed=58, freq=7, strength=0.55)), 1.4, bump=1.4),
    'rock_pale': M((T.mottled, dict(tone=(156, 151, 142), seed=59, freq=7, strength=0.45)), 1.4, bump=1.2),
    'rock_brown': M((T.mottled, dict(tone=(130, 112, 90), seed=60, freq=7, strength=0.55)), 1.4, bump=1.4),
    # the fire before the hall: stone black with soot, burned wood, coals, ash
    'rock_black': M((T.mottled, dict(tone=(62, 57, 53), seed=101, freq=7, strength=0.6)), 1.4, bump=1.3),
    'char': M((T.charred, {}), 2.4, bump=1.4),
    'ember': M((T.embers, {}), 2.2, glow=2.0),
    'ash': M((T.mottled, dict(tone=(84, 79, 75), seed=102, freq=9, strength=0.9)), 1.6, bump=1.0),
    # the bells of heather, and the scales of fish
    'moor': M((T.mottled, dict(tone=(112, 62, 98), seed=103, freq=16, strength=0.5)), 2.0),
    'scales': M((T.mottled, dict(tone=(76, 92, 104), seed=104, freq=18, strength=0.6)), 2.0, rough=0.35),
    'gold': M((T.mottled, dict(tone=(240, 186, 48), seed=61, freq=14, strength=0.35)), 2.0, rough=0.28),
    'deer': M((T.mottled, dict(tone=(152, 104, 62), seed=81)), 2.0),
    'deer_dark': M((T.mottled, dict(tone=(92, 62, 42), seed=82)), 2.0),
    'antler': M((T.mottled, dict(tone=(196, 172, 134), seed=83)), 2.0),
    'berry': M((T.mottled, dict(tone=(164, 36, 58), seed=84)), 2.0, rough=0.4),
    'fish': M((T.mottled, dict(tone=(62, 82, 100), seed=85)), 2.0, rough=0.4),
    'worn': M((T.worn, dict(tone=(128, 100, 66))), 1.0, cut=True),
    'soil': M((T.mottled, dict(tone=(112, 84, 56), seed=62, freq=12, strength=0.5)), 1.5, bump=1.2),
    'furrow': M((T.mottled, dict(tone=(94, 68, 46), seed=63, freq=12, strength=0.5)), 1.5, bump=1.2),
    'hay': M((T.thatch, dict(tone=(208, 172, 88), seed=64)), 2.2, bump=1.0),
    'sack': M((T.cloth, dict(seed=65)), 2.5, tint=(196, 168, 116), bump=0.5),
    'canvas': M((T.cloth, dict(seed=66)), 1.5, tint=(226, 210, 176), bump=0.5, through=0.25),
    'own': M((T.cloth, {}), 1.6, group=3, bump=0.5),
    'leaves_oak': M((T.oakleaves, {}), 1.0, through=0.35, cut=True),
    'leaves_deep': M((T.darkleaves, {}), 1.0, through=0.3, cut=True),
    'leaves_birch': M((T.birchleaves, {}), 1.0, through=0.45, cut=True),
    'needles': M((T.needles, {}), 1.0, through=0.2, cut=True),
    'core_leaf': M((T.leaves, dict(tone=(50, 65, 33))), 2.0, bump=1.0),
    'bark': M((T.bark, {}), 2.0, bump=1.2),
    'bark_birch': M((T.bark, dict(birch=True, seed=68)), 2.0, bump=0.5),
    'wheat': M((T.stalks, {}), 1.0, through=0.3, cut=True),
    'wheat_green': M((T.stalks, dict(tone=(116, 146, 52), head=(150, 168, 66), seed=69)), 1.0, through=0.3, cut=True),
    'sprouts': M((T.stalks, dict(tone=(96, 134, 46), seed=70, heads=False, n=20)), 1.0, through=0.35, cut=True),
    'tuft': M((T.stalks, dict(tone=(112, 130, 56), seed=71, heads=False, n=26)), 1.0, through=0.35, cut=True),
    'reed': M((T.stalks, dict(tone=(130, 140, 70), head=(128, 88, 50), seed=72, n=20)), 1.0, through=0.3, cut=True),
    'glass': M(FLAT, tint=(52, 58, 72), rough=0.25),
    'window': M(FLAT, tint=(52, 58, 72), rough=0.25),
    'void': M(FLAT, tint=(34, 26, 20), rough=1.0),
    'lit': M(FLAT, tint=(255, 184, 92), glow=1.0),
    'fire': M(FLAT, tint=(255, 132, 40), glow=2.2),
    'flame': M(FLAT, tint=(255, 208, 96), glow=2.6),
    # the sorcerers' cold light: violet glass, the flames of their braziers, the shard over their tower
    # blood that has stood, in a basin and in what is left of a church window
    'blood': M(FLAT, tint=(104, 6, 8), rough=0.15),
    'hexglass': M(FLAT, tint=(58, 52, 205), glow=1.6, rough=0.2),
    'hexfire': M(FLAT, tint=(52, 58, 232), glow=2.2),
    'hexcore': M(FLAT, tint=(128, 104, 255), glow=2.8),
    'skin': M(FLAT, tint=(214, 158, 116), rough=0.8),
    'hair': M(FLAT, tint=(76, 50, 34), rough=0.9),
    'locks': M((T.cloth, dict(seed=73)), 2.0, group=3),
    'leather': M((T.mottled, dict(tone=(112, 76, 48), seed=74)), 3.0, rough=0.7),
    'wool': M((T.cloth, dict(seed=75)), 4.0, tint=(150, 128, 100)),
    'wool_dark': M((T.cloth, dict(seed=76)), 4.0, tint=(96, 80, 66)),
    'linen': M((T.cloth, dict(seed=77)), 4.0, tint=(212, 198, 166)),
    'night_cloth': M((T.cloth, dict(seed=96)), 4.0, tint=(46, 44, 54)),
    'hide': M((T.mottled, dict(tone=(126, 84, 52), seed=78, freq=5)), 1.6, rough=0.8),
    'hide_dark': M((T.mottled, dict(tone=(70, 48, 34), seed=79, freq=5)), 1.6, rough=0.8),
    'fleece': M((T.mottled, dict(tone=(222, 214, 194), seed=80, freq=16)), 3.0, bump=1.5),
    # the mountains
    'crag': M((T.crag, dict(tone=(146, 137, 122), cracks=0.3)), 0.55, bump=1.1),
    'crag_brown': M((T.crag, dict(tone=(138, 116, 90), seed=91, cracks=0.3)), 0.55, bump=1.1),
    'crag_dark': M((T.crag, dict(tone=(112, 106, 98), seed=92, cracks=0.4)), 0.6, bump=1.2),
    'scree': M((T.mottled, dict(tone=(150, 136, 108), seed=82, freq=16, strength=0.6)), 1.1, bump=1.3),
    'turf': M((T.mottled, dict(tone=(93, 103, 38), seed=81, freq=11, strength=0.55)), 0.9, bump=1.1),
    # the scree at the foot, in the matte group of the owner's colour, so that it alone can be thinned toward the edge
    'skirt': M((T.mottled, dict(tone=(122, 103, 72), seed=95, freq=14, strength=0.55)), 1.0, group=3, bump=1.0),
    'snow': M((T.mottled, dict(tone=(228, 233, 241), seed=83, freq=6, strength=0.2)), 0.8, bump=1.4, rough=0.6),
    'snow_thin': M((T.crag, dict(tone=(196, 198, 200), seed=93, cracks=0.25)), 0.7, bump=0.8, rough=0.7),
    # winter's snow: in the matte group of the owner's colour, so that it can be cut out as a picture of its own
    'winter': M((T.mottled, dict(tone=(232, 237, 245), seed=84, freq=6, strength=0.18)), 0.8, group=3, bump=1.3, rough=0.6),
    'winter_thin': M((T.crag, dict(tone=(200, 203, 208), seed=94, cracks=0.25)), 0.7, group=3, bump=0.8, rough=0.7),
    'ground_catch': M(FLAT, tint=(128, 148, 80), group=2, rough=1.0),
}


class Library:
    """The textures of one look, made on first use and kept in `folder`."""

    def __init__(self, style, folder):
        self.style, self.folder = style, os.path.join(folder, style)
        os.makedirs(self.folder, exist_ok=True)
        self.made = {}

    def light(self, night=False):
        return NIGHT if night else STYLES[self.style]['day']

    def material(self, name):
        if name not in self.made:
            dark = name.endswith('@night')
            spec = dict(MATERIALS[name.split('@')[0]])
            out = dict(tint=spec['tint'], rough=spec['rough'], group=spec['group'], through=spec['through'],
                       glow=spec['glow'], dense=spec['dense'], bump=spec['bump'] * STYLES[self.style]['bump'])
            if spec['tex']:
                out.update(self.textures(name.split('@')[0], spec))
            if dark and not spec['glow']:
                out.update(tint=(0, 0, 0), albedo=None, normal=None)
            self.made[name] = out
        return self.made[name]

    def textures(self, name, spec):
        base = os.path.join(self.folder, name)
        paths = {'albedo': base + '.png'}
        if spec['bump']:
            paths['normal'] = base + '_n.png'
        if spec['cut']:
            paths['alpha'] = base + '_a.png'
        if not all(os.path.exists(p) for p in paths.values()):
            fn, args = spec['tex']
            rgb, height, alpha = fn(**args)
            finish(rgb, self.style, fn is T.cloth).save(paths['albedo'])
            if 'normal' in paths:
                n = noise.normals(height.astype(np.float32), 1.0)
                Image.fromarray((np.clip(n, 0, 1) * 255 + 0.5).astype(np.uint8)).save(paths['normal'])
            if 'alpha' in paths:
                a = (np.clip(alpha, 0, 1) * 255 + 0.5).astype(np.uint8)
                Image.fromarray(np.dstack([a, a, a])).save(paths['alpha'])
        return paths
