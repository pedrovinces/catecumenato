// Compara as falas dos planos com o texto dos roteiros (sem rubricas, pausas e pontuação).
const { chromium } = require('playwright');
const fs = require('fs');
(async () => {
  const [,, src, md3, md4] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage();
  const erros = [];
  p.on('pageerror', (e) => erros.push(e.message));
  await p.goto('file://' + src, { waitUntil: 'networkidle' });
  const falas = await p.evaluate(() => Object.fromEntries(Object.entries(PARTES).map(([n, pt]) => [n, pt.planos.map((x) => x.fala).join(' ')])));
  const norm = (s) => s.replace(/<em>.*?<\/em>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/\[pausa( longa)?\]/g, ' ').replace(/\([^)]*\)/g, ' ')
    .toLowerCase().replace(/[“”"…:;,.!?]/g, ' ').split(/\s+/).filter(Boolean);
  const roteiro = (f) => {
    const t = fs.readFileSync(f, 'utf8').match(/```\n([\s\S]*?)\n```/)[1].split('\n').slice(3)
      .filter((l) => l.trim() && !/^\[[^\]]+\]$/.test(l.trim()) && !l.startsWith('(tom:')).join(' ');
    return t;
  };
  for (const [n, f] of [['3', md3], ['4', md4]]) {
    const a = norm(falas[n]).filter((w) => w !== 'vinheta' && w !== 'amém');
    const r = norm(roteiro(f));
    let i = 0;
    while (i < Math.min(a.length, r.length) && a[i] === r[i]) i++;
    console.log(`parte ${n}: planos ${a.length} palavras, roteiro ${r.length}`, i === a.length && i === r.length ? 'IGUAIS' : `DIFERE na palavra ${i}: planos "${a.slice(i, i + 6).join(' ')}" x roteiro "${r.slice(i, i + 6).join(' ')}"`);
  }
  console.log('erros:', erros);
  await b.close();
})();
