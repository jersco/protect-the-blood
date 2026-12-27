"""Reads what main.blood.txt wrote."""
def lands(path):
    out, cur, lines, i = [], None, open(path).read().split('\n'), 0
    while i < len(lines):
        p = lines[i].split(' ')
        if p[0] == 'land':
            n = int(p[2])
            cur = {'seed': int(p[1]), 'n': n, 'name': ' '.join(p[3:]), 'rows': [lines[i+1+2*k] for k in range(n)],
                   'h': [lines[i+2+2*k] for k in range(n)], 'items': [], 'dens': [], 'towns': [], 'shrines': [], 'took': took}
            out.append(cur); i += 1 + 2*n; continue
        if p[0] == 'time': took = lines[i]
        if p[0] == 'item': cur['items'].append((p[1], int(p[2]), int(p[3])))
        if p[0] == 'den': cur['dens'].append((p[1], int(p[2]), int(p[3]), int(p[4])))
        if p[0] == 'town': cur['towns'].append((int(p[1]), int(p[2])))
        if p[0] == 'shrine': cur['shrines'].append((int(p[1]), int(p[2])))
        i += 1
    return out
