// Fotos de alguns cartões do storyboard na largura de celular, para conferir legendas, balões e carimbos.
// Uso: node tela.js <html> <prefixo> <números dos planos separados por vírgula>
const { chromium } = require('playwright');
(async () => {
  const src = process.argv[2];
  const prefixo = process.argv[3];
  const nums = (process.argv[4] || '1').split(',').map(Number);
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 1 });
  await p.goto('file://' + src, { waitUntil: 'networkidle', timeout: 60000 });
  await p.evaluate(() => document.fonts.ready);
  const quadros = await p.$$('.plano .quadro');
  for (const n of nums) {
    await quadros[n - 1].screenshot({ path: prefixo + '-q' + n + '.png' });
  }
  await b.close();
})();
