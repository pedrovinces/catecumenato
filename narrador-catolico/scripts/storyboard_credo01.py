#!/usr/bin/env python3
"""Uso: python3 -I scripts/storyboard_credo01.py

Gera docs/credo01-storyboard.html (série "O Credo, frase por frase", Ep. 01 · "Creio em Deus Pai Todo-Poderoso"),
a partir do roteiro do Gustavo, com as imagens de cena do Canva em assets/img/credo01, no visual dos storyboards
anteriores. PDFs: node scripts/storyboard_pdf.cjs (celular 412x915, um plano por página, e A4)."""
import base64
import html
import io
import pathlib
import re

from PIL import Image, ImageEnhance, ImageOps

RAIZ = pathlib.Path(__file__).resolve().parent.parent
IMG = RAIZ / "assets/img/credo01"

css = (RAIZ / "docs/ep03-04-storyboard.html").read_text(encoding="utf-8")
css = css[css.find("<style>") + 7: css.find("</style>")]
css += """
.quadro .x { position: absolute; z-index: 5; color: #FF5A4E; font-weight: 800; font-size: 26px; line-height: 1; text-shadow: 0 0 3px #000; }
.quadro .x.grande { font-size: 64px; }
.quadro .quadro-nat { position: absolute; left: 8%; right: 8%; top: 30%; text-align: center; font-family: var(--serifa); font-weight: 700; font-size: 8px; letter-spacing: 0.08em; line-height: 1.6; color: var(--creme); background: rgba(18,13,10,0.82); border: 1px solid #A8832E; padding: 5px 6px; z-index: 4; }
.quadro .quadro-nat b { color: var(--ouro); font-size: 11px; }
.quadro .slide { position: absolute; z-index: 3; background: #FBF7EF; color: #1A1424; font-weight: 800; font-size: 6px; line-height: 1.3; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; gap: 2px; padding: 2px 4px; }
.quadro .slide b { color: #8A2E22; }
.quadro .slide small { font-size: 4px; font-weight: 700; color: #6B5418; letter-spacing: 0.04em; }
.quadro .contador { position: absolute; right: 6%; top: 4%; z-index: 4; font-family: var(--sans); font-weight: 800; font-size: 8px; letter-spacing: 0.06em; color: #fff; background: rgba(150,22,18,0.92); border: 1px solid #FFD9CF; padding: 3px 6px; }
.quadro .crono { position: absolute; right: 5%; top: 3%; z-index: 4; font-family: var(--sans); font-weight: 800; font-size: 9px; color: #fff; background: rgba(0,0,0,0.72); border: 1px solid #FF8A7E; border-radius: 4px; padding: 2px 5px; font-variant-numeric: tabular-nums; }
.quadro .recorde { position: absolute; right: 5%; top: 11.5%; z-index: 4; font-family: var(--sans); font-weight: 800; font-size: 5.5px; letter-spacing: 0.08em; color: #1A1424; background: #F2C14E; border-radius: 3px; padding: 2px 4px; transform: rotate(-4deg); }
.quadro .carregando { position: absolute; z-index: 5; display: flex; flex-direction: column; align-items: center; gap: 2px; }
.quadro .carregando span { width: 22px; height: 22px; border-radius: 50%; background: rgba(0,0,0,0.55); border: 3px solid rgba(255,255,255,0.25); border-top-color: #fff; border-right-color: #fff; box-shadow: 0 0 4px rgba(0,0,0,0.6); }
.quadro .carregando small { font-family: var(--sans); font-weight: 800; font-size: 5.5px; color: #fff; background: rgba(0,0,0,0.65); border-radius: 3px; padding: 1px 4px; }
.quadro .credo-l { position: absolute; left: 7%; right: 7%; top: 40%; z-index: 4; font-family: var(--serifa); font-size: 7px; line-height: 1.5; color: rgba(246,235,211,0.5); text-align: center; background: rgba(18,13,10,0.78); border: 1px solid rgba(168,131,46,0.6); border-radius: 6px; padding: 5px 4px; }
.quadro .credo-l b { color: var(--ouro); font-size: 8.5px; }
.quadro .interrog { position: absolute; right: 5%; top: 5%; z-index: 4; display: flex; flex-direction: column; align-items: center; gap: 1px; }
.quadro .interrog span { font-family: var(--serifa); font-weight: 700; font-size: 30px; line-height: 1; color: #F2C14E; text-shadow: 0 0 6px rgba(242,193,78,0.85), 0 0 2px #000; }
.quadro .interrog small { font-family: var(--sans); font-weight: 800; font-size: 5.5px; letter-spacing: 0.1em; color: #1A1424; background: #F2C14E; padding: 1px 4px; border-radius: 2px; }
.quadro .prox { position: absolute; left: 10%; right: 10%; top: 80%; z-index: 5; text-align: center; font-family: var(--sans); font-weight: 800; font-size: 6px; letter-spacing: 0.1em; color: #EBCB86; background: rgba(18,13,10,0.9); border: 1px solid #A8832E; border-radius: 6px; padding: 4px 4px; line-height: 1.5; }
.quadro .prox b { display: block; font-family: var(--serifa); font-size: 8.5px; letter-spacing: 0.02em; color: var(--creme); }
.quadro .prox i { font-style: normal; color: #fff; background: rgba(150,22,18,0.92); padding: 0 4px; }
.reuso { font-size: 11px; font-weight: 700; color: var(--apagado); }
.pessoa .fotos img { object-position: 50% 30%; }
.ficha dd.narr { font-family: var(--sans); font-size: 15.5px; font-weight: 600; line-height: 1.45; color: var(--creme); background: rgba(235,203,134,0.08); border-left: 3px solid var(--ouro); border-radius: 4px; padding: 6px 9px; }
.ficha dd.narr em { font-style: italic; font-weight: 500; color: var(--apagado); font-size: 12.5px; }
.nota-plano { font-size: 12px; font-weight: 700; color: #F2C14E; }
.notas { counter-reset: nota; list-style: none; padding: 0; margin: 0; display: flex; flex-direction: column; gap: 12px; }
.notas li { background: var(--noite-2); border: 1px solid var(--linha); border-left: 3px solid #A8832E; border-radius: 10px; padding: 12px 14px; }
.notas li h4 { margin: 0 0 4px; font-size: 15px; }
.notas li h4::before { counter-increment: nota; content: counter(nota) " · "; color: var(--ouro); }
.notas li p { margin: 4px 0; }
.notas li .decide { display: inline-block; font-size: 11px; font-weight: 800; letter-spacing: 0.06em; color: #1A1424; background: #F2C14E; border-radius: 4px; padding: 1px 6px; margin-right: 6px; }
.notas li .feito { display: inline-block; font-size: 11px; font-weight: 800; letter-spacing: 0.06em; color: #fff; background: #1E6B3A; border-radius: 4px; padding: 1px 6px; margin-right: 6px; }
.notas li ul { margin: 6px 0 0; padding-left: 18px; }
.notas li q { color: var(--creme); }
"""

