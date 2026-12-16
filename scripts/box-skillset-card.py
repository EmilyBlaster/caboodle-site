# add one index card, pulled up out of the middle of the stack, to the card-box line drawing
import numpy as np
from PIL import Image, ImageDraw
from PIL import ImageFilter
SRC = '/Users/emilygreen/Desktop/Caboodle Design/caboodle-site/assets/scenes/desk/props/'
ink = Image.open(SRC + 'box-ink.png').convert('LA'); fill = Image.open(SRC + 'box-fill.png').convert('LA')
W, H = ink.size; PAD = 40                          # room above the box for the raised card
def grow(im):
    out = Image.new('LA', (W, H + PAD), (0, 0)); out.paste(im, (0, PAD)); return out
ink, fill = grow(ink), grow(fill)
A = np.array(ink)[:, :, 1] > 110                   # ink lines
F = np.array(fill)[:, :, 1] > 110                  # the box's whole silhouette
base = Image.fromarray(np.where(F & ~A, 255, 0).astype('uint8'))
def face(x, y):                                    # one white face the lines enclose, by flood fill
    im = base.copy()
    if im.getpixel((x, y + PAD)) != 255: return None
    ImageDraw.floodfill(im, (x, y + PAD), 128); return np.array(im) == 128
seeds = {'card6': (200, 150), 'card6tab': (268, 70), 'card5': (135, 125), 'card5tab': (145, 95), 'front': (83, 220), 'right': (268, 240)}
front = np.zeros_like(F)
for k, (x, y) in seeds.items():
    m = face(x, y); print(k, None if m is None else int(m.sum()))
    if m is not None: front |= m
frontd = np.array(Image.fromarray(np.where(front, 255, 0).astype('uint8')).filter(ImageFilter.MaxFilter(11))) > 0   # the faces in front, plus the lines that bound them
np.save('front.npy', frontd)
# the new card, in the plane of its neighbours: top edge rising right, sides leaning a little
R = 58                                            # how far it's pulled up
tl = np.array([99, 111 - R + PAD]); top = np.array([177, -70]); side = np.array([18, 95])
poly = [tuple(tl), tuple(tl + top), tuple(tl + top + side * 2.2), tuple(tl + side * 2.2)]
cardF = Image.new('L', ink.size, 0); ImageDraw.Draw(cardF).polygon(poly, fill=255)
SS = 4; LW = float(__import__('os').environ.get('LW', '4.4'))          # drawn 4x and scaled down, so the line is as smooth as the original
big = Image.new('L', (ink.size[0] * SS, ink.size[1] * SS), 0); dk = ImageDraw.Draw(big)
P = [(x * SS, y * SS) for x, y in poly]
for a, b in zip(P, P[1:] + P[:1]): dk.line([a, b], fill=255, width=int(LW * SS))
for p in P: r = LW * SS / 2; dk.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=255)
cardK = big.resize(ink.size, Image.LANCZOS)
cF = np.array(cardF) > 0; cKa = (np.array(cardK).astype(float) * 237 / 255).astype('uint8'); cK = cKa > 0   # the original ink tops out at 237
visible = cF & ~frontd                            # what of the card shows
newA = (A & ~(cF & ~frontd)) | (cK & ~frontd)    # its outline replaces whatever is behind it, except where the front hides it
newF = F | cF
iA = np.array(ink); iA[:, :, 0] = 0; iA[:, :, 1] = np.where(newA, 255, 0)
# keep the original anti-aliasing wherever we didn't touch
orig = np.array(ink)[:, :, 1]; touched = cF & ~frontd
iA[:, :, 1] = np.where(touched, np.where(newA, 255, 0), orig)
iA[:, :, 1] = np.where(cF & ~frontd, np.where(cK, cKa, 0), iA[:, :, 1])
iA[:, :, 1] = np.where(~cF & cK & ~frontd, np.maximum(iA[:, :, 1], cKa), iA[:, :, 1])
# a few hairs of the lines behind the card poke out where they met the tabs in front: rub them out
front0 = front
near = np.array(Image.fromarray(np.where(front0, 255, 0).astype('uint8')).filter(ImageFilter.MaxFilter(7))) > 0
for x0, y0, x1, y1 in [(114, 126, 123, 134), (157, 108, 168, 116), (259, 86, 268, 95), (109, 168, 120, 206)]:
    box = np.zeros_like(F); box[y0:y1, x0:x1] = True
    iA[:, :, 1] = np.where(box & cF & ~near & ~(cK & ~frontd), 0, iA[:, :, 1])
fA = np.array(fill); fA[:, :, 1] = np.where(newF, 255, fA[:, :, 1])
Image.fromarray(iA, 'LA').save('box-ink.png'); Image.fromarray(fA, 'LA').save('box-fill.png')
# preview: paper fill, ink over it
pv = Image.new('RGB', ink.size, (246, 243, 236)); paper = Image.new('RGB', ink.size, (251, 250, 244)); pv.paste(paper, (0, 0), Image.fromarray(fA[:, :, 1]))
pv.paste(Image.new('RGB', ink.size, (40, 40, 40)), (0, 0), Image.fromarray(iA[:, :, 1])); pv.resize((W * 2, (H + PAD) * 2)).save('preview.png')
print('card poly', poly)
