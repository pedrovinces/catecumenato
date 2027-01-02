// Grafismos do Ep. 07, "7 momentos da missa", nas duas partes (códigos ep09 e ep10), conforme o storyboard
// (scripts/storyboard_ep09.py). Os itens vêm da lista "quadro" de cada cena do roteiro (gerada por scripts/montagem_ep09.py):
// relógio da contagem (a linha em volta do número se esgota), opções DIREITO? / ESQUERDO?, selo de acerto, balões da
// Dona Fátima, carimbos das fontes, frases com palavra em destaque ou riscada, lista dos momentos, pontos do sinal da cruz,
// as três cruzinhas desenhadas pelo polegar (primeiro o risco vertical, depois o horizontal) e o AMÉM riscado.
// O contador "MOMENTOS: n/7" sobe com o evento "conta" de cada momento. Coordenadas em px do quadro 1080 x 1920.
import React from "react";
import { Easing, interpolate } from "remotion";
import { fitText } from "@remotion/layout-utils";
import { LEGENDA, SERIFA } from "../lib/fontes";
import { pop } from "../lib/anim";
import { useCena } from "../components/motor/contexto";
import { Balao, CarimboVermelho, saindo } from "./GraficosEp03";
import cruzPeito from "../../roteiro/ep09-cruzinha-peito.json";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const TOPO = 296; // logo abaixo da interface das redes (AREA.topo = 288)
const AREA_LEG = 1262;
const OURO = "#F2C14E";
const CREME = "#F6EBD3";
const CONTORNO: React.CSSProperties = { WebkitTextStroke: "6px rgba(18,13,10,0.78)", paintOrder: "stroke fill" };

type Item = {
  tipo: string;
  palavra?: string;
  ate?: string;
  texto?: string;
  itens?: (string | string[])[];
  linhas?: string[];
  palavras?: string[];
  risco?: string;
  titulo?: string;
  y?: number;
  x?: number;
  n?: number;
  cx?: number;
  alvo?: [number, number];
  baixo?: boolean;
  fundo?: boolean;
  ok?: boolean;
  tam?: number;
  caminho?: string;
  ocorrencia?: number;
  ateOcorrencia?: number;
  pontos?: [number, number][];
  quadros?: number;
};

// ---------------- contador ----------------

const BASE: Record<string, Record<string, number>> = {
  ep09: { joelho: 0, inclinacao: 1, sinal: 2, fecho: 3 },
  ep10: { palavras: 3, receba: 4, maos: 5, amem: 6, fecho: 7 },
};

const Contador: React.FC<{ codigo: string }> = ({ codigo }) => {
  const { f, ev, cena } = useCena();
  const base = BASE[codigo]?.[cena.id];
  if (base === undefined) return null;
  const congela = ev("congela");
  if (congela !== undefined && f >= congela) return null;
  const e = ev("conta");
  const ok = ev("ok");
  const n = base + (e !== undefined && f >= e ? 1 : 0);
  const verde = ok !== undefined && f >= ok;
  const salto = e !== undefined && f >= e ? interpolate(f - e, [0, 4, 9], [1, 1.35, 1], clamp) : verde ? interpolate(f - ok!, [0, 4, 9], [1, 1.3, 1], clamp) : 1;
  return (
    <div style={{ position: "absolute", top: TOPO, right: 124, transform: `scale(${salto})`, transformOrigin: "right center" }}>
      <div style={{ fontFamily: LEGENDA, fontWeight: 900, fontSize: 38, letterSpacing: "0.04em", color: "#FFFFFF", background: verde ? "#1E7A3E" : "#B3261E", border: "4px solid #FFFFFF", borderRadius: 14, padding: "8px 20px", boxShadow: "0 10px 24px rgba(0,0,0,0.45)", whiteSpace: "nowrap" }}>
        {verde && codigo === "ep10" ? "7/7 MOMENTOS ✓" : `MOMENTOS: ${n}/7`}
      </div>
    </div>
  );
};

// ---------------- peças ----------------

