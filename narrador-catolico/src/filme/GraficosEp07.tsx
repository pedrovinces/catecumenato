// Grafismos do Ep. 06, "Sinais da Eucaristia", nas duas partes (códigos ep07 e ep08), conforme o storyboard
// (scripts/storyboard_ep07.py): carimbos das fontes no alto à esquerda, rótulos FIGURA / REALIDADE no alto à direita,
// palavras que entram uma a uma, balões e selos de humor (Zzz, CADÊ A COMIDA?, + 5 MINUTINHOS, PRÓXIMO…), o contador
// dos 40 dias e as palavras riscadas do bloco "Levado à perfeição". Coordenadas em px do quadro 1080 x 1920.
import React from "react";
import { interpolate } from "remotion";
import { LEGENDA, SERIFA } from "../lib/fontes";
import { pop } from "../lib/anim";
import { useCena } from "../components/motor/contexto";
import { Balao, CarimboVermelho, saindo } from "./GraficosEp03";

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const AREA_LEG = 1262; // topo da área da legenda (AREA.legendaTopo)
const TOPO = 296; // logo abaixo da interface das redes (AREA.topo = 288)
const SELO = 100;
// Nas cenas da missa, da comunhão e da cruz (pedido do autor, 17/12: "O foco é Jesus eucarístico"), os letreiros
// descem para a faixa logo acima da legenda ou para o céu ao lado da cruz: nada sobre o padre, a hóstia ou o crucificado.
const BAIXO_ROT = AREA_LEG - 150;
const BAIXO_CAR = AREA_LEG - 92; // o rótulo do bloco sai em ~3 s: os carimbos do alto entram depois dele

/** Palavra em caixa escura com borda dourada (ou riscada). */
const Chip: React.FC<{ texto: string; ouro?: boolean; risco?: number; tam?: number }> = ({ texto, ouro = false, risco = 0, tam = 42 }) => (
  <div style={{ position: "relative", fontFamily: SERIFA, fontWeight: 700, fontSize: tam, letterSpacing: "0.06em", color: ouro ? "#1A1424" : "#F2C14E", backgroundColor: ouro ? "#F2C14E" : "rgba(18,13,10,0.8)", border: `3px solid ${ouro ? "#FFF3C4" : "#EBCB86"}`, borderRadius: 10, padding: "8px 18px 6px", whiteSpace: "nowrap", boxShadow: "0 10px 22px rgba(0,0,0,0.45)" }}>
    {texto}
    {risco > 0 && <div style={{ position: "absolute", left: 8, top: "50%", height: 7, width: `calc(${risco * 100}% - 16px)`, background: "#E0241B", borderRadius: 4, transform: "rotate(-4deg)" }} />}
  </div>
);

/** Fileira (ou coluna) de palavras que entram cada uma no seu evento e saem juntas. */
const Fileira: React.FC<{ itens: { texto: string; em: number | undefined; ouro?: boolean; risco?: number }[]; ate: number; top: number; coluna?: boolean; tam?: number }> = ({ itens, ate, top, coluna = false, tam }) => {
  const { f } = useCena();
  const primeiro = itens.find((x) => x.em !== undefined)?.em;
  if (primeiro === undefined || f < primeiro || f >= ate) return null;
  return (
    <div style={{ position: "absolute", top, left: 40, right: 40, display: "flex", flexDirection: coluna ? "column" : "row", flexWrap: "wrap", alignItems: "center", justifyContent: "center", gap: 18, opacity: saindo(f, ate) }}>
      {itens.map((x) =>
        x.em !== undefined && f >= x.em ? (
          <div key={x.texto} style={{ transform: `scale(${pop(f, x.em, 8)})` }}>
            <Chip texto={x.texto} ouro={x.ouro} tam={tam} risco={x.risco !== undefined && f >= x.risco ? interpolate(f - x.risco, [0, 6], [0, 1], clamp) : 0} />
          </div>
        ) : null,
      )}
    </div>
  );
};

