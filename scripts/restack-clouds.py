# the two cloud strips each hold their clouds on one baseline, so the sky reads as a line of clouds.
# cut each cloud out and restack them at different heights and sizes: clouds-a2 / clouds-b2 (1100x440)
# run from the repo root: python3 scripts/restack-clouds.py
from PIL import Image
import numpy as np
def pieces(path):
    im = Image.open(path).convert('RGBA'); a = np.array(im)[:, :, 3]
    on = (a > 6).any(axis=0); out = []; x = 0
    while x < len(on):
        if on[x]:
            x0 = x
            while x < len(on) and (on[x] or on[x:x + 12].any()): x += 1   # gaps under 12px stay inside one cloud
            ys = np.where((a[:, x0:x] > 6).any(axis=1))[0]
            out.append(im.crop((x0, ys[0], x, ys[-1] + 1)))
        x += 1
    return out
A, B = pieces('assets/scenes/clouds-a.webp'), pieces('assets/scenes/clouds-b.webp')
A = [p for p in A if p.width > 80]; B = [p for p in B if p.width > 80]   # drop specks
print('a', [p.size for p in A], 'b', [p.size for p in B])
def lay(parts, path):
    c = Image.new('RGBA', (1100, 440), (0, 0, 0, 0))
    for im, (x, y, s) in parts:
        im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); c.alpha_composite(im, (x, y))
    c.save(path, 'WEBP', quality=82, method=6)
big = lambda L: sorted(L, key=lambda p: -p.width * p.height)
A, B = big(A), big(B)
lay([(A[0], (60, 30, 1.0)), (A[1], (640, 210, .78)), (B[-1].transpose(Image.FLIP_LEFT_RIGHT), (420, 300, .9))], 'assets/scenes/clouds-a2.webp')
lay([(B[0], (20, 230, .85)), (B[1], (600, 20, 1.1)), (B[2], (380, 120, .7))], 'assets/scenes/clouds-b2.webp')

# and each cloud on its own (clouds-1..5.webp), so every one can drift at its own height and speed
for i, im in enumerate(sorted(A + B, key=lambda p: -p.width), 1):
    im.save(f'assets/scenes/clouds-{i}.webp', 'WEBP', quality=82, method=6); print(f'clouds-{i}', im.size)
