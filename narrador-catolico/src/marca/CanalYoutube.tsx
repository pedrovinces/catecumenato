// Identidade do canal no YouTube: capa (2560 x 1440), imagem de perfil (800 x 800) e marca-d'água dos vídeos.
// Só elementos da marca e dos vídeos, sem personagens (pedido do autor): o símbolo em traço dourado, o nome em Cinzel,
// vitrais com as cores litúrgicas, os carimbos de referência e o bordão no estilo da legenda karaokê.
// Capa: tudo o que importa fica na área segura de todos os aparelhos (1546 x 423 no centro: x 507 a 2053, y 508 a 932);
// a faixa do computador é 2560 x 423 (y 508 a 932); o resto aparece na TV.
import React from "react";
import { AbsoluteFill, random } from "remotion";
import { carregarFontes, LEGENDA, SERIFA } from "../lib/fontes";
import { CORES_ESTOLA, CREME, NOITE, OURO, OURO_CLARO, Simbolo, CONCEITO_OFICIAL } from "./Marca";

carregarFontes();

const LITURGICAS = [CORES_ESTOLA.verde, CORES_ESTOLA.roxo, CORES_ESTOLA.branco, CORES_ESTOLA.vermelho, CORES_ESTOLA.rosa];

/** Vitral gótico: arco ogival com caixilhos de chumbo dourado e vidros nas cores litúrgicas. */
const Vitral: React.FC<{ x: number; y: number; l: number; a: number; semente: string; opacidade?: number }> = ({ x, y, l, a, semente, opacidade = 0.5 }) => {
  const arco = l * 0.62; // altura do arco ogival
  const contorno = `M 0 ${a} L 0 ${arco} Q 0 0 ${l / 2} 0 Q ${l} 0 ${l} ${arco} L ${l} ${a} Z`;
  const cols = 3;
  const linhas = 7;
  const vidros: React.ReactNode[] = [];
  for (let c = 0; c < cols; c++) {
    for (let r = 0; r < linhas; r++) {
      const cor = LITURGICAS[Math.floor(random(`${semente}${c}-${r}`) * LITURGICAS.length)];
      const px = (c * l) / cols;
      const py = arco * 0.55 + (r * (a - arco * 0.55)) / linhas;
      vidros.push(<rect key={`${c}-${r}`} x={px} y={py} width={l / cols} height={(a - arco * 0.55) / linhas} fill={cor} opacity={0.35 + 0.45 * random(`${semente}o${c}${r}`)} />);
    }
  }
  return (
    <svg width={l} height={a} viewBox={`0 0 ${l} ${a}`} style={{ position: "absolute", left: x, top: y, opacity: opacidade, overflow: "visible", filter: "drop-shadow(0 0 40px rgba(233,185,73,0.25))" }}>
      <defs>
        <clipPath id={`clip-${semente}`}>
          <path d={contorno} />
        </clipPath>
        <radialGradient id={`luz-${semente}`} cx="50%" cy="40%" r="70%">
          <stop offset="0%" stopColor="#FFF4D0" stopOpacity={0.55} />
          <stop offset="100%" stopColor="#FFF4D0" stopOpacity={0} />
        </radialGradient>
      </defs>
      <g clipPath={`url(#clip-${semente})`}>
        <rect x={0} y={0} width={l} height={a} fill="#2B2238" />
        {vidros}
        {/* rosácea no arco */}
        <circle cx={l / 2} cy={arco * 0.55} r={l * 0.26} fill={CORES_ESTOLA.roxo} opacity={0.7} />
        {Array.from({ length: 8 }).map((_, i) => {
          const ang = (i / 8) * Math.PI * 2;
          return <circle key={i} cx={l / 2 + Math.cos(ang) * l * 0.15} cy={arco * 0.55 + Math.sin(ang) * l * 0.15} r={l * 0.07} fill={LITURGICAS[i % 5]} opacity={0.85} />;
        })}
        <rect x={0} y={0} width={l} height={a} fill={`url(#luz-${semente})`} />
        {/* chumbo dourado */}
        {Array.from({ length: cols - 1 }).map((_, c) => (
          <line key={`v${c}`} x1={((c + 1) * l) / cols} y1={arco * 0.55} x2={((c + 1) * l) / cols} y2={a} stroke={OURO} strokeWidth={5} opacity={0.8} />
        ))}
        {Array.from({ length: linhas }).map((_, r) => {
          const py = arco * 0.55 + (r * (a - arco * 0.55)) / linhas;
          return <line key={`h${r}`} x1={0} y1={py} x2={l} y2={py} stroke={OURO} strokeWidth={5} opacity={0.8} />;
        })}
        <circle cx={l / 2} cy={arco * 0.55} r={l * 0.26} fill="none" stroke={OURO} strokeWidth={6} />
      </g>
      <path d={contorno} fill="none" stroke={OURO} strokeWidth={10} />
    </svg>
  );
};

