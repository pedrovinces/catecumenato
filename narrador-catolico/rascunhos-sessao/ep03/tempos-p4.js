const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage();
  const erros = [];
  p.on('console', (m) => { if (m.type() === 'error') erros.push(m.text()); });
  p.on('pageerror', (e) => erros.push(String(e)));
  await p.goto('file:///home/user/catecumenato/narrador-catolico/docs/ep03-04-storyboard.html', { waitUntil: 'networkidle' });
  const r = await p.evaluate(() => ({ chips: document.getElementById('chips').innerText, p4: PARTES[4].planos.map((x) => `${String(x.n).padStart(2, '0')} ${x.ini.toFixed(2)}-${x.fim.toFixed(2)} ${x.fala.replace(/<[^>]+>/g, '').slice(0, 46)}`) }));
  console.log(r.chips); console.log(r.p4.join('\n')); console.log('erros:', JSON.stringify(erros));
  await b.close();
})();
