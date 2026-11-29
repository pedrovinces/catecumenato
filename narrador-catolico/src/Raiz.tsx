import React from "react";
import { Composition, Still } from "remotion";
import { Episodio, type PropsEpisodio } from "./Episodio";
import { Filme, type PropsFilme } from "./filme/Filme";
import { resolverPlanos } from "./filme/planos";
import { Capa, type PropsCapa } from "./filme/Capa";
import { PranchaMarca } from "./marca/PranchaMarca";
import { MarcaAvatar, MarcaEmpilhada, MarcaHorizontal, MarcaPerfil, MarcaSimbolo } from "./marca/Exportar";
import { AvatarYoutube, BannerYoutube, MarcaDagua } from "./marca/CanalYoutube";
import clipes from "./clipes-disponiveis.json";
import { EPISODIOS } from "./episodios";
import { resolverLinha, FPS, LARGURA, ALTURA } from "./lib/linha-do-tempo";
import { PranchaLogos } from "./Logos";
import { QuadrosEstilo, type PropsEstilo } from "./estilo/QuadrosEstilo";
import { TestePadre } from "./teste/TestePadre";
import { TestePadreLP } from "./teste/TestePadreLP";

export const Raiz: React.FC = () => (
  <>
    {Object.keys(EPISODIOS)
      .filter((codigo) => EPISODIOS[codigo].planos)
      .map((codigo) => (
        <Composition
          key={codigo}
          id={codigo}
          component={Filme}
          fps={FPS}
          width={LARGURA}
          height={ALTURA}
          durationInFrames={300}
          defaultProps={{ codigo, audio: true, legenda: true } as PropsFilme}
          calculateMetadata={({ props }) => {
            const ep = EPISODIOS[props.codigo];
            const linha = resolverLinha(ep.roteiro, ep.tempos);
            const planos = resolverPlanos(ep.planos, linha, (clipes as Record<string, Record<string, number>>)[props.codigo] ?? {});
            const encerramento = (ep.roteiro as { encerramento?: string }).encerramento;
            // acabamento (cor, clarão, desfoque) aprovado em 29/11: ligado nos episódios com roteiro/<cod>-cor.json
            return {
              durationInFrames: linha.duracao,
              props: { ...props, linha, planos, cor: ep.cor as PropsFilme["cor"], acabamento: props.acabamento ?? Boolean(ep.cor), vinhetaExterna: encerramento === "vinheta" },
            };
          }}
        />
      ))}
    {Object.keys(EPISODIOS).map((codigo) => (
      <Composition
        key={`${codigo}-desenho`}
        id={`${codigo}-desenho`}
        component={Episodio}
        fps={FPS}
        width={LARGURA}
        height={ALTURA}
        durationInFrames={300}
        defaultProps={{ codigo, audio: true, legenda: true } as PropsEpisodio}
        calculateMetadata={({ props }) => {
          const ep = EPISODIOS[props.codigo];
          const linha = resolverLinha(ep.roteiro, ep.tempos);
          return { durationInFrames: linha.duracao, props: { ...props, linha } };
        }}
      />
    ))}
    <Still id="Capa" component={Capa} width={1080} height={1920} defaultProps={{ codigo: "ep01", imagem: "p01-espelho", episodio: "01", titulo: "Cores litúrgicas", cores: ["#2E7D32", "#5E2B7E", "#F4EFE2", "#B71C1C", "#E78FB3"], enquadre: { escala: 1.08, x: 0, y: 150 } } as PropsCapa} />
    <Still id="Marca" component={PranchaMarca} width={1800} height={2400} />
    <Still id="MarcaAvatar" component={MarcaAvatar} width={1080} height={1080} />
    <Still id="MarcaPerfil" component={MarcaPerfil} width={1080} height={1080} />
    <Still id="MarcaHorizontal" component={MarcaHorizontal} width={2400} height={800} defaultProps={{ claro: false }} />
    <Still id="MarcaEmpilhada" component={MarcaEmpilhada} width={1600} height={1600} defaultProps={{ claro: false }} />
    <Still id="MarcaSimbolo" component={MarcaSimbolo} width={1024} height={1024} defaultProps={{ cor: "#E9B949" }} />
    <Still id="BannerYoutube" component={BannerYoutube} width={2560} height={1440} />
    <Still id="AvatarYoutube" component={AvatarYoutube} width={800} height={800} />
    <Still id="MarcaDagua" component={MarcaDagua} width={600} height={600} />
    <Still id="Logos" component={PranchaLogos} width={1080} height={1920} />
    <Still id="Estilo" component={QuadrosEstilo} width={1080} height={1920} defaultProps={{ quadro: 1 } as PropsEstilo} />
    <Still id="TestePadre" component={TestePadre} width={1080} height={1920} />
    <Still id="TestePadreLP" component={TestePadreLP} width={1080} height={1920} />
  </>
);