e = html.escape
_cache = {}


def b64(nome, larg, alt=None, recorte=None, efeito=None):
    chave = (nome, larg, alt, recorte, efeito)
    if chave in _cache:
        return _cache[chave]
    im = Image.open(IMG / f"{nome}.png").convert("RGB")
    if recorte:
        w, h = im.size
        im = im.crop(tuple(int(v) for v in (recorte[0] * w, recorte[1] * h, recorte[2] * w, recorte[3] * h)))
    if alt is None:
        alt = int(im.height * larg / im.width)
    im = im.resize((larg, alt), Image.LANCZOS)
    if efeito == "sepia":  # congelamento da série
        cinza = ImageOps.grayscale(im)
        im = ImageOps.colorize(cinza, "#2A1D10", "#F3E2C0", mid="#A9875A")
    elif efeito == "sepia-grafico":  # sépia escurecida, para o texto ler por cima
        cinza = ImageOps.grayscale(im)
        im = ImageEnhance.Brightness(ImageOps.colorize(cinza, "#2A1D10", "#F3E2C0", mid="#A9875A")).enhance(0.55)
    elif efeito == "escuro":
        im = ImageEnhance.Brightness(im).enhance(0.42)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=80, optimize=True)
    _cache[chave] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    return _cache[chave]


# ---------- elenco ----------
# (nome, imagem, recorte (x0, y0, x1, y1) na proporção 4:5, texto, estado)
elenco = [
    ("Davi", "davi-jaleco-ref", (0.15, 0.02, 0.85, 0.514),
     "Protagonista da série do Credo. Uns 20 anos, estudante de medicina, crismado, “católico de domingo”: reza o Credo no automático. "
     "Na faculdade, jaleco branco aberto com as mangas puxadas até o meio do antebraço e crachá azul, sem estetoscópio (o estetoscópio é do colega), "
     "por cima da camisa xadrez verde e azul e da camiseta creme; mochila azul-marinho nas duas alças, terço de madeira no bolso, cabelo crespo curto. "
     "Na missa e no teatro, sem o jaleco. "
     "Faz o caminho da série inteira e diz o bordão.", "NOVO · SÉRIE DO CREDO"),
    ("O colega do laboratório", "colega-ref", (0.15, 0.02, 0.85, 0.514),
     "Caricatura do Gustavo, como o autor pediu: franja escura, barba cheia, olhos que viram meia-lua no sorriso. "
     "Jaleco, estetoscópio, camisa preta, calça cáqui, mochila preta num ombro. Cético, sem deboche: faz a pergunta e, no fim, solta a próxima. "
     "Sem óculos, para não confundir com o Leandro (nota 3).", "NOVO · ESCOLHIDO ENTRE 9 VERSÕES"),
    ("O padre da missa", "padre-ref", (0.15, 0.02, 0.85, 0.514),
     "Padre novo, diferente dos padres dos episódios anteriores: jovem, cabelo preto penteado para o lado, rosto fino, "
     "casula verde do Tempo Comum sobre a alva (nota 9). Celebra a missa do plano 1.", "NOVO"),
    ("Priscila, a madrinha", "c10-teatro-plateia", (0.58, 0.43, 1.0, 0.727),
     "A mesma do Ep. 04. Coordena o catecumenato com o Leandro; no palco, segura o passador de slides na mão direita. "
     "Camisa vermelha lisa: a logo do Catecumenato entra na montagem, centrada. Gag da série: em todo episódio ela chora em algum momento, e o Leandro sempre tem o lenço.", "REFERÊNCIA PRONTA (EP. 04)"),
    ("Leandro, o padrinho", "c10-teatro-plateia", (0.0, 0.40, 0.40, 0.682),
     "O mesmo do Ep. 04. De óculos na formação, fala ao microfone. Meia cabeça mais alto que a Priscila.",
     "REFERÊNCIA PRONTA (EP. 04)"),
    ("Jesus", "c13a-jesus-monte", (0.2, 0.22, 0.8, 0.644),
     "O mesmo dos ep. 2 a 4. Reza ao Pai no alto do monte, ensina o Pai-Nosso aos discípulos; na cruz, com a coroa de espinhos e as chagas (versão moderada aprovada pelo autor em 13/12).",
     "REFERÊNCIA PRONTA"),
    ("São Tomás de Aquino", "c08c-tomas", (0.1, 0.03, 0.9, 0.595),
     "Hábito dominicano branco e preto, o sol no peito, livro na mão esquerda. Ergue a mão direita aberta: cinco dedos, as cinco vias.",
     "NOVO · PLANO 8"),
    ("Santo Agostinho", "c09-agostinho", (0.15, 0.15, 0.85, 0.644),
     "Hábito escuro, barba grisalha, cruz peitoral. Escreve com pena, à luz de vela, a frase das Confissões.", "NOVO · PLANO 9"),
    ("Moisés", "c11-sarca", (0.0, 0.33, 0.55, 0.718),
     "Descalço e de joelhos diante da sarça que arde sem se consumir, as sandálias no chão (Ex 3,5), o braço protegendo o rosto.",
     "NOVO · PLANOS 11 E 12"),
    ("Maria e o anjo Gabriel", "c14-anunciacao", (0.0, 0.15, 1.0, 0.856),
     "A Anunciação: o anjo de pé, com um lírio, estende a mão; Maria ajoelhada, manto azul, mãos no peito.", "NOVO · PLANO 14"),
]
html_elenco = "\n".join(
    f'<div class="pessoa"><div class="fotos"><img alt="{e(n)}" src="{b64(c, 320, 400, r)}"></div><h3>{e(n)}</h3><p>{e(t)}</p><span class="estado">{e(st)}</span></div>'
    for n, c, r, t, st in elenco)

