// Grafismos do Ep. 04, Natal ("O motivo de tudo isso", código ep05): os balões do tio do pavê e da pergunta do Lucas,
// as placas "A PASSEIO?" e "ACIDENTE DE PERCURSO?" riscadas com X vermelho, os dois passos da missão, o fundo
// escurecido de "a Paixão é a razão de ser da Encarnação", o carimbo da heresia de Ário, o *SNIF* da Priscila,
// o quadro "1 PESSOA · 2 NATUREZAS" e o balão vazio do tio sem piada.
// Coordenadas em px do quadro 1080 x 1920, medidas nas imagens de partida; nada essencial acima de AREA.topo.
import React from "react";
import { AbsoluteFill, interpolate } from "remotion";
import { LEGENDA, SERIFA } from "../lib/fontes";
import { pop } from "../lib/anim";
import { useCena } from "../components/motor/contexto";
import { Balao, CarimboVermelho, saindo, Veus } from "./GraficosEp03";

const CREME = "#F6EBD3";
const OURO = "#EBCB86";
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

/** Balão que entra num evento e sai alguns quadros antes de uma palavra (ou no fim da cena). */
const BalaoEv: React.FC<{
  evento: string;
  ate?: string;
  texto: string;
  cx: number;
  y: number;
  alvo: [number, number];
  tam?: number;
  /** Acompanha a boca quando a cabeça se move: [quadros desde a entrada, y do balão, alvo x, alvo y], interpolados. */
  trilha?: [number, number, number, number][];
}> = ({ evento, ate, texto, cx, y, alvo, tam = 40, trilha }) => {
  const { f, ev, pal, cena } = useCena();
  const e = ev(evento);
  if (e === undefined) return null;
  const fim = ate ? pal(ate) - 3 : cena.duracao;
  if (f < e || f >= fim) return null;
  const d = f - e;
  const ds = trilha?.map((t) => t[0]);
  const por = (i: number) => (trilha && ds ? interpolate(d, ds, trilha.map((t) => t[i]), clamp) : undefined);
  const yy = por(1) ?? y;
  const al: [number, number] = trilha ? [por(2)!, por(3)!] : alvo;
  return <Balao texto={texto} cx={cx} y={yy} alvo={al} d={d} op={saindo(f, fim)} tam={tam} />;
};

/** Placa de madeira com a pergunta, riscada por um X vermelho que se desenha. */
const PlacaX: React.FC<{ evento: string; xis: string; ate: string; texto: string; cx: number; y: number; tam?: number }> = ({
  evento,
  xis,
  ate,
  texto,
  cx,
  y,
  tam = 52,
}) => {
  const { f, ev, pal } = useCena();
  const e = ev(evento);
  const fim = pal(ate) - 3;
  if (e === undefined || f < e || f >= fim) return null;
  const x = ev(xis) ?? Infinity;
  const t1 = interpolate(f - x, [0, 5], [0, 1], clamp);
  const t2 = interpolate(f - x, [4, 9], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", left: 0, width: 1080, top: y, display: "flex", justifyContent: "center", opacity: saindo(f, fim) }}>
      <div
        style={{
          position: "relative",
          left: cx - 540,
          transform: `scale(${pop(f, e, 8)}) rotate(-2deg)`,
          padding: "14px 34px",
          background: "linear-gradient(180deg, #E9C987, #B98B3E)",
          border: "5px solid #6B4A1C",
          borderRadius: 10,
          boxShadow: "0 14px 30px rgba(0,0,0,0.55)",
        }}
      >
        <div style={{ fontFamily: SERIFA, fontWeight: 700, fontSize: tam, letterSpacing: "0.05em", color: "#2A1B08", whiteSpace: "nowrap" }}>{texto}</div>
        <svg width="100%" height="100%" viewBox="0 0 100 100" preserveAspectRatio="none" style={{ position: "absolute", inset: 0, overflow: "visible" }}>
          <line x1={-4} y1={-12} x2={-4 + 108 * t1} y2={-12 + 124 * t1} stroke="#D0312D" strokeWidth={12} strokeLinecap="round" vectorEffect="non-scaling-stroke" />
          <line x1={104} y1={-12} x2={104 - 108 * t2} y2={-12 + 124 * t2} stroke="#D0312D" strokeWidth={12} strokeLinecap="round" vectorEffect="non-scaling-stroke" />
        </svg>
      </div>
    </div>
  );
};

/** Rótulo dourado de um passo ("1 · PREGAR O REINO"). */
const Passo: React.FC<{ evento: string; ate: string; numero: string; texto: string; y: number }> = ({ evento, ate, numero, texto, y }) => {
  const { f, ev, pal } = useCena();
  const e = ev(evento);
  const fim = pal(ate) - 3;
  if (e === undefined || f < e || f >= fim) return null;
  return (
    <div style={{ position: "absolute", left: 0, width: 1080, top: y, display: "flex", justifyContent: "center", opacity: saindo(f, fim) }}>
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 18,
          transform: `scale(${pop(f, e, 8)})`,
          padding: "10px 30px 10px 12px",
          backgroundColor: "rgba(18,13,10,0.86)",
          border: `3px solid ${OURO}`,
          borderRadius: 60,
          boxShadow: "0 12px 28px rgba(0,0,0,0.5)",
        }}
      >
        <div style={{ width: 64, height: 64, borderRadius: 32, backgroundColor: OURO, color: "#2A1B08", fontFamily: SERIFA, fontWeight: 700, fontSize: 42, display: "flex", alignItems: "center", justifyContent: "center" }}>
          {numero}
        </div>
        <div style={{ fontFamily: LEGENDA, fontWeight: 900, fontSize: 44, letterSpacing: "0.06em", color: CREME, whiteSpace: "nowrap" }}>{texto}</div>
      </div>
    </div>
  );
};

