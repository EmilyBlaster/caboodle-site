# riso-print objects for the desk room, drawn in the room's own angle (stage px), printed in two inks a little off the line
import math, random
from PIL import Image, ImageDraw, ImageChops, ImageFilter
S = 3
INK = (40, 40, 40); MAG = (236, 0, 140); BLUE = (3, 89, 155); LIME = (150, 230, 80); PAPER = (246, 243, 236)

class Plate:
    def __init__(s, x0, y0, x1, y1):
        s.x0, s.y0, s.W, s.H = x0, y0, x1 - x0, y1 - y0
        s.cw, s.ch = s.W * S, s.H * S
        s.paper = Image.new('L', (s.cw, s.ch), 0)                # where there is an object at all
        s.inks = {c: Image.new('L', (s.cw, s.ch), 0) for c in ('mag', 'blue', 'lime')}
        s.line = Image.new('L', (s.cw, s.ch), 0)
    def P(s, pts): return [((x - s.x0) * S, (y - s.y0) * S) for x, y in pts]
    def mask(s, pts): m = Image.new('L', (s.cw, s.ch), 0); ImageDraw.Draw(m).polygon(s.P(pts), fill=255); return m
    def shape(s, pts, ink=None, val=None, ang=22, cell=4.2, flat=.45):
        m = s.mask(pts); s.paper = ImageChops.lighter(s.paper, m)
        for c in s.inks: s.inks[c] = ImageChops.subtract(s.inks[c], m)   # nearer shapes cover what is behind
        s.line = ImageChops.subtract(s.line, m)
        if ink: s.inks[ink] = ImageChops.lighter(s.inks[ink], s.halftone(m, val, ang, cell, flat))
        s.stroke(pts + [pts[0]])
        return m
    def halftone(s, m, val, ang, cell, flat):
        bb = m.getbbox()
        if not bb: return m
        out = Image.new('L', (s.cw, s.ch), 0); d = ImageDraw.Draw(out); a = math.radians(ang); ca, sa = math.cos(a), math.sin(a)
        c = cell * S; R = max(s.cw, s.ch); k = -R
        while k < R:
            j = -R
            while j < R:
                x = s.cw / 2 + k * ca - j * sa; y = s.ch / 2 + k * sa + j * ca
                if bb[0] <= x < bb[2] and bb[1] <= y < bb[3] and m.getpixel((int(x), int(y))) > 100:
                    v = val((x - bb[0]) / max(1, bb[2] - bb[0]), (y - bb[1]) / max(1, bb[3] - bb[1])) if callable(val) else val
                    r = c * .7 * math.sqrt(max(0, min(1, v)))
                    if r > .5: d.ellipse([x - r, y - r, x + r, y + r], fill=255)
                j += c
            k += c
        return ImageChops.lighter(out, m.point(lambda p: int(p * flat)))
    def stroke(s, pts, w=4.5):
        d = ImageDraw.Draw(s.line); q = s.P(pts); d.line(q, fill=255, width=int(w * S), joint='curve')
        for x, y in q: r = w * S / 2; d.ellipse([x - r, y - r, x + r, y + r], fill=255)
    def inkline(s, pts, ink, w=2.4):
        d = ImageDraw.Draw(s.inks[ink]); d.line(s.P(pts), fill=255, width=int(w * S))
    def shadow(s, pts, val=.42):
        m = s.mask(pts); m = ImageChops.subtract(m, s.paper)
        s.inks['blue'] = ImageChops.lighter(s.inks['blue'], s.halftone(m, val, 67, 4.2, 0))
    def save(s, path, off=(4, 3)):
        def layer(m, col, o=(0, 0)):
            l = Image.new('RGBA', (s.cw, s.ch), col + (0,)); l.putalpha(m); out = Image.new('RGBA', (s.cw, s.ch), (0, 0, 0, 0)); out.paste(l, o, l); return out
        out = Image.new('RGBA', (s.cw, s.ch), (0, 0, 0, 0)); out.paste(Image.new('RGBA', (s.cw, s.ch), PAPER + (255,)), (0, 0), s.paper)
        out = Image.alpha_composite(out, layer(s.inks['blue'], BLUE))
        out = Image.alpha_composite(out, layer(s.inks['lime'], LIME, (-2 * S, 2 * S)))
        out = Image.alpha_composite(out, layer(s.inks['mag'], MAG, (off[0] * S, off[1] * S)))
        random.seed(3); g = Image.effect_noise((s.cw, s.ch), 70).point(lambda p: 110 if p > 205 else 0)
        sp = Image.new('RGBA', (s.cw, s.ch), PAPER + (255,)); sp.putalpha(ImageChops.multiply(g, s.paper)); out = Image.alpha_composite(out, sp)
        out.putalpha(ImageChops.lighter(out.split()[3], s.paper))
        out.resize((s.W, s.H), Image.LANCZOS).save(path)
        ln = Image.new('LA', (s.cw, s.ch), (0, 0)); ln.putalpha(s.line)
        ln.resize((s.W, s.H), Image.LANCZOS).save(path.replace('.png', '-line.png')); print(path, s.x0, s.y0, s.W, s.H)

lit = lambda lo, hi: (lambda u, v: lo + (hi - lo) * u ** 1.4)    # light from the window, on the left

