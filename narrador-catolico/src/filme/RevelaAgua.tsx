// Revelação "como água penetrando o tecido" (ep. 3, árvore genealógica, pedidos do autor em 30/11):
// o papel de parede vazio (`base`) está na tela e o desenho completo vai surgindo de baixo para cima, mas
// não numa linha reta: a umidade sobe em línguas e manchas arredondadas, cada parte numa altura, como líquido
// subindo pelas fibras (ruído orgânico somado a uma rampa vertical, com um limiar que desce no tempo).
// Logo à frente do desenho, o papel escurece um pouco, molhado. Tudo em filtros SVG, sem WebGL.
import React, { useEffect, useState } from "react";
import { continueRender, delayRender, Easing, interpolate, useCurrentFrame } from "remotion";

const L = 1080;
const A = 1920;
const NITIDEZ = 60; // quanto maior, mais seca a borda da mancha

/** Campo "umidade": rampa (1 embaixo, 0 em cima) + ruído alongado na vertical; acende onde passa do limiar. */
const Filtro: React.FC<{ id: string; limiar: number }> = ({ id, limiar }) => {
  const b = 0.5 - NITIDEZ * limiar; // saída = NITIDEZ * (campo - limiar) + 0,5, presa entre 0 e 1
  return (
    <filter id={id} x={0} y={0} width={L} height={A} filterUnits="userSpaceOnUse" colorInterpolationFilters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.0042 0.0016" numOctaves={4} seed={11} result="ruido" />
      <feColorMatrix in="ruido" type="matrix" values="1 0 0 0 0  1 0 0 0 0  1 0 0 0 0  0 0 0 0 1" result="r" />
      <feTurbulence type="fractalNoise" baseFrequency="0.018 0.018" numOctaves={2} seed={23} result="fino" />
      <feColorMatrix in="fino" type="matrix" values="1 0 0 0 0  1 0 0 0 0  1 0 0 0 0  0 0 0 0 1" result="f" />
      <feComposite in="SourceGraphic" in2="r" operator="arithmetic" k1={0} k2={1} k3={0.5} k4={-0.25} result="s1" />
      <feComposite in="s1" in2="f" operator="arithmetic" k1={0} k2={1} k3={0.08} k4={-0.04} result="campo" />
      <feComponentTransfer in="campo">
        <feFuncR type="linear" slope={NITIDEZ} intercept={b} />
        <feFuncG type="linear" slope={NITIDEZ} intercept={b} />
        <feFuncB type="linear" slope={NITIDEZ} intercept={b} />
        <feFuncA type="linear" slope={0} intercept={1} />
      </feComponentTransfer>
    </filter>
  );
};

export const RevelaAgua: React.FC<{ chave: string; imagem: string; base: string; desenho?: string; quadros: number; ate: number }> = ({ chave, imagem, base, desenho, quadros, ate }) => {
  const f = useCurrentFrame();
  // o <image> do SVG não avisa o Remotion quando carrega: segura o quadro até as duas imagens estarem prontas
  const [espera] = useState(() => delayRender(`revela ${chave}`));
  useEffect(() => {
    const fontes = desenho ? [imagem, base, desenho] : [imagem, base];
    let faltam = fontes.length;
    const pronto = () => {
      faltam -= 1;
      if (faltam === 0) continueRender(espera);
    };
    for (const src of fontes) {
      const im = new Image();
      im.onload = pronto;
      im.onerror = pronto;
      im.src = src;
    }
  }, [espera, imagem, base, desenho]);
  const t = interpolate(f, [0, Math.max(1, quadros * ate)], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) });
  // campo vai de ~-0,1 (topo) a ~1,1 (base); o ruído varia quase só na horizontal, então a frente sobe
  // inteira e ligada (sem ilhas soltas), com lobos arredondados de alturas diferentes
  const limiar = interpolate(t, [0, 1], [1.12, -0.2]);
  const id = chave.replace(/[^a-zA-Z0-9]/g, "");
  return (
    <svg width="100%" height="100%" viewBox={`0 0 ${L} ${A}`} preserveAspectRatio="xMidYMid slice" style={{ position: "absolute", inset: 0 }}>
      <defs>
        <linearGradient id={`rampa${id}`} gradientUnits="userSpaceOnUse" x1="0" y1={0} x2="0" y2={A}>
          <stop offset="0" stopColor="#000" />
          <stop offset="1" stopColor="#fff" />
        </linearGradient>
        <Filtro id={`seco${id}`} limiar={limiar} />
        <Filtro id={`molhado${id}`} limiar={limiar - 0.035} />
        <mask id={`m${id}`} maskUnits="userSpaceOnUse" x={0} y={0} width={L} height={A}>
          <rect x={0} y={0} width={L} height={A} fill={`url(#rampa${id})`} filter={`url(#seco${id})`} />
        </mask>
        <mask id={`mm${id}`} maskUnits="userSpaceOnUse" x={0} y={0} width={L} height={A}>
          <rect x={0} y={0} width={L} height={A} fill={`url(#rampa${id})`} filter={`url(#molhado${id})`} />
        </mask>
        {/* só onde há desenho (árvore, galhos, medalhões, raízes): o papel em volta fica neutro, nem molha nem muda */}
        {desenho && (
          <mask id={`d${id}`} maskUnits="userSpaceOnUse" x={0} y={0} width={L} height={A}>
            <image href={desenho} x={0} y={0} width={L} height={A} preserveAspectRatio="xMidYMid slice" />
          </mask>
        )}
      </defs>
      <image href={base} x={0} y={0} width={L} height={A} preserveAspectRatio="xMidYMid slice" />
      {/* papel molhado um passo à frente da pintura: mais escuro e quente (fica escondido sob o desenho) */}
      <g mask={desenho ? `url(#d${id})` : undefined}>
        {t > 0 && t < 1 && <rect x={0} y={0} width={L} height={A} fill="#6A4520" opacity={0.3} mask={`url(#mm${id})`} style={{ mixBlendMode: "multiply" }} />}
        <image href={imagem} x={0} y={0} width={L} height={A} preserveAspectRatio="xMidYMid slice" mask={`url(#m${id})`} />
      </g>
    </svg>
  );
};
