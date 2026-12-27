"""render.py LANDS OUT.png CELL COLUMNS [seed…]: the lands as shaded maps. White-rimmed red: towns, with the ring of their
wall; yellow squares: shrines; gold, light grey, crimson, brown, pale blue: gold, stone, berries, game, fish.
Beasts are diamonds: grey wolf, orange outlaw, green dead, purple troll."""
import sys
from PIL import Image, ImageDraw
from read import lands
all_ = lands(sys.argv[1]); cell = int(sys.argv[3]); cols = int(sys.argv[4]); want = [int(a) for a in sys.argv[5:]]
if want: all_ = [l for l in all_ if l['seed'] in want]
COL = {'w':(62,104,150),'f':(130,170,180),'s':(214,196,150),'g':(150,176,96),'d':(186,172,108),'o':(120,150,84),'h':(150,150,104),'r':(140,126,114)}
IT = {'tree':(66,102,60),'gold':(255,206,40),'stone':(236,236,240),'berries':(214,30,80),'game':(110,60,20),'fish':(170,225,255)}
DEN = {'wolf':(90,90,100),'outlaw':(245,120,20),'dead':(40,190,120),'troll':(150,50,200)}
def shade(l):
    n = l['n']; H = [[int(c) for c in r] for r in l['h']]; im = Image.new('RGB', (n, n)); px = im.load()
    for y in range(n):
        for x in range(n):
            c = l['rows'][y][x]; k = 1.0
            if c != 'w':
                k = 1.0 + .11*(H[y][min(x+1,n-1)]-H[y][max(x-1,0)] + H[min(y+1,n-1)][x]-H[max(y-1,0)][x]); k *= .92 + .035*H[y][x]
            px[x, y] = tuple(max(0, min(255, int(v*k))) for v in COL[c])
    for w, x, y in l['items']: px[x, y] = IT[w]
    return im
rows = (len(all_)+cols-1)//cols
sheet = Image.new('RGB', (cols*(cell+8)+8, rows*(cell+26)+8), (24,24,24)); d = ImageDraw.Draw(sheet)
for k, l in enumerate(all_):
    s = cell/l['n']; im = shade(l).resize((cell, cell), Image.NEAREST); dd = ImageDraw.Draw(im)
    for i, (x, y) in enumerate(l['towns']):
        dd.rectangle([(x-12)*s, (y-12)*s, (x+13)*s, (y+13)*s], outline=(255,255,255) if i else (255,60,60), width=2 if i else 3)
        dd.ellipse([x*s-4, y*s-4, x*s+4, y*s+4], fill=(200,50,40), outline=(255,255,255))
    for x, y in l['shrines']: dd.rectangle([x*s-4, y*s-4, x*s+4, y*s+4], fill=(240,230,60), outline=(0,0,0))
    for w, x, y, m in l['dens']:
        r = 3 + m
        dd.polygon([(x*s, y*s-r), (x*s+r, y*s), (x*s, y*s+r), (x*s-r, y*s)], fill=DEN[w], outline=(0,0,0))
    X = 8+(k%cols)*(cell+8); Y = 8+(k//cols)*(cell+26)
    d.text((X, Y+4), f"seed {l['seed']}  {l['name']}", fill=(235,235,235)); sheet.paste(im, (X, Y+18))
sheet.save(sys.argv[2]); print(sys.argv[2], sheet.size)
