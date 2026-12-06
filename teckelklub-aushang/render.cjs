// node render.cjs  ->  aushang.pdf (A4, Vektortext) + aushang.png (300 dpi)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 3.125 });
  await p.goto('file://' + path.resolve(__dirname, 'aushang.html'));
  await p.evaluate(() => document.fonts.ready.then(() => 1));
  await p.waitForTimeout(300);
  await p.pdf({ path: path.resolve(__dirname, 'aushang.pdf'), format: 'A4', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 } });
  await p.screenshot({ path: path.resolve(__dirname, 'aushang.png'), fullPage: false });
  await b.close();
})();