/** Coluna de palavras encostada num lado do quadro (deixa o centro livre para quem está no meio). */
const Lado: React.FC<{ itens: { texto: string; em: number | undefined; ouro?: boolean; risco?: number }[]; ate: number; top: number; lado: "esquerda" | "direita"; tam?: number }> = ({ itens, ate, top, lado, tam }) => {
  const { f } = useCena();
  const primeiro = itens.find((x) => x.em !== undefined)?.em;
  if (primeiro === undefined || f < primeiro || f >= ate) return null;
  return (
    <div style={{ position: "absolute", top, [lado === "esquerda" ? "left" : "right"]: lado === "esquerda" ? 36 : 120, display: "flex", flexDirection: "column", alignItems: lado === "esquerda" ? "flex-start" : "flex-end", gap: 14, opacity: saindo(f, ate) }}>
      {itens.map((x) =>
        x.em !== undefined && f >= x.em ? (
          <div key={x.texto} style={{ transform: `scale(${pop(f, x.em, 8)})` }}>
            <Chip texto={x.texto} ouro={x.ouro} tam={tam} risco={x.risco !== undefined && f >= x.risco ? interpolate(f - x.risco, [0, 6], [0, 1], clamp) : 0} />
          </div>
        ) : null,
      )}
    </div>
  );
};

/** Rótulo FIGURA (cinza) ou REALIDADE (dourado), no alto à direita. */
const Rotulo: React.FC<{ texto: string; ouro?: boolean; de: number; ate: number; top?: number; esq?: number }> = ({ texto, ouro = false, de, ate, top = TOPO + 68, esq }) => {
  const { f } = useCena();
  if (f < de || f >= ate) return null;
  return (
    <div style={{ position: "absolute", top, ...(esq !== undefined ? { left: esq } : { right: 96 }), transform: `scale(${pop(f, de, 8)})`, transformOrigin: esq !== undefined ? "left center" : "right center", opacity: saindo(f, ate) }}>
      <div style={{ fontFamily: LEGENDA, fontWeight: 900, fontSize: 26, letterSpacing: "0.08em", whiteSpace: "nowrap", color: ouro ? "#1A1424" : "#FFFFFF", background: ouro ? "#F2C14E" : "rgba(60,56,50,0.88)", border: "3px solid #FFFFFF", borderRadius: 10, padding: "6px 16px" }}>{texto}</div>
    </div>
  );
};

/** Selo amarelo torto, de humor. */
const Selo: React.FC<{ texto: string; de: number; ate: number; x: number; y: number }> = ({ texto, de, ate, x, y }) => {
  const { f } = useCena();
  if (f < de || f >= ate) return null;
  return (
    <div style={{ position: "absolute", left: x, top: y, transform: `rotate(-5deg) scale(${pop(f, de, 8)})`, opacity: saindo(f, ate) }}>
      <div style={{ fontFamily: LEGENDA, fontWeight: 900, fontSize: 38, letterSpacing: "0.06em", color: "#1A1424", background: "#F2C14E", border: "3px solid #FFFFFF", borderRadius: 8, padding: "6px 16px", boxShadow: "0 10px 22px rgba(0,0,0,0.45)", whiteSpace: "nowrap" }}>{texto}</div>
    </div>
  );
};

const BalaoEm: React.FC<{ de: number | undefined; ate: number; texto: string; cx: number; y: number; alvo: [number, number]; tam?: number }> = ({ de, ate, texto, cx, y, alvo, tam = 42 }) => {
  const { f } = useCena();
  if (de === undefined || f < de || f >= ate) return null;
  return <Balao texto={texto} cx={cx} y={y} alvo={alvo} d={f - de} op={saindo(f, ate)} tam={tam} />;
};

// ---------------- parte 1 (ep07) ----------------