/** Carimbo de referência, como os dos vídeos (moldura dupla dourada). */
const Carimbo: React.FC<{ texto: string; x: number; y: number; giro: number; tam: number; op: number }> = ({ texto, x, y, giro, tam, op }) => (
  <div style={{ position: "absolute", left: x, top: y, transform: `rotate(${giro}deg)`, opacity: op, fontFamily: SERIFA, fontWeight: 700, fontSize: tam, letterSpacing: "0.08em", color: OURO, border: `4px double ${OURO}`, padding: `${tam * 0.18}px ${tam * 0.55}px ${tam * 0.12}px`, whiteSpace: "nowrap" }}>
    {texto}
  </div>
);

const Particulas: React.FC<{ n: number; l: number; a: number; semente: string }> = ({ n, l, a, semente }) => (
  <>
    {Array.from({ length: n }).map((_, i) => {
      const r = 1.5 + random(`${semente}r${i}`) * 3.5;
      return (
        <div
          key={i}
          style={{
            position: "absolute",
            left: random(`${semente}x${i}`) * l,
            top: random(`${semente}y${i}`) * a,
            width: r * 2,
            height: r * 2,
            borderRadius: r,
            backgroundColor: OURO_CLARO,
            opacity: 0.15 + random(`${semente}o${i}`) * 0.55,
            boxShadow: `0 0 ${r * 4}px rgba(247,219,138,0.8)`,
          }}
        />
      );
    })}
  </>
);

