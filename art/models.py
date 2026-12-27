"""Writes the shapes of the models into ../assets/models as binary files, and their pictures into ../assets.
python3 models.py FOLDER [NAME ...], where assassin.py, wolf.py, king.py, guards.py and foes.py have left theirs."""
import os, sys
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); only = sys.argv[2:]
out = os.path.join(here, '..', 'assets', 'models')
os.makedirs(out, exist_ok=True)
for name in ('assassin', 'wolf', 'king', 'guard', 'archer', 'servant', 'outlaw', 'dead', 'troll'):
    if only and name not in only: continue
    for end, ext in (('.vert', '.v'), ('.index', '.i')):
        with open(os.path.join(sys.argv[1], name + end), 'rb') as f:
            data = f.read()
        with open(os.path.join(out, name + ext), 'wb') as f:
            f.write(data)
    # Its alpha says how smooth a thing is: nothing may be lost where it is low.
    Image.open(os.path.join(sys.argv[1], name + '.png')).save(os.path.join(here, '..', 'assets', name + '.webp'), quality=88, method=6, exact=True)
