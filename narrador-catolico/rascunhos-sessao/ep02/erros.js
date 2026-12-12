const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage();
  p.on('pageerror', e => console.log('ERRO:', e.message));
  p.on('console', m => { if (m.type()==='error') console.log('console:', m.text().slice(0,200)); });
  await p.goto('file://' + process.argv[2], { waitUntil: 'load' });
  console.log('planos:', await p.locator('article.plano').count());
  await b.close();
})();