/** Texto com {destaque} em ouro e [riscado] (risco vermelho que entra em `risco`). */
const Rico: React.FC<{ texto: string; risco: number }> = ({ texto, risco }) => (
  <>
    {texto.split(/(\{[^}]*\}|\[[^\]]*\])/).filter(Boolean).map((p, j) => {
      if (p.startsWith("{")) return <span key={j} style={{ color: OURO }}>{p.slice(1, -1)}</span>;
      if (p.startsWith("["))
        return (
          <span key={j} style={{ position: "relative", display: "inline-block" }}>
            {p.slice(1, -1)}
            <span style={{ position: "absolute", left: -6, top: "52%", height: 9, width: `calc(${risco * 100}% + 12px)`, background: "#E0241B", borderRadius: 5, transform: "rotate(-5deg)", WebkitTextStroke: "0" }} />
          </span>
        );
      return <span key={j}>{p}</span>;
    })}
  </>
);

const Chip: React.FC<{ texto: string; verde?: boolean; ouro?: boolean; tam?: number }> = ({ texto, verde, ouro, tam = 46 }) => (
  <div style={{ fontFamily: LEGENDA, fontWeight: 900, fontSize: tam, letterSpacing: "0.04em", color: ouro ? "#1A1424" : "#FFFFFF", background: verde ? "#1E7A3E" : ouro ? OURO : "rgba(18,13,10,0.82)", border: `4px solid ${verde || ouro ? "#FFFFFF" : "#EBCB86"}`, borderRadius: 14, padding: "8px 22px", boxShadow: "0 10px 24px rgba(0,0,0,0.45)", whiteSpace: "nowrap" }}>{texto}</div>
);

/** Relógio da contagem: cada número com a linha em volta se esgotando até o próximo. */
const Relogio: React.FC<{ marcas: number[]; fim: number; y: number }> = ({ marcas, fim, y }) => {
  const { f } = useCena();
  if (f < marcas[0] || f >= fim) return null;
  const k = marcas.filter((m) => f >= m).length - 1;
  const a = marcas[k];
  const b = marcas[k + 1] ?? fim;
  const resto = interpolate(f, [a, b], [1, 0], clamp);
  const R = 92;
  const C = 2 * Math.PI * R;
  const cor = ["#2E9E5B", "#E7A321", "#D8342B"][k] ?? "#D8342B";
  return (
    <div style={{ position: "absolute", left: 540 - 120, top: y, width: 240, height: 240, transform: `scale(${pop(f, a, 6)})`, opacity: saindo(f, fim) }}>
      <svg width={240} height={240} style={{ position: "absolute", inset: 0 }}>
        <circle cx={120} cy={120} r={R + 14} fill="rgba(18,13,10,0.82)" stroke="#FFFFFF" strokeWidth={4} />
        <circle cx={120} cy={120} r={R} fill="none" stroke="rgba(255,255,255,0.18)" strokeWidth={14} />
        <circle cx={120} cy={120} r={R} fill="none" stroke={cor} strokeWidth={14} strokeLinecap="round" strokeDasharray={`${C * resto} ${C}`} transform="rotate(-90 120 120)" />
      </svg>
      <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: LEGENDA, fontWeight: 900, fontSize: 130, color: "#FFFFFF", ...CONTORNO }}>{3 - k}</div>
    </div>
  );
};

