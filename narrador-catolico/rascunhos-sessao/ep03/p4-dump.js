const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file:///home/user/catecumenato/narrador-catolico/docs/ep03-04-storyboard.html', { waitUntil: 'networkidle' });
  const r = await p.evaluate(() => PARTES[4].planos.map((x) => ({ n: x.n, id: x.id, b: x.b, tipo: x.tipo, nova: x.nova, ini: +x.ini.toFixed(2), fim: +x.fim.toFixed(2), fala: x.fala.replace(/<[^>]+>/g, ''), img: x.img, anim: x.anim, tela: x.tela, som: x.som, foto: x.foto })));
  require('fs').writeFileSync(process.argv[2], JSON.stringify(r, null, 1));
  await b.close();
})();
