// npx tsx scripts/quadros_planos.ts <cod> [fração=0.6]: imprime "cod:quadro:nome" de cada plano (para quadros-graficos.ts)
import fs from "node:fs";
import { resolverPlanos } from "../src/filme/planos";
const cod = process.argv[2];
const fr = Number(process.argv[3] ?? "0.6");
const linha = JSON.parse(fs.readFileSync(`out/${cod}-linha-do-tempo.json`, "utf8"));
const clipes = JSON.parse(fs.readFileSync("src/clipes-disponiveis.json", "utf8"))[cod] ?? {};
const planos = resolverPlanos(JSON.parse(fs.readFileSync(`roteiro/${cod}-planos.json`, "utf8")), linha, clipes);
console.log(planos.map((p, k) => `${cod}:${Math.round(p.inicio + (p.fim - p.inicio) * fr)}:${cod}-${String(k).padStart(2, "0")}-${p.chave}`).join(" "));
