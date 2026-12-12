// Uso: node scripts/storyboard_pdf.cjs <storyboard.html> <saída-celular.pdf> <saída-A4.pdf>
// PDF de celular: páginas de 412 x 915, um plano por página, nenhum cartão partido (regra do CLAUDE.md).
// PDF A4: a versão de impressão do próprio HTML (@media print), em escala 0,74.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [,, src, celular, a4] = process.argv;
  const url = 'file://' + path.resolve(src);
  const b = await chromium.launch();

  const p = await b.newPage({ viewport: { width: 412, height: 915 } });
  await p.goto(url, { waitUntil: 'networkidle', timeout: 90000 });
  await p.evaluate(() => document.fonts.ready);
  await p.emulateMedia({ media: 'screen' });
  await p.addStyleTag({ content: `
    @page { size: 412px 915px; margin: 14px 0; background: #14111C; }
    html, body { background: #14111C; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
    body { padding-top: 4px; padding-bottom: 4px; }
    .plano, .pessoa, .tempo, .parte-cab, .roteiro p, .roteiro h4, .notas li { break-inside: avoid; }
    .olho, .bloco-titulo, .roteiro h4, .roteiro h3, .parte-cab { break-after: avoid; }
    .quebra, #narracao, #notas, #producao { break-before: page; }
    .planos { display: block; }
    .planos > .plano { margin-top: 0; }
    .bloco-titulo { break-before: page; break-after: avoid; }
    .plano:not(.bloco-titulo + .plano) { break-before: page; }
    .planos > :first-child { break-before: auto; }
    .indice { display: none; }
  ` });
  await p.pdf({ path: celular, width: '412px', height: '915px', printBackground: true, margin: { top: '0', right: '0', bottom: '0', left: '0' } });
  await p.close();

  const q = await b.newPage({ viewport: { width: 1000, height: 1400 } });
  await q.goto(url, { waitUntil: 'networkidle', timeout: 90000 });
  await q.evaluate(() => document.fonts.ready);
  await q.emulateMedia({ media: 'print' });
  await q.pdf({ path: a4, format: 'A4', printBackground: true, preferCSSPageSize: true, scale: 0.74 });
  await b.close();
})();