# ---------- planos ----------
# (número, imagem, efeito, bloco, narração (rubricas entre parênteses), legenda curta (HTML), sobreposições (HTML),
#  na tela, movimento, som, tipo, classes extra, nota)
P = [
 ("01", "c01-missa", None, "Gancho", "(desafio) Você reza o Credo todo domingo. (rápido) Sem respirar.",
  "SEM <b>RESPIRAR</b>", '<div class="crono">0:19</div><div class="recorde">RECORDE DA PARÓQUIA</div>',
  "Missa de domingo: o padre novo no altar, de casula verde, mãos postas; a assembleia reza o Credo em ritmo acelerado. No meio dela, o Davi, mãos juntas no automático, olha o relógio da parede. Cronômetro correndo no canto; em “Sem respirar”, ele para em 0:19 e ganha o selo RECORDE DA PARÓQUIA (humor).",
  "Imagem acelerada; o povo fala rápido; os olhos do Davi vão ao relógio.", "Murmúrio de reza acelerado, voz levemente afinada; apito de chegada no recorde.", "clipe", "", ""),
 ("02", "c01-missa", "sepia-grafico", "Gancho", "(devagar) Mas sabe o que está dizendo? Hoje: a primeira frase.",
  "FRASE POR FRASE · <b>1/13</b>",
  '<div class="contador">1/13</div><div class="tit" style="top:16%">O CREDO,<br><b>FRASE POR FRASE</b></div>'
  '<div class="credo-l"><b>Creio em Deus Pai todo-poderoso,</b><br>criador do céu e da terra.<br>E em Jesus Cristo, seu único Filho,<br>nosso Senhor…</div>',
  "Tudo para: a missa congela em sépia. Título da série em serifa, O CREDO, FRASE POR FRASE, e o contador 1/13. O texto do Credo entra apagado e a primeira frase acende.",
  "Congelamento curto em sépia (efeito da série); as linhas do Credo sobem e a primeira acende em dourado.", "Record scratch; a trilha começa, leve.", "grafico", "congela",
  "Contador e divisão das frases: nota 1."),
 ("03", "c03-corredor-terco", None, "Abertura", "(contando um causo) Na faculdade, o colega do Davi vê o terço e solta:",
  "NA <b>FACULDADE</b>", "",
  "Corredor da faculdade, luz de fim de tarde. Os dois de jaleco: o do Davi aberto, com as mangas puxadas e sem estetoscópio. O Davi com a mão direita no bolso e o terço de madeira pendurado para fora, a esquerda na alça da mochila; o colega, de jaleco e estetoscópio, aponta o terço com a caneta azul na mão direita, a esquerda na alça da mochila.",
  "A câmera aproxima devagar dos dois.", "Burburinho de corredor.", "clipe", "", ""),
 ("04", "c04-colega-cetico", None, "Abertura", "(cético) “Você acredita mesmo num Deus que nunca viu?”",
  "NUM DEUS QUE <b>NUNCA VIU?</b>", '<div class="balao" style="left:14%;top:7%">VOCÊ ACREDITA MESMO<br>NUM DEUS QUE NUNCA VIU?</div>',
  "O colega sozinho no quadro, braços cruzados, sobrancelha erguida, meio sorriso. O terço de cima fica livre para o balão.",
  "Ele ergue a sobrancelha e inclina a cabeça.", "Plim curto na pergunta.", "clipe", "", ""),
 ("05", "c05-davi-travou", None, "Abertura", "(seco) O Davi travou.",
  "O DAVI <b>TRAVOU</b>", '<div class="carregando" style="left:66%;top:5%"><span></span><small>carregando…</small></div>',
  "O Davi de olhos arregalados e boca entreaberta, a mão direita meio erguida, o terço pendurado do bolso. Ao lado da cabeça, um ícone de carregando gira sem parar (humor: ele travou como um computador).",
  "Congelamento curto em sépia (efeito da série); o ícone de carregando continua girando.", "Record scratch, a trilha some e um bipe curto de erro.", "imagem", "congela", ""),
 ("06", "c06-teatro-davi", None, "Abertura", "(cúmplice) No domingo, levou a pergunta à Priscila e ao Leandro, que coordenam o catecumenato da paróquia.",
  "COORDENAM O <b>CATECUMENATO</b>",
  '<div class="slide" style="left:28%;right:28%;top:14%;height:8.8%;font-size:5.5px;line-height:1.15;gap:1px;padding:1px 3px"><b>CREIO EM DEUS PAI<br>TODO-PODEROSO</b><small>PARÓQUIA SÃO JUDAS TADEU · CATECUMENATO</small></div>',
  "Teatro da paróquia (o do Ep. 04). O Davi entra pelo corredor entre as poltronas, de costas, mochila nas costas; no palco, o Leandro com o microfone na mão direita e a Priscila acenando com a direita. No telão, na faixa de cima, acima das cabeças: “Creio em Deus Pai Todo-Poderoso”, com rodapé da paróquia e a logo do Catecumenato. A logo também na camisa dos dois (entra na montagem).",
  "O Davi caminha pelo corredor; a Priscila acena do palco.", "Ambiente de auditório, eco leve.", "clipe", "", ""),
 ("07", "c07-chute-escuro", None, "1. Creio", "(firme) Primeiro: “creio” não é “acho”. Fé não é chute no escuro.",
  "“CREIO” NÃO É <b>“ACHO”</b>",
  '<div class="car verm" style="top:6%">ACHO?</div><div class="x" style="left:44%;top:3.5%">✕</div><div class="car" style="top:88%">CATECISMO 157</div>',
  "Placa “ACHO?” com X vermelho; depois o Davi de olhos vendados chuta uma bola num quarto escuro, e o chute também leva X. Catecismo 157: a fé é “mais certa que qualquer conhecimento humano”.",
  "A placa entra e o X carimba; o chute sai torto e o X carimba de novo.", "Carimbo seco, duas vezes.", "clipe", "", ""),
 ("08a", "c08a-universo", None, "1. Creio", "(maravilhado) A razão já chega a Deus: olha a ordem do universo,",
  "A RAZÃO JÁ <b>CHEGA A DEUS</b>", '<div class="car" style="top:88%">RM 1,20 · SL 19,2</div>',
  "Céu estrelado com a galáxia em espiral sobre as montanhas. Na montagem, opção de tela dividida com o 08b (universo em cima, Davi embaixo), como no rascunho do Gustavo; as duas imagens existem separadas.",
  "A câmera sobe às estrelas; a galáxia gira devagar.", "Trilha cresce.", "clipe", "", "Nuance opcional: nota 7."),
 ("08b", "c08b-davi-luz", None, "1. Creio", "e olha para dentro: a consciência, a sede de verdade, o desejo de um amor que não acaba.",
  "OLHA PARA <b>DENTRO</b>", '<div class="rot" style="top:8%">CONSCIÊNCIA · VERDADE · AMOR</div><div class="car" style="top:88%">CATECISMO 31 A 34</div>',
  "O Davi de perfil no escuro, olhos fechados, uma luz acesa no peito. Entram um a um: CONSCIÊNCIA · VERDADE · AMOR.",
  "A câmera mergulha na luz do peito; a luz pulsa a cada palavra.", "Um clique a cada item.", "clipe", "", ""),
 ("08c", "c08c-tomas", None, "1. Creio", "(cúmplice) São Tomás de Aquino contou cinco caminhos.",
  "<b>CINCO</b> CAMINHOS", '<div class="car verm" style="top:58%;left:70%">AS 5 VIAS</div><div class="car" style="top:88%">SUMA TEOLÓGICA I, Q. 2, A. 3</div>',
  "São Tomás de Aquino, de hábito dominicano e o sol no peito, livro na mão esquerda, ergue a mão direita aberta: cinco dedos. O carimbo “AS 5 VIAS” fica no canto, sem explicação (curiosidade proposital do Gustavo).",
  "Ele ergue a mão; o carimbo cai no canto.", "Carimbo seco no fim.", "clipe", "", ""),
 ("09", "c09-agostinho", None, "1. Creio", "(devagar) Santo Agostinho resumiu: “Fizeste-nos para ti, e inquieto está o nosso coração enquanto não repousa em ti.”",
  "SANTO <b>AGOSTINHO</b>",
  '<div class="tit" style="top:6%;font-size:9px">“Fizeste-nos para ti, e inquieto está o nosso coração <b>enquanto não repousa em ti.</b>”</div><div class="car" style="top:88%">CONFISSÕES I,1</div>',
  "Santo Agostinho escreve com pena à luz de vela; a frase em serifa, palavra por palavra, enquanto a narração lê.",
  "Aproximação lenta da pena; a chama da vela tremula.", "Coro suave, sustentado.", "grafico", "", "Tradução e rótulo: nota 6."),
 ("10", "c10-teatro-plateia", None, "1. Creio", "(firme) A Igreja ensina: a razão pode conhecer Deus com certeza. E a fé vai além: crê porque Deus falou.",
  "PORQUE <b>DEUS FALOU</b>",
  '<div class="slide" style="left:11%;right:11%;top:16%;height:22%;font-size:8px"><span><b>RAZÃO</b> → Deus existe</span><span><b>FÉ</b> → Deus falou</span><small>PARÓQUIA SÃO JUDAS TADEU · CATECUMENATO</small></div><div class="car" style="top:3%">CATECISMO 36 · 50 · HB 1,1-2</div>',
  "De volta ao teatro, plateia de costas, o Davi na frente. O Leandro fala ao microfone (mão direita) e abre a esquerda para o telão; a Priscila, com o passador na mão direita, avança o slide. No telão, em dois degraus: RAZÃO → “Deus existe”; FÉ → “Deus falou” (Bíblia aberta com luz).",
  "O Leandro fala ao microfone; a Priscila avança o slide.", "Um clique de passador a cada degrau.", "clipe", "", "Hb 1,1-2 no lugar de Hb 11,6: nota 4."),
 ("11", "c11-sarca", None, "2. Em Deus", "(solene) Em Deus: um só. Que se apresentou a Moisés assim: (devagar) “Eu sou aquele que sou.”",
  "EU SOU <b>AQUELE QUE SOU</b>", '<div class="car" style="top:6%">EX 3,14 · CATECISMO 200 · 213</div>',
  "A sarça ardente ao entardecer, no deserto; Moisés descalço, de joelhos, o braço protegendo o rosto, as sandálias no chão. A frase em serifa.",
  "As chamas dançam sem consumir a sarça.", "A trilha cai; um acorde grave.", "clipe", "", ""),
 ("12", "c11-sarca", "escuro", "2. Em Deus", "Sem começo, sem fim, sem precisar de nada. (caloroso) E São João completa: Deus é amor.",
  "DEUS É <b>AMOR</b>",
  '<div class="quadro-nat">ETERNO · INFINITO · AUTOSSUFICIENTE<br><b>DEUS É AMOR</b></div><div class="car" style="top:88%">1JO 4,8 · CATECISMO 213 · 221</div>',
  "Sobre a sarça escurecida, três selos: ETERNO · INFINITO · AUTOSSUFICIENTE; depois, sozinho e grande: DEUS É AMOR.",
  "Os selos entram e somem; a última frase acende em dourado.", "Sino suave na última frase.", "grafico", "", "Número do Catecismo trocado: nota 8."),
 ("13a", "c13a-jesus-monte", None, "3. Pai", "(caloroso) Pai: Pai de um Filho eterno. (intrigado) Eterno? (cúmplice) Guarda essa pergunta.",
  "PAI DE UM <b>FILHO ETERNO</b>",
  '<div class="interrog"><span>?</span><small>EP. 3</small></div><div class="car" style="top:88%">CATECISMO 238 A 240</div>',
  "Jesus reza ao Pai no alto do monte, ao pôr do sol sobre o lago, olhos no céu e mãos abertas. Na palavra “Eterno?”, um ponto de interrogação dourado fica pendurado no canto com a etiqueta “EP. 3” (o gancho fica aberto: o Filho eterno é o assunto de “E em Jesus Cristo, seu único Filho”).",
  "Jesus ergue os olhos ao céu; o “?” balança e fica.", "Trilha calorosa; um plim no “Eterno?”.", "clipe", "", "Contador da série: nota 1."),
 ("13b", "c13b-pai-nosso", None, "3. Pai", "E, por Jesus, Pai nosso também. (cúmplice) Não patrão. Não juiz de plantão. (sorrindo) Pai.",
  "NÃO PATRÃO. <b>PAI.</b>",
  '<div class="car verm" style="top:4%;left:56%">PATRÃO?</div><div class="x" style="left:26%;top:2.3%">✕</div>'
  '<div class="car verm" style="top:11.5%;left:58%">JUIZ DE PLANTÃO?</div><div class="x" style="left:14%;top:9.8%">✕</div>'
  '<div class="car" style="top:88%">MT 6,9 · RM 8,15</div>',
  "Jesus sentado na pedra, o indicador direito apontando para o alto, ensina o Pai-Nosso a quatro discípulos de mãos postas. Placas “PATRÃO?” e “JUIZ DE PLANTÃO?” com X vermelho.",
  "As placas carimbam uma de cada vez; em “Pai”, as placas somem e a luz esquenta.", "Carimbo seco duas vezes; depois trilha calorosa.", "clipe", "", ""),
 ("13c", "c13c-priscila-chora", None, "3. Pai", "(sem narração, 1,5 s)",
  "", '<div class="balao" style="left:60%;top:21%">*SNIF*</div>',
  "Corte rápido para o teatro: a Priscila chora de emoção, lenço no olho e mão no peito; o Leandro segue falando ao microfone e, sem olhar, estende a caixinha de lenços. Na primeira fila, o Davi ergue as sobrancelhas. Gag da série, vinda do Ep. 04: em todo episódio a Priscila chora em algum momento.",
  "Ela funga e puxa um lenço; ele não para de falar.", "Fungada cômica, curtinha; a trilha calorosa continua.", "imagem", "", "Humor: nota 11. Como imagem com movimento não custa nada; vira clipe se o autor quiser."),
 ("14", "c14-anunciacao", None, "4. Todo-Poderoso", "(firme) Todo-poderoso: o único atributo de Deus que o Credo nomeia. “Para Deus nada é impossível.”",
  "NADA É <b>IMPOSSÍVEL</b>", '<div class="car" style="top:88%">LC 1,37 · CATECISMO 268 · 273</div>',
  "A Anunciação: o anjo Gabriel, de pé, com um lírio na mão esquerda, estende a direita para Maria, ajoelhada, de manto azul, mãos no peito. A frase em serifa.",
  "A luz entra pela janela e cresce.", "Coro suave subindo.", "clipe", "", ""),
 ("15a", "c15a-raio", None, "4. Todo-Poderoso", "(sério) Mas repara: é o poder de um Pai, poder de quem ama. E o maior sinal dele não foi um raio.",
  "NÃO FOI <b>UM RAIO</b>", '<div class="x grande" style="left:36%;top:36%">✕</div><div class="car" style="top:6%">CATECISMO 270</div>',
  "Um raio violeta cai numa planície de pedra, sob tempestade, e leva um X vermelho.",
  "O raio congela e rebobina.", "Trovão cortado no meio.", "clipe", "", ""),
 ("15b", "c15b-cruz", None, "4. Todo-Poderoso", "(devagar) Foi a cruz. E o túmulo vazio.",
  "A CRUZ. <b>E O TÚMULO VAZIO.</b>", '<div class="car" style="top:88%">1COR 1,24-25 · CATECISMO 272</div>',
  "A cruz ao entardecer, sem a placa do título; o sol baixo ao fundo e nuvens escuras no alto. Jesus de cabeça caída e olhos fechados, coroa de espinhos com fios de sangue na testa, cravos nas mãos e nos pés com um fio de sangue cada, marcas de açoite no peito (autor, 13/12: “mais cruento”, versão moderada). Em “túmulo vazio”, a luz do amanhecer cresce atrás da cruz.",
  "A câmera sobe devagar até a cruz.", "Silêncio e um sino grave; em “túmulo vazio”, um acorde que abre.", "clipe", "", "Ressurreição incluída: nota 5."),
 ("16a", "c16-coca-cabeca", None, "Fechamento", "(sorriso na voz) O Davi respondeu ao colega. (seco) Ele não se converteu.",
  "ELE NÃO <b>SE CONVERTEU</b>", '<div class="balao vazio" style="left:60%;top:6%">cri, cri…</div>',
  "De volta ao corredor: o Davi explica com as duas mãos abertas; o colega coça a cabeça com a mão direita, a esquerda na alça da mochila.",
  "O colega coça a cabeça e pensa.", "Grilo cômico curtinho.", "clipe", "", ""),
 ("16b", "c16b-link", None, "Fechamento", "Mas pediu o link do catecumenato. (seco) Pra um amigo. E soltou outra:",
  "PRA UM <b>AMIGO</b>", '<div class="balao dir" style="left:40%;top:8%">ME MANDA O LINK?</div>',
  "O colega, com sorriso amarelo, segura o celular na mão direita com a tela virada para o Davi, a esquerda na alça da mochila; o Davi sorri de canto. Balão: ME MANDA O LINK? Ideia do próprio Gustavo (no elenco dele, o colega “pede o link”), que pisca para quem assiste: o link está na bio.",
  "Ele estende o celular e desvia o olhar.", "Plim curto de notificação; o grilo volta por um instante.", "clipe", "", "Humor: nota 11."),
 ("17", "c17-tv-tempestade", None, "Fechamento", "(cético) “Se Deus é Pai e todo-poderoso, por que o mundo está desse jeito?” (sorrindo) O Davi sorriu: essa é a próxima frase do Credo.",
  "A PRÓXIMA FRASE <b>DO CREDO</b>",
  '<div class="balao" style="left:46%;top:33%">SE DEUS É PAI<br>E TODO-PODEROSO,<br>POR QUE O MUNDO<br>ESTÁ DESSE JEITO?</div>'
  '<div class="prox">PRÓXIMA FRASE<b>“Criador do céu e da terra”</b><i>2/13</i></div><div class="car" style="top:57%;left:74%">CATECISMO 309</div>',
  "Lanchonete da faculdade: o colega ergue o indicador direito, a mão esquerda na cintura; o Davi, ao lado, sorri de canto. Atrás, na TV da parede, um noticiário de tempestade sobre a cidade (sem texto na imagem). Balão do colega com a pergunta; depois o cartão PRÓXIMA FRASE · “CRIADOR DO CÉU E DA TERRA” · 2/13.",
  "Zoom lento no sorriso do Davi; o cartão entra deslizando.", "Plim da pergunta; um acorde de suspense curto, que fica no ar.", "clipe", "",
  "Cenário e contador: notas 1 e 10."),
 ("18", "c15b-cruz", "escuro", "Fechamento", "Moral da história: quem diz “creio” não está chutando. (caloroso) Está respondendo a um Pai que falou primeiro.",
  "UM PAI QUE <b>FALOU PRIMEIRO</b>",
  '<div class="rot">MORAL DA HISTÓRIA</div><div class="tit">QUEM DIZ <b>“CREIO”</b><br>NÃO ESTÁ <b>CHUTANDO</b></div>',
  "Retomada da cruz, escurecida, com o título em serifa.",
  "Aproximação lenta, luz quente.", "Sino de “moral da história” (padrão da série).", "imagem", "", ""),
 ("19", "c19-bordao", None, "Bordão e logo", "(sorrindo) E foi assim que eu aprendi. E agora você também.",
  "E AGORA <b>VOCÊ TAMBÉM</b>", "",
  "O Davi de jaleco no corredor da faculdade, ao entardecer, mão direita no peito. Fecho na regra nova do autor (07/12): mão no peito em “E foi assim que eu aprendi. E agora”; em “você”, a MESMA mão direita sai do peito e aponta para a câmera; “também” já apontando e parado; a imagem congela no FIM de “também” (conferir_congela.py). Depois, o cartão da logo desenhada em linha.",
  "Mão direita no peito; em “você”, a mesma mão aponta para a câmera, para e congela.", "Record scratch no congelamento, encostado no Amém do cartão; Amém com o sino único.", "clipe", "congela",
  "Fecho atualizado: nota 2."),
]


