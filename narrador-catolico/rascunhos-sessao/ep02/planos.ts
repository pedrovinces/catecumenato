import { EPISODIOS } from "/home/user/catecumenato/narrador-catolico/src/episodios";
import { resolverLinha } from "/home/user/catecumenato/narrador-catolico/src/lib/linha-do-tempo";
import { resolverPlanos } from "/home/user/catecumenato/narrador-catolico/src/filme/planos";
import clipes from "/home/user/catecumenato/narrador-catolico/src/clipes-disponiveis.json";
const ep = EPISODIOS.ep02;
const linha = resolverLinha(ep.roteiro, ep.tempos);
const planos = resolverPlanos(ep.planos, linha, (clipes as any).ep02);
for (const p of planos) {
  const dur = (p.fim - p.inicio) / 30;
  const v = p.video ? p.video.duracao - p.trecho / 30 : null;
  const nota = v === null ? "imagem" : v >= dur ? "ok" : v / dur >= 0.68 ? `desacelera ${(v / dur * 100).toFixed(0)}%` : `SEGURA último quadro ${(dur - v).toFixed(2)} s`;
  console.log(`${p.chave.padEnd(22)} ${(p.inicio / 30).toFixed(2).padStart(6)} → ${(p.fim / 30).toFixed(2).padStart(6)}  ${dur.toFixed(2)} s  clipe ${v === null ? "-" : v.toFixed(2)}  ${nota}`);
}
console.log("congelamentos:", linha.cenas.flatMap((c) => c.congelas.map((j) => `${c.id} ${((c.inicio + j.inicio) / 30).toFixed(2)}-${((c.inicio + j.fim) / 30).toFixed(2)}`)).join(", "));
