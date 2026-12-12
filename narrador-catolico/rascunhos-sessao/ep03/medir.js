const { chromium } = require('playwright');
(async () => {
  const [,, src, larg = '390'] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +larg, height: 844 } });
  await p.goto('file://' + src, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const r = await p.evaluate(() => {
    const hs = [...document.querySelectorAll('.plano')].map((e) => Math.round(e.getBoundingClientRect().height));
    const ps = [...document.querySelectorAll('.pessoa')].map((e) => Math.round(e.getBoundingClientRect().height));
    const bt = Math.round(document.querySelector('.bloco-titulo').getBoundingClientRect().height);
    return { max: Math.max(...hs), min: Math.min(...hs), media: Math.round(hs.reduce((a, c) => a + c, 0) / hs.length), maiores: hs.map((h, i) => [i, h]).sort((a, c) => c[1] - a[1]).slice(0, 6), pessoa: Math.max(...ps), bt };
  });
  console.log(JSON.stringify(r));
  await b.close();
})();
