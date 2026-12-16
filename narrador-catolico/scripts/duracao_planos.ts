// Duração de cada plano (segundos) sobre a linha do tempo atual: base para pedir os clipes com a medida certa.
// Uso: npx tsx scripts/duracao_planos.ts <cod>
import fs from "node:fs";
import { resolverPlanos } from "../src/filme/planos";
const cod = process.argv[2];
const linha = JSON.parse(fs.readFileSync(`out/${cod}-linha-do-tempo.json`, "utf-8"));
const bruto = JSON.parse(fs.readFileSync(`roteiro/${cod}-planos.json`, "utf-8"));
for (const p of resolverPlanos(bruto, linha, {})) console.log(`${p.chave.padEnd(26)} ${(p.inicio / linha.fps).toFixed(2).padStart(7)} ${((p.fim - p.inicio) / linha.fps).toFixed(2).padStart(6)}`);
