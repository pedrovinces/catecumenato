// Grafismos do Ep. 05, postura na missa ("Os 7 erros na missa", código ep06): o contador de jogo "ERROS: n/7"
// (sobe com um pulo em cada "Um", "Dois"... da narração), o "+ BÔNUS" do abraço da paz, o "7/7 CORRIGIDOS" do fecho
// e os balões do Padre ("Ide em paz..."), do "CALMA" e do "AMÉM". Coordenadas em px do quadro 1080 x 1920.
import React from "react";
import { interpolate } from "remotion";
import { LEGENDA, SERIFA } from "../lib/fontes";
import { pop } from "../lib/anim";
import { useCena } from "../components/motor/contexto";
import { Balao, saindo } from "./GraficosEp03";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
// Faixa do topo (pedido do autor, 06/12: nada em cima de personagem): contador à direita, carimbos das fontes à
// esquerda, logo abaixo da área coberta pela interface das redes (AREA.topo = 288).
const TOPO = 296;
const BASE: Record<string, number> = { abertura: 0, erro1: 0, erro2: 1, erro3: 2, erro4: 3, erro5: 4, erro6: 5, erro7: 6 };

const Placa: React.FC<{ texto: string; verde?: boolean; salto: number }> = ({ texto, verde = false, salto }) => (
  <div style={{ position: "absolute", top: TOPO, right: 124, transform: `scale(${salto})`, transformOrigin: "right center" }}>
    <div
      style={{
        fontFamily: LEGENDA,
        fontWeight: 900,
        fontSize: 40,
        letterSpacing: "0.04em",
        color: "#FFFFFF",
        background: verde ? "#1E7A3E" : "#B3261E",
        border: "4px solid #FFFFFF",
        borderRadius: 14,
        padding: "8px 20px",
        boxShadow: "0 10px 24px rgba(0,0,0,0.45)",
        whiteSpace: "nowrap",
      }}
    >
      {texto}
    </div>
  </div>
);

/** Contador "ERROS: n/7" no canto, em todas as cenas menos "o que não é detalhe". */
const Contador: React.FC = () => {
  const { f, ev, cena } = useCena();
  if (cena.id in BASE) {
    const e = ev("conta");
    const n = BASE[cena.id] + (e !== undefined && f >= e ? 1 : 0);
    const salto = e !== undefined && f >= e ? interpolate(f - e, [0, 4, 9], [1, 1.35, 1], clamp) : 1;
    return <Placa texto={`ERROS: ${n}/7`} salto={salto} />;
  }
  if (cena.id === "bonus") {
    const e = ev("bonus") ?? 0;
    return <Placa texto="ERROS: 7/7 + BÔNUS" salto={interpolate(f - e, [0, 4, 9], [1, 1.3, 1], clamp)} />;
  }
  if (cena.id === "fecho") {
    const e = ev("corrigidos");
    const congela = ev("congela");
    if (e === undefined || f < e || (congela !== undefined && f >= congela)) return null;
    return <Placa texto="7/7 CORRIGIDOS" verde salto={pop(f, e, 8)} />;
  }
  return null;
};


/** Carimbos das fontes (Catecismo, Cânon, IGMR, Mt), no alto à esquerda; no "o que não é detalhe" (sem contador), à direita. */
const CARIMBOS: { cena: string; palavra: string; ate?: string; texto: string; esquerda?: boolean }[] = [
  { cena: "erro2", palavra: "O Catecismo pede", texto: "CATECISMO 1387" },
  { cena: "erro3", palavra: "Quem vai comungar", ate: "Uma hora", texto: "CÂN. 919" },
  { cena: "erro4", palavra: "joelho direito", ate: "Diante do altar", texto: "IGMR 274" },
  { cena: "erro4", palavra: "uma inclinação", ate: "E antes", texto: "IGMR 275" },
  { cena: "erro5", palavra: "porque o Sagrado", texto: "IGMR 45" },
  { cena: "erro6", palavra: "mas de toda palavra", ate: "A notificação", texto: "MT 4,4" },
  { cena: "bonus", palavra: "quando o padre convida", ate: "E quando", texto: "IGMR 154" },
  { cena: "bonus", palavra: "um cumprimento simples", texto: "IGMR 82" },
  { cena: "detalhe", palavra: "Jesus inteiro", ate: "De joelhos", texto: "CATECISMO 1374", esquerda: true },
  { cena: "detalhe", palavra: "quem está em pecado", ate: "Na fila", texto: "CATECISMO 1385" },
  { cena: "detalhe", palavra: "Uma reverência", ate: "De volta", texto: "IGMR 160 · 161" },
];

const Carimbos: React.FC = () => {
  const { f, pal, cena } = useCena();
  return (
    <>
      {CARIMBOS.filter((c) => c.cena === cena.id).map((c) => {
        const ini = pal(c.palavra);
        const fim = c.ate ? pal(c.ate) - 3 : cena.duracao;
        if (f < ini || f >= fim) return null;
        const d = f - ini;
        const escala = interpolate(d, [0, 3, 6], [1.8, 0.95, 1], clamp);
        const dir = cena.id === "detalhe" && !c.esquerda;
        return (
          <div key={c.texto} style={{ position: "absolute", top: TOPO + 2, [dir ? "right" : "left"]: dir ? 124 : 56, transform: `rotate(-4deg) scale(${escala})`, transformOrigin: dir ? "right center" : "left center", opacity: saindo(f, fim) }}>
            <div style={{ fontFamily: SERIFA, fontWeight: 700, fontSize: 38, letterSpacing: "0.08em", color: "#F2C14E", backgroundColor: "rgba(18,13,10,0.8)", border: "4px double #EBCB86", padding: "8px 22px 6px", boxShadow: "0 10px 24px rgba(0,0,0,0.45)", whiteSpace: "nowrap" }}>{c.texto}</div>
          </div>
        );
      })}
    </>
  );
};

/** Balão que entra num evento e sai alguns quadros antes de uma palavra (ou no fim da cena). */
const BalaoEv: React.FC<{ cenaId: string; evento: string; ate?: string; texto: string; cx: number; y: number; alvo: [number, number]; tam?: number }> = ({
  cenaId,
  evento,
  ate,
  texto,
  cx,
  y,
  alvo,
  tam = 42,
}) => {
  const { f, ev, pal, cena } = useCena();
  if (cena.id !== cenaId) return null;
  const e = ev(evento);
  if (e === undefined) return null;
  const fim = ate ? pal(ate) - 3 : cena.duracao;
  if (f < e || f >= fim) return null;
  return <Balao texto={texto} cx={cx} y={y} alvo={alvo} d={f - e} op={saindo(f, fim)} tam={tam} />;
};

export const GraficosEp06: React.FC = () => (
  <>
    <Contador />
    <Carimbos />
    <BalaoEv cenaId="erro7" evento="balao" ate="A gente deixa" texto={"IDE EM PAZ,\nE O SENHOR\nVOS ACOMPANHE!"} cx={290} y={400} alvo={[455, 470]} tam={36} />
    <BalaoEv cenaId="bonus" evento="calma" ate="A saudação" texto="CALMA!" cx={760} y={420} alvo={[460, 600]} tam={56} />
    <BalaoEv cenaId="detalhe" evento="amem" ate="De volta ao banco" texto="AMÉM" cx={270} y={330} alvo={[300, 470]} tam={50} />
  </>
);
