const { chromium } = require('playwright');
(async () => {
  const [,, src, out] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1060, height: 1400 } });
  const erros = [];
  p.on('pageerror', e => erros.push(e.message));
  p.on('console', m => { if (m.type() === 'error') erros.push(m.text()); });
  await p.goto('file://' + src, { waitUntil: 'networkidle', timeout: 60000 });
  await p.evaluate(() => document.fonts.ready);
  console.log('erros:', erros);
  console.log(await p.evaluate(() => [...document.querySelectorAll('.chip')].slice(0,4).map(c => c.textContent.trim()).join(' | ')));
  console.log(await p.evaluate(() => document.getElementById('numeros').innerText.replace(/\n+/g,' / ')));
  const alvos = ['#elenco', '#p3-abertura', '#p3-serpente', '#p3-heranca', '#p3-fecho', '#p4-abertura', '#p4-exame', '#p4-arrep', '#p4-hora', '#p4-ato', '#p4-absol', '#narracao'];
  let i = 0;
  for (const a of alvos) {
    await p.evaluate((s) => document.querySelector(s).scrollIntoView(), a);
    await p.screenshot({ path: `${out}/v${String(i++).padStart(2,'0')}.png` });
  }
  const larg = await p.evaluate(() => document.documentElement.scrollWidth);
  await p.setViewportSize({ width: 390, height: 844 });
  const larg2 = await p.evaluate(() => document.documentElement.scrollWidth);
  await p.evaluate(() => document.querySelector('#p3-abertura').scrollIntoView());
  await p.screenshot({ path: `${out}/celular.png` });
  console.log('largura', larg, 'celular', larg2);
  await b.close();
})();