export const BannerYoutube: React.FC = () => {
  const carimbos: [string, number, number, number, number, number][] = [
    // texto, x, y, giro, tamanho, opacidade (fora da faixa central, ou bem apagados atrás dela)
    ["MT 16,18", 640, 150, -8, 54, 0.32],
    ["CATECISMO 1733", 1080, 300, 5, 48, 0.24],
    ["JO 20,22-23", 1650, 140, -4, 56, 0.3],
    ["GN 3,5", 2000, 330, 7, 50, 0.24],
    ["RM 7,19", 700, 1050, 6, 52, 0.3],
    ["CATECISMO 405", 1120, 1210, -5, 46, 0.24],
    ["LC 22,32", 1600, 1080, -7, 54, 0.3],
    ["CATECISMO 1461", 1920, 1240, 4, 44, 0.22],
  ];
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 60% at 50% 50%, #2C2338 0%, ${NOITE} 58%, #09070D 100%)`, overflow: "hidden" }}>
      {/* feixes de luz de vitral */}
      <AbsoluteFill style={{ background: "conic-gradient(from 200deg at 50% -10%, rgba(255,240,200,0) 0deg, rgba(255,240,200,0.06) 8deg, rgba(255,240,200,0) 16deg, rgba(255,240,200,0.05) 26deg, rgba(255,240,200,0) 34deg, rgba(255,240,200,0.06) 44deg, rgba(255,240,200,0) 52deg)" }} />
      {/* vitrais nas laterais (aparecem no computador e na TV) */}
      <Vitral x={150} y={210} l={340} a={1020} semente="esq" />
      <Vitral x={2070} y={210} l={340} a={1020} semente="dir" />
      <Particulas n={170} l={2560} a={1440} semente="p" />
      {carimbos.map(([t, x, y, g, tam, op], i) => (
        <Carimbo key={i} texto={t} x={x} y={y} giro={g} tam={tam} op={op} />
      ))}
      {/* véu escuro só no miolo da faixa (os vitrais das laterais continuam acesos no computador) */}
      <div style={{ position: "absolute", left: 470, width: 1620, top: 470, height: 500, background: "radial-gradient(ellipse 52% 50% at 50% 50%, rgba(14,11,20,0.9) 0%, rgba(14,11,20,0.85) 62%, rgba(14,11,20,0) 100%)" }} />
      {/* filetes dourados que marcam a faixa, como as faixas dos títulos dos vídeos */}
      <div style={{ position: "absolute", left: 560, right: 560, top: 512, height: 3, background: `linear-gradient(90deg, rgba(233,185,73,0), ${OURO}, rgba(233,185,73,0))`, opacity: 0.8 }} />
      <div style={{ position: "absolute", left: 560, right: 560, top: 926, height: 3, background: `linear-gradient(90deg, rgba(233,185,73,0), ${OURO}, rgba(233,185,73,0))`, opacity: 0.8 }} />

      {/* área segura (x 507 a 2053, y 508 a 932): símbolo, nome, cores litúrgicas, carimbo e o bordão */}
      <div style={{ position: "absolute", left: 590, top: 536, filter: "drop-shadow(0 0 30px rgba(233,185,73,0.55))" }}>
        <Simbolo conceito={CONCEITO_OFICIAL} tamanho={270} id="banner" brilho />
      </div>
      <div style={{ position: "absolute", left: 892, top: 552, fontFamily: SERIFA, fontWeight: 700, lineHeight: 1.0, whiteSpace: "nowrap" }}>
        <div style={{ fontSize: 112, letterSpacing: "0.12em", color: CREME, textShadow: "0 6px 26px rgba(0,0,0,0.7)" }}>NARRADOR</div>
        <div style={{ fontSize: 112, letterSpacing: "0.12em", color: OURO, textShadow: "0 0 30px rgba(233,185,73,0.35), 0 6px 26px rgba(0,0,0,0.7)" }}>CATÓLICO</div>
        <div style={{ display: "flex", gap: 12, marginTop: 18 }}>
          {LITURGICAS.map((c, i) => (
            <div key={i} style={{ width: 112, height: 12, borderRadius: 6, backgroundColor: c, border: "2px solid rgba(233,185,73,0.85)" }} />
          ))}
        </div>
      </div>
      <div style={{ position: "absolute", left: 1748, top: 600, width: 290, transform: "rotate(-6deg)", fontFamily: SERIFA, fontWeight: 700, textAlign: "center", color: OURO, border: `5px double ${OURO}`, padding: "12px 0 8px", backgroundColor: "rgba(20,17,28,0.85)", boxShadow: "0 12px 30px rgba(0,0,0,0.5)", whiteSpace: "nowrap" }}>
        <div style={{ fontSize: 25, letterSpacing: "0.1em" }}>A FÉ CATÓLICA</div>
        <div style={{ fontSize: 22, letterSpacing: "0.18em", color: OURO_CLARO, marginTop: 4 }}>EM HISTÓRIAS</div>
      </div>
      {/* o bordão, no estilo da legenda karaokê dos vídeos (palavra em destaque dourada) */}
      <div style={{ position: "absolute", left: 507, width: 1546, top: 850, display: "flex", justifyContent: "center" }}>
        <div style={{ fontFamily: LEGENDA, fontWeight: 800, fontSize: 44, letterSpacing: "0.02em", color: CREME, whiteSpace: "nowrap", textShadow: "0 3px 0 rgba(0,0,0,0.85), 0 0 18px rgba(0,0,0,0.8)" }}>
          E FOI ASSIM QUE EU APRENDI. E AGORA <span style={{ color: OURO }}>VOCÊ</span> TAMBÉM.
        </div>
      </div>
    </AbsoluteFill>
  );
};

/** Imagem de perfil do YouTube (exibida redonda): o símbolo com brilho, centrado no círculo. */
export const AvatarYoutube: React.FC = () => (
  <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center", background: `radial-gradient(circle at 50% 44%, #2A2236 0%, ${NOITE} 60%, #0B0910 100%)` }}>
    <div style={{ marginTop: 12, filter: "drop-shadow(0 0 26px rgba(233,185,73,0.5))" }}>
      <Simbolo conceito={CONCEITO_OFICIAL} tamanho={560} id="avatar-yt" brilho />
    </div>
  </AbsoluteFill>
);

/** Marca-d'água dos vídeos (YouTube pede 150 x 150, PNG): símbolo dourado num disco escuro translúcido,
 * legível sobre cenas claras e escuras. Renderizada em 600 x 600 e reduzida. */
export const MarcaDagua: React.FC = () => (
  <AbsoluteFill style={{ display: "flex", alignItems: "center", justifyContent: "center" }}>
    <div style={{ width: 580, height: 580, borderRadius: 290, backgroundColor: "rgba(20,17,28,0.62)", border: `10px solid rgba(233,185,73,0.9)`, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ marginTop: 18 }}>
        <Simbolo conceito={CONCEITO_OFICIAL} tamanho={430} id="marca-dagua" espessura={20} />
      </div>
    </div>
  </AbsoluteFill>
);
