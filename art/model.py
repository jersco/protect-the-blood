"""Low-poly models with painted textures: every part is a loft, a grid of points, so the paint knows where in space each
texel lies. numpy and Pillow only."""
import numpy as np
from PIL import Image

np.seterr(all="ignore")
rng = np.random.default_rng(7)
V = lambda *a: np.array(a, float)
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
mix = lambda a, b, t: a + (b - a) * t
def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)
def rgb(*c): return np.array(c, float) / 255

def noise(p, seed=0):
    """Value noise at the points p (..., 3), 0 to 1."""
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f)
    def h(o):
        q = i + np.array(o)
        n = (q[..., 0] * 374761393 + q[..., 1] * 668265263 + q[..., 2] * 2147483647 + seed * 974711) & 0xFFFFFFFF
        n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
        return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0
    x, y, z = f[..., 0], f[..., 1], f[..., 2]
    a = mix(mix(h((0,0,0)), h((1,0,0)), x), mix(h((0,1,0)), h((1,1,0)), x), y)
    b = mix(mix(h((0,0,1)), h((1,0,1)), x), mix(h((0,1,1)), h((1,1,1)), x), y)
    return mix(a, b, z)
def fbm(p, seed=0, n=3):
    s = 0; w = 0; a = 1
    for k in range(n): s = s + a * noise(p * 2 ** k, seed + k); w += a; a *= .5
    return s / w

class Part:
    """A grid of points `g` (rows, columns, 3); the last column repeats the first when it goes round."""
    def __init__(s, g, bones, paint, density=1.0, round_=True, mirror=False, flip=False, name='', crease=38, edge=1.0, key=None, soft=0.0):
        s.g = np.asarray(g, float); s.paint = paint; s.density = density; s.mirror = mirror; s.name = name; s.crease = crease; s.edge = edge; s.key = key; s.soft = soft
        s.bones = bones; s.flip = flip
        if round_:
            # Outward, whatever way the rings were wound.
            a = s.g[:-1, :-1]; b = s.g[:-1, 1:]; c = s.g[1:, 1:]; d = s.g[1:, :-1]
            m = s.g.reshape(-1, 3).mean(0)
            vol = (np.cross(b - a, d - a) * (a - m)).sum() + (np.cross(d - c, b - c) * (c - m)).sum()
            if vol < 0: s.flip = not s.flip

def frame(d, side):
    d = unit(d); a = unit(side - d * np.dot(side, d)); return a, np.cross(d, a)

def ring(c, d, ra, rb, n, side=V(1, 0, 0), power=2.0, turn=0.0, shape=None):
    """n points round c, across the direction d: `ra` along `side`, `rb` along the other. It begins at the back."""
    a, b = frame(V(*d) if not isinstance(d, np.ndarray) else d, side)
    t = np.linspace(0, 2 * np.pi, n + 1) + turn
    cs, sn = np.cos(t), np.sin(t)
    k = (np.abs(cs) ** power + np.abs(sn) ** power) ** (-1 / power)
    if shape is not None: k = k * np.append(shape, shape[0])
    return c + np.outer(sn * k * ra, a) + np.outer(cs * k * rb, b)

def tube(path, n, side=V(1, 0, 0), power=2.0, turn=0.0, cap=True):
    """Rings along `path`, a list of (centre, ra, rb[, direction])."""
    cs = [np.asarray(p[0], float) for p in path]; g = []
    for i, p in enumerate(path):
        d = p[3] if len(p) > 3 else cs[min(i + 1, len(cs) - 1)] - cs[max(i - 1, 0)]
        g.append(ring(cs[i], np.asarray(d, float), p[1], p[2], n, side, power, turn))
    if cap: g = [g[0] * .02 + cs[0] * .98] + g + [g[-1] * .02 + cs[-1] * .98]
    return np.array(g)

