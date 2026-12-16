// print the paper grain once: the same noise the room drew live, made seamless (stitchTiles) so it repeats without a seam
import { chromium } from '/Users/emilygreen/Desktop/Caboodle Design/caboodle-site/node_modules/playwright/index.mjs';
const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 256, height: 256 }, deviceScaleFactor: 1 });
await p.setContent(`<html><body style="margin:0;background:transparent"><svg width="256" height="256"><filter id="g" x="0" y="0" width="256" height="256" filterUnits="userSpaceOnUse"><feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4" stitchTiles="stitch"/><feColorMatrix values="0 0 0 0 .3  0 0 0 0 .26  0 0 0 0 .2  0 0 0 .55 0"/></filter><rect width="256" height="256" filter="url(#g)"/></svg></body></html>`);
await p.screenshot({ path: '/Users/emilygreen/Desktop/Caboodle Design/caboodle-site/assets/scenes/desk/paper-grain.png', omitBackground: true }); await b.close();