/** Fundo escurecido (sem desfoque) sob o título da Encarnação, do evento até o fim da cena. */
const Escuro: React.FC<{ evento: string }> = ({ evento }) => {
  const { f, ev, cena } = useCena();
  const e = ev(evento);
  if (e === undefined || f < e) return null;
  const op = Math.min(interpolate(f, [e, e + 10], [0, 1], clamp), interpolate(f, [cena.duracao - 6, cena.duracao], [1, 0], clamp));
  return <AbsoluteFill style={{ backgroundColor: "rgba(10,7,5,0.5)", opacity: op }} />;
};

/** Quadro "1 PESSOA · 2 NATUREZAS / DIVINA E HUMANA". */
const Naturezas: React.FC = () => {
  const { f, ev, pal } = useCena();
  const e = ev("naturezas");
  const fim = pal("A Igreja chama") - 3;
  if (e === undefined || f < e || f >= fim) return null;
  const d2 = f - e - 10;
  return (
    <div style={{ position: "absolute", left: 0, width: 1080, top: 900, display: "flex", justifyContent: "center", opacity: saindo(f, fim) }}>
      <div
        style={{
          transform: `scale(${pop(f, e, 9)})`,
          padding: "18px 40px 16px",
          backgroundColor: "rgba(18,13,10,0.88)",
          border: `4px solid ${OURO}`,
          borderRadius: 22,
          boxShadow: "0 16px 34px rgba(0,0,0,0.55)",
          textAlign: "center",
        }}
      >
        <div style={{ fontFamily: SERIFA, fontWeight: 700, fontSize: 64, color: CREME, whiteSpace: "nowrap", letterSpacing: "0.03em" }}>
          1 PESSOA · <span style={{ color: OURO }}>2 NATUREZAS</span>
        </div>
        <div style={{ fontFamily: LEGENDA, fontWeight: 900, fontSize: 36, letterSpacing: "0.14em", color: CREME, marginTop: 6, opacity: interpolate(d2, [0, 6], [0, 1], clamp) }}>
          DIVINA E HUMANA
        </div>
      </div>
    </div>
  );
};

/** Carimbo da heresia, por cima do slide, até "gerado". */
const Heresia: React.FC = () => {
  const { f, ev, pal } = useCena();
  const e = ev("heresia");
  const fim = pal("gerado") - 3;
  if (e === undefined || f < e || f >= fim) return null;
  return (
    <div style={{ position: "absolute", left: 0, width: 1080, top: 470, display: "flex", justifyContent: "center", opacity: saindo(f, fim) }}>
      <CarimboVermelho texto="HERESIA DE ÁRIO" d={f - e} tam={76} giro={-9} />
    </div>
  );
};

export const GraficosEp05: React.FC = () => {
  const { cena } = useCena();
  return (
    <>
      <Veus />
      {cena.id === "abertura" && (
        <>
          <BalaoEv evento="piada" ate="quando o Lucas" texto={"É PAVÊ OU\nPACOMÊ?"} cx={760} y={300} alvo={[420, 560]} />
          <BalaoEv evento="pergunta" ate="Silêncio na mesa" texto={"SE JESUS É DEUS,\nPRA QUE VIRAR BEBÊ?"} cx={712} y={300} alvo={[300, 690]} tam={34} />
        </>
      )}
      {cena.id === "passeio" && (
        <>
          <PlacaX evento="passeio" xis="xis1" ate="Não foi visita" texto="A PASSEIO?" cx={790} y={440} />
          <BalaoEv evento="eunhein" ate="Veio com" texto="EU, HEIN?" cx={800} y={700} alvo={[600, 470]} />
          <Passo evento="missao1" ate="e nos salvar" numero="1" texto="PREGAR O REINO" y={1060} />
          <Passo evento="missao2" ate="E a cruz" numero="2" texto="SALVAR PELA PAIXÃO" y={1060} />
          <PlacaX evento="acidente" xis="xis2" ate="Ele mesmo disse" texto="ACIDENTE DE PERCURSO?" cx={540} y={1060} tam={44} />
          <Escuro evento="escuro" />
        </>
      )}
      {cena.id === "credo" && (
        <>
          <Heresia />
          <BalaoEv evento="snif" texto="*SNIF*" cx={860} y={860} alvo={[840, 1110]} tam={36} />
        </>
      )}
      {cena.id === "bebe" && (
        <>
          <Naturezas />
          <BalaoEv evento="hipo" ate="Deus se fez homem" texto="HIPO... O QUÊ?" cx={700} y={820} alvo={[580, 600]} tam={36} />
        </>
      )}
      {cena.id === "fecho" && (
        <>
          <BalaoEv evento="sempiada" ate="Durou até" texto="…" cx={330} y={300} alvo={[300, 760]} tam={60} />
          {/* ao lado da boca, com o rabicho horizontal; antes saía do nariz (autor, 07/12). A cabeça desce ~150 px entre
              os quadros 12 e 20 do balão (canto da boca medido no vídeo final: ~595,548 até ~625,695), e o balão desce junto */}
          <BalaoEv
            evento="volta"
            ate="Moral"
            texto={"É PAVÊ OU\nPACOMÊ?"}
            cx={845}
            y={600}
            alvo={[560, 700]}
            tam={32}
            trilha={[
              [0, 458, 595, 548],
              [12, 455, 600, 545],
              [14, 495, 610, 585],
              [16, 540, 630, 630],
              [20, 605, 625, 695],
              [60, 600, 630, 690],
            ]}
          />
        </>
      )}
    </>
  );
};
