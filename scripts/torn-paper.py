# torn paper scraps for the header: ragged fibrous edges on every side, a whiter rim where the paper split, fine grain.
# usage: python3 -I scripts/torn-paper.py
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
def scrap(W, H, seed, colour, ruled=(), out=''):
    random.seed(seed); m = 16
    def edge(p0, p1, amp):
        (xa, ya), (xb, yb) = p0, p1; n = max(2, int(math.hypot(xb - xa, yb - ya) / 5)); nx, ny = -(yb - ya), xb - xa; L = math.hypot(nx, ny); nx, ny = nx / L, ny / L
        pts, off = [], 0
        for i in range(n):
            off = max(-amp, min(amp, off + random.uniform(-amp * .55, amp * .55)))   # a wandering tear, not even teeth
            pts.append((xa + (xb - xa) * i / n + nx * off, ya + (yb - ya) * i / n + ny * off))
        return pts
    a = 5
    pts = edge((m, m + 3), (W - m, m), a) + edge((W - m, m), (W - m - 2, H - m), a * .8) + edge((W - m - 2, H - m), (m + 2, H - m - 2), a) + edge((m + 2, H - m - 2), (m, m + 3), a * .8)
    mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).polygon(pts, fill=255)
    # torn fibres: the mask's edge gets a fuzzy halo of short hairs
    hair = Image.new('L', (W, H), 0); hd = ImageDraw.Draw(hair)
    for (x, y) in pts[::2]:
        for _ in range(2):
            ang = random.uniform(0, 2 * math.pi); r = random.uniform(1.5, 4.5)
            hd.line([(x, y), (x + math.cos(ang) * r, y + math.sin(ang) * r)], fill=170, width=1)
    mask = ImageChops.lighter(mask, hair).filter(ImageFilter.GaussianBlur(.6))
    page = Image.new('RGB', (W, H), colour); d = ImageDraw.Draw(page)
    for f in ruled: d.line([(0, int(H * f)), (W, int(H * f))], fill=(170, 196, 222), width=2)   # words sit on the lower rule
    g = Image.effect_noise((W, H), 18).filter(ImageFilter.GaussianBlur(.7)).point(lambda v: 232 + v // 11)
    page = ImageChops.multiply(page, Image.merge('RGB', [g] * 3))
    # the white core that shows along a tear
    rim = ImageChops.subtract(mask, mask.filter(ImageFilter.MinFilter(7))).filter(ImageFilter.GaussianBlur(.8))
    page = Image.composite(Image.new('RGB', (W, H), (253, 251, 245)), page, rim)
    page.putalpha(mask); page.save(out); print(out, page.size)
scrap(540, 156, 3, (246, 244, 236), ruled=(.2, .8), out='assets/scenes/desk/stickers/paper-name.png')
scrap(1060, 136, 11, (246, 244, 236), ruled=(.2, .8), out='assets/scenes/desk/stickers/paper-menu.png')
scrap(1080, 330, 21, (246, 244, 236), ruled=(.6,), out='assets/scenes/desk/stickers/paper-phone.png')   # a phone's one sheet: name and job above the rule, menu below
