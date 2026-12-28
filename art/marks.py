"""Keeps of what fighters.py packs only the marks of a fight, now that those who fight are models: arcs, cones, arrows, bars.
python3 marks.py FIGHTERS.webp FIGHTERS.blood, into ../assets/marks.webp and ../show/pieces/marks.blood."""
import os, re, sys
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); text = open(sys.argv[2]).read()
rest = text[text.index('/// A blow through the air'):]
ys = [(int(y), int(h)) for y, h in re.findall(r'y: (\d+)u16, w: \d+u16, h: (\d+)u16', rest)]; top = min(y for y, h in ys) - 2; end = max(y + h for y, h in ys) + 2
im = Image.open(sys.argv[1]).convert('RGBA').crop((0, top, 4096, end)); im.save(os.path.join(here, '..', 'assets', 'marks.webp'), quality=90, method=6)
rest = re.sub(r'y: (\d+)u16', lambda m: 'y: %du16' % (int(m[1]) - top), rest)
open(os.path.join(here, '..', 'show', 'pieces', 'marks.blood'), 'w').write('''/// Made by art/marks.py: what is shown over and under those who fight, cut from assets/marks.webp.
namespace realm.show

pub fn marks_sheet() -> scene.Sheet { scene.Sheet { source: "asset:marks.webp", wide: %du32, high: %du32, px: 0.5f32 } }

''' % im.size + rest)
