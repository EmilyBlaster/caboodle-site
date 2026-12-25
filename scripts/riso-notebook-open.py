# the desk notebook, picked up: same drawing, inks and paper as scripts/riso-objects.py, printed large enough to read
# wide = the open spread (laptops); tall = one page (phones)
import math, random
from PIL import Image, ImageDraw, ImageChops
src = open('scripts/riso-objects.py').read(); exec(src[:src.index('lit = lambda')])      # the Plate printer and the inks
S = 4; CELL = 5.4

def rule(p, x0, y0, x1, y1):   # thinner and paler than the desk print, so the handwriting reads first
    ImageDraw.Draw(p.inks['blue']).line(p.P([(x0, y0), (x1, y1)]), fill=185, width=int(1.8 * S))
def graph(p, scrap, lean):
    m = p.mask(scrap); p.paper = ImageChops.lighter(p.paper, m); g = Image.new('L', (p.cw, p.ch), 0); d = ImageDraw.Draw(g)
    for k in range(-10, 60):
        y = k * 25; d.line(p.P([(0, y), (p.W, y - p.W * .018)]), fill=130, width=int(1.5 * S))
        x = k * 27; d.line(p.P([(x, p.H), (x + lean, 0)]), fill=130, width=int(1.5 * S))
    p.inks['blue'] = ImageChops.lighter(p.inks['blue'], ImageChops.multiply(g, m)); p.stroke(scrap + [scrap[0]], 2)
def pencil(p, x, y, L, a, w=25):
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); q = lambda u, v: (x + u * c - v * s, y + u * s + v * c)
    k = dict(cell=CELL)
    p.shape([q(0, 0), q(L, 0), q(L, w), q(0, w)], 'lime', .95, flat=.7, **k)
    p.shape([q(L, 0), q(L + 52, w / 2), q(L, w)], 'mag', .28, flat=.3, **k)
    p.shape([q(L + 36, w * .35), q(L + 52, w / 2), q(L + 36, w * .65)], 'blue', 1, cell=3, flat=.95)
    p.shape([q(-26, 0), q(0, 0), q(0, w), q(-26, w)], 'mag', .9, flat=.7, **k)
def flag(p, x, y): p.shape([(x, y), (x + 7, y - 58), (x + 62, y - 54), (x + 55, y + 4)], 'mag', .9, flat=.6, cell=CELL)
def save(p, path):
    def layer(m, col, o=(0, 0)):
        l = Image.new('RGBA', m.size, col + (0,)); l.putalpha(m); out = Image.new('RGBA', m.size, (0, 0, 0, 0)); out.paste(l, (o[0] * S, o[1] * S), l); return out
    out = Image.new('RGBA', (p.cw, p.ch), (0, 0, 0, 0)); out.paste(Image.new('RGBA', out.size, PAPER + (255,)), (0, 0), p.paper)
    for ink, col, o in (('blue', BLUE, (0, 0)), ('lime', LIME, (-2, 3)), ('mag', MAG, (4, 3))): out = Image.alpha_composite(out, layer(p.inks[ink], col, o))
    # the paper specks that show through the ink on the desk print, at twice the size of a pixel
    random.seed(3); n = Image.effect_noise((p.W, p.H), 70).point(lambda v: 70 if v > 215 else 0).resize(out.size, Image.BICUBIC)
    sp = Image.new('RGBA', out.size, PAPER + (255,)); sp.putalpha(ImageChops.multiply(n, p.paper)); out = Image.alpha_composite(out, sp)
    # the ink outline goes on last and solid, as it does in the room
    ink = Image.new('RGBA', out.size, INK + (0,)); ink.putalpha(p.line); out = Image.alpha_composite(out, ink)
    out.resize((p.W * 2, p.H * 2), Image.LANCZOS).save(path, lossless=True, method=6); print(path, p.W, p.H)

D = 'assets/scenes/desk/stickers/'
w = Plate(0, 0, 1000, 640)
scrap = [(24, 96), (400, 76), (640, 84), (964, 58), (980, 214), (968, 372), (990, 598), (600, 606), (300, 616), (30, 628), (50, 462), (26, 280)]
graph(w, scrap, 40)
w.shape([(78, 92), (918, 78), (940, 572), (62, 580)], 'blue', .9, flat=.6, cell=CELL)
w.shape([(92, 92), (498, 72), (506, 532), (78, 550)]); w.shape([(498, 72), (908, 90), (926, 546), (506, 532)])
for k in range(11): y = 148 + k * 32; rule(w, 118, y + 14, 462, y); k < 10 and rule(w, 540, y, 890, y + 14)   # room for the pencil under the links
flag(w, 800, 86); pencil(w, 610, 500, 200, -5, 22)
w.shadow([(x + 10, y + 14) for x, y in scrap], .36)
save(w, D + 'notebook-open.webp')

t = Plate(0, -26, 366, 566)      # short enough to fit above an iPhone's own toolbar
scrap = [(6, 40), (200, 32), (354, 42), (350, 220), (358, 390), (350, 548), (180, 542), (8, 552), (13, 350), (5, 180)]
graph(t, scrap, 14)
t.shape([(18, 46), (342, 42), (346, 534), (16, 538)], 'blue', .9, flat=.6, cell=CELL)
t.shape([(28, 46), (332, 43), (335, 514), (26, 518)])
for y in [160, 216] + [244 + 28 * k for k in range(9)]: rule(t, 46, y + 2, 316, y - 1)     # the two at the top sit under the two lines of the hello
flag(t, 262, 45); pencil(t, 124, 492, 130, -4, 16)
t.shadow([(x + 7, y + 10) for x, y in scrap], .36)
save(t, D + 'notebook-open-tall.webp')

# graphite grain: laid over the handwriting so it catches on the paper like a pencil
random.seed(5); g = Image.new('LA', (256, 256)); g.putdata([(0, 255 if random.random() > .3 else random.randint(120, 215)) for _ in range(256 * 256)]); g.save(D + 'pencil-grain.webp', lossless=True)
