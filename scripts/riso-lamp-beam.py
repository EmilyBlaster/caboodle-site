# run from the repo root: python3 scripts/riso-lamp-beam.py
# riso light beam: a halftone print in warm yellow, dense at the shade, fading by dot size toward the desk
from PIL import Image, ImageDraw, ImageFilter
import math, random
random.seed(7)
S = 2                                   # print at 2x for sharp dots
X0, Y0, W, H = 400, 640, 960, 800       # stage box this image covers
img = Image.new('RGBA', (W*S, H*S), (0,0,0,0))
d = ImageDraw.Draw(img)
beam = [(688,744),(884,680),(1230,1300),(520,1300)]
def inside(px, py, poly):
    c = False
    for i in range(len(poly)):
        x1,y1 = poly[i]; x2,y2 = poly[i-1]
        if (y1 > py) != (y2 > py) and px < (x2-x1)*(py-y1)/(y2-y1)+x1: c = not c
    return c
def tone(x, y):
    t = 0.0
    if inside(x, y, beam):
        f = (y - 712) / (1300 - 712)            # 0 at the mouth, 1 at the desk
        t = 0.62 - 0.42 * max(0, min(1, f))
    # the pool on the desk
    e = ((x-870)/470)**2 + ((y-1300)/110)**2
    if e < 1: t = max(t, 0.55 * (1 - e) ** .8)
    # the mouth of the shade
    a = math.radians(18); dx, dy = x-785, y-712
    rx = dx*math.cos(a) - dy*math.sin(a); ry = dx*math.sin(a) + dy*math.cos(a)
    if (rx/104)**2 + (ry/26)**2 < 1: t = 0.95
    return t
P = 7.0                                  # screen pitch in stage px
ang = math.radians(15)
ink = (255, 214, 120, 255)
n = int(max(W, H) * 1.6 / P)
for i in range(-n, n):
    for j in range(-n, n):
        u, v = i*P, j*P
        x = X0 + W/2 + u*math.cos(ang) - v*math.sin(ang)
        y = Y0 + H/2 + u*math.sin(ang) + v*math.cos(ang)
        if not (X0 <= x < X0+W and Y0 <= y < Y0+H): continue
        t = tone(x, y)
        if t <= 0.03: continue
        r = P * 0.56 * math.sqrt(t) * (0.92 + random.random()*0.16)   # dot area follows tone, slight ink wobble
        cx, cy = (x-X0)*S, (y-Y0)*S
        d.ellipse((cx-r*S, cy-r*S, cx+r*S, cy+r*S), fill=ink)
img = img.filter(ImageFilter.GaussianBlur(0.6))   # ink softens a hair into the paper
# saved as a grayscale stencil; the page paints it warm yellow (#ffd678) through an svg mask
out = 'assets/scenes/desk/stickers/lamp-beam-mask.png'
img.getchannel('A').save(out, optimize=True)
print(out)
