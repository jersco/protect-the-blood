"""Draws a few pictures again and puts them into the sheet as it is, instead of drawing all of it:

    python3 again.py RENDERER WORK PREFIX[,PREFIX...] [--reuse]

The sheet's old pieces are cleared, the new ones go where there is room, and sheet.blood is told where they are. What
each function shows stays the same; only things that are in the sheet already can be drawn again."""
import os
import re
import sys

import numpy as np
from PIL import Image

import mats
import pack
import roster

HERE = os.path.dirname(os.path.abspath(__file__))
SHEET, TABLE = HERE + '/../assets/sheet.webp', HERE + '/../show/pieces/sheet.blood'
CUT = re.compile(r'Cut \{ x: (\d+)u16, y: (\d+)u16, w: (\d+)u16, h: (\d+)u16, foot_x: (-?\d+)i16, foot_y: (-?\d+)i16 \}')


def names_in_table(text, prefix):
    """Where the table names the pieces of the walls and trees: name -> the place of its words in `text`."""
    out = {}
    runs = {'wall': (('WALL_CUTS', 'wall.%d'), ('WALL_SHADOW_CUTS', 'wall.%d.shadow')),
            'tree': (('TREE_CUTS', 'tree.%d'), ('TREE_SHADOW_CUTS', 'tree.%d.shadow'))}
    for const, name in runs[prefix]:
        start = text.index('const %s:' % const)
        end = text.index('\n]', start)
        for i, m in enumerate(CUT.finditer(text, start, end)):
            out[name % i] = m
    if prefix == 'wall':
        start = text.index('pub fn wall_own_cut')
        for m in re.finditer(r'if n == (\d+)u64 \{ return \.Some\(scene\.(.*?)\) \}', text[start:start + 1200]):
            out['wall.%s.own' % m.group(1)] = next(CUT.finditer(text, start + m.start(2), start + m.end(2)))
    return out


def main():
    args = [a for a in sys.argv[1:] if a != '--reuse']
    renderer, work, prefixes = args[0], args[1], args[2].split(',')
    os.makedirs(work, exist_ok=True)
    library = mats.Library(pack.STYLE, os.path.join(work, 'tex'))
    library.made['own'] = dict(library.material('own'), tint=pack.BLUE_GREY)
    cells = pack.Cells()
    things = [t for t in roster.buildings() + roster.wild() if t.name.split('.')[0] in prefixes]
    frames = pack.layout(things)
    pack.cut(cells, pack.draw(renderer, work, 'things', frames, library, reuse='--reuse' in sys.argv), frames)
    pack.proof(cells, os.path.join(work, 'proof.png'))

    sheet = np.array(Image.open(SHEET).convert('RGBA'))
    text = open(TABLE).read()
    old = {}
    for p in prefixes:
        old.update(names_in_table(text, p))
    for m in old.values():
        x, y, w, h = (int(m.group(i)) for i in range(1, 5))
        sheet[y:y + h, x:x + w] = 0
    # The whole box of every piece that stays is taken, clear corners and all.
    used = np.zeros(sheet.shape[:2], bool)
    gone = {m.start() for m in old.values()}
    for m in CUT.finditer(text):
        if m.start() not in gone:
            x, y, w, h = (int(m.group(i)) for i in range(1, 5))
            used[y:y + h, x:x + w] = True
    said = []
    for name, m in sorted(old.items(), key=lambda n: -cells.all[n[0]][0].shape[0]):
        px, ox, oy = cells.all[name]
        h, w = px.shape[:2]
        sums = np.pad(used.astype(np.int64), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        H, W = h + 4, w + 4
        full = sums[H:, W:] - sums[:-H, W:] - sums[H:, :-W] + sums[:-H, :-W]
        ys, xs = np.nonzero(full == 0)
        if len(ys) == 0:
            raise SystemExit('no room in the sheet for ' + name)
        y, x = ys[0] + 2, xs[0] + 2
        sheet[y:y + h, x:x + w] = px
        used[y - 1:y + h + 1, x - 1:x + w + 1] = True
        said.append((m.start(), m.end(), 'Cut { x: %du16, y: %du16, w: %du16, h: %du16, foot_x: %di16, foot_y: %di16 }' % (x, y, w, h, ox, oy)))
    for start, end, words in sorted(said, reverse=True):
        text = text[:start] + words + text[end:]
    Image.fromarray(sheet).save(SHEET, 'WEBP', quality=94, method=6)
    open(TABLE, 'w').write(text)
    print('%d pictures drawn again' % len(old))


if __name__ == '__main__':
    main()
