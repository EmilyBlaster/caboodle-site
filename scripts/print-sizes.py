# Room-size copies of the case covers that hang on the cork (studio-lines.html).
# Chrome softens a picture it has to shrink 3x or more, and the room shows the 1,400px covers
# at 200-600px, so each print gets a 480px and a 960px copy, shrunk carefully (Lanczos).
# The room's srcset picks the copy that fits the screen; the full cover loads for look-closer.
from PIL import Image
import os
SRC = 'assets/work-covers/gallery'; OUT = 'assets/scenes/desk/prints'
for n in ['airbnb-3', 'affirm-library', 'tmobile', 'gitlab', 'intuit-2', 'trust20', 'apple']:
    im = Image.open(f'{SRC}/{n}.webp').convert('RGB')
    for w in (480, 960):
        if w >= im.width: continue
        im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(f'{OUT}/{n}-{w}.webp', 'WEBP', quality=90, method=6)
        print(n, w, os.path.getsize(f'{OUT}/{n}-{w}.webp') // 1000, 'KB')
