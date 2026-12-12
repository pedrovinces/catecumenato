// Fotografa quadros de um storyboard HTML para conferir sobreposições (selo, balão, rodapé) sem abrir o PDF.
// Uso: node scripts/storyboard_quadros.cjs <html> <pasta-saida> [--cartao] <índice> [índice...]
//   sem --cartao: o quadro da imagem (.plano .quadro), 1000 px de largura, escala 2
//   com --cartao: o cartão inteiro do plano (.plano) na largura do PDF de celular (412 px)
// Os índices contam os planos na ordem do HTML, começando em 0 (no Credo Ep. 01: 0 = plano 01, 7 = 08a, 17 = 14...).
const path = require('node:path');
const fs = require('node:fs');
const { chromium } = require('playwright');

const args = process.argv.slice(2);
const cartao = args.includes('--cartao');
const [html, saida, ...resto] = args.filter((a) => a !== '--cartao');
const indices = resto.map(Number).filter((n) => Number.isInteger(n) && n >= 0);
if (!html || !saida || indices.length === 0) {
  console.error('uso: node scripts/storyboard_quadros.cjs <html> <pasta-saida> [--cartao] <índice> [índice...]');
  process.exit(2);
}
fs.mkdirSync(saida, { recursive: true });

(async () => {
  const navegador = await chromium.launch();
  const pagina = await navegador.newPage(
    cartao
      ? { viewport: { width: 412, height: 915 }, deviceScaleFactor: 1 }
      : { viewport: { width: 1000, height: 1400 }, deviceScaleFactor: 2 },
  );
  await pagina.goto('file://' + path.resolve(html), { waitUntil: 'networkidle' });
  await pagina.evaluate(() => document.fonts.ready);
  const elementos = await pagina.$$(cartao ? '.plano' : '.plano .quadro');
  for (const i of indices) {
    if (!elementos[i]) {
      console.error(`índice ${i} não existe (há ${elementos.length})`);
      continue;
    }
    const arquivo = path.join(saida, `${cartao ? 'cartao' : 'q'}${String(i).padStart(2, '0')}.png`);
    await elementos[i].screenshot({ path: arquivo });
    console.log(arquivo);
  }
  await navegador.close();
})();
