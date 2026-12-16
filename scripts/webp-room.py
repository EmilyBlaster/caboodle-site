# speed pass: every PNG the desk room (studio-lines.html) uses, over 20KB, gets a WebP twin and the room points at it.
# line, ink, fill and mask images are masks, and riso prints are fine dots: those go lossless (exact). other colour pictures go lossy at q84.
# the PNGs stay, other pages may still use them. run from the repo root: python3 scripts/webp-room.py
import re, os
from PIL import Image
p = 'studio-lines.html'; s = open(p).read()
refs = sorted(set(re.findall(r'(assets/[A-Za-z0-9_\-/]+)\.png', s)))
saved = 0
for r in refs:
    src = r + '.png'
    if not os.path.exists(src) or os.path.getsize(src) < 20000: continue
    im = Image.open(src); mask = re.search(r'(-ink|-fill|-line|-mask|-k|-mask-dec)$', r) is not None or re.search(r'riso|garland|heart', r) is not None   # riso dots smudge in lossy WebP, so prints go lossless too
    if im.mode == 'P': im = im.convert('RGBA')
    if mask: im.save(r + '.webp', 'WEBP', lossless=True, method=6)
    else: im.save(r + '.webp', 'WEBP', quality=84, alpha_quality=90, method=6)
    a, b = os.path.getsize(src), os.path.getsize(r + '.webp')
    if b >= a * .9: os.remove(r + '.webp'); print('keep png', src, a // 1000); continue   # not worth it
    saved += a - b; s = s.replace(src, r + '.webp'); print(f'{src}: {a//1000} -> {b//1000} KB', 'lossless' if mask else '')
open(p, 'w').write(s); print('saved', saved // 1000, 'KB')