const Gancho: React.FC = () => {
  const { f, ev, cena } = useCena();
  if (cena.id !== "gancho") return null;
  const placa = ev("placa") ?? cena.duracao;
  const nao = ev("nao") ?? cena.duracao;
  const cong = ev("titulo") ?? ev("congela") ?? cena.duracao;
  return (
    <>
      <BalaoEm de={6} ate={placa} texto="Zzz…" cx={820} y={430} alvo={[640, 560]} tam={52} />
      {f >= placa && f < cong && (
        <div style={{ position: "absolute", left: 540, top: 430, transform: "translateX(-50%)", opacity: saindo(f, cong) }}>
          <CarimboVermelho texto="HISTÓRIAS ANTIGAS?" d={f - placa} tam={56} giro={-4} />
          {f >= nao && (
            <div style={{ position: "absolute", left: "50%", top: "50%", transform: `translate(-50%, -50%) scale(${interpolate(f - nao, [0, 3, 6], [2, 0.92, 1], clamp)}) rotate(-6deg)`, fontFamily: LEGENDA, fontWeight: 900, fontSize: 190, lineHeight: 1, color: "#E0241B", WebkitTextStroke: "6px #FFFFFF", paintOrder: "stroke fill" }}>✕</div>
          )}
        </div>
      )}
    </>
  );
};

const Esboco: React.FC = () => {
  const { ev, pal, cena } = useCena();
  if (cena.id !== "esboco") return null;
  const deus = pal("Deus fez") - 3;
  return (
    <>
      <Fileira top={430} ate={deus} itens={[{ texto: "ANTIGO · LÁPIS", em: ev("lapis") }, { texto: "NOVO · CORES", em: ev("cores"), ouro: true }]} />
      <Fileira top={420} coluna ate={cena.duracao} itens={[{ texto: "AVISO → PRESENTE", em: ev("aviso") }, { texto: "FIGURA → REALIDADE", em: ev("figura"), ouro: true }]} />
    </>
  );
};

const Tipologia: React.FC = () => {
  const { f, ev, pal, cena } = useCena();
  if (cena.id !== "tipologia") return null;
  const borracha = ev("borracha") ?? cena.duracao;
  return (
    <>
      <Fileira top={700} ate={pal("É quando") - 3} tam={38} itens={[{ texto: "FIGURA", em: ev("t1") }, { texto: "ESBOÇO", em: ev("t2") }, { texto: "SINAL", em: ev("t3") }]} />
      <Fileira top={420} coluna ate={pal("É como uma sombra") - 3} tam={38} itens={[{ texto: "PESSOA", em: ev("q1") }, { texto: "OBJETO", em: ev("q2") }, { texto: "ACONTECIMENTO", em: ev("q3") }, { texto: "INTEIRO NO NOVO", em: ev("q4"), ouro: true }]} />
      <Fileira top={430} ate={pal("O próprio Jesus") - 3} itens={[{ texto: "ANTIGO", em: ev("seta") }, { texto: "↔", em: ev("seta") }, { texto: "NOVO", em: ev("seta"), ouro: true }]} />
      {f >= borracha && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 300, display: "flex", justifyContent: "center", opacity: saindo(f, cena.duracao) }}>
          <CarimboVermelho texto="BORRACHA? ✕" d={f - borracha} tam={50} giro={6} />
        </div>
      )}
    </>
  );
};

const Sermao: React.FC = () => {
  const { f, pal, cena } = useCena();
  if (cena.id !== "tipologia") return null;
  const ini = pal("O próprio Jesus");
  const fim = pal("Ou seja", 2) - 3;
  const lev = pal("levá-los");
  return (
    <>
      {f >= ini + 4 && f < fim && (
        <div style={{ position: "absolute", left: 0, right: 0, top: AREA_LEG - 78, display: "flex", justifyContent: "center", transform: `scale(${pop(f, ini + 4, 8)})`, opacity: saindo(f, fim) }}>
          <div style={{ fontFamily: SERIFA, fontWeight: 700, fontSize: 36, letterSpacing: "0.1em", color: "#F2C14E", backgroundColor: "rgba(18,13,10,0.82)", border: "3px solid #EBCB86", borderRadius: 10, padding: "6px 22px 4px", boxShadow: "0 10px 22px rgba(0,0,0,0.45)" }}>MATEUS 5,17</div>
        </div>
      )}
      {f >= lev && f < fim && (
        <div style={{ position: "absolute", right: 120, top: TOPO + 40, textAlign: "right", transform: `scale(${pop(f, lev, 8)})`, transformOrigin: "right center", opacity: saindo(f, fim), fontFamily: SERIFA, fontWeight: 700, fontSize: 66, lineHeight: 1.05, color: "#FFFFFF", WebkitTextStroke: "3px #2A1D0C", paintOrder: "stroke fill", textShadow: "0 8px 20px rgba(0,0,0,0.6)" }}>
          LEVAR À<br /><span style={{ color: "#F2C14E" }}>PERFEIÇÃO</span>
        </div>
      )}
    </>
  );
};

