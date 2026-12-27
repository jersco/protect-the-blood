"""Chance as a picture: 256 by 256 numbers from 0 to 255, which the land's shader reads in place of reckoning them.

    python3 art/grain.py          writes assets/grain.png
"""
from pathlib import Path
import numpy as np
from PIL import Image

to = Path(__file__).resolve().parent.parent / 'assets/grain.png'
Image.fromarray(np.random.default_rng(5).integers(0, 256, (256, 256), dtype=np.uint8), 'L').save(to, optimize=True)
