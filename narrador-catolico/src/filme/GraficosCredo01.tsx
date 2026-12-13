// Grafismos do Credo · Ep. 01 ("Creio em Deus Pai Todo-Poderoso", código credo01), conforme o storyboard
// (scripts/storyboard_credo01.py): cronômetro da missa que para em 0:19 com o selo RECORDE DA PARÓQUIA, contador da
// série 1/13, ícone de carregando no "O Davi travou", placas com X (ACHO?, chute, PATRÃO?, JUIZ DE PLANTÃO?, raio),
// itens da consciência, carimbo AS 5 VIAS, "?" pendurado com EP. 3, balões, cartão da próxima frase e os carimbos das
// fontes no alto à esquerda. Coordenadas em px do quadro 1080 x 1920.
import React from "react";
import { interpolate } from "remotion";
import { LEGENDA, SERIFA } from "../lib/fontes";
import { pop } from "../lib/anim";
import { useCena } from "../components/motor/contexto";
import { Balao, CarimboVermelho, saindo } from "./GraficosEp03";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const TOPO = 296; // logo abaixo da interface das redes (AREA.topo = 288)
const SELO = 100; // o rótulo do bloco sai em ~3 s: os carimbos do alto entram depois dele

const Placa: React.FC<{ texto: string; cor?: string; salto?: number; top?: number }> = ({ texto, cor = "#B3261E", salto = 1, top = TOPO }) => (
  <div style={{ position: "absolute", top, right: 124, transform: `scale(${salto})`, transformOrigin: "right center" }}>
    <div style={{ fontFamily: LEGENDA, fontWeight: 900, fontSize: 40, letterSpacing: "0.04em", color: "#FFFFFF", background: cor, border: "4px solid #FFFFFF", borderRadius: 14, padding: "8px 20px", boxShadow: "0 10px 24px rgba(0,0,0,0.45)", whiteSpace: "nowrap" }}>
      {texto}
    </div>
  </div>
);

/** X vermelho que carimba (entra grande e assenta). */
const Xis: React.FC<{ d: number; cx: number; cy: number; tam?: number; op?: number }> = ({ d, cx, cy, tam = 150, op = 1 }) => {
  if (d < 0 || op <= 0) return null;
  const e = interpolate(d, [0, 3, 6], [2.0, 0.92, 1], clamp);
  return (
    <div style={{ position: "absolute", left: cx - tam / 2, top: cy - tam / 2, width: tam, height: tam, transform: `scale(${e}) rotate(-6deg)`, opacity: op, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: LEGENDA, fontWeight: 900, fontSize: tam, lineHeight: 1, color: "#E0241B", WebkitTextStroke: "6px #FFFFFF", paintOrder: "stroke fill", textShadow: "0 10px 24px rgba(0,0,0,0.5)" }}>
      ✕
    </div>
  );
};

/** Placa vermelha com uma pergunta e o X por cima. */
const PlacaX: React.FC<{ texto: string; d: number; cx: number; y: number; op: number; tam?: number }> = ({ texto, d, cx, y, op, tam = 56 }) => {
  if (d < 0 || op <= 0) return null;
  return (
    <>
      <div style={{ position: "absolute", left: cx, top: y, transform: "translateX(-50%)", opacity: op }}>
        <CarimboVermelho texto={texto} d={d} tam={tam} giro={-4} />
      </div>
      <Xis d={d - 6} cx={cx} cy={y + tam * 0.75} tam={tam * 2.4} op={op} />
    </>
  );
};

/** Gancho: cronômetro da missa correndo até 0:19 em "Sem respirar", com RECORDE DA PARÓQUIA; no congelamento, 1/13. */
const Gancho: React.FC = () => {
  const { f, ev, cena } = useCena();
  if (cena.id !== "gancho") return null;
  const rec = ev("recorde") ?? 60;
  const cong = ev("congela") ?? cena.duracao;
  if (f < cong) {
    const s = Math.min(19, Math.floor(interpolate(f, [0, rec], [0, 19], clamp)));
    const parou = f >= rec;
    const salto = parou ? interpolate(f - rec, [0, 4, 9], [1, 1.3, 1], clamp) : 1;
    return (
      <>
        <Placa texto={`⏱ 0:${String(s).padStart(2, "0")}`} cor={parou ? "#1E7A3E" : "rgba(18,13,10,0.85)"} salto={salto} top={TOPO + 90} />
        {parou && (
          <div style={{ position: "absolute", top: TOPO + 190, right: 110 }}>
            <CarimboVermelho texto="RECORDE DA PARÓQUIA" d={f - rec - 3} tam={40} giro={-5} />
          </div>
        )}
      </>
    );
  }
  return <Placa texto="1/13" cor="#7A5A12" salto={pop(f, cong + 4, 8)} />;
};