/** Cruzinha desenhada pelo polegar: risco vertical, depois horizontal. A ponta brilha onde o traço está sendo feito. */
const Cruz: React.FC<{ caminho: string; inicio: number }> = ({ caminho, inicio }) => {
  const { f } = useCena();
  const d = f - inicio;
  if (d < 0) return null;
  let cx: number, cy: number, v: [number, number], h: [number, number], alt: number, larg: number;
  if (caminho === "peito") {
    // trajetória medida no clipe (24 fps): o traço segue a ponta do punho, sempre atrás dela
    const P = cruzPeito.ponta as number[][];
    const q = (s: number) => Math.round((s / 24) * 30);
    v = [q(cruzPeito.vertical[0]), q(cruzPeito.vertical[1])];
    h = [q(cruzPeito.horizontal[0]), q(cruzPeito.horizontal[1])];
    const [x0, y0] = P[cruzPeito.vertical[0]];
    const [, y1] = P[cruzPeito.vertical[1]];
    const [hx0, hy] = P[cruzPeito.horizontal[0]];
    const [hx1] = P[cruzPeito.horizontal[1]];
    cx = x0;
    cy = (y0 + y1) / 2;
    alt = y1 - y0;
    larg = hx1 - hx0;
    const tv = interpolate(d, v, [0, 1], clamp);
    const th = interpolate(d, h, [0, 1], clamp);
    const fimBrilho = interpolate(d, [h[1], h[1] + 6, h[1] + 30], [0, 1, 0.6], clamp);
    return <Tracos x={x0} y0={y0} y1={y0 + alt * tv} hy={hy} hx0={hx0} hx1={hx0 + larg * th} tv={tv} th={th} brilho={fimBrilho} />;
  }
  // testa e boca: o polegar fica quase parado no clipe; a cruz nasce na ponta dele (px do quadro 1080 x 1920)
  const ponto: Record<string, [number, number]> = { testa: [628, 440], boca: [514, 734] };
  [cx, cy] = ponto[caminho] ?? [540, 900];
  alt = caminho === "boca" ? 52 : 80;
  larg = caminho === "boca" ? 40 : 58;
  v = [1, 8]; // "na testa, na boca" passam depressa na narração: a cruz fica pronta em meio segundo
  h = [9, 15];
  const tv = interpolate(d, v, [0, 1], clamp);
  const th = interpolate(d, h, [0, 1], clamp);
  const brilho = interpolate(d, [h[1], h[1] + 6, h[1] + 30], [0, 1, 0.6], clamp);
  const y0 = cy - alt / 2;
  const hy = cy - alt * 0.12;
  return <Tracos x={cx} y0={y0} y1={y0 + alt * tv} hy={hy} hx0={cx - larg / 2} hx1={cx - larg / 2 + larg * th} tv={tv} th={th} brilho={brilho} />;
};

const Tracos: React.FC<{ x: number; y0: number; y1: number; hy: number; hx0: number; hx1: number; tv: number; th: number; brilho: number }> = ({ x, y0, y1, hy, hx0, hx1, tv, th, brilho }) => {
  const ponta = th > 0 && th < 1 ? [hx1, hy] : tv > 0 && tv < 1 ? [x, y1] : null;
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
      <defs>
        <filter id="brilhoCruz" filterUnits="userSpaceOnUse" x="0" y="0" width="1080" height="1920">
          <feGaussianBlur stdDeviation={6 + brilho * 6} result="b" />
          <feMerge>
            <feMergeNode in="b" />
            <feMergeNode in="SourceGraphic" />
          </feMerge>
        </filter>
      </defs>
      <g filter="url(#brilhoCruz)" stroke="#FFD76A" strokeWidth={9} strokeLinecap="round" fill="none" opacity={0.95}>
        {tv > 0 && <line x1={x} y1={y0} x2={x} y2={y1} />}
        {th > 0 && <line x1={hx0} y1={hy} x2={hx1} y2={hy} />}
      </g>
      {ponta && <circle cx={ponta[0]} cy={ponta[1]} r={10} fill="#FFF6D0" opacity={0.9} filter="url(#brilhoCruz)" />}
    </svg>
  );
};

// ---------------- percurso do sinal da cruz (seta que percorre testa, peito, ombro esquerdo, ombro direito) ----------------

