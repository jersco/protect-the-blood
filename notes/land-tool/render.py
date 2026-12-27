import sys, time
from PIL import Image, ImageDraw, ImageFont
lands=[]; cur=None
lines=open(sys.argv[1]).read().split('\n'); i=0
while i < len(lines):
    p=lines[i].split(' ')
    if p[0]=='land':
        n=int(p[2]); cur={'name':' '.join(p[3:]),'seed':p[1],'n':n,'towns':[],'shrines':[]}
        cur['rows']=[lines[i+1+2*k] for k in range(n)]; cur['h']=[lines[i+2+2*k] for k in range(n)]
        lands.append(cur); i+=1+2*n; continue
    if p[0]=='town': cur['towns'].append((int(p[1]),int(p[2])))
    if p[0]=='shrine': cur['shrines'].append((int(p[1]),int(p[2])))
    if p[0]=='lair': cur['lair']=(int(p[1]),int(p[2]))
    i+=1
COL={'w':(62,104,150),'f':(130,170,180),'s':(214,196,150),'g':(150,176,96),'d':(186,172,108),'o':(108,142,78),'t':(70,108,62),'h':(150,150,104),'r':(150,136,120)}
def shade(land):
    n=land['n']; H=[[int(c) for c in r] for r in land['h']]
    im=Image.new('RGB',(n,n)); px=im.load()
    for y in range(n):
        for x in range(n):
            c=land['rows'][y][x]; r,g,b=COL[c]
            h=H[y][x]
            if c=='w': k=1.0
            else:
                dx=H[y][min(x+1,n-1)]-H[y][max(x-1,0)]; dy=H[min(y+1,n-1)][x]-H[max(y-1,0)][x]
                k=1.0+0.11*(dx+dy)
                k*=0.92+0.035*h
                if h>=9: r,g,b=(232,234,236)
            px[x,y]=tuple(max(0,min(255,int(v*k))) for v in (r,g,b))
    return im
cell=384
cols=int(sys.argv[3]) if len(sys.argv)>3 else 5
rows=(len(lands)+cols-1)//cols
sheet=Image.new('RGB',(cols*(cell+8)+8, rows*(cell+26)+8),(24,24,24))
d=ImageDraw.Draw(sheet)
for k,l in enumerate(lands):
    im=shade(l).resize((cell,cell), Image.NEAREST if cell>=l['n']*2 else Image.BILINEAR)
    dd=ImageDraw.Draw(im); s=cell/l['n']
    for x,y in l['towns']: dd.ellipse([x*s-5,y*s-5,x*s+5,y*s+5],fill=(200,50,40),outline=(255,255,255))
    for x,y in l['shrines']: dd.rectangle([x*s-4,y*s-4,x*s+4,y*s+4],fill=(240,200,60),outline=(0,0,0))
    if 'lair' in l:
        x,y=l['lair']; dd.polygon([(x*s,y*s-7),(x*s+7,y*s),(x*s,y*s+7),(x*s-7,y*s)],fill=(120,60,160),outline=(255,255,255))
    X=8+(k%cols)*(cell+8); Y=8+(k//cols)*(cell+26)
    d.text((X,Y+4),f"seed {l['seed']}  {l['name']}",fill=(235,235,235))
    sheet.paste(im,(X,Y+18))
sheet.save(sys.argv[2])
print(sys.argv[2], sheet.size)
