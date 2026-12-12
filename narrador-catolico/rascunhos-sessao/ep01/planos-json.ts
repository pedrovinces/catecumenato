// Resolve os planos e a linha do tempo do ep01 exatamente como o filme e grava em JSON.
import { writeFileSync } from "fs";
import { EPISODIOS } from "/home/user/catecumenato/narrador-catolico/src/episodios";
import { resolverLinha } from "/home/user/catecumenato/narrador-catolico/src/lib/linha-do-tempo";
import { resolverPlanos } from "/home/user/catecumenato/narrador-catolico/src/filme/planos";
import clipes from "/home/user/catecumenato/narrador-catolico/src/clipes-disponiveis.json";

const ep = EPISODIOS.ep01;
const linha: any = resolverLinha(ep.roteiro, ep.tempos);
const planos: any[] = resolverPlanos(ep.planos, linha, (clipes as any).ep01);
const saida = {
  duracao: linha.duracao,
  planos: planos.map((p) => ({ chave: p.chave, id: p.id, cena: p.cena, inicio: p.inicio, fim: p.fim, video: !!p.video })),
  cenas: linha.cenas.map((c: any) => ({
    id: c.id, inicio: c.inicio, fim: c.fim, selo: c.selo, congelas: c.congelas, textos: c.textos,
    palavras: c.palavras.map((w: any) => ({ texto: w.texto, inicio: w.inicio, fim: w.fim })),
  })),
  sfx: linha.sfx,
};
writeFileSync(process.argv[2], JSON.stringify(saida, null, 1));
console.log(planos.length, "planos;", linha.cenas.length, "cenas; duração", linha.duracao);
