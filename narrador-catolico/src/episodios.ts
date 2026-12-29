// Cada episódio = roteiro JSON + tempos das palavras + planos do filme. Para um episódio novo, acrescente os imports.
import roteiro01 from "../roteiro/ep01-cores-liturgicas.json";
import tempos01 from "../roteiro/ep01-timestamps.json";
import planos01 from "../roteiro/ep01-planos.json";
import roteiro02 from "../roteiro/ep02-papa-nunca-erra.json";
import tempos02 from "../roteiro/ep02-timestamps.json";
import planos02 from "../roteiro/ep02-planos.json";
import cor02 from "../roteiro/ep02-cor.json";
import roteiro03 from "../roteiro/ep03-a-culpa-e-da-serpente.json";
import tempos03 from "../roteiro/ep03-timestamps.json";
import planos03 from "../roteiro/ep03-planos.json";
import cor03 from "../roteiro/ep03-cor.json"; // scripts/igualar_cor.py (opção "acabamento")
import roteiro04 from "../roteiro/ep04-como-se-confessar.json";
import tempos04 from "../roteiro/ep04-timestamps.json";
import planos04 from "../roteiro/ep04-planos.json";
import cor04 from "../roteiro/ep04-cor.json";
import roteiro05 from "../roteiro/ep05-o-motivo-de-tudo-isso.json";
import tempos05 from "../roteiro/ep05-timestamps.json";
import planos05 from "../roteiro/ep05-planos.json";
import roteiro06 from "../roteiro/ep06-os-7-erros-na-missa.json";
import tempos06 from "../roteiro/ep06-timestamps.json";
import planos06 from "../roteiro/ep06-planos.json";
import roteiroCredo01 from "../roteiro/credo01-creio-em-deus-pai.json";
import temposCredo01 from "../roteiro/credo01-timestamps.json";
import planosCredo01 from "../roteiro/credo01-planos.json";
import roteiro07 from "../roteiro/ep07-o-esboco-a-lapis.json";
import tempos07 from "../roteiro/ep07-timestamps.json";
import planos07 from "../roteiro/ep07-planos.json";
import roteiro08 from "../roteiro/ep08-o-pao-que-veio-antes.json";
import tempos08 from "../roteiro/ep08-timestamps.json";
import planos08 from "../roteiro/ep08-planos.json";
import roteiro09 from "../roteiro/ep09-sete-momentos-parte-1.json";
import tempos09 from "../roteiro/ep09-timestamps.json";
import planos09 from "../roteiro/ep09-planos.json";
import roteiro10 from "../roteiro/ep10-sete-momentos-parte-2.json";
import tempos10 from "../roteiro/ep10-timestamps.json";
import planos10 from "../roteiro/ep10-planos.json";

export const EPISODIOS: Record<string, { roteiro: unknown; tempos: unknown; planos?: unknown; cor?: unknown }> = {
  ep01: { roteiro: roteiro01, tempos: tempos01, planos: planos01 },
  ep02: { roteiro: roteiro02, tempos: tempos02, planos: planos02, cor: cor02 },
  ep03: { roteiro: roteiro03, tempos: tempos03, planos: planos03, cor: cor03 },
  ep04: { roteiro: roteiro04, tempos: tempos04, planos: planos04, cor: cor04 },
  ep05: { roteiro: roteiro05, tempos: tempos05, planos: planos05 },
  ep06: { roteiro: roteiro06, tempos: tempos06, planos: planos06 },
  credo01: { roteiro: roteiroCredo01, tempos: temposCredo01, planos: planosCredo01 },
  ep07: { roteiro: roteiro07, tempos: tempos07, planos: planos07 },
  ep08: { roteiro: roteiro08, tempos: tempos08, planos: planos08 },
  ep09: { roteiro: roteiro09, tempos: tempos09, planos: planos09 },
  ep10: { roteiro: roteiro10, tempos: tempos10, planos: planos10 },
};
