# speed pass: the woods below the city were saved at 1000px but never show wider than about 800 device px (a 5K screen).
# resave every season's woods at 800px, q80. run from the repo root: python3 scripts/shrink-woods.py
from PIL import Image
import glob, os
for f in sorted(glob.glob('assets/scenes/trees-[abc]*.webp')):
    im = Image.open(f).convert('RGBA'); a = os.path.getsize(f)
    if im.width <= 800: print('already', f); continue
    im.resize((800, round(im.height * 800 / im.width)), Image.LANCZOS).save(f, 'WEBP', quality=80, alpha_quality=85, method=6)
    print(f, a // 1000, '->', os.path.getsize(f) // 1000, 'KB')
