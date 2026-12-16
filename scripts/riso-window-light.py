# riso daylight: the window's two panes of light falling across the desk, printed as a warm yellow halftone stencil
# run from the repo root: python3 scripts/riso-window-light.py
from PIL import Image, ImageDraw, ImageFilter
import math, random
random.seed(11)
S = 2; X0, Y0, W, H = 0, 1190, 900, 300               # the stage box this stencil covers: the desk in front of the window
def inside(px, py, poly):
    c = False
    for i in range(len(poly)):
        x1, y1 = poly[i]; x2, y2 = poly[i - 1]
        if (y1 > py) != (y2 > py) and px < (x2 - x1) * (py - y1) / (y2 - y1) + x1: c = not c
    return c
# two panes, the mullion between them, foreshortened on the desk: narrow at the back edge, wider toward you
panes = [[(p[0] - X0, p[1] - Y0) for p in q] for q in ([(44, 1226), (262, 1226), (392, 1446), (130, 1446)], [(300, 1226), (500, 1226), (660, 1446), (430, 1446)])]
def tone(x, y):
    for p in panes:
        if inside(x, y, p):
            f = (y - 36) / (H - 36)                     # stronger at the back, by the window
            return 0.58 - 0.26 * f
    return 0
img = Image.new('L', (W * S, H * S), 0); d = ImageDraw.Draw(img)
P = 7.0; ang = math.radians(15); n = int(max(W, H) * 1.6 / P)
for i in range(-n, n):
    for j in range(-n, n):
        u, v = i * P, j * P
        x = W / 2 + u * math.cos(ang) - v * math.sin(ang); y = H / 2 + u * math.sin(ang) + v * math.cos(ang)
        if not (0 <= x < W and 0 <= y < H): continue
        t = tone(x, y)
        if t <= 0: continue
        r = P * 0.56 * math.sqrt(t) * (0.92 + random.random() * 0.16)
        d.ellipse(((x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S), fill=255)
img = img.filter(ImageFilter.GaussianBlur(0.6))
img.save('assets/scenes/desk/stickers/window-light-mask.png', optimize=True)
print('ok')