/** Ícone de carregando girando ao lado da cabeça do Davi (ele travou como um computador). */
const Carregando: React.FC = () => {
  const { f, ev, pal, cena } = useCena();
  if (cena.id !== "abertura") return null;
  const e = ev("travou");
  if (e === undefined) return null;
  const fim = pal("No domingo") - 3;
  if (f < e || f >= fim) return null;
  const op = Math.min(interpolate(f - e, [0, 4], [0, 1], clamp), saindo(f, fim));
  return (
    <div style={{ position: "absolute", left: 700, top: 380, width: 220, display: "flex", flexDirection: "column", alignItems: "center", opacity: op }}>
      <div style={{ width: 120, height: 120, borderRadius: "50%", border: "16px solid rgba(255,255,255,0.35)", borderTopColor: "#FFFFFF", transform: `rotate(${(f - e) * 18}deg)`, boxShadow: "0 8px 20px rgba(0,0,0,0.4)" }} />
      <div style={{ marginTop: 14, fontFamily: LEGENDA, fontWeight: 800, fontSize: 36, color: "#FFFFFF", WebkitTextStroke: "6px #141210", paintOrder: "stroke fill" }}>carregando…</div>
    </div>
  );
};

const BalaoEv: React.FC<{ cenaId: string; evento: string; ate?: string; texto: string; cx: number; y: number; alvo: [number, number]; tam?: number }> = ({ cenaId, evento, ate, texto, cx, y, alvo, tam = 42 }) => {
  const { f, ev, pal, cena } = useCena();
  if (cena.id !== cenaId) return null;
  const e = ev(evento);
  if (e === undefined) return null;
  const fim = ate ? pal(ate) - 3 : cena.duracao;
  if (f < e || f >= fim) return null;
  return <Balao texto={texto} cx={cx} y={y} alvo={alvo} d={f - e} op={saindo(f, fim)} tam={tam} />;
};

/** 1 · Creio: ACHO? com X, o chute com X, os três itens da consciência e o carimbo AS 5 VIAS. */
const Creio: React.FC = () => {
  const { f, ev, pal, cena } = useCena();
  if (cena.id !== "creio") return null;
  const acho = ev("acho") ?? 0;
  const chute = ev("chute") ?? 0;
  const fimAcho = pal("Fé não é") - 2;
  const fimChute = pal("A razão") - 3;
  const fimItens = pal("São Tomás") - 3;
  const vias = ev("vias") ?? 0;
  const fimVias = pal("Santo Agostinho") - 3;
  const itens = ["CONSCIÊNCIA", "VERDADE", "AMOR"].map((t, i) => ({ t, e: ev(`i${i + 1}`) ?? 0 }));
  return (
    <>
      {f >= acho && f < fimAcho && <PlacaX texto="ACHO?" d={f - acho} cx={820} y={400} op={saindo(f, fimAcho)} tam={72} />}
      {f >= chute && f < fimChute && <Xis d={f - chute} cx={540} cy={820} tam={360} op={saindo(f, fimChute)} />}
      {f >= itens[0].e && f < fimItens && (
        <div style={{ position: "absolute", top: 420, left: 0, right: 0, display: "flex", justifyContent: "center", gap: 22, opacity: saindo(f, fimItens) }}>
          {itens.map((x) =>
            f >= x.e ? (
              <div key={x.t} style={{ transform: `scale(${pop(f, x.e, 8)})`, fontFamily: SERIFA, fontWeight: 700, fontSize: 44, letterSpacing: "0.06em", color: "#F2C14E", backgroundColor: "rgba(18,13,10,0.78)", border: "3px solid #EBCB86", borderRadius: 10, padding: "8px 18px 6px", whiteSpace: "nowrap" }}>
                {x.t}
              </div>
            ) : null,
          )}
        </div>
      )}
      {f >= vias + 8 && f < fimVias && (
        <div style={{ position: "absolute", left: 640, top: 1080, opacity: saindo(f, fimVias) }}>
          <CarimboVermelho texto="AS 5 VIAS" d={f - vias - 8} tam={58} giro={-8} />
        </div>
      )}
    </>
  );
};