class Model:
    cloth = -1; airy = ()   # parts of these names let the light through
    def __init__(s, size, floor=True): s.size = size; s.parts = []; s.floor = floor
    def add(s, *a, **k): p = Part(*a, **k); s.parts.append(p); return p

    def pack(s, texels):
        """Gives each part a place in the picture, about `texels` to the unit."""
        W, H = s.size; boxes = []; seen = {}
        for p in s.parts:
            if p.key and p.key in seen: p.like = seen[p.key]; continue
            p.like = None
            if p.key: seen[p.key] = p
            along = np.linalg.norm(np.diff(p.g, axis=0), axis=-1).mean(1); round_ = np.linalg.norm(np.diff(p.g, axis=1), axis=-1).max(0)
            p.vs = np.r_[0, np.cumsum(np.maximum(along, 1e-4))]; p.us = np.r_[0, np.cumsum(np.maximum(round_, 1e-4))]
            p.long, p.wide = p.vs[-1], p.us[-1]; p.vs = p.vs / p.long; p.us = p.us / p.wide
        while True:
            boxes = []
            for p in s.parts:
                if p.like: continue
                p.w = max(6, int(p.wide * texels * p.density)); p.h = max(6, int(p.long * texels * p.density)); boxes.append(p)
            boxes.sort(key=lambda p: -p.h); x = y = 0; row = 0; ok = True
            for p in boxes:
                if x + p.w + 6 > W: x = 0; y += row; row = 0
                p.x, p.y = x + 3, y + 3; x += p.w + 6; row = max(row, p.h + 6)
                if y + row > H or p.w + 6 > W: ok = False; break
            if ok: break
            texels *= .985
        s.texels = texels; print('texels to the unit', round(texels), 'parts', len(boxes), 'of', len(s.parts))

    def build(s):
        P = []; F = []; UV = []; B = []; own = []; vown = []; W, H = s.size
        for k, p in enumerate(s.parts):
            q = p.like or p; R, C = p.g.shape[:2]
            uv = np.stack(np.meshgrid((q.x + q.us * (q.w - 1) + .5) / W, (q.y + q.vs * (q.h - 1) + .5) / H), -1)
            for m in ([0, 1] if p.mirror else [0]):
                g = p.g * V(-1, 1, 1) if m else p.g
                o = sum(len(x) for x in P); P.append(g.reshape(-1, 3)); vown.append(np.full(R * C, k)); UV.append(uv.reshape(-1, 2))
                b = np.array([[tuple(p.bones(i, j, p.g[i, j])) + (m,) * (4 - len(p.bones(i, j, p.g[i, j]))) for j in range(C)] for i in range(R)], float).reshape(-1, 4)
                if m: b[:, 3] += 40 * (b[:, 1] == s.cloth)
                if m: b[:, 0] = s.other(b[:, 0]); b[:, 1] = s.other(b[:, 1])
                B.append(b)
                i, j = np.meshgrid(np.arange(R - 1), np.arange(C - 1), indexing='ij'); i = i.ravel(); j = j.ravel()
                a, b_, c, d = o + i * C + j, o + i * C + j + 1, o + (i + 1) * C + j + 1, o + (i + 1) * C + j
                f = np.r_[np.c_[a, b_, c], np.c_[a, c, d]]
                if bool(m) != p.flip: f = f[:, ::-1]
                F.append(f); own.append(np.full(len(f), k))
        P = np.concatenate(P); UV = np.concatenate(UV); B = np.concatenate(B); vown = np.concatenate(vown); F = np.concatenate(F); own = np.concatenate(own)
        n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); size = np.linalg.norm(n, axis=1)
        keep = size > 1e-9; F, n, own = F[keep], n[keep], own[keep]
        fn = unit(n)
        # A corner's normal: the faces round the point that turn less than the crease from its own.
        _, weld = np.unique(np.c_[np.round(P[F.ravel()] * 1e5), np.repeat(own, 3)], axis=0, return_inverse=True); weld = weld.ravel()
        order = np.argsort(weld, kind='stable'); starts = np.searchsorted(weld[order], np.arange(weld.max() + 2))
        cn = np.zeros((len(F) * 3, 3)); face = np.repeat(np.arange(len(F)), 3)
        lim = np.cos(np.radians(np.array([p.crease for p in s.parts])))[own]
        for c in range(len(cn)):
            fs = face[order[starts[weld[c]]:starts[weld[c] + 1]]]; me = fn[face[c]]
            cn[c] = n[fs[fn[fs] @ me > lim[face[c]]]].sum(0)
        cn = unit(cn)
        vi = F.ravel(); all_ = np.c_[P[vi], cn, UV[vi], B[vi], vown[vi]]
        uniq, inv = np.unique(np.round(all_, 5), axis=0, return_inverse=True)
        s.V, s.F, s.P, s.FN = uniq, inv.reshape(-1, 3), P, fn; s.vown = uniq[:, 12].astype(int); s.loose = np.array([bool(p.key) for p in s.parts])
        s.tris = P[F[~np.isin(own, [k for k, p in enumerate(s.parts) if p.name in s.airy])]]
        print('triangles', len(s.F), 'vertices', len(uniq))

    def shade_maps(s, n=72, res=420):
        """How deep the model lies as seen from n directions, for the light that gets into its corners."""
        i = np.arange(n) + .5; y = 1 - 1.25 * i / n; r = np.sqrt(np.maximum(0, 1 - y * y)); a = i * 2.39996
        s.dirs = np.c_[r * np.cos(a), y, r * np.sin(a)]; T = s.tris; lo = T.reshape(-1, 3).min(0); hi = T.reshape(-1, 3).max(0)
        mid = (lo + hi) / 2; rad = np.linalg.norm(hi - lo) / 2 * 1.02; s.maps = []
        for d in s.dirs:
            a, b = frame(d, V(0, 1, 0) if abs(d[1]) < .9 else V(1, 0, 0)); Z = np.full((res, res), -9.0)
            q = np.stack([((T - mid) @ a / rad * .5 + .5) * res, ((T - mid) @ b / rad * .5 + .5) * res, (T - mid) @ d], -1)
            e1 = q[:, 1] - q[:, 0]; e2 = q[:, 2] - q[:, 0]; det = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]
            mn = np.maximum(np.floor(q[..., :2].min(1)).astype(int), 0); mx = np.minimum(np.ceil(q[..., :2].max(1)).astype(int) + 1, res)
            for k in np.nonzero(np.abs(det) > 1e-9)[0]:
                x0, y0 = mn[k]; x1, y1 = mx[k]
                X = np.arange(x0, x1) + .5 - q[k, 0, 0]; Y = (np.arange(y0, y1) + .5 - q[k, 0, 1])[:, None]
                u = (X * e2[k, 1] - Y * e2[k, 0]) / det[k]; v = (Y * e1[k, 0] - X * e1[k, 1]) / det[k]
                z = np.where((u >= -.01) & (v >= -.01) & (u + v <= 1.01), q[k, 0, 2] + u * e1[k, 2] + v * e2[k, 2], -9)
                w = Z[y0:y1, x0:x1]; np.maximum(w, z, out=w)
            s.maps.append((d, a, b, mid, rad, Z))

    def open_to(s, P, N, eps=.012):
        got = 0; all_ = 0; res = s.maps[0][5].shape[0]
        for d, a, b, mid, rad, Z in s.maps:
            w = np.maximum(N @ d, 0) * (.45 if d[1] < 0 else 1); Q = P + N * eps - mid
            x = np.clip(((Q @ a) / rad * .5 + .5) * res, 0, res - 1).astype(int); y = np.clip(((Q @ b) / rad * .5 + .5) * res, 0, res - 1).astype(int)
            got = got + w * (Z[y, x] < Q @ d + .006); all_ = all_ + w
        return got / np.maximum(all_, 1e-6)

    def bake(s, light):
        W, H = s.size; out = np.zeros((H, W, 4)); out[..., :3] = .05
        s.shade_maps()
        # What shares its paint with others has its own light at its corners.
        s.shade = np.full(len(s.V), .5); q = s.loose[s.vown]; Pv, Nv = s.V[q, :3], s.V[q, 3:6]; soft = np.array([p.soft for p in s.parts])[s.vown[q]]
        up = unit(Nv + V(0, .9, 0) * soft[:, None]); s.shade[q] = np.clip(.5 * light['of'](Pv, up) * mix(.24 + .84 * s.open_to(Pv, up, .03) ** 1.15, 1, .55 * soft), 0, 1)
        for p in s.parts:
            if p.like: continue
            x = np.clip(np.arange(-3, p.w + 3) / (p.w - 1), 0, 1); y = np.clip(np.arange(-3, p.h + 3) / (p.h - 1), 0, 1)
            j = np.clip(np.searchsorted(p.us, x, 'right') - 1, 0, len(p.us) - 2); i = np.clip(np.searchsorted(p.vs, y, 'right') - 1, 0, len(p.vs) - 2)
            a = (x - p.us[j]) / (p.us[j + 1] - p.us[j]); b = (y - p.vs[i]) / (p.vs[i + 1] - p.vs[i])
            I, J = np.meshgrid(i, j, indexing='ij'); A = np.broadcast_to(a, I.shape); Bb = np.broadcast_to(b[:, None], I.shape)
            g = p.g; at = lambda m: ((m[I, J].T * (1 - A).T + m[I, J + 1].T * A.T) * (1 - Bb).T + (m[I + 1, J].T * (1 - A).T + m[I + 1, J + 1].T * A.T) * Bb.T).T
            Pt = at(g)
            fn = np.cross(g[:-1, 1:] - g[:-1, :-1], g[1:, :-1] - g[:-1, :-1]) + np.cross(g[1:, :-1] - g[1:, 1:], g[:-1, 1:] - g[1:, 1:])
            fn = unit(fn) * (-1 if p.flip else 1); R, C = fn.shape[:2]
            closed = np.allclose(g[:, 0], g[:, -1])
            # The bend at each edge: over 0 stands out, under 0 lies in.
            def bend(f, h, across): return np.arccos(np.clip((f * h).sum(-1), -1, 1)) * np.sign(((h - f) * across).sum(-1))
            mid = (g[:-1, :-1] + g[1:, :-1] + g[:-1, 1:] + g[1:, 1:]) / 4
            left = np.zeros((R, C + 1)); nxt = np.roll(fn, -1, 1); m2 = np.roll(mid, -1, 1); q = bend(fn, nxt, m2 - mid)
            left[:, 1:] = q; left[:, 0] = q[:, -1]
            if not closed: left[:, 0] = left[:, -1] = 1.2
            top = np.zeros((R + 1, C)); top[1:-1] = bend(fn[:-1], fn[1:], mid[1:] - mid[:-1])
            if not closed: top[0] = top[-1] = 1.2
            # Smooth normals for the painted light, flat ones where the edge is hard.
            fs = np.zeros(g.shape); 
            for di, dj in ((0, 0), (0, 1), (1, 0), (1, 1)): fs[di:R + di, dj:C + dj] += fn
            if closed: e = fs[:, 0] + fs[:, -1]; fs[:, 0] = fs[:, -1] = e
            Nt = unit(at(unit(fs)) * .5 + fn[I, J] * .5)
            su = (p.us[J + 1] - p.us[J]) * p.wide; sv = (p.vs[I + 1] - p.vs[I]) * p.long
            wob = noise(Pt * 38, 5); width = (.0050 + .0085 * wob) * light.get('edge', 1)
            hi = 0; lo = 0
            for dist, k in ((A * su, left[I, J]), ((1 - A) * su, left[I, J + 1]), (Bb * sv, top[I, J]), ((1 - Bb) * sv, top[I + 1, J])):
                near = np.clip(1 - dist / width, 0, 1); hi = np.maximum(hi, near * np.clip((k - .32) / .6, 0, 1)); lo = np.maximum(lo, np.clip(1 - dist / (width * 1.7), 0, 1) * np.clip((-k - .22) / .5, 0, 1))
            U = np.broadcast_to(x, I.shape); Vv = np.broadcast_to(y[:, None], I.shape)
            c = dict(P=Pt, N=Nt, u=U, v=Vv, s=U * p.wide, t=Vv * p.long, wide=p.wide, long=p.long)
            col, L, gloss, spec = p.paint(c)
            ao = s.open_to(Pt, Nt) if not p.key else np.ones(U.shape)
            if not p.key: L = L * light['of'](Pt, Nt) * (.24 + .84 * ao ** 1.15)
            L = L * (1 - .55 * lo)
            col = tint(col, L)
            wear = (hi * p.edge * (.35 + .65 * step(.25, .6, wob)))[..., None] * np.clip(.35 + .75 * ao, 0, 1)[..., None]
            col = mix(col, spec, np.clip(wear * .85, 0, 1))
            out[p.y - 3:p.y + p.h + 3, p.x - 3:p.x + p.w + 3] = np.dstack([np.clip(col, 0, 1), np.where(np.broadcast_to(gloss, I.shape) < 0, 0, .2 + .8 * np.abs(np.broadcast_to(gloss, I.shape)))])
        for k, p in enumerate(s.parts):   # what the shader lays out itself is kept by its middle
            if hasattr(p, 'mid'): q = s.vown == k; at = {tuple(np.round(a, 5)): b for a, b in zip(p.g.reshape(-1, 3), p.mid.reshape(-1, 3))}; s.V[q, :3] = [at[tuple(a)] for a in s.V[q, :3]]
        s.picture = Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')

    def save(s, name):
        """Vertices of 20 bytes: place u16x4 (five metres from two below; the last is spare), normal i8x3 and light i8, uv u16x2,
        bones u8x4 (first, second, how much of the second). They stand in the order the triangles first name them."""
        _, first = np.unique(s.F.ravel(), return_index=True); order = s.F.ravel()[np.sort(first)]; to = np.zeros(len(s.V), int); to[order] = np.arange(len(order)); s.V = s.V[order]; s.shade = s.shade[order]; s.F = to[s.F]
        n = len(s.V); a = np.zeros(n, dtype=[('p', '<u2', 4), ('n', 'i1', 4), ('uv', '<u2', 2), ('b', 'u1', 4)])
        a['p'][:, :3] = np.round(np.clip((s.V[:, :3] + 2) / 5, 0, 1) * 65535); a['n'][:, :3] = np.round(s.V[:, 3:6] * 127); a['n'][:, 3] = np.round(s.shade * 127); a['uv'] = np.round(np.clip(s.V[:, 6:8], 0, 1) * 65535)
        a['b'][:, 0] = s.V[:, 8]; a['b'][:, 1] = s.V[:, 9]; a['b'][:, 2] = np.round(np.clip(s.V[:, 10], 0, 1) * 255); a['b'][:, 3] = s.V[:, 11]
        open(name + '.vert', 'wb').write(a.tobytes()); open(name + '.index', 'wb').write(s.F.astype('<u2').tobytes())
        s.picture.save(name + '.png')

def tint(c, L):
    """The colour in light L, 1 as it is: shadows turn cold and deep, lights warm, as a painter mixes them."""
    L = np.asarray(L)[..., None]; dark = np.clip(1 - L, 0, 1); lite = np.clip(L - 1, 0, 1)
    c = c * np.minimum(L, 1) ** 1.05 * mix(1, V(.86, .84, 1.10), dark)
    hi = np.clip(c * 1.9 + .035, 0, 1) * V(1.04, 1.0, .92); return c + (hi - c) * lite * .8