const Figuras: React.FC = () => {
  const { ev, pal, cena } = useCena();
  if (cena.id !== "figuras") return null;
  const b = pal("já anunciava o Batismo") - 3;
  const i = pal("O povo escolhido") - 3;
  const ig = pal("já anunciava a Igreja") - 3;
  const c = pal("O cordeiro") - 3;
  return (
    <>
      <Rotulo texto="FIGURA" de={0} ate={b} />
      <Rotulo texto="REALIDADE" ouro de={b} ate={i} />
      <Rotulo texto="FIGURA" de={i} ate={ig} />
      <Rotulo texto="REALIDADE" ouro de={ig} ate={c} />
      <Fileira top={430} ate={pal("o centro") - 3} tam={38} itens={[{ texto: "CORDEIRO", em: ev("c1") }, { texto: "PROFETA", em: ev("c1") }, { texto: "REI", em: ev("c1") }]} />
    </>
  );
};

const Parte2: React.FC = () => {
  const { f, ev, cena } = useCena();
  if (cena.id !== "parte2") return null;
  const q = ev("interrogacao") ?? cena.duracao;
  const c = ev("cartao") ?? cena.duracao;
  return (
    <>
      {f >= q && f < c && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 560, textAlign: "center", transform: `scale(${pop(f, q, 10)})`, opacity: saindo(f, c), fontFamily: SERIFA, fontWeight: 700, fontSize: 320, lineHeight: 1, color: "#F2C14E", WebkitTextStroke: "8px #3A2A0E", paintOrder: "stroke fill", textShadow: "0 14px 30px rgba(0,0,0,0.55)" }}>?</div>
      )}
      {f >= c && (
        <div style={{ position: "absolute", left: 130, right: 130, top: 830, transform: `translateX(${interpolate(f - c, [0, 10], [500, 0], clamp)}px)`, opacity: saindo(f, cena.duracao) }}>
          <div style={{ background: "rgba(18,13,10,0.86)", border: "4px double #EBCB86", borderRadius: 16, padding: "14px 24px", textAlign: "center", boxShadow: "0 14px 30px rgba(0,0,0,0.5)" }}>
            <div style={{ fontFamily: LEGENDA, fontWeight: 900, fontSize: 34, letterSpacing: "0.12em", color: "#EBCB86" }}>PARTE 2</div>
            <div style={{ fontFamily: SERIFA, fontWeight: 700, fontSize: 52, color: "#FFFFFF", marginTop: 4 }}>O pão que veio antes</div>
            <div style={{ fontFamily: LEGENDA, fontWeight: 800, fontSize: 32, letterSpacing: "0.08em", color: "#F2C14E", marginTop: 10 }}>O MANÁ · O PÃO DE ELIAS</div>
          </div>
        </div>
      )}
    </>
  );
};

// ---------------- parte 2 (ep08) ----------------

const Retomada: React.FC = () => {
  const { ev, pal, cena } = useCena();
  if (cena.id !== "retomada") return null;
  const hoje = Math.min(pal("Hoje") - 3, ev("congela") ?? cena.duracao);
  return (
    <>
      <Selo texto="NA PARTE 1…" de={SELO} ate={hoje} x={60} y={TOPO} />
      <Fileira top={430} ate={hoje} itens={[{ texto: "ANTIGO · LÁPIS", em: ev("lapis") }, { texto: "NOVO · CORES", em: ev("cores"), ouro: true }]} />
    </>
  );
};

