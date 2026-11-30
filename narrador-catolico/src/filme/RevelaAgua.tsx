// Revelação "como água penetrando o tecido" (ep. 3, árvore genealógica, pedido do autor em 30/11):
// o papel de parede vazio (`base`) está na tela e o desenho completo vai surgindo de baixo para cima, com a
// frente irregular e fibrosa de uma mancha de umidade e uma faixa um pouco mais escura de papel molhado na borda.
// Tudo em SVG (máscara com turbulência e deslocamento), sem WebGL: roda no render sem placa de vídeo.
import React, { useEffect, useState } from "react";
import { continueRender, delayRender, Easing, interpolate, useCurrentFrame } from "remotion";

const L = 1080;
const A = 1920;

export const RevelaAgua: React.FC<{ chave: string; imagem: string; base: string; quadros: number; ate: number }> = ({ chave, imagem, base, quadros, ate }) => {
  const f = useCurrentFrame();
  // o <image> do SVG não avisa o Remotion quando carrega: segura o quadro até as duas imagens estarem prontas
  const [espera] = useState(() => delayRender(`revela ${chave}`));
  useEffect(() => {
    let faltam = 2;
    const pronto = () => {
      faltam -= 1;
      if (faltam === 0) continueRender(espera);
    };
    for (const src of [imagem, base]) {
      const im = new Image();
      im.onload = pronto;
      im.onerror = pronto;
      im.src = src;
    }
  }, [espera, imagem, base]);
  const t = interpolate(f, [0, Math.max(1, quadros * ate)], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.sin) });
  // a frente sai de baixo da tela e passa do topo no fim (a margem cobre a ondulação da borda)
  const y = interpolate(t, [0, 1], [A + 40, -300]);
  const id = chave.replace(/[^a-zA-Z0-9]/g, "");
  const semente = 7;
  return (
    <svg width="100%" height="100%" viewBox={`0 0 ${L} ${A}`} preserveAspectRatio="xMidYMid slice" style={{ position: "absolute", inset: 0 }}>
      <defs>
        {/* borda orgânica: ruído grosso (manchas) + fino (fibras do papel) deslocando a frente */}
        <filter id={`fibra${id}`} x="-20%" y="-20%" width="140%" height="140%">
          <feTurbulence type="fractalNoise" baseFrequency="0.0045 0.011" numOctaves={4} seed={semente} result="grosso" />
          <feDisplacementMap in="SourceGraphic" in2="grosso" scale={380} xChannelSelector="R" yChannelSelector="G" result="d1" />
          <feTurbulence type="fractalNoise" baseFrequency="0.035 0.07" numOctaves={3} seed={semente + 3} result="fino" />
          <feDisplacementMap in="d1" in2="fino" scale={46} xChannelSelector="G" yChannelSelector="R" />
        </filter>
        <linearGradient id={`revela${id}`} gradientUnits="userSpaceOnUse" x1="0" y1={y - 40} x2="0" y2={y + 60}>
          <stop offset="0" stopColor="#000" />
          <stop offset="1" stopColor="#fff" />
        </linearGradient>
        <linearGradient id={`molhado${id}`} gradientUnits="userSpaceOnUse" x1="0" y1={y - 90} x2="0" y2={y + 110}>
          <stop offset="0" stopColor="#000" />
          <stop offset="0.35" stopColor="#fff" />
          <stop offset="0.6" stopColor="#888" />
          <stop offset="1" stopColor="#000" />
        </linearGradient>
        <mask id={`m${id}`} maskUnits="userSpaceOnUse" x={-200} y={-400} width={L + 400} height={A + 800}>
          <rect x={-200} y={-400} width={L + 400} height={A + 800} fill={`url(#revela${id})`} filter={`url(#fibra${id})`} />
        </mask>
        <mask id={`mm${id}`} maskUnits="userSpaceOnUse" x={-200} y={-400} width={L + 400} height={A + 800}>
          <rect x={-200} y={-400} width={L + 400} height={A + 800} fill={`url(#molhado${id})`} filter={`url(#fibra${id})`} />
        </mask>
      </defs>
      <image href={base} x={0} y={0} width={L} height={A} preserveAspectRatio="xMidYMid slice" />
      <image href={imagem} x={0} y={0} width={L} height={A} preserveAspectRatio="xMidYMid slice" mask={`url(#m${id})`} />
      {/* papel molhado na frente da mancha: mais escuro e quente, some quando a frente passa */}
      {t > 0 && t < 1 && (
        <rect x={0} y={0} width={L} height={A} fill="#5B3A17" opacity={0.2} mask={`url(#mm${id})`} style={{ mixBlendMode: "multiply" }} />
      )}
    </svg>
  );
};
