// PDF em formato de tela de celular: mesma aparência da página aberta no telefone,
// em páginas verticais 390 x 844, sem cortar cartão no meio.
const { chromium } = require('playwright');
(async () => {
  const [,, src, out, larg = '390', alt = '844'] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: +larg, height: +alt } });
  await p.goto('file://' + src, { waitUntil: 'networkidle', timeout: 60000 });
  await p.evaluate(() => document.fonts.ready);
  await p.emulateMedia({ media: 'screen' });
  await p.addStyleTag({ content: `
    @page { size: ${larg}px ${alt}px; margin: 16px 0; background: #14111C; }
    html, body { background: #14111C; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
    body { padding-top: 4px; padding-bottom: 4px; }
    .plano, .pessoa, .numeros div, .ato-cartao, .tempo, .parte-cab, .roteiro p, .roteiro h4 { break-inside: avoid; }
    .olho, .bloco-titulo, .roteiro h4, .roteiro h3, .parte-cab { break-after: avoid; }
    .quebra, #narracao { break-before: page; }
    .plano { break-before: auto; }
    .indice { display: none; }
    /* filtros viram bitmap no PDF: sem eles o arquivo fica leve */
    .quadro .pers, .quadro .pers.noite, .quadro .pers.anjo { filter: none; }
  ` });
  await p.pdf({ path: out, width: `${larg}px`, height: `${alt}px`, printBackground: true, margin: { top: '0', right: '0', bottom: '0', left: '0' } });
  await b.close();
})();