const Mana: React.FC = () => {
  const { ev, pal, cena } = useCena();
  if (cena.id !== "mana") return null;
  const umdia = ev("umdia") ?? cena.duracao;
  const sempre = pal("O pão de Jesus") - 3;
  return (
    <>
      <BalaoEm de={ev("cade")} ate={pal("E Deus respondeu") - 3} texto="CADÊ A COMIDA?" cx={720} y={430} alvo={[560, 620]} />
      <BalaoEm de={ev("pergunta")} ate={pal("Era um pão") - 3} texto="QUE É ISTO?" cx={700} y={420} alvo={[560, 640]} tam={48} />
      <Fileira top={590} ate={pal("Era um pão") - 3} itens={[{ texto: "= MANÁ", em: ev("mana"), ouro: true }]} />
      <Lado lado="esquerda" top={TOPO + 10} ate={pal("Guarde essa imagem") - 3} tam={56} itens={[{ texto: "DO ALTO", em: ev("g1") }, { texto: "DE GRAÇA", em: ev("g2") }, { texto: "TODOS OS DIAS", em: ev("g3"), ouro: true }]} />
      <Selo texto="SÉCULOS DEPOIS" de={ev("seculos") ?? cena.duracao} ate={pal("Eu sou") - 3} x={600} y={TOPO + 20} />
      <Fileira top={430} ate={sempre} itens={[{ texto: "POR UM DIA", em: umdia }]} />
      <Lado lado="direita" top={BAIXO_ROT - 10} ate={cena.duracao} tam={38} itens={[{ texto: "PARA SEMPRE", em: ev("sempre"), ouro: true }]} />
    </>
  );
};

const Elias: React.FC = () => {
  const { f, ev, pal, cena } = useCena();
  if (cena.id !== "elias") return null;
  const zzz = ev("zzz") ?? cena.duracao;
  const volta = pal("O anjo voltou") - 3;
  const dias = ev("dias") ?? cena.duracao;
  const fimDias = ev("dias40") ?? cena.duracao;
  const n = Math.max(1, Math.min(40, Math.round(interpolate(f, [dias, fimDias], [1, 40], clamp))));
  return (
    <>
      <Lado lado="direita" top={TOPO + 10} ate={pal("Foi então") - 3} tam={40} itens={[{ texto: "SEM FORÇA", em: ev("s1") }, { texto: "SEM COMPANHIA", em: ev("s2") }, { texto: "SEM FUTURO", em: ev("s3") }]} />
      <BalaoEm de={ev("levanta")} ate={pal("Elias abriu") - 3} texto="LEVANTA-TE E COME" cx={360} y={470} alvo={[690, 540]} />
      <BalaoEm de={zzz} ate={volta} texto="Zzz…" cx={300} y={600} alvo={[420, 780]} tam={52} />
      <Selo texto="+ 5 MINUTINHOS" de={zzz + 6} ate={volta} x={50} y={TOPO + 130} />
      <BalaoEm de={ev("levanta2")} ate={pal("E o texto diz") - 3} texto={"LEVANTA-TE E COME:\nTENS UM LONGO CAMINHO"} cx={350} y={470} alvo={[690, 540]} tam={38} />
      {f >= dias && (
        <div style={{ position: "absolute", top: TOPO + 4, right: 124, transform: `scale(${n === 40 ? interpolate(f - fimDias, [0, 4, 9], [1, 1.3, 1], clamp) : 1})`, transformOrigin: "right center", opacity: saindo(f, cena.duracao) }}>
          <div style={{ fontFamily: LEGENDA, fontWeight: 900, fontSize: 40, color: "#FFFFFF", background: n === 40 ? "#1E7A3E" : "rgba(18,13,10,0.85)", border: "4px solid #FFFFFF", borderRadius: 14, padding: "8px 20px", fontVariantNumeric: "tabular-nums" }}>DIA {n}</div>
        </div>
      )}
      <Selo texto="1 REFEIÇÃO · 40 DIAS" de={fimDias} ate={cena.duracao} x={60} y={TOPO + 90} />
    </>
  );
};

