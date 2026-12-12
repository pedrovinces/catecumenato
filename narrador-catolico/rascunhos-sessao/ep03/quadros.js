const { chromium } = require('playwright');
(async () => {
  const [,, src, out] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1060, height: 1400 }, deviceScaleFactor: 2 });
  await p.goto('file://' + src, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const qs = await p.$$('.quadro');
  const pick = [1, 2, 6, 9, 10, 14, 34, 35, 44, 46];
  for (const i of pick) await qs[i].screenshot({ path: `${out}/q${String(i).padStart(2, '0')}.png` });
  await b.close();
})();
