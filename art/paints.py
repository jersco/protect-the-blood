"""What the models are painted with: steel, gold, cloth, leather, mail, fur, skin and hair, each as a function of the
place on the part. All of it is made here; nothing is taken from anywhere."""
from model import *

def bands(x, at, w): return np.clip(1 - np.abs(x - at) / w, 0, 1)
def grey(c, k): return c[..., None] * k if np.ndim(c) else c * k

def steel(base=rgb(92, 100, 114), trims=(), rivets=(), trim_w=.012, gold=True, flutes=0):
    """Plate. `trims`: how far along the part a gilded rim lies (0 to 1)."""
    def paint(c):
        P, v, u = c['P'], c['v'], c['u']
        smear = fbm(P * V(26, 7, 26), 3); fine = fbm(P * 60, 9)
        L = .74 + .46 * smear + .16 * (fine - .5)
        # A plate mirrors a dark ground and a pale sky: a hard light band high on it and a dull one below.
        L = L + .34 * bands(v, .24 + .05 * smear, .13) - .16 * bands(v, .62, .22)
        if flutes:
            f = np.abs((u * flutes) % 1 - .5) * 2; L = L * mix(.72, 1.18, step(.05, .5, f))
        scr = fbm(P * V(30, 150, 30) + 4, 17); L = L * mix(1, .74, step(.68, .74, scr)); L = L * mix(1, 1.22, step(.30, .24, scr))
        col = np.broadcast_to(base, P.shape) * 1.0; col = mix(col, rgb(74, 66, 66), (.45 * step(.55, .8, fbm(P * 13, 23)))[..., None])
        spec = np.broadcast_to(rgb(206, 218, 232), P.shape) * 1.0; gloss = np.full(v.shape, .62)
        for at in trims:
            d = np.abs(v - at) * c['long']; m = step(trim_w, trim_w * .86, d); L = L * mix(1, .42, step(trim_w * 1.9, trim_w, d) * (1 - m))
            bev = (v - at) * c['long'] / trim_w; gl = .80 - .55 * bev * np.abs(bev) + .5 * bands(bev, -.45, .32) + .25 * (fine - .5)
            g = GOLD if gold else rgb(150, 156, 166)
            col = mix(col, np.broadcast_to(g, P.shape), m[..., None]); L = mix(L, gl, m); spec = mix(spec, np.broadcast_to(GLINT, P.shape), m[..., None]); gloss = mix(gloss, .8, m)
        for at, n in rivets:
            du = ((u * n) % 1 - .5) / n * c['wide']; dv = (v - at) * c['long']; r = np.hypot(du, dv)
            L = L * mix(1, .45, step(.0105, .0070, np.hypot(du, dv - .002))); m = step(.0070, .0055, r)
            L = mix(L, 1.25 - 60 * dv, m)
        return col, L, gloss, spec
    return paint

GOLD = rgb(196, 138, 48); GLINT = rgb(255, 236, 160)
def gold(base=GOLD):
    def paint(c):
        P = c['P']; s = fbm(P * V(30, 14, 30), 31); f = fbm(P * 80, 37)
        L = .62 + .62 * s + .22 * (f - .5); L = L * mix(1, .6, step(.62, .72, fbm(P * 45, 41)))
        return np.broadcast_to(base, P.shape) * 1.0, L, np.full(L.shape, .85), np.broadcast_to(GLINT, P.shape) * 1.0
    return paint