const Percurso: React.FC<{ pontos: [number, number][]; d: number; quadros: number; op: number }> = ({ pontos, d, quadros, op }) => {
  const seg = pontos.slice(1).map((p, k) => Math.hypot(p[0] - pontos[k][0], p[1] - pontos[k][1]));
  const total = seg.reduce((a, b) => a + b, 0);
  let resta = total * interpolate(d, [0, quadros], [0, 1], { ...clamp, easing: Easing.inOut(Easing.quad) });
  const caminho: [number, number][] = [pontos[0]];
  let alcancados = 1;
  for (let k = 0; k < seg.length && resta > 0; k++) {
    const t = Math.min(1, resta / seg[k]);
    const [a, b] = [pontos[k], pontos[k + 1]];
    caminho.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]);
    if (t >= 1) alcancados++;
    resta -= seg[k];
  }
  const ponta = caminho[caminho.length - 1];
  const ant = caminho.length > 1 ? caminho[caminho.length - 2] : pontos[0];
  const ang = Math.atan2(ponta[1] - ant[1], ponta[0] - ant[0]);
  const seta = (r: number) => [
    [ponta[0] + Math.cos(ang) * r, ponta[1] + Math.sin(ang) * r],
    [ponta[0] + Math.cos(ang + 2.5) * r, ponta[1] + Math.sin(ang + 2.5) * r],
    [ponta[0] + Math.cos(ang - 2.5) * r, ponta[1] + Math.sin(ang - 2.5) * r],
  ].map((q) => q.join(",")).join(" ");
  const pts = caminho.map((q) => q.join(",")).join(" ");
  return (
    <svg width={1080} height={1920} style={{ position: "absolute", left: 0, top: 0, opacity: op }}>
      <polyline points={pts} fill="none" stroke="#FFFFFF" strokeWidth={22} strokeLinecap="round" strokeLinejoin="round" opacity={0.9} />
      <polyline points={pts} fill="none" stroke="#F2B233" strokeWidth={12} strokeLinecap="round" strokeLinejoin="round" />
      {caminho.length > 1 && <polygon points={seta(40)} fill="#FFFFFF" />}
      {caminho.length > 1 && <polygon points={seta(30)} fill="#F2B233" />}
      {pontos.slice(0, alcancados).map((q, k) => (
        <g key={k}>
          <circle cx={q[0]} cy={q[1]} r={30} fill="#F2B233" stroke="#FFFFFF" strokeWidth={5} />
          <text x={q[0]} y={q[1] + 13} textAnchor="middle" fontFamily={LEGENDA} fontWeight={900} fontSize={36} fill="#1A1424">{k + 1}</text>
        </g>
      ))}
    </svg>
  );
};

// ---------------- itens do roteiro ----------------

