"""judge.py LANDS: whether what lies and lives on the lands is in good places. Distances are steps walked from the hall."""
import sys
from collections import deque
from read import lands
def walk(l, frm):
    n = l['n']; R = l['rows']; d = [-1]*(n*n); d[frm[1]*n+frm[0]] = 0; q = deque([frm])
    while q:
        x, y = q.popleft(); e = d[y*n+x]+1
        for a, b in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)):
            if 0 <= a < n and 0 <= b < n and d[b*n+a] < 0 and R[b][a] not in 'wr': d[b*n+a] = e; q.append((a, b))
    return d
def got(l, d, x, y):
    n = l['n']; v = [d[b*n+a] for a, b in ((x,y),(x+1,y),(x-1,y),(x,y+1),(x,y-1)) if 0 <= a < n and 0 <= b < n and d[b*n+a] >= 0]
    return min(v) if v else 9999
NTH = {'tree':40,'gold':10,'stone':10,'berries':8,'game':2,'fish':3}
tot = {}
def add(k, v): tot.setdefault(k, []).append(v)
print(lands(sys.argv[1])[0]['took'])
for l in lands(sys.argv[1]):
    n = l['n']; line = []; homes = [walk(l, t) for t in l['towns']]
    for w, k in NTH.items():
        v = []
        for d in homes:
            # Work counts the steps of a square; what is a long walk round does not count.
            t = l['towns'][len(v)]
            a = sorted(max(abs(x-t[0]), abs(y-t[1])) for q, x, y in l['items'] if q == w and got(l, d, x, y) <= 60); v.append(a[k-1] if len(a) >= k else 9999)
        add('worst '+w, max(v)); add('spread '+w, max(v)-min(v)); line.append(f"{w} {min(v)}-{max(v)}")
    T = l['towns']; add('neighbour town, straight', min(int(((a-c)**2+(b-e)**2)**.5) for i,(a,b) in enumerate(T) for j,(c,e) in enumerate(T) if i != j))
    ways = [min(d[y*n+x] if d[y*n+x] >= 0 else 9999 for j,(x,y) in enumerate(T) if j != i) for i, d in enumerate(homes)]; add('neighbour town, walked least', min(ways)); add('neighbour town, walked most', max(ways))
    # What stands alone: no other of its kind within 2 tiles.
    for w in ('gold','stone','berries'):
        p = {(x, y) for q, x, y in l['items'] if q == w}
        alone = sum(1 for x, y in p if not any((x+a, y+b) in p for a in range(-2,3) for b in range(-2,3) if a or b))
        add('alone % '+w, 100*alone//max(1, len(p))); add('all '+w, len(p))
    # Dens: how near the halls, the nearest of each hall, against each other, and those nobody can walk to.
    near = [min(got(l, d, x, y) for _, x, y, _ in l['dens']) for d in homes]
    first = [min((got(l, d, x, y), b, m) for b, x, y, m in l['dens']) for d in homes]
    work = 0
    for b, x, y, m in l['dens']:
        work += any(max(abs(x-a), abs(y-c)) <= 24 for a, c in l['towns'])
    lost = sum(1 for b, x, y, m in l['dens'] if homes[0][y*n+x] < 0)
    # What is worth a guard and has one within 9 tiles: every patch of 8 or more gold or stone away from the towns.
    ore = {(x, y) for q, x, y in l['items'] if q in ('gold','stone') and all(max(abs(x-a), abs(y-c)) > 26 for a, c in l['towns'])}
    seen = set(); rich = kept = 0
    for p in ore:
        if p in seen: continue
        part = [p]; seen.add(p)
        for x, y in part:
            for a in range(-2, 3):
                for b in range(-2, 3):
                    if (x+a, y+b) in ore and (x+a, y+b) not in seen: seen.add((x+a, y+b)); part.append((x+a, y+b))
        if len(part) < 12: continue
        cx = sum(x for x, _ in part)/len(part); cy = sum(y for _, y in part)/len(part); rich += 1
        kept += any((x-cx)**2+(y-cy)**2 <= 100 for _, x, y, _ in l['dens'])
    add('dens', len(l['dens'])); add('dens in the villagers\' work (24)', work); add('dens nobody gets to', lost)
    add('nearest den least', min(near)); add('nearest den most', max(near)); add('rich patches', rich); add('guarded %', 100*kept//max(1, rich))
    add('first den a troll or 3+', sum(1 for _, b, m in first if b == 'troll' or m >= 3))
    ground = {}
    for b, x, y, m in l['dens']: ground[b+' on '+l['rows'][y][x]] = ground.get(b+' on '+l['rows'][y][x], 0)+1
    if '-v' in sys.argv: print(l['seed'], l['name'], '|', ', '.join(line), '| dens', len(l['dens']), 'near', near, ground)
for k, v in tot.items(): print(f"{k:36} least {min(v):5} middle {sorted(v)[len(v)//2]:5} most {max(v):5}")