def palavras(t):
    return len(re.sub(r"\([^)]*\)", "", t).split())


total = sum(palavras(p[4]) for p in P)
RITMO, CAUDA = 444 / 144.0, 5.3  # palavras por segundo do Ep. 04 já acelerado (1,3x); cauda do cartão final
t = 0.0
tempos = []
for p in P:
    d = palavras(p[4]) / RITMO or 1.5  # plano sem narração: 1,5 s
    if p[3] == "Bordão e logo":
        d += CAUDA
    tempos.append((t, d)); t += d
DUR = t


def mmss(x):
    return f"{int(x // 60)}:{int(round(x % 60)):02d}"


cores = {"Gancho": "#7A2E22", "Abertura": "#6B5418", "1. Creio": "#3E2A5C", "2. Em Deus": "#4A2A6B",
         "3. Pai": "#1E4E6B", "4. Todo-Poderoso": "#1E6B5A", "Fechamento": "#1E6B3A", "Bordão e logo": "#5C3A1A"}
blocos = []
for p, (ini, d) in zip(P, tempos):
    bl = p[3]
    if not blocos or blocos[-1][0] != bl:
        blocos.append([bl, ini, d])
    else:
        blocos[-1][2] += d
html_tempo = "".join(
    f'<a href="#b{i}" style="flex:{d:.2f};background:{cores[bl]}">{e(bl)}<span>{mmss(ini)}</span></a>' for i, (bl, ini, d) in enumerate(blocos))

