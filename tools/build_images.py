"""Smaller WebP copies of the photos in img/, written to img/web/. Needs Pillow. Run: python tools/build_images.py .

Two kinds:
  name-<width>.webp      the whole photo, for wide screens and for photos shown whole
  name-tall-<width>.webp a 7:10 cut for phones held upright, for photos that fill the screen. It is cut at the
                         photo's own object-position, so a phone shows exactly the same part as before.
"""
import os
import sys
from PIL import Image

ROOT = sys.argv[1] if len(sys.argv) > 1 else '.'
OUT = os.path.join(ROOT, 'img', 'web')
FULL = {  # widths
    'deck-fjord': (1280, 2000), 'exterior-dock': (1280, 2000), 'stove-bucket': (1000, 1536),
    'interior-bench': (1000, 1536), 'deck-wide': (1280, 2000), 'window-view': (1000, 1536),
    'deck-reflection': (720, 1000, 1536), 'harbour-reflection': (720, 1000, 1500, 2000),
    'fiska-harbour': (480, 720, 1100), 'fjord-calm': (480, 720, 1100), 'pier-rocks': (800,), 'gift-card': (587,),
}
TALL = {  # horizontal object-position
    'deck-fjord': .6, 'exterior-dock': .5, 'stove-bucket': .5, 'interior-bench': .2,
    'deck-wide': .5, 'window-view': .5, 'deck-reflection': .5,
}


def save(im, name, width, quality):
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(os.path.join(OUT, f'{name}-{width}.webp'), quality=quality, method=6, icc_profile=im.info.get('icc_profile'))


os.makedirs(OUT, exist_ok=True)
for name, widths in FULL.items():
    src = Image.open(os.path.join(ROOT, 'img', name + ('.png' if name == 'gift-card' else '.jpg')))
    if src.mode not in ('RGB', 'RGBA'):
        src = src.convert('RGBA')
    for w in widths:
        save(src, name, w, 92 if name == 'gift-card' else 78)
    if name in TALL:
        w = round(src.height * .7)
        x = round((src.width - w) * TALL[name])
        cut = src.crop((x, 0, x + w, src.height))
        for tw in (640, 840):
            save(cut, name + '-tall', min(tw, 808) if name in ('interior-bench', 'deck-reflection') else tw, 74)
