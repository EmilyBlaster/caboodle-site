# three little paper stars for the Skill Set box: riso halftone in magenta, lime and blue on a cut white paper edge
# run from the repo root: python3 scripts/riso-paper-stars.py
from PIL import Image, ImageDraw, ImageFilter
import math, random
random.seed(5)
S = 4; N = 96                                   # drawn 4x, saved at 96px, shown at 34-44 stage px
def star(cx, cy, R, r, rot=-90):
    return [(cx + (R if i % 2 == 0 else r) * math.cos(math.radians(rot + i * 36)), cy + (R if i % 2 == 0 else r) * math.sin(math.radians(rot + i * 36))) for i in range(10)]
for name, ink, tint in [('magenta', (236, 0, 140), (252, 217, 238)), ('lime', (150, 230, 80), (239, 251, 229)), ('blue', (3, 89, 155), (217, 230, 240))]:
    W = N * S; c = W / 2
    paper = Image.new('L', (W, W), 0); ImageDraw.Draw(paper).polygon(star(c, c, W * .48, W * .22), fill=255)   # the cut edge, a little rough
    paper = paper.filter(ImageFilter.GaussianBlur(S * .5)).point(lambda v: 255 if v > 128 else 0)
    inner = Image.new('L', (W, W), 0); ImageDraw.Draw(inner).polygon(star(c, c, W * .40, W * .18), fill=255)
    dots = Image.new('L', (W, W), 0); d = ImageDraw.Draw(dots); P = 3.4 * S; a = math.radians(15)
    for i in range(-30, 30):
        for j in range(-30, 30):
            x = c + (i * math.cos(a) - j * math.sin(a)) * P; y = c + (i * math.sin(a) + j * math.cos(a)) * P
            rr = P * .33 * (0.9 + random.random() * .2); d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=255)
    im = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    im.paste((251, 250, 244, 255), (0, 0), paper)                                   # paper
    im.paste(tint + (255,), (0, 0), inner)                                          # pale ink first
    ink_m = Image.composite(dots, Image.new('L', (W, W), 0), inner)
    im.paste(ink + (255,), (1 * S, 1 * S), ink_m)                                   # the halftone, a hair off register
    sh = Image.new('RGBA', (W, W), (40, 30, 20, 0)); sh.putalpha(paper.filter(ImageFilter.GaussianBlur(S * 1.5)).point(lambda v: v * .35))
    out = Image.new('RGBA', (W, W), (0, 0, 0, 0)); out.alpha_composite(sh, (S, 2 * S)); out.alpha_composite(im)
    out.resize((N, N), Image.LANCZOS).save(f'assets/scenes/desk/stickers/paper-star-{name}.png', optimize=True)
print('ok')
