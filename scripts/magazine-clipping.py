# one torn magazine clipping for the wall: a photo printed in four-colour dots (CMYK, each ink screened at its own angle),
# a serif headline, a few lines of body type, yellowed paper, a torn edge. usage: python3 -I scripts/magazine-clipping.py
import math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
random.seed(7)
W, H = 420, 470                                    # drawn at 2x; shown at about 210 x 235 on the stage
paper = (241, 235, 220)
page = Image.new('RGB', (W, H), paper)

# the photo: sky, a cloud, the balloon
PX, PY, PW, PH = 0, 0, 420, 430
ph = Image.new('RGB', (PW, PH))
for y in range(PH):
    t = y / PH
    ImageDraw.Draw(ph).line([(0, y), (PW, y)], fill=(int(110 + 90 * t), int(178 + 50 * t), int(228 + 20 * t)))
cl = Image.open('assets/scenes/clouds-a.webp').convert('RGBA').crop((40, 58, 640, 230)); cl = cl.resize((420, int(420 * cl.height / cl.width)))
cl = cl.resize((640, int(640 * cl.height / cl.width))); ph.paste(cl, (-120, 280), cl)
b = Image.open('assets/scenes/balloon.webp').convert('RGBA'); b.thumbnail((250, 330)); ph.paste(b, (96, 40), b)

def screen(ch, ang, cell=3.3):
    # one ink: dots on a grid rotated to ang, sized by the ink amount under each
    w, h = ch.size; out = Image.new('L', (w, h), 0); d = ImageDraw.Draw(out)
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang)); R = int(max(w, h) * 1.5 / cell)
    for i in range(-R, R):
        for j in range(-R, R):
            x = (i * ca - j * sa) * cell + w / 2; y = (i * sa + j * ca) * cell + h / 2
            if -cell < x < w + cell and -cell < y < h + cell:
                v = ch.getpixel((min(w - 1, max(0, int(x))), min(h - 1, max(0, int(y))))) / 255
                r = cell * .5 * math.sqrt(v * .82)
                if r > .25: d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    return out
# a proper separation: black takes the shared darkness (grey component replacement), the colour inks take the rest
import numpy as np
A = np.asarray(ph).astype(float) / 255
K = 1 - A.max(axis=2); den = np.maximum(1 - K, 1e-3)
C, M, Y = [(1 - A[..., i] - K) / den for i in range(3)]
L = lambda x: Image.fromarray(np.clip(x * 255, 0, 255).astype('uint8'))
inks = [(L(C * .9), 15, (0, 158, 224)), (L(M * .55), 75, (230, 0, 126)), (L(Y), 0, (255, 230, 0)), (L(np.maximum(K - .12, 0) * 1.1), 45, (40, 36, 36))]
photo = Image.new('RGB', (PW, PH), paper)
for ch, ang, col in inks:
    dots = screen(ch, ang)
    photo = ImageChops.multiply(photo, Image.composite(Image.new('RGB', (PW, PH), col), Image.new('RGB', (PW, PH), (255, 255, 255)), dots))
page.paste(photo, (PX, PY))

d = ImageDraw.Draw(page); ink = (36, 32, 30)
fs = ImageFont.truetype('/System/Library/Fonts/Supplemental/Didot.ttc', 20)
d.text((18, PH + 8), 'up, up and away: the slow art of', font=fs, fill=ink)   # the caption, torn through
# grain, then a torn edge on the right and bottom (the top is cut straight with scissors)
g = Image.effect_noise((W, H), 14).filter(ImageFilter.GaussianBlur(.6))
page = ImageChops.multiply(page, Image.merge('RGB', [g.point(lambda v: 225 + v // 9)] * 3))
mask = Image.new('L', (W, H), 0); md = ImageDraw.Draw(mask)
def tear(p0, p1, amp):
    (xa, ya), (xb, yb) = p0, p1; n = int(math.hypot(xb - xa, yb - ya) / 9); nx, ny = -(yb - ya), xb - xa; L = math.hypot(nx, ny); nx, ny = nx / L, ny / L
    return [(xa + (xb - xa) * i / n + nx * random.uniform(0, amp), ya + (yb - ya) * i / n + ny * random.uniform(0, amp)) for i in range(n)]
m0 = 10
pts = tear((m0, m0), (W - m0, m0 + 6), 9) + tear((W - m0, m0 + 6), (W - m0 - 4, H - m0), 9) + tear((W - m0 - 4, H - m0), (m0 + 6, H - m0 - 26), 9) + tear((m0 + 6, H - m0 - 26), (m0, m0), 9)
md.polygon(pts, fill=255)
# the torn fibre: a lighter rim just inside the tear, where the paper splits
rim = ImageChops.subtract(mask, mask.filter(ImageFilter.MinFilter(7)))
page = Image.composite(Image.new('RGB', (W, H), (252, 249, 240)), page, rim)
page.putalpha(mask.filter(ImageFilter.GaussianBlur(.5)))
page.save('assets/scenes/desk/stickers/clipping-balloon.webp', quality=90, method=6)
page.save('/private/tmp/claude-501/s/613038409641/scratchpad/clipping.png')
print('clipping ok', page.size)
