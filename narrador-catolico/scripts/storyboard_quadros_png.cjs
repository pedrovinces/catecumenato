// Uso: node scripts/storyboard_quadros_png.cjs <storyboard.html> <pasta>   fotografa cada quadro (miniatura) para conferência
const { chromium } = require("playwright");
const path = require("path");
(async () => {
  const [, , src, pasta] = process.argv;
  const b = await chromium.launch();
  const g = await b.newPage({ viewport: { width: 412, height: 915 }, deviceScaleFactor: 1.25 });
  await g.goto("file://" + path.resolve(src));
  await g.waitForTimeout(1500);
  const q = g.locator(".plano .quadro");
  const n = await q.count();
  for (let i = 0; i < n; i++) await q.nth(i).screenshot({ path: `${pasta}/q${String(i).padStart(2, "0")}.png` });
  console.log(n);
  await b.close();
})();