def narr_html(fala):
    return re.sub(r"\(([^)]+)\)", r"<em>(\1)</em>", e(fala))


vistos = {}
cards = []
bloco_atual = None
bi = -1
for (num, img, ef, bl, fala, leg, extra, natela, mov, som, tipo, cls, nota), (ini, d) in zip(P, tempos):
    if bl != bloco_atual:
        bloco_atual = bl; bi += 1
        cards.append(f'<div class="bloco-titulo" id="b{bi}"><h3>{e(bl)}</h3><span>{mmss(ini)}</span></div>')
    reuso = f' <span class="reuso">(mesma imagem do plano {vistos[img]})</span>' if img in vistos else ""
    vistos.setdefault(img, num)
    src = b64(img, 360, 640, efeito=ef)
    tipo_txt = {"clipe": "clipe animado", "imagem": "imagem com movimento", "grafico": "gráfico"}[tipo]
    quadro = (f'<div class="quadro {cls}"><img class="foto" alt="{e(img)}" src="{src}">{extra}'
              f'<div class="leg">{leg}</div></div>')
    nota_html = f'<p class="nota-plano">{e(nota)}</p>' if nota else ""
    cards.append(
        f'<article class="plano">{quadro}<div><div class="cab"><span class="num">{num}</span><span class="hora">{mmss(ini)} a {mmss(ini + d)}</span>'
        f'<span class="tipo {tipo}">{tipo_txt}</span>{reuso}</div>'
        f'<dl class="ficha"><dt>Narração</dt><dd class="narr">{narr_html(fala)}</dd><dt>Na tela</dt><dd>{e(natela)}</dd><dt>Movimento</dt><dd>{e(mov)}</dd>'
        f'<dt>Som</dt><dd>{e(som)}</dd></dl>{nota_html}</div></article>')

