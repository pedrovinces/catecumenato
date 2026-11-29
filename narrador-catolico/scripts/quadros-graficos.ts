// npx tsx scripts/quadros-graficos.ts <pasta> [--props '{"x":1}'] [--escala 0.5] <cod:quadro:nome> ...
// Renderiza muitos quadros de episódios com um único empacotamento (revisão de design dos gráficos, comparações).
import fs from "node:fs";
import path from "node:path";
import { renderStill, selectComposition } from "@remotion/renderer";
import { prepararBundle } from "./quadros-chave";
import { CHROMIUM } from "./config-render";

const args = process.argv.slice(2);
const pasta = path.resolve(args.shift() ?? "out/quadros-graficos");
const opc = (nome: string) => {
  const i = args.indexOf(nome);
  if (i < 0) return undefined;
  const v = args[i + 1];
  args.splice(i, 2);
  return v;
};
const extras = JSON.parse(opc("--props") ?? "{}") as Record<string, unknown>;
const escala = Number(opc("--escala") ?? "0.5");

const principal = async () => {
  fs.mkdirSync(pasta, { recursive: true });
  const serveUrl = await prepararBundle();
  const comps = new Map<string, Awaited<ReturnType<typeof selectComposition>>>();
  for (const item of args) {
    const [cod, q, nome] = item.split(":");
    const inputProps = { codigo: cod, ...extras };
    if (!comps.has(cod)) comps.set(cod, await selectComposition({ serveUrl, id: cod, inputProps, browserExecutable: CHROMIUM }));
    const saida = path.join(pasta, `${nome ?? `${cod}-${q}`}.png`);
    await renderStill({ composition: comps.get(cod)!, serveUrl, output: saida, frame: Number(q), inputProps, browserExecutable: CHROMIUM, imageFormat: "png", scale: escala });
    console.log(`  ${path.basename(saida)}  (${cod}, quadro ${q})`);
  }
};

principal().catch((e) => {
  console.error(e);
  process.exit(1);
});
