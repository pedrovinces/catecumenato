// Um plano: o clipe animado (quando existe) ou a imagem parada com movimento de câmera.
import React from "react";
import { AbsoluteFill, Freeze, Img, interpolate, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { cameraNoQuadro, type PlanoQ } from "./planos";
import { RevelaAgua } from "./RevelaAgua";

const COBRIR: React.CSSProperties = { width: "100%", height: "100%", objectFit: "cover" };

/** "Acabamento": usa as cópias com cor igualada por cenário e graduação leve, geradas por scripts/igualar_cor.py
 *  em assets/cor/<cod>/ (ffmpeg; sem WebGL, que no render sem placa de vídeo deixou planos pretos). */
export type Acabamento = { cor: boolean };
const pasta = (tipo: "video" | "img", codigo: string, a?: Acabamento) => (a?.cor ? `cor/${codigo}` : `${tipo}/${codigo}`);

const Clipe: React.FC<{ p: PlanoQ; codigo: string; quadros: number; acabamento?: Acabamento }> = ({ p, codigo, quadros, acabamento }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const disponivel = Math.floor((p.video!.duracao * fps) - p.trecho) - 1;
  // clipe um pouco curto para o plano: desacelera até 68%; mais curto que isso, segura o último quadro
  const taxa = disponivel >= quadros ? 1 : disponivel / quadros >= 0.68 ? disponivel / quadros : 1;
  const video = <OffthreadVideo src={staticFile(`${pasta("video", codigo, acabamento)}/${p.id}.mp4`)} trimBefore={p.trecho} playbackRate={taxa} muted style={COBRIR} />;
  if (taxa === 1 && f >= disponivel) return <Freeze frame={disponivel - 1}>{video}</Freeze>;
  return video;
};

export const Plano: React.FC<{ p: PlanoQ; codigo: string; acabamento?: Acabamento }> = ({ p, codigo, acabamento }) => {
  const f = useCurrentFrame();
  const quadros = p.fim - p.inicio + p.fusao;
  const fAbs = p.inicio - p.fusao + f;
  const opacidade = p.fusao ? interpolate(f, [0, p.fusao], [0, 1], { extrapolateRight: "clamp" }) : 1;
  const img = staticFile(`${pasta("img", codigo, acabamento)}/${p.id}.png`);
  // tranco de câmera numa pancada (porta batendo): oscilação que morre em `quadros`; só o enquadramento treme
  const k = p.tremor ? f - p.fusao - p.tremor.em : -1;
  const forca = p.tremor && k >= 0 && k < p.tremor.quadros ? p.tremor.px * (1 - k / p.tremor.quadros) : 0;
  const tranco = forca ? `translate(${(Math.sin(k * 2.1) * forca).toFixed(2)}px, ${(Math.cos(k * 2.7) * forca * 0.8).toFixed(2)}px) scale(1.03)` : undefined;
  return (
    <AbsoluteFill style={{ opacity: opacidade, overflow: "hidden", transform: tranco }}>
      <AbsoluteFill style={{ transform: cameraNoQuadro(p, fAbs), transformOrigin: "50% 50%" }}>
        {p.video ? (
          <Clipe p={p} codigo={codigo} quadros={quadros} acabamento={acabamento} />
        ) : p.revelar ? (
          <RevelaAgua chave={p.chave} imagem={img} base={staticFile(`img/${codigo}/${p.revelar.base}.png`)} desenho={p.revelar.desenho ? staticFile(`img/${codigo}/${p.revelar.desenho}.png`) : undefined} quadros={quadros} ate={p.revelar.ate} />
        ) : (
          <Img src={img} style={COBRIR} />
        )}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
