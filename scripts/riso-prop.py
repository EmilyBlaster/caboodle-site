# riso-print one of the Canva line-art props from its own layers (-col for the colour areas, -ink for the outline).
# each pastel area becomes one riso ink by hue: blues -> deep blue, pinks and yellows -> magenta, greens -> lime.
# halftone dots lit from the left (window side), inks slightly off register, a blue dot shadow to the right.
# usage: python3 -I scripts/riso-prop.py cup assets/scenes/desk/stickers/cup-riso.png
import math, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
name, out = sys.argv[1], sys.argv[2]
P = 'assets/scenes/desk/props/'
col = Image.open(P + name + '-col.png').convert('RGBA'); ink = Image.open(P + name + '-ink.png').split()[-1]
W, H = col.size; S = 2; pad = 30
CW, CH = (W + 2 * pad) * S, (H + 2 * pad) * S
def up(im, mode):
    c = Image.new(mode, (W + 2 * pad, H + 2 * pad), 0); c.paste(im, (pad, pad)); return c.resize((CW, CH), Image.LANCZOS)
colU, inkU = up(col, 'RGBA'), up(ink, 'L')
A = np.asarray(colU).astype(float); a = A[..., 3] > 90
r, g, b = A[..., 0], A[..., 1], A[..., 2]
mx, mn = np.maximum(np.maximum(r, g), b), np.minimum(np.minimum(r, g), b)
hue = np.zeros_like(r)
d = np.where(mx - mn == 0, 1, mx - mn)
hue = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
blue = a & (hue >= 180) & (hue < 270)
green = a & (hue >= 70) & (hue < 180)
mag = a & ~blue & ~green
M = lambda m: Image.fromarray((m * 255).astype('uint8')).filter(ImageFilter.MinFilter(3))
x0, x1 = np.where(a.any(0))[0][[0, -1]]
def halftone(mask, lit, ang, cell=4.0 * S, flat=0.0):
    o = Image.new('L', (CW, CH), 0); dd = ImageDraw.Draw(o); ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); R = int(max(CW, CH) / cell) + 2
    m = np.asarray(mask)
    for i in range(-R, R):
        for j in range(-R, R):
            x = CW / 2 + (i * ca - j * sa) * cell; y = CH / 2 + (i * sa + j * ca) * cell
            if 0 <= x < CW and 0 <= y < CH and m[int(y), int(x)] > 100:
                v = lit((x - x0) / max(1, x1 - x0)); rr = cell * .7 * math.sqrt(max(0, min(1, v)))
                if rr > .5: dd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=255)
    if flat: o = ImageChops.lighter(o, mask.point(lambda p: int(p * flat)))
    return o
lit = lambda u: .25 + .75 * u ** 1.4          # pale on the window side, full ink on the far side
inks = []
inks.append((halftone(M(blue), lit, 67, flat=.45), (3, 89, 155), (0, 0)))
inks.append((halftone(M(mag), lambda u: .35 + .65 * u, 22, flat=.5), (236, 0, 140), (4, 3)))
inks.append((halftone(M(green), lambda u: .6 + .4 * u, 45, flat=.75), (150, 230, 80), (-2, 2)))
# shadow: blue dots falling right of the base
base = np.where(a.any(1))[0][-1]
sh = Image.new('L', (CW, CH), 0); ImageDraw.Draw(sh).ellipse([x0 + 40 * S, base - 12 * S, x1 + 50 * S, base + 14 * S], fill=255)
sh = ImageChops.subtract(sh, M(a).filter(ImageFilter.MaxFilter(5)))
inks.append((halftone(sh, lambda u: .4, 67), (3, 89, 155), (0, 0)))
paper = (246, 243, 236)
img = Image.new('RGB', (CW, CH), (255, 255, 255))
for m, c, (dx, dy) in inks:
    m = ImageChops.offset(m, dx * S // 2, dy * S // 2)
    img = ImageChops.multiply(img, Image.composite(Image.new('RGB', (CW, CH), c), Image.new('RGB', (CW, CH), (255, 255, 255)), m))
# paper inside the outline so the room's lines never show through; ink coverage elsewhere
body = M(a).filter(ImageFilter.MaxFilter(5))
alpha = body
for m, _, (dx, dy) in inks: alpha = ImageChops.lighter(alpha, ImageChops.offset(m, dx * S // 2, dy * S // 2))
# unprinted paper inside the body reads as paper colour, not white
paperm = ImageChops.subtract(body, ImageChops.lighter(ImageChops.lighter(inks[0][0], inks[1][0]), inks[2][0]))
img = Image.composite(Image.new('RGB', (CW, CH), paper), img, paperm)
img.putalpha(alpha)
crop = (pad * S - 20, pad * S - 20, CW - pad * S + 60, CH - pad * S + 40)
img.crop(crop).save(out)
# the outline, saved on its own so the page can tint it (dark by day, cream after dark)
ln = inkU.crop(crop); Image.merge('LA', [Image.new('L', ln.size, 0), ln]).save(out.replace('.png', '-line.png'))
print(out, img.crop(crop).size, 'crop offset', [c / S - pad for c in crop[:2]])
