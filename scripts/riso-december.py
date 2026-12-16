# December in the desk room: a string of riso paper stars taped across the top of the board, and cocoa in the mug.
# reuses the Plate printer from riso-objects.py (same inks, same misregistration, outline saved apart for night tinting)
import math, random
src = open('scripts/riso-objects.py').read(); exec(src[:src.index('lit = lambda')])
random.seed(12)

def star(cx, cy, r, rot):
    return [(cx + (r if i % 2 == 0 else r * .45) * math.sin(math.radians(rot + i * 36)), cy - (r if i % 2 == 0 else r * .45) * math.cos(math.radians(rot + i * 36))) for i in range(10)]

# ---------- the garland ----------
g = Plate(1000, 30, 2600, 210)
A, B, C = (1036, 64), (1800, 168), (2564, 64)          # taped at both ends, a gentle sag in the middle
def q(t): return ((1 - t) ** 2 * A[0] + 2 * (1 - t) * t * B[0] + t * t * C[0], (1 - t) ** 2 * A[1] + 2 * (1 - t) * t * B[1] + t * t * C[1])
g.stroke([q(i / 80) for i in range(81)], 2.2)
inks = ['mag', 'lime', 'blue', None, 'mag', 'blue', 'lime', None, 'mag']
for k, ink in enumerate(inks):
    t = .08 + k * .105; x, y = q(t); drop = 18 + random.uniform(-4, 6); r = 27 + random.uniform(-3, 4)
    g.stroke([(x, y), (x, y + drop)], 1.6)                   # the thread each star hangs from
    g.shape(star(x, y + drop + r * .95, r, random.uniform(-14, 14)), ink, .8 if ink else None, ang=22 + k * 7, cell=3.6, flat=.55)
for (x, y), a in ((A, -20), (C, 22)):                     # a strip of masking tape at each end
    w, h = 58, 18; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
    g.shape([(x + dx * ca - dy * sa, y + dx * sa + dy * ca) for dx, dy in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))], None, None)
g.save('assets/scenes/desk/stickers/dec-garland.png')

# ---------- cocoa in the mug: a brown made the riso way, magenta printed over lime, and two marshmallows ----------
c = Plate(2120, 1182, 2272, 1232)
CX, CY, RX, RY = 2194.8, 1205.6, 58, 6.4
surface = [(CX + RX * math.cos(2 * math.pi * i / 48), CY + RY * math.sin(2 * math.pi * i / 48)) for i in range(48)]
m = c.mask(surface); c.paper = ImageChops.lighter(c.paper, m)
for mx, my, s in ((2176, 1201, 9), (2204, 1206, 8)):
    cube = [(mx - s, my), (mx - s * .2, my - s * .55), (mx + s, my - s * .3), (mx + s * .2, my + s * .3)]
    c.shape(cube, None, None)
c.save('assets/scenes/desk/stickers/dec-cocoa.png')

# the cocoa's brown: real overprint, magenta multiplied over lime (the printer above stacks inks, so mix this one by hand)
out = Image.open('assets/scenes/desk/stickers/dec-cocoa.png').convert('RGBA'); W2, H2 = out.size
sm = Image.new('L', (W2, H2), 0); ImageDraw.Draw(sm).ellipse([CX - RX - c.x0 + 1, CY - RY - c.y0 + 1, CX + RX - c.x0 - 1, CY + RY - c.y0 - 1], fill=255)
for mx, my, s_ in ((2176, 1201, 9), (2204, 1206, 8)):    # keep the marshmallows paper-white
    ImageDraw.Draw(sm).polygon([(x - c.x0, y - c.y0) for x, y in [(mx - s_, my), (mx - s_ * .2, my - s_ * .55), (mx + s_, my - s_ * .3), (mx + s_ * .2, my + s_ * .3)]], fill=0)
def dots(col, ang, cell, v):
    big = Image.new('L', (W2 * 4, H2 * 4), 0); d = ImageDraw.Draw(big); a = math.radians(ang); ca, sa = math.cos(a), math.sin(a); R = W2 * 4
    cc = cell * 4; r = cc * .62 * math.sqrt(v)
    for i in range(-int(R / cc), int(R / cc)):
        for j in range(-int(R / cc), int(R / cc)):
            x = W2 * 2 + (i * ca - j * sa) * cc; y = H2 * 2 + (i * sa + j * ca) * cc
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    m_ = big.resize((W2, H2), Image.LANCZOS)
    return Image.composite(Image.new('RGB', (W2, H2), col), Image.new('RGB', (W2, H2), (255, 255, 255)), ImageChops.lighter(m_, Image.new('L', (W2, H2), int(255 * .45))))
mix = ImageChops.multiply(ImageChops.multiply(Image.new('RGB', (W2, H2), PAPER), dots(LIME, 45, 2.6, .9)), dots(MAG, 18, 2.6, .7))
mix = ImageChops.multiply(mix, dots(BLUE, 70, 2.6, .25))
rgb = Image.composite(mix, out.convert('RGB'), sm); rgb.putalpha(out.split()[3]); rgb.save('assets/scenes/desk/stickers/dec-cocoa.png'); print('cocoa mixed')

# ---------- Valentine's week: one paper heart, cut a little uneven, printed magenta with a lime misregistration edge ----------
h = Plate(2000, 300, 2140, 430)
def heart(cx, cy, s, wob):
    pts = []
    for i in range(72):
        t = 2 * math.pi * i / 72
        x = 16 * math.sin(t) ** 3; y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        r = 1 + wob * math.sin(i * 1.7)
        pts.append((cx + x * s * r, cy + y * s * r))
    return pts
h.shape(heart(2070, 362, 3.6, .012), 'mag', lambda u, v: .65 + .3 * v, ang=22, cell=3.4, flat=.55)
h.save('assets/scenes/desk/stickers/val-heart.png')
