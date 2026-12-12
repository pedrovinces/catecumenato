const { chromium } = require('playwright');
(async () => {
  const [,, src, out] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1060, height: 1400 } });
  await p.goto('file://' + src, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  console.log(await p.evaluate(() => [...document.querySelectorAll('#chips .chip')].map((c) => c.textContent.trim()).join(' | ')));
  console.log(await p.evaluate(() => document.getElementById('numeros').innerText.replace(/\n+/g, ' / ')));
  console.log(await p.evaluate(() => document.querySelector('.ato-cartao h3').textContent));
  console.log(await p.evaluate(() => [...document.querySelectorAll('#planos-4 .plano')].slice(20, 23).map((c) => c.querySelector('.ficha').innerText.split('\n')[1]).join(' || ')));
  await p.evaluate(() => document.querySelector('#p4-absol').scrollIntoView());
  await p.screenshot({ path: `${out}/absol1.png` });
  await p.evaluate(() => window.scrollBy(0, 1300));
  await p.screenshot({ path: `${out}/absol2.png` });
  await b.close();
})();
