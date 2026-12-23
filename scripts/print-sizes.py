# Room-size copies of the case covers that hang on the cork (studio-lines.html).
# Chrome softens a picture it has to shrink a lot, and an ordinary (non-Retina) monitor shows the
# 1,400px covers at 130-330px wide. So each print gets a ladder of copies in small steps, shrunk
# carefully (Lanczos), and the small ones get a light sharpen so screenshots and faces stay crisp.
# The room's srcset picks the copy that fits the screen; the full cover loads for look-closer.
from PIL import Image, ImageFilter
import os
SRC = 'assets/work-covers/gallery'; OUT = 'assets/scenes/desk/prints'
STEPS = (140, 170, 200, 240, 280, 330, 400, 480, 600, 960)   # keep in step with PRINT_STEPS in studio-lines.html
for n in ['airbnb-3', 'affirm-library', 'tmobile', 'gitlab', 'intuit-2', 'trust20', 'apple']:
    im = Image.open(f'{SRC}/{n}.webp').convert('RGB')
    for w in STEPS:
        if w >= im.width: continue
        small = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
        if w <= 400: small = small.filter(ImageFilter.UnsharpMask(radius=.6, percent=70, threshold=2))
        small.save(f'{OUT}/{n}-{w}.webp', 'WEBP', quality=92 if w <= 400 else 90, method=6, use_sharp_yuv=True)
        print(n, w, round(os.path.getsize(f'{OUT}/{n}-{w}.webp') / 1000), 'KB')