const Eucaristia: React.FC = () => {
  const { pal, cena } = useCena();
  if (cena.id !== "eucaristia") return null;
  const e = pal("É exatamente") - 3;
  return (
    <>
    </>
  );
};

/** Na cruz, os letreiros ficam no céu, abaixo dos braços, dos dois lados do corpo. */
const CRUZ_Y = 960;

const Perfeicao: React.FC = () => {
  const { f, ev, pal, cena } = useCena();
  if (cena.id !== "perfeicao") return null;
  const cruz = pal("Jesus levou") - 3;
  const repara = pal("E repara") - 3;
  const porisso = pal("Por isso") - 3;
  const sempre = pal("uma vez para sempre");
  const x1 = ev("x1"), x2 = ev("x2"), x3 = ev("x3"), mesmo = ev("mesmo");
  return (
    <>
      <BalaoEm de={ev("folga")} ate={cruz} texto="PRÓXIMO…" cx={330} y={560} alvo={[600, 700]} tam={46} />
      {f >= sempre && f < porisso && (
        <div style={{ position: "absolute", right: 70, top: CRUZ_Y + 62, textAlign: "right", transform: `scale(${pop(f, sempre, 8)})`, transformOrigin: "right center", opacity: saindo(f, porisso), fontFamily: SERIFA, fontWeight: 700, fontSize: 58, lineHeight: 1.05, color: "#FFFFFF", WebkitTextStroke: "3px #2A1D0C", paintOrder: "stroke fill", textShadow: "0 8px 20px rgba(0,0,0,0.6)" }}>
          UMA VEZ<br /><span style={{ color: "#F2C14E" }}>PARA<br />SEMPRE</span>
        </div>
      )}
      <Lado lado="esquerda" top={870} ate={mesmo !== undefined ? mesmo + 6 : repara} tam={30} itens={[
        { texto: "MORRE DE NOVO", em: x1, risco: x1 !== undefined ? x1 + 10 : undefined },
        { texto: "SACRIFÍCIO NOVO", em: x2, risco: x2 !== undefined ? x2 + 10 : undefined },
      ]} />
      <Lado lado="direita" top={870} ate={mesmo !== undefined ? mesmo + 6 : repara} tam={30} itens={[
        { texto: "COMPLEMENTO", em: x3, risco: x3 !== undefined ? x3 + 10 : undefined },
      ]} />
      {mesmo !== undefined && f >= mesmo && f < repara && (
        <div style={{ position: "absolute", left: 0, right: 0, top: 880, display: "flex", justifyContent: "center", opacity: saindo(f, repara) }}>
          <div style={{ transform: `rotate(-6deg) scale(${interpolate(f - mesmo, [0, 3, 5, 7], [2.6, 0.9, 1.04, 1], clamp)})`, opacity: interpolate(f - mesmo, [0, 1], [0, 1], clamp), fontFamily: SERIFA, fontWeight: 700, fontSize: 82, lineHeight: 1.0, letterSpacing: "0.05em", textAlign: "center", color: "#1A1424", background: "#F2C14E", border: "7px double #1A1424", outline: "4px solid #FFF3C4", borderRadius: 12, padding: "14px 30px 10px", boxShadow: "0 18px 40px rgba(0,0,0,0.6)", whiteSpace: "nowrap" }}>
            O MESMO<br />SACRIFÍCIO
          </div>
        </div>
      )}
      <Fileira top={372} coluna ate={pal("É Ele mesmo") + 12} tam={40} itens={[
        { texto: "SÍMBOLO", em: ev("y1"), risco: (ev("y1") ?? 0) + 10 },
        { texto: "SIMPLES LEMBRANÇA", em: ev("y2"), risco: (ev("y2") ?? 0) + 12 },
      ]} />
    </>
  );
};