def cloth(base, hem=None, hem_w=.03, folds=9, gild=False, worn=.5, up=False):
    """Woven stuff that hangs: long folds, a dirty lower edge, and where `hem` says a border."""
    def paint(c):
        P, u, v = c['P'], c['u'], c['v']
        sway = fbm(P * V(7, 2.2, 7), 51)
        f = np.sin((u * folds + sway * 1.5) * 2 * np.pi); big = np.sin((u * folds * .37 + sway) * 2 * np.pi + 1)
        L = .80 + .20 * f * step(0, .5, v) + .13 * big + .26 * (fbm(P * V(34, 6, 34), 53) - .5)
        L = L * mix(1, .52, step(.55, 1, -f) * step(.1, .6, v))              # the dark in a fold
        L = L + .30 * np.clip(f, 0, 1) ** 6 * step(.05, .6, v)                # the light along its back
        L = L * (.93 + .14 * noise(np.stack([c['s'] * 260, c['t'] * 260, 0 * u], -1), 3))
        col = np.broadcast_to(base, P.shape) * 1.0
        col = mix(col, col * V(1.25, 1.02, .82) + .02, (.5 * step(.5, .8, fbm(P * 9, 57)))[..., None])
        dirt = step(1 - .28 * worn, 1.05, v + .16 * (fbm(P * 22, 59) - .5)); col = mix(col, rgb(62, 48, 38), (dirt * .8 * worn)[..., None])
        spec = np.clip(col * 1.5 + .10, 0, 1); gloss = np.full(L.shape, .04)
        if hem is not None:
            at = (1 - v) * c['long']; m = step(hem_w, hem_w * .93, at)
            x = (c['s'] / hem_w * .9) % 1 - .5; y = at / hem_w - .5; k = np.abs(x) + np.abs(y); pat = step(.36, .30, k) * step(.12, .18, k) + step(.34, .40, np.abs(y))
            h = mix(np.broadcast_to(hem, P.shape), np.broadcast_to(hem * .45, P.shape), (1 - np.clip(pat, 0, 1))[..., None])
            L = L * mix(1, .5, step(hem_w * 1.25, hem_w, at) * (1 - m)); col = mix(col, h, m[..., None]); L = mix(L, .50 + .62 * L, m); gloss = mix(gloss, .5, m)
            spec = mix(spec, np.broadcast_to(GLINT, P.shape), m[..., None])
        return col, L, gloss, spec
    return paint

def leather(base=rgb(92, 58, 36), rims=(), stitch=()):
    def paint(c):
        P, v = c['P'], c['v']; s = fbm(P * 17, 61); w = fbm(P * V(40, 90, 40), 63)
        L = .66 + .52 * s + .30 * (w - .5); L = L * mix(1, .62, step(.64, .70, fbm(P * V(26, 60, 26), 67)))
        col = mix(np.broadcast_to(base, P.shape), np.broadcast_to(base * V(1.45, 1.35, 1.2), P.shape), step(.55, .85, fbm(P * 30, 69))[..., None])
        for at in rims:
            d = np.abs(v - at) * c['long']; L = L * mix(1, .45, step(.012, .008, d)); L = L + .45 * bands((v - at) * c['long'], -.012, .005)
        for at in stitch:
            d = np.abs(v - at) * c['long']; m = step(.0042, .0028, d) * step(.30, .38, np.abs((c['s'] * 55) % 1 - .5)); col = mix(col, rgb(170, 140, 96), m[..., None])
        return col, L, np.full(L.shape, .22), np.broadcast_to(base * 2.1 + .06, P.shape) * 1.0
    return paint

def mail(base=rgb(88, 94, 104)):
    def paint(c):
        P = c['P']; n = 74.0; r = np.floor(c['t'] * n); x = (c['s'] * n * .8 + .5 * (r % 2)) % 1 - .5; y = (c['t'] * n) % 1 - .5
        d = np.hypot(x, y * 1.05); ring_ = bands(d, .34, .17); L = .26 + .95 * ring_ * (1.0 - .8 * y); L = L * (.72 + .56 * fbm(P * 12, 71))
        return np.broadcast_to(base, P.shape) * 1.0, L, np.full(L.shape, .5), np.broadcast_to(rgb(190, 198, 208), P.shape) * 1.0
    return paint

