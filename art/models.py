"""Writes ../models.gen.blood: the shapes of the models, as text the app carries, and their pictures into ../assets.
python3 models.py FOLDER [NAME ...], where assassin.py, wolf.py, king.py, guards.py and foes.py have left theirs."""
import base64, os, sys
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); only = sys.argv[2:]; old = open(os.path.join(here, '..', 'models.gen.blood')).read().split('\n'); out = ['/// Made by art/models.py from what art/assassin.py, art/wolf.py, art/king.py, art/guards.py and art/foes.py model. Do not edit.', 'namespace realm', '']
for name in ('assassin', 'wolf', 'king', 'guard', 'archer', 'servant', 'outlaw', 'dead', 'troll'):
    if only and name not in only:   # as it is
        out += [next(l for l in old if l.startswith('fn %s_shape' % name)), '']; continue
    text = lambda end: base64.b64encode(open(os.path.join(sys.argv[1], name + end), 'rb').read()).decode()
    out += ['fn %s_shape() -> scene.Shape { scene.Shape.of("%s", "%s", "asset:%s.webp", %du32) }' % (name, text('.vert'), text('.index'), name, Image.open(os.path.join(sys.argv[1], name + '.png')).width), '']
    # Its alpha says how smooth a thing is: nothing may be lost where it is low.
    Image.open(os.path.join(sys.argv[1], name + '.png')).save(os.path.join(here, '..', 'assets', name + '.webp'), quality=88, method=6, exact=True)
open(os.path.join(here, '..', 'models.gen.blood'), 'w').write('\n'.join(out))
