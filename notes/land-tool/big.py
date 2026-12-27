import sys
exec(open(sys.argv[0].replace('big.py','render.py')).read().split("cell=384")[0].replace("sys.argv[1]","'lands.txt'"))
cell=576
want=[int(a) for a in sys.argv[2:]]
pick=[l for l in lands if int(l['seed']) in want]
sheet=Image.new('RGB',(3*(cell+8)+8, ((len(pick)+2)//3)*(cell+26)+8),(24,24,24))
d=ImageDraw.Draw(sheet)
for k,l in enumerate(pick):
    im=shade(l).resize((cell,cell), Image.NEAREST); s=cell/l['n']
    X=8+(k%3)*(cell+8); Y=8+(k//3)*(cell+26)
    d.text((X,Y+4),f"seed {l['seed']}  {l['name']}",fill=(235,235,235))
    sheet.paste(im,(X,Y+18))
sheet.save(sys.argv[1])