/** 3 · Pai: "?" dourado com EP. 3, PATRÃO? e JUIZ DE PLANTÃO? com X, e o *SNIF* da Priscila. */
const Pai: React.FC = () => {
  const { f, ev, pal, cena } = useCena();
  if (cena.id !== "pai") return null;
  const eterno = ev("eterno") ?? 0;
  const fimEterno = pal("E, por Jesus") - 3;
  const patrao = ev("patrao") ?? 0;
  const juiz = ev("juiz") ?? 0;
  const pai = ev("pai") ?? cena.duracao;
  const snif = ev("snif") ?? cena.duracao;
  const balanco = Math.sin((f - eterno) / 6) * 8 * Math.exp(-(f - eterno) / 40);
  return (
    <>
      {f >= eterno && f < fimEterno && (
        <div style={{ position: "absolute", right: 120, top: TOPO + 30, display: "flex", flexDirection: "column", alignItems: "center", transform: `scale(${pop(f, eterno, 8)}) rotate(${balanco}deg)`, transformOrigin: "50% 0%", opacity: saindo(f, fimEterno) }}>
          <div style={{ fontFamily: SERIFA, fontWeight: 700, fontSize: 200, lineHeight: 1, color: "#F2C14E", WebkitTextStroke: "6px #3A2A0E", paintOrder: "stroke fill", textShadow: "0 10px 24px rgba(0,0,0,0.5)" }}>?</div>
          <div style={{ fontFamily: LEGENDA, fontWeight: 900, fontSize: 34, color: "#FFFFFF", background: "#7A5A12", border: "3px solid #FFFFFF", borderRadius: 10, padding: "4px 14px" }}>EP. 3</div>
        </div>
      )}
      {f >= patrao && f < pai && <PlacaX texto="PATRÃO?" d={f - patrao} cx={220} y={TOPO} op={saindo(f, pai)} tam={44} />}
      {f >= juiz && f < pai && <PlacaX texto="JUIZ DE PLANTÃO?" d={f - juiz} cx={770} y={TOPO} op={saindo(f, pai)} tam={40} />}
      {f >= snif && <Balao texto="*SNIF*" cx={780} y={420} alvo={[700, 600]} d={f - snif} tam={52} />}
    </>
  );
};

/** 4 · Todo-poderoso: X grande sobre o raio. */
const Poderoso: React.FC = () => {
  const { f, ev, pal, cena } = useCena();
  if (cena.id !== "poderoso") return null;
  const raio = ev("raio");
  if (raio === undefined) return null;
  const fim = pal("Foi a cruz") - 3;
  if (f < raio || f >= fim) return null;
  return <Xis d={f - raio} cx={540} cy={820} tam={420} op={saindo(f, fim)} />;
};

/** Fechamento: cartão PRÓXIMA FRASE · "Criador do céu e da terra" · 2/13. */
const Proxima: React.FC = () => {
  const { f, ev, pal, cena } = useCena();
  if (cena.id !== "fechamento") return null;
  const e = ev("proxima");
  if (e === undefined) return null;
  const fim = pal("Moral da história") - 3;
  if (f < e || f >= fim) return null;
  const x = interpolate(f - e, [0, 10], [500, 0], { ...clamp });
  return (
    <div style={{ position: "absolute", left: 90, right: 90, top: 980, transform: `translateX(${x}px)`, opacity: saindo(f, fim) }}>
      <div style={{ background: "rgba(18,13,10,0.86)", border: "4px double #EBCB86", borderRadius: 16, padding: "22px 30px", textAlign: "center", boxShadow: "0 14px 30px rgba(0,0,0,0.5)" }}>
        <div style={{ fontFamily: LEGENDA, fontWeight: 900, fontSize: 34, letterSpacing: "0.12em", color: "#EBCB86" }}>PRÓXIMA FRASE · 2/13</div>
        <div style={{ fontFamily: SERIFA, fontWeight: 700, fontSize: 58, color: "#FFFFFF", marginTop: 8 }}>“Criador do céu e da terra”</div>
      </div>
    </div>
  );
};