const ItemQuadro: React.FC<{ it: Item }> = ({ it }) => {
  const { f, pal, cena } = useCena();
  const ini = it.palavra ? pal(it.palavra, it.ocorrencia ?? 1) : 0;
  const fim = it.ate ? pal(it.ate, it.ateOcorrencia ?? 1) - 3 : cena.duracao;
  const congela = cena.eventos.congela?.[0];
  const fimReal = congela !== undefined ? Math.min(fim, congela) : fim;

  if (it.tipo === "relogio") {
    // "Três, dois, um...": um número por palavra
    const marcas = [ini, pal("dois,"), pal("um...")];
    return <Relogio marcas={marcas} fim={marcas[2] + 22} y={it.y ?? 400} />;
  }
  if (it.tipo === "cruz") return f < fimReal ? <Cruz caminho={it.caminho!} inicio={ini - 3} /> : null;
  if (f < ini || f >= fimReal) return null;
  const op = saindo(f, fimReal);
  const e = pop(f, ini, 8);

  switch (it.tipo) {
    case "titulo": {
      // título em serifa creme, {trecho} em ouro, com um véu escuro no alto para ler sobre fundo claro
      const linhas = it.texto!.split("\n");
      const tam = Math.min(74, ...linhas.map((l) => fitText({ text: l.replace(/[{}]/g, ""), withinWidth: 820, fontFamily: SERIFA, fontWeight: "700", letterSpacing: "0.06em" }).fontSize));
      return (
        <>
          {(it.y ?? 400) > 900 ? (
            // título embaixo (fora do rosto e do balão): véu só atrás das linhas
            <div style={{ position: "absolute", left: 0, right: 0, top: (it.y ?? 400) - 50, height: linhas.length * tam * 1.2 + 100, background: "linear-gradient(rgba(10,7,5,0), rgba(10,7,5,0.5) 30%, rgba(10,7,5,0.5) 70%, rgba(10,7,5,0))", opacity: op }} />
          ) : (
            <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: (it.y ?? 400) + linhas.length * tam * 1.2 + 120, background: "linear-gradient(rgba(10,7,5,0.55), rgba(10,7,5,0))", opacity: op }} />
          )}
          <div style={{ position: "absolute", left: 60, right: 60, top: it.y ?? 400, textAlign: "center", opacity: op, transform: `scale(${e})` }}>
            {linhas.map((l, k) => (
              <div key={k} style={{ fontFamily: SERIFA, fontWeight: 700, fontSize: tam, letterSpacing: "0.06em", lineHeight: 1.14, color: CREME, ...CONTORNO, textShadow: "0 4px 22px rgba(0,0,0,0.6)", whiteSpace: "nowrap" }}>
                <Rico texto={l} risco={0} />
              </div>
            ))}
          </div>
        </>
      );
    }
    case "opcoes":
      return (
        <div style={{ position: "absolute", top: it.y ?? 470, left: 0, right: 0, display: "flex", justifyContent: "center", gap: 36, opacity: op }}>
          {it.itens!.map((t, k) => (
            <div key={k} style={{ transform: `scale(${pop(f, ini + k * 6, 8)})` }}>
              <Chip texto={t as string} />
            </div>
          ))}
        </div>
      );
    case "certo":
      return (
        <div style={{ position: "absolute", top: it.y ?? 420, left: 0, right: 0, display: "flex", justifyContent: "center", opacity: op, transform: `scale(${e})` }}>
          <Chip texto={it.texto!} verde tam={52} />
        </div>
      );
    case "balao":
      return <Balao texto={it.texto!} cx={it.cx ?? 640} y={it.y ?? 400} alvo={it.alvo ?? [600, 640]} d={f - ini} op={op} tam={42} />;
    case "carimbo": {
      const d = f - ini;
      const escala = interpolate(d, [0, 3, 6], [1.8, 0.95, 1], clamp);
      const top = it.baixo ? AREA_LEG - 92 : TOPO + 2;
      return (
        <div style={{ position: "absolute", top, left: it.baixo ? 0 : 56, right: it.baixo ? 0 : undefined, display: "flex", justifyContent: it.baixo ? "center" : "flex-start", opacity: op }}>
          <div style={{ transform: `rotate(-4deg) scale(${escala})`, transformOrigin: it.baixo ? "center" : "left center", fontFamily: SERIFA, fontWeight: 700, fontSize: 38, letterSpacing: "0.08em", color: OURO, backgroundColor: "rgba(18,13,10,0.8)", border: "4px double #EBCB86", padding: "8px 22px 6px", boxShadow: "0 10px 24px rgba(0,0,0,0.45)", whiteSpace: "nowrap" }}>{it.texto}</div>
        </div>
      );
    }
    case "x":
      return (
        <div style={{ position: "absolute", left: it.x ?? 120, top: it.y ?? 360, transform: `scale(${interpolate(f - ini, [0, 3, 6], [2, 0.92, 1], clamp)}) rotate(-6deg)`, opacity: op, fontFamily: LEGENDA, fontWeight: 900, fontSize: 170, lineHeight: 1, color: "#E0241B", WebkitTextStroke: "6px #FFFFFF", paintOrder: "stroke fill" }}>✕</div>
      );
    case "segredo":
      // "? ? ?" tapado: a palavra que ninguém diz ainda
      return (
        <div style={{ position: "absolute", left: 0, right: 0, top: it.y ?? 1000, display: "flex", justifyContent: "center", opacity: op, transform: `scale(${e})` }}>
          <div style={{ fontFamily: LEGENDA, fontWeight: 900, fontSize: 64, letterSpacing: "0.3em", color: "#FFFFFF", background: "#1A1424", border: "4px solid #F2C14E", borderRadius: 12, padding: "6px 10px 6px 34px", boxShadow: "0 10px 24px rgba(0,0,0,0.45)" }}>???</div>
        </div>
      );
    case "risco":
      return (
        <div style={{ position: "absolute", left: 0, right: 0, top: it.y ?? 400, display: "flex", justifyContent: "center", opacity: op }}>
          <div style={{ transform: `scale(${e})` }}>
            <CarimboVermelho texto={it.texto!} d={f - ini} tam={80} giro={-4} />
          </div>
          <div style={{ position: "absolute", top: 18, fontFamily: LEGENDA, fontWeight: 900, fontSize: 150, lineHeight: 1, color: "#E0241B", WebkitTextStroke: "6px #FFFFFF", paintOrder: "stroke fill", transform: `scale(${interpolate(f - ini - 8, [0, 3, 6], [2, 0.92, 1], clamp)})`, opacity: f >= ini + 8 ? 1 : 0 }}>✕</div>
        </div>
      );
    case "carimbao":
      // carimbo grande que bate na tela (ex.: "NÃO" no "Digníssimo, não", autor 02/01)
      return (
        <div style={{ position: "absolute", left: 0, right: 0, top: it.y ?? 380, display: "flex", justifyContent: "center", opacity: op }}>
          <CarimboVermelho texto={it.texto!} d={f - ini} tam={it.tam ?? 190} giro={-10} />
        </div>
      );
    case "percurso":
      return <Percurso pontos={it.pontos!} d={f - ini} quadros={it.quadros ?? 24} op={op} />;
    case "ponto":
      return (
        <div style={{ position: "absolute", left: (it.x ?? 540) - 48, top: (it.y ?? 400) - 48, width: 96, height: 96, borderRadius: 48, background: OURO, border: "5px solid #FFFFFF", boxShadow: "0 0 30px rgba(255,200,80,0.8)", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: LEGENDA, fontWeight: 900, fontSize: 58, color: "#1A1424", transform: `scale(${e})`, opacity: op }}>{it.n}</div>
      );
    case "frase": {
      // linhas que entram juntas (ou uma por palavra, em "palavras"); "risco" dispara o traço vermelho sobre [palavra]
      const tempos = it.palavras ? it.palavras.map((w) => pal(w)) : it.linhas!.map(() => ini);
      const r = it.risco ? interpolate(f - pal(it.risco), [0, 6], [0, 1], clamp) : 0;
      const tam = it.tam ?? 56;
      const top = it.baixo ? AREA_LEG - 40 - it.linhas!.length * tam * 1.2 : it.y ?? 400;
      return (
        <div style={{ position: "absolute", left: 60, right: 60, top, textAlign: "center", opacity: op }}>
          {it.linhas!.map((l, k) =>
            f >= tempos[k] ? (
              <div key={k} style={{ fontFamily: SERIFA, fontWeight: 700, fontSize: tam, lineHeight: 1.2, color: CREME, ...CONTORNO, textShadow: "0 6px 18px rgba(0,0,0,0.6)", transform: `scale(${pop(f, tempos[k], 8)})`, whiteSpace: "nowrap" }}>
                <Rico texto={l} risco={r} />
              </div>
            ) : null,
          )}
        </div>
      );
    }
    case "lista": {
      const fundo = it.fundo !== false;
      return (
        <>
          {fundo && <div style={{ position: "absolute", inset: 0, background: "rgba(12,9,7,0.62)", opacity: interpolate(f - ini, [0, 8], [0, 1], clamp) * op }} />}
          <div style={{ position: "absolute", left: 0, right: 0, top: fundo ? 560 : 420, display: "flex", flexDirection: "column", alignItems: "center", gap: 22, opacity: op }}>
            {it.titulo && <div style={{ fontFamily: LEGENDA, fontWeight: 900, fontSize: 40, letterSpacing: "0.16em", color: "#EBCB86", transform: `scale(${e})`, ...CONTORNO }}>{it.titulo}</div>}
            {it.itens!.map((par, k) => {
              const [t, w] = par as string[];
              const em = pal(w);
              return f >= em ? (
                <div key={k} style={{ transform: `scale(${pop(f, em, 8)})` }}>
                  <Chip texto={it.ok ? `✓ ${t}` : t} verde={it.ok} ouro={!it.ok} tam={50} />
                </div>
              ) : null;
            })}
          </div>
        </>
      );
    }
    default:
      return null;
  }
};

export const GraficosEp09: React.FC<{ codigo: string }> = ({ codigo }) => {
  const { cena } = useCena();
  const itens = (Array.isArray(cena.quadro) ? cena.quadro : []) as Item[];
  return (
    <>
      {itens.map((it, k) => (
        <ItemQuadro key={k} it={it} />
      ))}
      <Contador codigo={codigo} />
    </>
  );
};
