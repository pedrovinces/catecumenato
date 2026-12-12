const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  await p.goto('file:///home/user/catecumenato/narrador-catolico/docs/ep03-04-storyboard.html', { waitUntil: 'networkidle' });
  const r = await p.evaluate(() => PARTES[3].planos.map((x) => ({ n: x.n, tipo: x.tipo, ini: +x.ini.toFixed(2), fim: +x.fim.toFixed(2), d: +(x.fim - x.ini).toFixed(2), fala: x.fala.replace(/<[^>]+>/g, '').slice(0, 50) })));
  console.log(JSON.stringify(r));
  await b.close();
})();
