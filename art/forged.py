"""The forged corners and the leather of every menu (`frame` in app/look/frame.blood), painted out of a height map and lit from
the upper left. Drawn six times as large as a point and brought down to three.

    python3 forged.py ..        # writes ../assets/pictures/corner_*.webp and leather.webp
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
S = 6      # samples a point while drawing
OUT = 3    # pixels a point in the end

def grid(w, h):
    y, x = np.mgrid[0:int(h*S), 0:int(w*S)].astype(np.float32)
    return (x+.5)/S, (y+.5)/S
def noise(w, h, size, seed):
    r = np.random.default_rng(seed); H, W = int(h*S), int(w*S); out = np.zeros((H, W), np.float32); amp = 1.0; tot = 0
    for o in range(4):
        c = max(size/(2**o), .4); gh, gw = int(h/c)+3, int(w/c)+3
        im = Image.fromarray((r.random((gh, gw))*255).astype('uint8')).resize((int(gw*c*S), int(gh*c*S)), Image.BICUBIC)
        out += np.asarray(im, np.float32)[:H, :W]/255*amp; tot += amp; amp *= .55
    return out/tot
def blur(a, pts):
    from numpy.fft import rfft2, irfft2, fftfreq, rfftfreq
    p = int(pts*S*3)+1; b = np.pad(a, p, mode='edge'); fy, fx = fftfreq(b.shape[0])[:, None], rfftfreq(b.shape[1])[None]
    return irfft2(rfft2(b)*np.exp(-2*(np.pi*pts*S)**2*(fx**2+fy**2)), b.shape)[p:p+a.shape[0], p:p+a.shape[1]].astype(np.float32)
def cut_box(x, y, x0, y0, x1, y1, c):
    """How far inside a box with cut corners, in points; below 0 is outside."""
    d = np.minimum(np.minimum(x-x0, x1-x), np.minimum(y-y0, y1-y))
    dx, dy = np.minimum(x-x0, x1-x), np.minimum(y-y0, y1-y)
    return np.minimum(d, (dx+dy-c)/1.4142)
def smooth(d, w=.18): return np.clip(d/(2*w)+.5, 0, 1)
def rgb(h): return np.array([(h>>16)&255, (h>>8)&255, h&255], np.float32)/255
def lit(height, shine=.5, power=18, slope=1.0):
    gy, gx = np.gradient(height*S*slope)
    n = np.dstack([-gx, -gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    l = np.array([-.42, -.68, .60]); l = l/np.linalg.norm(l); hv = l+np.array([0, 0, 1]); hv /= np.linalg.norm(hv)
    return np.clip((n*l).sum(2), 0, 1), shine*np.clip((n*hv).sum(2), 0, 1)**power
class Pic:
    def __init__(s, w, h): s.w, s.h = w, h; s.x, s.y = grid(w, h); s.c = np.zeros(s.x.shape+(3,), np.float32); s.a = np.zeros(s.x.shape, np.float32)
    def put(s, col, m):
        m = np.clip(m, 0, 1)[..., None]; na = m[..., 0]+s.a*(1-m[..., 0]); s.c = np.where(na[..., None] > 1e-4, (col*m+s.c*s.a[..., None]*(1-m))/np.maximum(na[..., None], 1e-4), s.c); s.a = na
    def metal(s, d, base, bevel=1.2, high=.9, seed=1, rough=.25, shine=.45, wear=None, flat=.62):
        """A plate where `d` is above 0: bevelled at its edge, hammered, and rubbed bright where it stands out."""
        n = noise(s.w, s.h, 5, seed); f = noise(s.w, s.h, 1.1, seed+50)
        t = np.clip(d/bevel, 0, 1); ht = high*(1-(1-t)**2)+rough*(n-.5)*np.clip(d, 0, 2)/2+.05*rough*f
        dif, spec = lit(ht, shine); sh = flat+(dif-.6)*1.25
        c = rgb(base)*np.clip(sh, .08, 2)[..., None]*(1+.30*(n-.5))[..., None]+rgb(0xfff0cf)*spec[..., None]*.55
        if wear is not None:
            e = np.exp(-((d-.55)/.55)**2)*np.clip((n-.38)*3.2, 0, 1); c = c+(rgb(wear)-c)*(e*.6)[..., None]
        s.put(np.clip(c, 0, 1), smooth(d))
    def shadow(s, d, pts=1.4, dy=1.2, a=.7):
        m = smooth(d); m = np.roll(m, int(dy*S), 0); m[:int(dy*S)] = 0; s.put(rgb(0x030203), blur(m, pts)*a)
    def image(s, k=OUT):
        a = np.dstack([s.c*s.a[..., None], s.a]); im = [Image.fromarray(a[..., i]).resize((round(s.w*k), round(s.h*k)), Image.LANCZOS) for i in range(4)]
        a = np.dstack([np.asarray(i) for i in im]); al = np.clip(a[..., 3:], 0, 1); c = np.where(al > 1e-3, a[..., :3]/np.maximum(al, 1e-3), 0)
        return Image.fromarray((np.clip(np.dstack([c, al]), 0, 1)*255).round().astype('uint8'))
BRASS = 0xa6814a

def stud(p, cx, cy, r, base=0xc09a58):
    d = r-np.hypot(p.x-cx, p.y-cy); p.shadow(d+.4, .5, .7, .8); q = np.clip(d/r, 0, 1); ht = np.sqrt(np.clip(1-(1-q)**2, 0, 1))*r
    dif, spec = lit(ht, .9, 24); c = rgb(base)*(.25+1.0*dif)[..., None]+rgb(0xfff2d0)*spec[..., None]; p.put(np.clip(c, 0, 1), smooth(d))
def corner(right, low, side=46):
    """A corner of a panel: a forged strap round it, pointed at both ends, nailed on with brass."""
    p = Pic(side, side); fx = (lambda x: side-x) if right else (lambda x: x); fy = (lambda y: side-y) if low else (lambda y: y)
    x, y = fx(p.x), fy(p.y); u, v = np.minimum(x, y), np.maximum(x, y)
    wide = 9.5+3.2*np.exp(-((v-27)/4.5)**2)-np.clip(v-31, 0, 99)*.86
    d = np.minimum(np.minimum(x-1, y-1), wide-u+1); d = np.minimum(d, (x+y-12)/1.4142)
    inner = np.hypot(np.maximum(0, 17-x), np.maximum(0, 17-y)); d = np.maximum(d, np.where((x < 17) & (y < 17), np.minimum(np.minimum(np.minimum(x-1, y-1), (x+y-12)/1.4142), (24-(x+y))/1.4142+0), -9))
    p.shadow(d, 1.6, 1.4, .9); p.metal(d, 0x5a4f50, 1.5, 1.1, 21, .55, .42, 0xc79c5c, .60)
    q = d-2.1; m = np.exp(-(q/.35)**2); p.put(rgb(0x0a0708), m*.6)
    for a, b, r in ((10.2, 10.2, 3.0), (27, 6.0, 1.7), (6.0, 27, 1.7)): stud(p, fx(a), fy(b), r)
    return p
def leather(w, h, seed=5):
    n, f = noise(w, h, 70, seed), noise(w, h, 2.2, seed+1); g = noise(w, h, 9, seed+2)
    ht = np.abs(f-.5)*1.1+g*.5; dif, spec = lit(ht, .12, 8, .55)
    p = Pic(w, h); c = rgb(0x1f1a1d)*(.55+.62*dif)[..., None]*(1+.5*(n-.5))[..., None]+rgb(0x6b5a48)*spec[..., None]*.25; p.put(np.clip(c, 0, 1), np.ones_like(n)); return p

if __name__ == '__main__':
    out = os.path.join(sys.argv[1], 'assets', 'pictures')
    for name, right, low in (('nw', 0, 0), ('ne', 1, 0), ('sw', 0, 1), ('se', 1, 1)):
        corner(right, low).image().save(os.path.join(out, 'corner_%s.webp' % name), quality=88, method=6)
    leather(350, 350).image(2).convert('RGB').save(os.path.join(out, 'leather.webp'), quality=90, method=6)