/** Carimbos das fontes, no alto à esquerda. */
const CARIMBOS: { cena: string; palavra: string; ate?: string; ateOc?: number; texto: string; dir?: boolean; y?: number; quebra?: boolean }[] = [
  { cena: "tipologia", palavra: "A Igreja dá", ate: "É quando", texto: "CATECISMO 128" },
  { cena: "tipologia", palavra: "Há uma frase", ate: "Ou seja", texto: "SANTO AGOSTINHO · CATECISMO 129" },
  { cena: "figuras", palavra: "já anunciava o Batismo", ate: "O povo escolhido", texto: "CATECISMO 1221" },
  { cena: "figuras", palavra: "já anunciava a Igreja", ate: "O cordeiro", texto: "CATECISMO 762" },
  { cena: "figuras", palavra: "O cordeiro", ate: "o profeta", texto: "ÊXODO 12 · CATECISMO 608" },
  { cena: "figuras", palavra: "o rei ungido", ate: "todos apontavam", texto: "CATECISMO 436" },
  { cena: "mana", palavra: "murmurar", ate: "E Deus respondeu", texto: "ÊXODO 16" },
  { cena: "mana", palavra: "E Deus respondeu", ate: "Toda manhã", texto: "ÊXODO 16,4" },
  { cena: "mana", palavra: "Toda manhã", ate: "O povo olhava", texto: "ÊXODO 16,14" },
  { cena: "mana", palavra: "O povo olhava", ate: "Era um pão", texto: "ÊXODO 16,15 · 31" },
  { cena: "mana", palavra: "Eu sou", ate: "O maná alimentava", texto: "JOÃO 6,51", dir: true },
  { cena: "mana", palavra: "O pão de Jesus", texto: "CATECISMO 1094", y: BAIXO_CAR },
  { cena: "elias", palavra: "Fugiu", ate: "Foi então", texto: "1 REIS 19,4" },
  { cena: "elias", palavra: "Elias abriu", ate: "Comeu", texto: "1 REIS 19,6" },
  { cena: "elias", palavra: "O anjo voltou", ate: "E o texto diz", texto: "1 REIS 19,5-7" },
  { cena: "elias", palavra: "E o texto diz", texto: "1 REIS 19,8" },
  { cena: "eucaristia", palavra: "É exatamente", ate: "uma vida inteira", texto: "ECCLESIA DE EUCHARISTIA 61", y: BAIXO_CAR },
  { cena: "perfeicao", palavra: "Todo dia", ate: "Jesus levou", texto: "HEBREUS 10,11" },
  { cena: "perfeicao", palavra: "Jesus levou", ate: "Por isso", texto: "HEBREUS 10,10-12 · CATECISMO 614", y: CRUZ_Y, quebra: true },
  { cena: "perfeicao", palavra: "Por isso", ate: "E repara", texto: "CATECISMO 1366 · 1367", y: BAIXO_CAR },
  { cena: "perfeicao", palavra: "E repara", texto: "CATECISMO 1374", dir: true },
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
          <div key={c.texto} style={{ position: "absolute", top: c.y ?? TOPO + 2, ...(c.dir ? { right: 120 } : { left: c.quebra ? 30 : 56 }), transform: `rotate(-4deg) scale(${escala})`, transformOrigin: c.dir ? "right center" : "left center", opacity: saindo(f, fim) }}>
            <div style={{ fontFamily: SERIFA, fontWeight: 700, fontSize: 34, letterSpacing: "0.08em", color: "#F2C14E", backgroundColor: "rgba(18,13,10,0.8)", border: "4px double #EBCB86", padding: "8px 20px 6px", boxShadow: "0 10px 24px rgba(0,0,0,0.45)", whiteSpace: c.quebra ? "pre" : "nowrap", lineHeight: 1.2 }}>{c.quebra ? c.texto.replace(" · ", "\n") : c.texto}</div>
          </div>
        );
      })}
    </>
  );
};

export const GraficosEp07: React.FC = () => (
  <>
    <Gancho />
    <Esboco />
    <Tipologia />
    <Sermao />
    <Figuras />
    <Parte2 />
    <Retomada />
    <Mana />
    <Elias />
    <Eucaristia />
    <Perfeicao />
    <Carimbos />
  </>
);