# ---------- notas de revisão ----------
notas = """
<li><h4>Contador “1/12” e a etiqueta “ARTIGO 2” (planos 2, 13a e 17)</h4>
<p>O Catecismo (n. 191) diz que <q>é costume enumerar doze artigos do Credo</q>, e o título do Artigo 1 é <q>Creio em Deus Pai todo-poderoso, Criador do céu e da terra</q>. Se “Criador do céu e da terra” vira o Ep. 2, o primeiro artigo ocupa dois episódios e a série passa a ter 13, não 12. E a etiqueta “ARTIGO 2” no “?” do plano 13a cairia no Ep. 3.</p>
<p><span class="feito">DECIDIDO: A</span>A série conta frases: 13 episódios, contador 1/13, 2/13…; o “?” do plano 13a leva “EP. 3”. Os caminhos considerados:</p>
<ul>
<li><b>A (recomendado):</b> a série conta frases, não artigos (o título já é “frase por frase”): contador 1/13, 2/13…; o “?” leva “EP. 3” ou “VEM AÍ”. Nada mais muda.</li>
<li><b>B:</b> 12 episódios = 12 artigos: o Ep. 1 incorpora “Criador do céu e da terra” e a pergunta do colega no plano 17 precisa abrir outro tema. Muda o roteiro.</li>
<li><b>C:</b> manter 12 e juntar dois artigos mais adiante (por exemplo, os dois últimos). O contador fica certo, mas a regra precisa estar decidida agora.</li>
</ul></li>
<li><h4>Fecho na regra nova (plano 19)</h4>
<p><span class="feito">FEITO</span>O PDF do Gustavo ainda dizia “congela em ‘E agora’”. Pela regra do autor de 07/12, a mão fica no peito até “E agora”, aponta em “você” com a mesma mão e a imagem congela no fim de “também”.</p></li>
<li><h4>O colega: estetoscópio, curso e óculos</h4>
<p>O colega é a caricatura do Gustavo e veio de jaleco com estetoscópio. Sem óculos: o Leandro já usa, e os dois ficariam parecidos. O rascunho dá ao Davi o curso de engenharia; a narração não fala de curso nenhum, diz “na faculdade”.</p>
<p><span class="feito">DECIDIDO: A</span>Pedido do autor depois da decisão (“tem que caracterizar ele também”): o Davi ganhou jaleco nas seis cenas da faculdade (planos 3, 5, 16a, 16b, 17 e 19), versão com as mangas puxadas, escolhida entre duas; na missa, no teatro e nas metáforas, a roupa de sempre.</p>
<p><b>A:</b> o Davi estuda medicina também (ou outro curso da saúde): muda uma linha do elenco, nada nas imagens. <b>B:</b> manter engenharia; o encontro acontece no corredor da faculdade, que é comum aos cursos. <b>C:</b> tirar o estetoscópio (refazer 4 cenas e a referência no Canva, sem custo de fal.ai).</p></li>
<li><h4>Plano 10: Hb 11,6 → Hb 1,1-2</h4>
<p>A frase é “crê porque Deus falou”. Hb 1,1-2 diz exatamente isso, e o Catecismo (n. 65) cita: <q>Muitas vezes e de muitos modos falou Deus antigamente aos nossos pais, pelos Profetas.</q> <q>Nestes dias, que são os últimos, falou-nos pelo seu Filho</q>. Hb 11,6 trata da fé necessária para agradar a Deus; casa menos com o slide. <span class="feito">FEITO</span>Rodapé: <b>CATECISMO 36 · 50 · HB 1,1-2</b>.</p></li>
<li><h4>Plano 15: a cruz e a ressurreição</h4>
<p>O Catecismo (n. 272) diz que o Pai mostrou a sua onipotência <q>na humilhação voluntária e na ressurreição de seu Filho</q>, <q>pelas quais venceu o mal</q>. A narração para na cruz.</p>
<p><span class="feito">DECIDIDO: A</span><b>A:</b> “Foi a cruz. | E o túmulo vazio.” (+4 palavras, cerca de 1 s; a imagem da cruz segue e a luz do amanhecer entra no fim). <b>B:</b> manter como está e deixar a ressurreição para o episódio do artigo dela.</p></li>
<li><h4>Plano 9: a frase de Santo Agostinho</h4>
<p>A tradução do Gustavo é outra versão do mesmo trecho das Confissões (I,1). A do Catecismo (n. 30) é: <q>nos fizeste para Ti e o nosso coração não descansa enquanto não repousar em Ti</q>. As duas servem; como a frase na tela é a do Gustavo, o rótulo ficou apenas “CONFISSÕES I,1” (com “CATECISMO 30” o leitor acharia outras palavras lá).</p></li>
<li><h4>Plano 8: “a razão já chega a Deus”</h4>
<p>Correto (Catecismo 36: Deus <q>pode ser conhecido, com certeza, pela luz natural da razão humana, a partir das coisas criadas</q>). O n. 37 equilibra: o homem encontra <q>muitas dificuldades para chegar ao conhecimento de Deus</q> por esse caminho, e por isso Deus vem ao encontro do homem e fala. O plano 10 já cobre isso (“a fé vai além”). Nada a mudar; fica o registro para quem perguntar nos comentários.</p></li>
<li><h4>Plano 12: Catecismo 212 → 213</h4>
<p><span class="feito">FEITO</span>O n. 213 tem as duas ideias da fala: <q>Deus é a plenitude do Ser e de toda a perfeição, sem princípio nem fim</q>. O 212 também foi conferido e serve; o rótulo ficou “1JO 4,8 · CATECISMO 213 · 221” (o 221 diz que <q>a própria essência de Deus é Amor</q>).</p></li>
<li><h4>Plano 1: cor da casula</h4>
<p>O padre está de verde (Tempo Comum). Se o episódio sair no Advento ou na Quaresma, a casula muda para roxo (uma imagem no Canva).</p></li>
<li><h4>Plano 17: onde passa o noticiário</h4>
<p>O rascunho pedia o noticiário “atrás da janela do laboratório”. A cena saiu na lanchonete da faculdade, com a TV na parede: a tempestade fica visível e os dois cabem no quadro. Se preferir o laboratório, é uma imagem nova no Canva.</p></li>
<li><h4>Toque de humor (pedido do autor, 12/12)</h4>
<p><span class="feito">FEITO</span>Quatro acréscimos, todos com imagem do Canva ou texto da montagem, sem custo de fal.ai:</p>
<ul>
<li><b>Plano 1:</b> o cronômetro para em 0:19 com o selo RECORDE DA PARÓQUIA.</li>
<li><b>Plano 5:</b> o Davi trava como um computador: ícone de carregando girando e bipe de erro.</li>
<li><b>Plano 13c:</b> a Priscila chora e o Leandro estende o lenço sem parar de falar (*SNIF*), 1,5 s sem narração. Vira gag fixa da série.</li>
<li><b>Plano 16b:</b> “Mas pediu o link do catecumenato. Pra um amigo. E soltou outra:” (+9 palavras; antes era “Mas soltou outra:”).</li>
</ul></li>
"""