def pelt(root, tip, spots=None, along=1.0, freq=46):
    """Fur painted along the part: dark at the root, light at the tips, in strokes."""
    def paint(c):
        P, v = c['P'], c['v']; q = np.stack([c['s'] * freq, c['t'] * freq * .13 / along, 0 * v], -1); q[..., 0] += 1.4 * fbm(P * 16, 73)
        k = fbm(q, 75, 3); big = fbm(P * V(16, 9, 16), 77)
        t = np.clip(v * 1.05 + .55 * (k - .5) + .2 * (big - .5), 0, 1)
        col = mix(np.broadcast_to(root, P.shape), np.broadcast_to(tip, P.shape), t[..., None]); L = (.60 + .50 * v) * (.62 + .78 * k)
        if spots is not None: col = mix(col, spots, step(.62, .66, fbm(P * 13, 79))[..., None])
        return col, L, np.full(L.shape, .04), np.clip(np.broadcast_to(tip, P.shape) * 1.25, 0, 1)
    return paint

def hair(base, light, freq=95):
    def paint(c):
        P, v = c['P'], c['v']; q = np.stack([c['s'] * freq + 2.0 * fbm(P * 11, 81), c['t'] * freq * .06, 0 * v], -1)
        k = fbm(q, 83, 3); f = noise(q * V(2.7, 1, 1), 85); t = np.clip((k - .32) * 2.1, 0, 1)
        L = (.34 + 1.02 * t) * (.80 + .32 * f) * mix(1.08, .84, v)
        L = L + .34 * bands(v, .30 + .10 * (f - .5), .15) * t
        L = L * mix(1, .45, step(.30, .22, k))
        grey_ = step(.55, .72, noise(q * V(.55, .3, 1), 87)); col = mix(np.broadcast_to(base, P.shape), np.broadcast_to(light, P.shape), (grey_ * .9)[..., None])
        return col, L, np.full(L.shape, .16), np.clip(col * 1.8 + .06, 0, 1)
    return paint

# Fur that bloodshot grew (fur.py): five locks and a square of coat that repeats.
_fur = {}
def grown(size=None):
    if size not in _fur:
        im = Image.open(__file__.rsplit('/', 1)[0] + '/fur.png'); a = im.crop((0, 0, 1280, 640)); c = im.crop((1280, 0, 1920, 640)).convert('L')
        if size: c = c.resize((size, size), Image.LANCZOS)
        _fur[size] = np.asarray(a, float) / 255, np.asarray(c, float) / 255
    return _fur[size]
def look_up(img, x, y, wrap):
    h, w = img.shape[:2]; x = x * w - .5; y = y * h - .5; i = np.floor(y).astype(int); j = np.floor(x).astype(int); a = x - j; b = y - i
    if img.ndim == 3: a = a[..., None]; b = b[..., None]
    f = (lambda k, n: k % n) if wrap else (lambda k, n: np.clip(k, 0, n - 1))
    return mix(mix(img[f(i, h), f(j, w)], img[f(i, h), f(j + 1, w)], a), mix(img[f(i + 1, h), f(j, w)], img[f(i + 1, h), f(j + 1, w)], a), b)
def short_coat(c, tile, size, across=False):
    """How light the coat is here, about 1: its hairs run along the part, or across it."""
    t = grown(size)[1]; x, y = c['s'] / tile, c['t'] / tile; return look_up(t, y if across else x, x if across else y, True) / .36
def lock_paint(k, root, tip, wide=.66, deep=.72, shine=.30):
    """Lock k on a card, its root at the top; what no hair covers is cut away (gloss 0)."""
    def paint(c):
        u, v = c['u'], c['v']; q = look_up(grown()[0], (k + .5 + (u - .5) * wide) / 5, .075 + v * .915, False); g = np.clip((q[..., 0] - .20) / .34, 0, 1.6); a = q[..., 3]
        col = mix(np.broadcast_to(root, c['P'].shape), np.broadcast_to(tip, c['P'].shape), np.clip(v * 1.15 - .1 + .35 * (g - .6), 0, 1)[..., None])
        return col, np.where(a > .1, .42 + .95 * g, 1.0) * mix(deep, 1.15, v), shine * step(.20, .60, a) - 1.0 * (a < .20), col * 1.0
    return paint