/** Carimbos das fontes (Catecismo, Bíblia, Suma, Confissões), no alto à esquerda. */
const CARIMBOS: { cena: string; palavra: string; ate?: string; ateOc?: number; texto: string }[] = [
  { cena: "creio", palavra: "Primeiro", ate: "A razão", texto: "CATECISMO 157" },
  { cena: "creio", palavra: "olha a ordem", ate: "e olha para dentro", texto: "RM 1,20 · SL 19,2" },
  { cena: "creio", palavra: "a consciência", ate: "São Tomás", texto: "CATECISMO 31 A 34" },
  { cena: "creio", palavra: "São Tomás", ate: "Santo Agostinho", texto: "SUMA TEOLÓGICA I, Q. 2, A. 3" },
  { cena: "creio", palavra: "Santo Agostinho", ate: "A Igreja", texto: "CONFISSÕES I,1" },
  // plano 10: as fontes (Catecismo 36 · 50 · Hb 1,1-2) estão no rodapé do slide no telão
  { cena: "emdeus", palavra: "Que se apresentou", ate: "Sem começo", texto: "EX 3,14 · CATECISMO 200 · 213" },
  { cena: "emdeus", palavra: "Sem começo", texto: "1JO 4,8 · CATECISMO 213 · 221" },
  { cena: "pai", palavra: "Pai de um", ate: "E, por Jesus", texto: "CATECISMO 238 A 240" },
  { cena: "pai", palavra: "Pai nosso", ate: "Não patrão", texto: "MT 6,9 · RM 8,15" },
  { cena: "poderoso", palavra: "Para Deus", ate: "Mas repara", texto: "LC 1,37 · CATECISMO 268 · 273" },
  { cena: "poderoso", palavra: "é o poder", ate: "Foi a cruz", texto: "CATECISMO 270" },
  { cena: "poderoso", palavra: "Foi a cruz", texto: "1COR 1,24-25 · CATECISMO 272" },
  { cena: "fechamento", palavra: "Se Deus é Pai", ate: "Moral da história", texto: "CATECISMO 309" },
];

const Carimbos: React.FC = () => {
  const { f, pal, cena } = useCena();
  return (
    <>
      {CARIMBOS.filter((c) => c.cena === cena.id).map((c) => {
        const ini = Math.max(pal(c.palavra), cena.selo ? SELO : 0);
        const fim = c.ate ? pal(c.ate, c.ateOc ?? 1) - 3 : cena.duracao;
        if (f < ini || f >= fim) return null;
        const escala = interpolate(f - ini, [0, 3, 6], [1.8, 0.95, 1], clamp);
        return (
          <div key={c.texto} style={{ position: "absolute", top: TOPO + 2, left: 56, transform: `rotate(-4deg) scale(${escala})`, transformOrigin: "left center", opacity: saindo(f, fim) }}>
            <div style={{ fontFamily: SERIFA, fontWeight: 700, fontSize: 36, letterSpacing: "0.08em", color: "#F2C14E", backgroundColor: "rgba(18,13,10,0.8)", border: "4px double #EBCB86", padding: "8px 22px 6px", boxShadow: "0 10px 24px rgba(0,0,0,0.45)", whiteSpace: "nowrap" }}>{c.texto}</div>
          </div>
        );
      })}
    </>
  );
};

export const GraficosCredo01: React.FC = () => (
  <>
    <Gancho />
    <Carregando />
    <Creio />
    <Pai />
    <Poderoso />
    <Proxima />
    <Carimbos />
    <BalaoEv cenaId="abertura" evento="pergunta" ate="O Davi travou" texto={"VOCÊ ACREDITA MESMO\nNUM DEUS QUE NUNCA VIU?"} cx={540} y={380} alvo={[560, 640]} tam={40} />
    <BalaoEv cenaId="fechamento" evento="cri" ate="Mas pediu" texto="cri, cri…" cx={760} y={400} alvo={[700, 600]} tam={44} />
    <BalaoEv cenaId="fechamento" evento="link" ate="E soltou outra" texto="ME MANDA O LINK?" cx={600} y={400} alvo={[700, 620]} tam={44} />
    <BalaoEv cenaId="fechamento" evento="pergunta" ate="O Davi sorriu" texto={"SE DEUS É PAI\nE TODO-PODEROSO,\nPOR QUE O MUNDO\nESTÁ DESSE JEITO?"} cx={560} y={380} alvo={[560, 700]} tam={40} />
  </>
);