# ---------- narração completa ----------
rot = (RAIZ / "docs/credo01-roteiro.md").read_text(encoding="utf-8")
bloco = rot.split("```")[1].strip()
linhas_html = []
for ln in bloco.splitlines():
    ln = ln.strip()
    if not ln:
        continue
    if ln.startswith("[") and ln.endswith("]"):
        linhas_html.append(f"<h4>{e(ln.strip('[]'))}</h4>"); continue
    if ln.startswith("(tom:"):
        linhas_html.append(f'<p class="tom">{e(ln.strip("()"))}</p>'); continue
    x = e(ln)
    x = x.replace("‖", '<span class="pz">‖</span>').replace("|", '<span class="pz">|</span>')
    x = re.sub(r"\(([^)]+)\)", r"<em>(\1)</em>", x)
    linhas_html.append(f"<p>{x}</p>")
html_rot = "\n".join(linhas_html)

pagina = f"""<meta charset="utf-8">
<title>Storyboard Credo · Ep. 01</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Montserrat:wght@500;700;800&display=swap">
<style>{css}</style>
<div class="pagina">
  <header>
    <div class="olho">Narrador Católico · O Credo, frase por frase · Ep. 01</div>
    <h1>Creio em Deus <span>Pai Todo-Poderoso</span></h1>
    <p class="lead">Num intervalo da faculdade, o colega pergunta ao Davi se ele acredita mesmo num Deus que nunca viu. Ele trava. No domingo, leva a pergunta à Priscila e ao Leandro, no catecumenato, e a resposta vem palavra por palavra: Creio · em Deus · Pai · Todo-Poderoso. Roteiro e planos do Gustavo; elenco novo e imagens de cena geradas no Canva e conferidas uma a uma (pessoas, braços, mãos, qual mão segura o quê). Os textos da tela entram na montagem. A narração está em cada plano (linha “Narração”) e inteira, com as rubricas, logo depois dos planos.</p>
    <div class="ficha-ep">
      <span class="chip">Duração estimada <b>{mmss(DUR)}</b> no ritmo da série</span>
      <span class="chip">Rascunho: <b>2:08</b> em ritmo natural</span>
      <span class="chip"><b>{len(P)}</b> planos · <b>{len(vistos)}</b> imagens · <b>{total}</b> palavras</span>
      <span class="chip">Versão: <b>Símbolo dos Apóstolos</b></span>
      <span class="chip">Bordão: <b>Davi</b></span>
      <span class="chip">Fecho: congela no fim de <b>“também”</b></span>
      <span class="chip">Próximo: <b>“Criador do céu e da terra”</b></span>
    </div>
  </header>
  <section id="elenco">
    <div class="olho">Elenco</div>
    <div class="elenco">{html_elenco}</div>
  </section>
  <section>
    <div class="parte-cab"><h2><small>LINHA DO TEMPO</small>Credo · Ep. 01 · Creio em Deus Pai Todo-Poderoso</h2></div>
    <div class="tempo">{html_tempo}</div>
    <div class="tempo-legenda"><span>0:00</span><span>{mmss(DUR)}</span></div>
    <div class="planos">{''.join(cards)}</div>
  </section>
  <section class="quebra" id="narracao">
    <div class="olho">Narração completa para gravar</div>
    <p class="lead">O texto do Gustavo com as rubricas e as decisões do autor de 12/12 (ressurreição no plano 15 e o link “pra um amigo” no 16b). Ritmo natural, como nos episódios anteriores; depois eu acelero e sincronizo a legenda. | = respiro curto · ‖ = respiro longo.</p>
    <article class="roteiro"><h3>Credo · Ep. 01 · “Creio em Deus Pai Todo-Poderoso”</h3>{html_rot}</article>
  </section>
  <section class="quebra" id="notas">
    <div class="olho">Notas de revisão</div>
    <p class="lead">Todos os números do Catecismo foram conferidos no texto oficial (vatican.va), com as frases entre aspas copiadas de lá. Em amarelo, o que espera decisão antes da gravação; em verde, o que já foi aplicado.</p>
    <ol class="notas">{notas}</ol>
  </section>
  <section class="quebra" id="producao">
    <div class="olho">Produção</div>
    <ol class="passos-prod">
      <li>O autor aprova o storyboard (notas 1, 3 e 5 decididas em 12/12) ou pede ajuste em qualquer plano.</li>
      <li>Gravação da narração com as rubricas; o áudio vem para mim.</li>
      <li>Com o áudio sincronizado, os 19 clipes no fal.ai no tempo de cada fala, e apenas depois da autorização do autor (estimativa: entre US$ 13 e US$ 27, de 5 a 10 s por clipe, a cerca de US$ 0,14/s), mais trilha e sonoplastia, também com autorização.</li>
      <li>Montagem no mesmo motor dos episódios anteriores: legenda karaokê, carimbos, sépia, contador da série, slides no telão, logo na camisa da Priscila e do Leandro, fecho padrão com o congelamento conferido; prévia para o autor aprovar.</li>
    </ol>
  </section>
  <p class="fontes">Fontes conferidas no Catecismo da Igreja Católica (texto oficial em português, vatican.va): n. 30 (Santo Agostinho, Confissões I,1), 31 a 34 (os “caminhos” a partir do mundo material e da pessoa humana; o 32 cita Rm 1,19-20), 36 (Deus conhecido com certeza pela luz natural da razão), 37, 50 (Deus fala ao homem), 65 (Hb 1,1-2), 157 (a fé, mais certa que qualquer conhecimento humano), 190 e 191 (as três partes e os doze artigos do Credo), 200 (Deus é único), 212 e 213 (Ex 3,14: “Eu sou Aquele que sou”; sem princípio nem fim), 221 (1Jo 4,8: Deus é Amor), 238 a 240 (Deus Pai; Pai eternamente em relação ao seu Filho único), 268 (a onipotência, único atributo nomeado no Símbolo), 270 e 271 (paternidade e poder), 272 (1Cor 1,24-25: a onipotência na humilhação e na ressurreição do Filho), 273 (Lc 1,37), 309 (por que o mal existe). Bíblia: Rm 1,20 · Sl 19(18),2 · Ex 3,5 e 3,14 · 1Jo 4,8 · Mt 6,9 · Rm 8,15 · Lc 1,37 · 1Cor 1,24-25 · Hb 1,1-2. São Tomás de Aquino, Suma Teológica I, q. 2, a. 3 (as cinco vias).</p>
</div>
"""
(RAIZ / "docs/credo01-storyboard.html").write_text(pagina, encoding="utf-8")
print("ok", len(pagina) // 1024, "KB;", len(P), "planos;", total, "palavras;", f"duração {mmss(DUR)}")