# ---------- the case files: three books, spines toward you, top covers just visible ----------
b = Plate(2270, 1080, 2680, 1350)
dx, dy = -3, -18   # the tops recede almost straight back: these books sit right under the room's vanishing point
def book(x0, x1, y0, y1, ink, lo, hi, tilt=0):
    t = lambda x, y: (x, y + (x - x0) * tilt)
    top = [t(x0, y0), t(x1, y0), (t(x1, y0)[0] + dx, t(x1, y0)[1] + dy), (t(x0, y0)[0] + dx, t(x0, y0)[1] + dy)]
    b.shape(top, ink, .22, cell=3.6, flat=.2)
    spine = [t(x0, y0), t(x1, y0), t(x1, y1), t(x0, y1)]
    b.shape(spine, ink, lit(lo, hi))
    for f in (.16, .84):                            # the two bands every cloth spine has
        xx = x0 + (x1 - x0) * f; b.stroke([t(xx, y0 + 6), t(xx, y1 - 6)], 2.6)
b.shadow([(2560, 1300), (2668, 1296), (2676, 1322), (2560, 1326)])
book(2296, 2626, 1236, 1312, 'blue', .45, 1)
book(2320, 2592, 1182, 1236, 'mag', .2, .95)
book(2304, 2604, 1132, 1182, 'blue', .2, .8, tilt=-.02)
b.save('assets/scenes/desk/stickers/books-riso.png')

# ---------- about me: an open notebook lying on a torn scrap of graph paper, a pencil across it, a sticky flag ----------
n = Plate(1340, 1230, 1780, 1460)
scrap = [(1372, 1312), (1520, 1300), (1600, 1304), (1736, 1290), (1744, 1340), (1740, 1384), (1752, 1430), (1600, 1436), (1480, 1440), (1380, 1444), (1386, 1400), (1374, 1356)]
m = n.mask(scrap); n.paper = ImageChops.lighter(n.paper, m)
grid = Image.new('L', (n.cw, n.ch), 0); gd = ImageDraw.Draw(grid)
for k in range(-40, 60):                              # the grid, in the desk's perspective: rows across, columns leaning back
    y = 1290 + k * 11; gd.line(n.P([(1340, y), (1780, y - 8)]), fill=170, width=S)
    x = 1340 + k * 13; gd.line(n.P([(x, 1460), (x + 24, 1230)]), fill=170, width=S)
n.inks['blue'] = ImageChops.lighter(n.inks['blue'], ImageChops.multiply(grid, m))
n.stroke(scrap + [scrap[0]], 1.6)
cover = [(1396, 1300), (1700, 1290), (1716, 1408), (1392, 1414)]
n.shape(cover, 'blue', .9, flat=.6)                   # the blue cover, just showing under the pages
L = [(1404, 1300), (1548, 1292), (1556, 1392), (1398, 1400)]; R = [(1548, 1292), (1700, 1298), (1712, 1398), (1556, 1392)]
n.shape(L); n.shape(R)
for i in range(4):
    y = 1318 + i * 19; n.inkline([(1420, y), (1536, y - 6)], 'blue'); n.inkline([(1568, y - 4), (1688, y)], 'blue')
flag = [(1640, 1296), (1644, 1262), (1676, 1264), (1672, 1298)]
n.shape(flag, 'mag', .9, flat=.6)
pencil = [(1460, 1384), (1660, 1352), (1664, 1366), (1464, 1398)]
n.shape(pencil, 'lime', .95, flat=.7)
n.shape([(1660, 1352), (1690, 1354), (1664, 1366)], 'mag', .28, cell=3.4, flat=.3)              # the sharpened wood, printed so it holds up after dark
n.shape([(1681, 1353.4), (1690, 1354), (1682.2, 1357.6)], 'blue', 1, cell=2.6, flat=.95)         # the graphite point
n.shape([(1446, 1386), (1460, 1384), (1464, 1398), (1450, 1400)], 'mag', .9, cell=3.4, flat=.7)  # an eraser on the other end
n.shadow([(1600, 1412), (1720, 1402), (1724, 1424), (1600, 1430)], .3)
n.save('assets/scenes/desk/stickers/notebook-riso.png')

# ---------- the labs: the funky desk lamp, same drawing, printed: blue arms and base, a lime shade, magenta joints ----------
def bez(p0, p1, p2, p3, n=16):
    return [tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t**2*c + t**3*d for a, b, c, d in zip(p0, p1, p2, p3)) for t in [i / n for i in range(n + 1)]]
def circ(cx, cy, r, n=28): return [(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
def ell(cx, cy, rx, ry, n=40): return [(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]
l = Plate(250, 460, 920, 1320)
l.shadow(ell(560, 1290, 150, 22), .35)
l.shape(ell(470, 1272, 138, 28), 'blue', lit(.35, .9))
l.shape([(458, 1246), (290, 806), (312, 798), (480, 1244)], 'blue', .75, cell=3.4)
l.shape([(300, 784), (656, 586), (664, 610), (310, 812)], 'blue', .75, cell=3.4)
shade = [(676, 566), (748, 500), (790, 516)] + bez((790, 516), (790, 516), (888, 676), (888, 676))[1:] + bez((888, 676), (820, 732), (740, 752), (678, 748))[1:]
l.shape(shade, 'lime', lambda u, v: .55 + .45 * u, flat=.55)
l.stroke(bez((678, 748), (760, 700), (840, 680), (888, 676)), 4.5)
l.shape(circ(752, 500, 22), 'blue', .85, flat=.5)
# hinges, printed on top: a magenta pivot plate with a blue bolt, at the elbow and where the arm meets the shade
for cx, cy, r in ((302, 800, 24), (664, 598, 20)):
    l.shape(circ(cx, cy, r), 'mag', .95, flat=.7)
    l.shape(circ(cx, cy, r * .38), 'blue', 1, flat=.8)
l.save('assets/scenes/desk/stickers/lamp-riso.png')
