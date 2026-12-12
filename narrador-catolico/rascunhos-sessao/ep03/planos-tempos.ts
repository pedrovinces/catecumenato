import fs from "node:fs";
import { resolverPlanos } from "/home/user/catecumenato/narrador-catolico/src/filme/planos";
const R = "/home/user/catecumenato/narrador-catolico/";
const linha = JSON.parse(fs.readFileSync(R + "out/ep03-linha-do-tempo.json", "utf8"));
const planos = JSON.parse(fs.readFileSync(R + "roteiro/ep03-planos.json", "utf8"));
const clipes: Record<string, number> = {};
for (const f of fs.readdirSync(R + "assets/video/ep03")) if (f.endsWith(".mp4")) clipes[f.replace(".mp4", "")] = 5;
const res = resolverPlanos(planos, linha, clipes);
const ev: [string, string, number][] = [];
for (const c of linha.cenas) for (const [k, v] of Object.entries(c.eventos as Record<string, number[]>)) for (const x of v) ev.push([c.id, k, c.inicio + x]);
for (const p of res) {
  const evs = ev.filter((e) => e[2] >= p.inicio && e[2] < p.fim).map((e) => `${e[1]}@clip${((e[2] - p.inicio + p.trecho) / 30).toFixed(2)}`);
  console.log(p.chave.padEnd(20), (p.inicio / 30).toFixed(2).padStart(6), (p.fim / 30).toFixed(2).padStart(6), ((p.fim - p.inicio) / 30).toFixed(2).padStart(5), p.video ? "clipe" : "img  ", evs.join(" "));
}
