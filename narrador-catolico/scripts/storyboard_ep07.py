#!/usr/bin/env python3
"""Uso: python3 -I scripts/storyboard_ep07.py

Gera docs/ep07-08-storyboard.html: Ep. 06 em duas partes, "Sinais da Eucaristia no Antigo Testamento"
(parte 1, código ep07: "O esboço a lápis"; parte 2, código ep08: "O pão que veio antes"), a partir do texto do autor
de 14/12, com as imagens de cena do Canva em assets/img/ep07 e assets/img/ep08 (e reusos de credo01 e ep06), no visual
dos storyboards anteriores. PDFs: node scripts/storyboard_pdf.cjs (celular 412x915, um plano por página, e A4)."""
import base64
import html
import io
import pathlib
import re

from PIL import Image, ImageEnhance, ImageOps

RAIZ = pathlib.Path(__file__).resolve().parent.parent
IMG = RAIZ / "assets/img"  # os nomes das imagens levam a pasta: "ep07/e01-lucas-tedio"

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
.quadro .selo { position: absolute; z-index: 5; font-family: var(--sans); font-weight: 800; font-size: 6px; letter-spacing: 0.08em; color: #1A1424; background: #F2C14E; border-radius: 3px; padding: 2px 5px; transform: rotate(-4deg); white-space: nowrap; }
.quadro .meio { position: absolute; z-index: 4; font-family: var(--sans); font-weight: 800; font-size: 6.5px; letter-spacing: 0.08em; color: #fff; background: rgba(18,13,10,0.82); border: 1px solid #A8832E; border-radius: 4px; padding: 2px 5px; white-space: nowrap; }
.quadro .meio.ouro { color: #1A1424; background: #EBCB86; }
.parte-sep { margin-top: 34px; }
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
    elif efeito == "lapis":  # a cena como esboço a lápis (a cor entra na montagem)
        im = ImageEnhance.Contrast(ImageOps.colorize(ImageOps.grayscale(im), "#4A4640", "#F6F1E4", mid="#BDB6A6")).enhance(1.15)
    elif efeito == "escuro":
        im = ImageEnhance.Brightness(im).enhance(0.42)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=80, optimize=True)
    _cache[chave] = "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()
    return _cache[chave]

# ---------- elenco ----------
# (nome, imagem, recorte (x0, y0, x1, y1) na proporção 4:5, texto, estado)
elenco = [
    ("Lucas", "ep07/e15-bordao", (0.15, 0.10, 0.85, 0.594),
     "O protagonista dos episódios 1 a 3. Aqui ele aparece pouco: abre a parte 1 entediado, com a Bíblia aberta na mesa do quarto, "
     "e fecha as duas partes com o bordão (mão direita no peito, a esquerda sobre a Bíblia). Moletom cinza, o mesmo rosto e o mesmo cabelo. "
     "No meio, a narração é direta, sobre cenas bíblicas.", "JÁ EXISTE · ABRE E FECHA"),
    ("Moisés", "ep08/m02-deserto", (0.25, 0.28, 0.90, 0.739),
     "O mesmo da sarça do Credo: cabelo e barba brancos, manto marrom, túnica clara, cajado de madeira. Abre o mar (parte 1), "
     "guia o povo no deserto e ouve a murmuração (parte 2).", "JÁ EXISTE · CENAS NOVAS"),
    ("Elias", "ep08/l10-elias-foge", (0.02, 0.10, 0.77, 0.63),
     "Personagem novo. Uns 50 anos, cabelo preto com fios grisalhos, barba escura, túnica rústica de pelo, cinto de couro largo, sandálias, cajado. "
     "A mesma figura nas seis cenas dele (geradas com a primeira como referência).", "NOVO · PARTE 2"),
    ("O anjo", "ep08/l14-dorme", (0.45, 0.07, 1.0, 0.458),
     "Personagem novo. Jovem de cabelo castanho curto, túnica branca simples, asas brancas, brilho dourado, sem auréola em anel. "
     "Paciente e bem-humorado: precisa acordar Elias duas vezes.", "NOVO · PARTE 2"),
    ("Jesus", "ep08/m08-cafarnaum", (0.10, 0.08, 0.90, 0.645),
     "O mesmo dos episódios anteriores e do Credo: cabelo castanho ondulado, barba curta, túnica creme, manto bege. "
     "Ensina na sinagoga de Cafarnaum (João 6) e fecha a parte 1 como o centro de tudo.", "JÁ EXISTE · CENAS NOVAS"),
    ("Santo Agostinho", "credo01/c09-agostinho", (0.0, 0.12, 1.0, 0.826),
     "O mesmo do Credo, escrevendo à luz de vela. Dele vem a frase do Novo escondido no Antigo (Catecismo 129, nota 110).", "REUSO DO CREDO · EP. 01"),
]
html_elenco = "\n".join(
    f'<div class="pessoa"><div class="fotos"><img alt="{e(n)}" src="{b64(c, 320, 400, r)}"></div><h3>{e(n)}</h3><p>{e(t)}</p><span class="estado">{e(st)}</span></div>'
    for n, c, r, t, st in elenco)

# ---------- planos ----------
# (número, imagem, efeito, bloco, narração (rubricas entre parênteses), legenda curta (HTML), sobreposições (HTML),
#  na tela, movimento, som, tipo, classes extra, nota)
P1 = [
 ("01", "ep07/e01-lucas-tedio", None, "Gancho",
  "(conversa) Quando abrimos a Bíblia, muita gente pensa que o Antigo Testamento é só um livro de histórias antigas, que não têm nada a ver com a nossa vida.",
  "HISTÓRIAS <b>ANTIGAS?</b>", '<div class="balao" style="left:58%;top:16%">Zzz…</div>',
  "Quarto do Lucas, à noite, luz do abajur. Ele sentado à mesa, a bochecha apoiada na mão direita, olhos semicerrados e boca aberta de tédio; a mão esquerda espalmada sobre a Bíblia aberta. Crucifixo na parede. Balão de sono sobre a cabeça (humor).",
  "Ele pisca devagar e a cabeça escorrega um pouco na mão. A câmera aproxima devagar.", "Tique-taque de relógio e um bocejo.", "clipe", "", ""),
 ("02", "ep07/e01-lucas-tedio", "sepia-grafico", "Gancho", "(firme) Mas não é assim.",
  "MAS <b>NÃO É ASSIM</b>",
  '<div class="car verm" style="top:24%">HISTÓRIAS ANTIGAS</div><div class="x grande" style="left:40%;top:19%">✕</div>'
  '<div class="tit" style="top:40%">SINAIS DA EUCARISTIA<br><b>PARTE 1 · O ESBOÇO A LÁPIS</b></div>',
  "A imagem congela em sépia. A placa HISTÓRIAS ANTIGAS leva um X vermelho; entra o título do episódio com PARTE 1.",
  "Congelamento curto em sépia (efeito da série); o X carimba e o título sobe.", "Record scratch; a trilha começa, leve.", "grafico", "congela",
  "Título do episódio e nomes das partes: nota 3."),
 ("03", "ep07/e03-cavalete", None, "O esboço",
  "(mostrando um quadro) O Antigo Testamento é como o esboço a lápis de um quadro: alguém desenha primeiro as linhas, e depois as cores vêm completar tudo.",
  "O <b>ESBOÇO A LÁPIS</b>",
  '<div class="meio" style="left:13%;top:25%">ANTIGO · LÁPIS</div><div class="meio ouro" style="left:55%;top:25%">NOVO · CORES</div>',
  "Ateliê com luz de fim de tarde. No cavalete, um quadro de Jesus segurando um pão, com um cálice de barro à frente: a metade esquerda ainda em lápis, a metade direita já pintada. Lápis, pincel e paleta na bandeja do cavalete. Sem pessoas no ateliê.",
  "Na montagem, a tela começa toda em lápis e a cor avança da direita para a esquerda até a metade. Câmera aproxima devagar do cavalete.",
  "Lápis riscando o papel; depois uma pincelada molhada.", "imagem", "", ""),
 ("04", "ep07/e03-cavalete", None, "O esboço",
  "(devagar) Deus fez exatamente isso. Antes de enviar o presente, Ele mandou o aviso. Antes de dar a realidade, Ele desenhou a figura.",
  "PRIMEIRO A <b>FIGURA</b>",
  '<div class="meio" style="left:10%;top:8%">AVISO →</div><div class="meio ouro" style="left:58%;top:8%">PRESENTE</div>'
  '<div class="meio" style="left:10%;top:15%">FIGURA →</div><div class="meio ouro" style="left:56%;top:15%">REALIDADE</div>',
  "O mesmo quadro, mais de perto. Sobre a metade em lápis entram AVISO e FIGURA; sobre a metade em cores, PRESENTE e REALIDADE, cada par ligado por uma seta.",
  "As palavras entram uma a uma, no tempo da fala; a seta de cada par se desenha da esquerda para a direita.", "Um toque suave em cada palavra.", "grafico", "", ""),
 ("05", "ep07/e05-biblia", None, "Tipologia",
  "(professor) A Igreja dá um nome a isso: tipologia. Tipo quer dizer figura, esboço, sinal.",
  "<b>TIPOLOGIA</b>",
  '<div class="tit" style="top:14%"><b>TIPOLOGIA</b><br>FIGURA · ESBOÇO · SINAL</div><div class="car" style="top:88%">CATECISMO 128</div>',
  "Bíblia grande aberta sobre um ambão de madeira: a página esquerda banhada pela luz azul da lua que entra pela janela, a página direita pela luz dourada da vela. Fita vermelha no meio. Título TIPOLOGIA e as três palavras entrando uma a uma.",
  "A chama da vela oscila; câmera desce devagar até o livro.", "Página virando; nota grave e limpa no título.", "imagem", "",
  "Catecismo 128: a tipologia vê nas obras de Deus da Antiga Aliança prefigurações do que Ele realizou em seu Filho."),
 ("06", "ep07/e05-biblia", None, "Tipologia",
  "É quando uma pessoa, um objeto ou um acontecimento do Antigo Testamento antecipa algo que só vai aparecer inteiro no Novo.",
  "ANTECIPA O QUE <b>VEM DEPOIS</b>",
  '<div class="meio" style="left:8%;top:40%">PESSOA</div><div class="meio" style="left:8%;top:46%">OBJETO</div><div class="meio" style="left:8%;top:52%">ACONTECIMENTO</div>'
  '<div class="meio ouro" style="left:66%;top:46%">NO NOVO</div>',
  "A mesma Bíblia. Sobre a página do lado azul entram PESSOA, OBJETO e ACONTECIMENTO; uma linha de luz atravessa a fita vermelha e acende NO NOVO sobre a página dourada.",
  "As três palavras entram no tempo da fala; a linha de luz cruza o livro da esquerda para a direita.", "Três toques e um brilho.", "grafico", "", ""),
 ("07", "ep07/e07-sombra", None, "Tipologia",
  "(devagar) É como uma sombra que chega antes da pessoa: a sombra não é a pessoa, mas já revela que ela está vindo.",
  "A SOMBRA <b>CHEGA ANTES</b>", "",
  "Rua de pedra de uma vila antiga ao pôr do sol. Da esquina à direita, uma sombra comprida de alguém de túnica se estende pelo chão; a pessoa ainda não aparece. Ninguém no quadro.",
  "A sombra cresce devagar pela rua, vindo da direita. Câmera parada.", "Passos de sandália se aproximando, vento leve.", "clipe", "", ""),
 ("08", "credo01/c09-agostinho", None, "Tipologia",
  "(solene) Há uma frase que a tradição cristã repete desde os primeiros séculos: o Novo Testamento está escondido no Antigo, e o Antigo se torna claro no Novo.",
  "O NOVO <b>ESCONDIDO</b> NO ANTIGO",
  '<div class="quadro-nat" style="top:8%">O NOVO ESTÁ <b>ESCONDIDO</b> NO ANTIGO,<br>E O ANTIGO SE TORNA <b>CLARO</b> NO NOVO</div><div class="car" style="top:88%">SANTO AGOSTINHO · CATECISMO 129</div>',
  "Santo Agostinho escrevendo à luz de vela (a imagem do Credo · Ep. 01): pena na mão direita, a esquerda sobre o livro. A frase entra em duas linhas, com ESCONDIDO e CLARO em dourado.",
  "A pena risca o livro; a chama oscila. A frase se escreve linha por linha.", "Pena no pergaminho.", "clipe", "",
  "A frase do autor é paráfrase: no Catecismo, “oculto” e “desvendado”. Nota 4."),
 ("09", "ep07/e05-biblia", None, "Tipologia",
  "(cúmplice) Ou seja: um explica o outro. Nenhum dos dois se entende sozinho.",
  "UM <b>EXPLICA</b> O OUTRO",
  '<div class="meio" style="left:12%;top:46%">ANTIGO</div><div class="meio ouro" style="left:64%;top:46%">NOVO</div><div class="meio" style="left:43%;top:46%">↔</div>',
  "A Bíblia de novo: ANTIGO sobre a página azul, NOVO sobre a página dourada e uma seta de mão dupla entre as duas.",
  "A seta pulsa de um lado para o outro; as duas luzes se misturam sobre a fita.", "Dois toques, um em cada lado.", "grafico", "", ""),
 ("09b", "ep07/e09b-sermao", None, "Tipologia",
  "(firme) O próprio Jesus avisou, no Sermão da Montanha: (devagar) “Não julgueis que vim abolir a Lei ou os profetas. Não vim para os abolir, mas sim para levá-los à perfeição.”",
  "LEVAR À <b>PERFEIÇÃO</b>",
  '<div class="selo" style="left:8%;top:5%">ACRÉSCIMO · NOTA 12</div><div class="car" style="top:88%">MATEUS 5,17 · CATECISMO 577</div>',
  "Encosta sobre o mar da Galileia. Jesus sentado numa pedra, a mão direita erguida, a esquerda aberta sobre o joelho; a multidão na relva, de costas. PERFEIÇÃO em dourado.",
  "Jesus baixa devagar a mão direita; vento na relva. Câmera parada.", "Vento; a multidão se cala.", "clipe", "",
  "Plano novo (áudio de 14/12). Redação da Bíblia Ave-Maria."),
 ("09c", "ep07/e03-cavalete", None, "Tipologia",
  "(sorrindo) Ou seja: Jesus não passou a borracha no esboço. Ele pintou o quadro.",
  "ELE <b>PINTOU</b> O QUADRO",
  '<div class="selo" style="left:8%;top:5%">ACRÉSCIMO · NOTA 12</div><div class="balao" style="left:52%;top:16%">BORRACHA ✕</div>',
  "O cavalete do plano 3 de novo. Uma borracha entra pelo canto, treme sobre o esboço e sai de cena, dispensada, com um X vermelho; o pincel termina de colorir o quadro.",
  "A borracha entra, hesita e é empurrada para fora pelo pincel; a cor toma a tela inteira.", "Rangido de borracha, um “não” de buzina curta e o pincel deslizando.", "grafico", "",
  "Humor leve de montagem; a frase é nova (a aprovar)."),
 ("10", "ep07/e10-mar-vermelho", "lapis", "As figuras",
  "(maravilhado) E quantas coisas foram desenhadas assim, antes de acontecerem de verdade. A passagem pelo mar Vermelho",
  "O <b>MAR VERMELHO</b>", '<div class="meio" style="left:8%;top:6%">FIGURA</div>',
  "Moisés de costas, o cajado erguido na mão direita, a esquerda caída; as duas muralhas de água e o povo atravessando a pé enxuto. A cena começa como desenho a lápis (como neste quadro) e ganha cor em “mar Vermelho”.",
  "Do lápis à cor, de baixo para cima; as muralhas de água tremem e o povo caminha.", "Lápis riscando; depois o rugido do mar.", "clipe", "",
  "Efeito “do lápis à cor” feito na montagem, sobre a imagem colorida."),
 ("10b", "ep07/e10b-batismo", None, "As figuras", "já anunciava o Batismo.",
  "JÁ ANUNCIAVA O <b>BATISMO</b>",
  '<div class="meio ouro" style="left:8%;top:6%">REALIDADE</div><div class="car" style="top:88%">CATECISMO 1221</div>',
  "Batistério de uma igreja, círio pascal aceso ao fundo. O padre, de alva e estola branca, derrama água com uma concha na mão direita sobre a cabeça de um jovem de túnica branca, inclinado sobre a pia, de mãos postas; na mão esquerda do padre, o ritual aberto.",
  "A água cai da concha; o jovem fecha os olhos.", "Água caindo na pia.", "clipe", "", ""),
 ("11", "ep07/e11-sinai", "lapis", "As figuras", "O povo escolhido de Israel",
  "O POVO DE <b>ISRAEL</b>", '<div class="meio" style="left:8%;top:6%">FIGURA</div>',
  "O povo reunido ao pé do monte Sinai, visto de trás; Moisés sobre uma elevação, o cajado na mão direita, o braço esquerdo estendido para o povo. Começa em lápis e ganha cor.",
  "Do lápis à cor; a nuvem sobre o monte se move devagar.", "Multidão ao longe, vento.", "imagem", "", ""),
 ("11b", "ep06/p22-consagracao", None, "As figuras", "já anunciava a Igreja.",
  "JÁ ANUNCIAVA A <b>IGREJA</b>",
  '<div class="meio ouro" style="left:8%;top:6%">REALIDADE</div><div class="car" style="top:88%">CATECISMO 762</div>',
  "A missa do Ep. 05 (reuso): o padre eleva a hóstia no altar e os fiéis estão de joelhos. O povo reunido em volta do altar responde ao povo reunido ao pé do monte.",
  "Câmera sobe devagar dos fiéis até a hóstia.", "Sino de consagração, uma vez.", "imagem", "",
  "Catecismo 762: pela sua eleição, Israel deve ser o sinal da reunião futura de todas as nações."),
 ("12a", "ep07/e12a-cordeiro", None, "As figuras", "O cordeiro imolado na Páscoa,",
  "O <b>CORDEIRO</b>", '<div class="car" style="top:88%">ÊXODO 12 · CATECISMO 608</div>',
  "Noite da primeira Páscoa: um cordeiro branco diante de uma casa de barro com os umbrais e a verga da porta marcados de vermelho; lamparina acesa lá dentro, ramo de hissopo no chão. Sem pessoas.",
  "O cordeiro vira a cabeça para a câmera; a chama da lamparina oscila.", "Balido baixo, noite.", "clipe", "", ""),
 ("12b", "ep07/e12b-profeta", None, "As figuras", "o profeta que falava em nome de Deus,",
  "O <b>PROFETA</b>", "",
  "Um profeta idoso na porta da cidade: o braço direito erguido, o indicador apontando para o alto; na mão esquerda, um rolo junto ao peito. O povo ouve, de costas para a câmera.",
  "Ele fala e o dedo sobe mais um pouco; as cabeças do povo se movem.", "Burburinho de praça.", "clipe", "", ""),
 ("12c", "ep07/e12c-rei", None, "As figuras", "o rei ungido com óleo:",
  "O <b>REI UNGIDO</b>", '<div class="car" style="top:88%">CATECISMO 436</div>',
  "Samuel, idoso, derrama óleo de um chifre com a mão direita sobre a cabeça do jovem Davi, ajoelhado, de mãos postas; o braço esquerdo de Samuel passa por trás da cabeça do rapaz e a mão descansa no ombro dele. Cajado de pastor no chão.",
  "O fio de óleo escorre; o jovem mantém os olhos fechados.", "Óleo escorrendo, brisa.", "clipe", "",
  "No clipe, descrever os dois braços de Samuel um a um (o esquerdo fica parado)."),
 ("13", "ep07/e13-cristo", None, "As figuras", "(devagar, firme) todos apontavam para Jesus Cristo, o centro de tudo.",
  "<b>JESUS CRISTO</b>, O CENTRO",
  '<div class="meio" style="left:6%;top:30%">CORDEIRO</div><div class="meio" style="left:68%;top:30%">PROFETA</div><div class="meio" style="left:40%;top:7%">REI</div>',
  "Jesus de frente, no alto de uma colina sobre o lago, os dois braços abertos com as palmas para cima, sol nascendo atrás. As três palavras (CORDEIRO, PROFETA, REI) entram pelas bordas e três linhas de luz convergem para Ele.",
  "As linhas de luz se desenham das bordas até o peito de Jesus; o manto se move com o vento.", "Acorde cheio da trilha.", "clipe", "",
  "Catecismo 436: Jesus realiza a tríplice função de sacerdote, profeta e rei."),
 ("14a", "ep07/e05-biblia", "escuro", "Gancho para a parte 2",
  "(segredo) Nós vamos olhar para uma dessas figuras. Uma das mais bonitas. E, ao mesmo tempo, uma das mais escondidas.",
  "UMA DAS MAIS <b>ESCONDIDAS</b>", '<div class="interrog"><span>?</span><small>PARTE 2</small></div>',
  "A Bíblia aberta, agora quase no escuro; um foco de luz pequeno procura alguma coisa pela página esquerda. Interrogação dourada no canto.",
  "O foco de luz passeia pela página e para.", "A trilha baixa; nota suspensa.", "grafico", "",
  "Texto mudado: saiu o “Hoje” do começo. Nota 1."),
 ("14b", "ep06/p22-consagracao", None, "Gancho para a parte 2",
  "(convite) Na parte 2, nós vamos procurar, dentro do Antigo Testamento, os sinais que apontam para a Eucaristia.",
  "OS SINAIS DA <b>EUCARISTIA</b>",
  '<div class="prox">PARTE 2<b>O pão que veio antes</b><i>O MANÁ · O PÃO DE ELIAS</i></div>',
  "A elevação da hóstia (reuso do Ep. 05). Cartão da próxima parte: PARTE 2 · O pão que veio antes · O MANÁ · O PÃO DE ELIAS.",
  "Câmera aproxima da hóstia; o cartão sobe.", "Sino, uma vez.", "imagem", "",
  "Texto mudado: “Hoje” virou “Na parte 2”. Nota 1."),
 ("15", "ep07/e15-bordao", None, "Bordão e logo", "(sorrindo) E foi assim que eu aprendi. E agora você também.",
  "E AGORA <b>VOCÊ TAMBÉM</b>", "",
  "O Lucas no mesmo quarto, agora desperto e sorrindo: mão direita no peito, a esquerda sobre a Bíblia aberta. Em “você” ele aponta para a câmera com a mesma mão direita; a imagem congela no fim de “também” e entra o cartão da logo com o Amém.",
  "Mão direita no peito até “E agora”; aponta em “você”; parado em “também”; congela.", "Record scratch no congelamento; Amém e sino da vinheta.", "clipe", "",
  "Quem diz o bordão: nota 2."),
]

P2 = [
 ("01", "ep07/e03-cavalete", None, "Retomada",
  "(retomando) Na parte 1, a gente viu: o Antigo Testamento é o esboço a lápis; o Novo traz as cores.",
  "NA <b>PARTE 1</b>…",
  '<div class="meio" style="left:13%;top:25%">ANTIGO · LÁPIS</div><div class="meio ouro" style="left:55%;top:25%">NOVO · CORES</div><div class="selo" style="left:8%;top:5%">NA PARTE 1</div>',
  "O quadro do cavalete (reuso da parte 1): metade em lápis, metade em cores. Selo NA PARTE 1 no canto.",
  "Câmera aproxima devagar do quadro; a cor avança um pouco sobre o lápis.", "Lápis riscando; a trilha começa.", "imagem", "",
  "Frase nova, para quem não viu a parte 1. Nota 1."),
 ("01b", "ep06/p22-consagracao", "sepia-grafico", "Retomada",
  "(convite) Hoje nós vamos procurar, dentro do Antigo Testamento, os sinais que apontam para a Eucaristia.",
  "OS SINAIS DA <b>EUCARISTIA</b>",
  '<div class="tit" style="top:30%">SINAIS DA EUCARISTIA<br><b>PARTE 2 · O PÃO QUE VEIO ANTES</b></div>',
  "A elevação da hóstia em sépia escurecida, com o título do episódio e PARTE 2.",
  "Congelamento em sépia (efeito da série); o título sobe.", "Record scratch leve.", "grafico", "congela", ""),
 ("02", "ep08/m02-deserto", None, "1º sinal · O maná",
  "(contando) O primeiro sinal aparece logo no caminho do Êxodo. O povo de Israel atravessou o mar e entrou no deserto. (seco) E o deserto não dá comida.",
  "O DESERTO <b>NÃO DÁ COMIDA</b>", '<div class="contador">1º SINAL</div>',
  "Sol a pino. Moisés à frente, a mão esquerda fazendo sombra sobre os olhos, o cajado na direita; ao lado, uma mulher com um cesto vazio; atrás, a fila do povo e os jumentos até o horizonte. Chão rachado.",
  "O povo caminha devagar; o calor treme o horizonte. Em “não dá comida”, a câmera desce até o cesto vazio.", "Vento seco, passos na areia.", "clipe", "", ""),
 ("03", "ep08/m03-murmuram", None, "1º sinal · O maná", "Ali, com fome, o povo começou a murmurar contra Moisés.",
  "O POVO <b>MURMUROU</b>",
  '<div class="balao" style="left:8%;top:12%">CADÊ A COMIDA?</div><div class="car" style="top:88%">ÊXODO 16</div>',
  "Acampamento ao entardecer. Quatro reclamando: um homem grande com a mão esquerda na barriga e uma tigela vazia estendida na direita; uma mulher de braços cruzados; um menino segurando um cesto vazio com as duas mãos; um velho de mão na cintura. À direita, Moisés ergue as duas mãos pedindo calma, o cajado apoiado no ombro. Balão CADÊ A COMIDA? (humor).",
  "O homem sacode a tigela vazia; Moisés balança as mãos pedindo calma.", "Burburinho de reclamação; um ronco de barriga.", "clipe", "",
  "Humor leve (balão e ronco de barriga): nota 9."),
 ("04", "ep08/m04-ceu", None, "1º sinal · O maná", "(solene) E Deus respondeu: “Eis que vou fazer chover pão do céu sobre vós.”",
  "PÃO <b>DO CÉU</b>",
  '<div class="quadro-nat" style="top:60%">“VOU FAZER CHOVER<br><b>PÃO DO CÉU</b>”</div><div class="car" style="top:88%">ÊXODO 16,4</div>',
  "Moisés de costas no alto de uma pedra, os dois braços abertos, o cajado fincado ao lado; as nuvens escuras se abrem e um facho de luz dourada desce sobre ele. Acampamento pequeno ao fundo.",
  "O facho de luz se alarga; o manto se move com o vento.", "A trilha abre; trovão distante e suave.", "clipe", "",
  "Redação da citação: nota 5."),
 ("05", "ep08/m05-mana", None, "1º sinal · O maná", "(maravilhado) Toda manhã, o chão amanhecia coberto de pequenos grãos brancos.",
  "PEQUENOS <b>GRÃOS BRANCOS</b>", '<div class="car" style="top:88%">ÊXODO 16,14</div>',
  "Amanhecer no acampamento, visto do chão: a terra coberta de grãos brancos miúdos, como geada; tendas e o sol nascendo ao fundo. Sem pessoas.",
  "Câmera rente ao chão, avançando devagar; os grãos brilham com o sol.", "Silêncio de manhã, um pássaro.", "imagem", "", ""),
 ("06", "ep08/m06-que-e-isto", None, "1º sinal · O maná",
  "O povo olhava aquilo e perguntava: (curioso) “Que é isto?”, e daí veio o nome maná, que quer dizer justamente “que é isto?”.",
  "“<b>QUE É ISTO?</b>”",
  '<div class="balao" style="left:10%;top:12%">QUE É ISTO?</div><div class="meio ouro" style="left:58%;top:13%">= MANÁ</div><div class="car" style="top:88%">ÊXODO 16,15 · 31</div>',
  "Uma família agachada sobre o chão branco: o pai coça a cabeça com a mão direita, a esquerda no joelho; a menina, no meio, mostra os grãos na palma esquerda e aponta com a direita; a mãe segura um jarro de barro com as duas mãos. Balão QUE É ISTO? e, ao lado, = MANÁ.",
  "A menina ergue a mão com os grãos; o pai coça a cabeça.", "Plim curto na pergunta.", "clipe", "",
  "Origem do nome maná: nota 6."),
 ("07", "ep08/m07-colhendo", None, "1º sinal · O maná",
  "(caloroso) Era um pão que vinha do alto, dado de graça, todos os dias, para sustentar o povo durante a caminhada.",
  "DADO <b>DE GRAÇA</b>",
  '<div class="meio" style="left:8%;top:6%">DO ALTO</div><div class="meio" style="left:8%;top:12%">DE GRAÇA</div><div class="meio" style="left:8%;top:18%">TODOS OS DIAS</div>',
  "O povo colhendo: em primeiro plano, uma mulher ajoelhada deixa os grãos caírem das duas mãos num jarro de barro; um menino sorridente segura um cesto cheio com as duas mãos; ao fundo, outros quatro colhem perto das tendas.",
  "Os grãos caem das mãos no jarro; o menino levanta o cesto.", "Grãos caindo no barro; a trilha fica calorosa.", "clipe", "", ""),
 ("08a", "ep08/m08-cafarnaum", None, "1º sinal · O maná",
  "(cúmplice) Guarde essa imagem. Porque séculos depois, numa sinagoga de Cafarnaum, Jesus vai olhar para aquela mesma história e dizer:",
  "NA SINAGOGA DE <b>CAFARNAUM</b>", '<div class="selo" style="left:8%;top:5%">SÉCULOS DEPOIS</div><div class="car" style="top:88%">JOÃO 6,59</div>',
  "Sinagoga de pedra escura, luz entrando pelas janelas altas. Jesus de pé, a mão direita no peito, a esquerda aberta para os ouvintes, sentados de costas para a câmera.",
  "Corte seco do deserto para a sinagoga, com o selo SÉCULOS DEPOIS. Jesus olha para os ouvintes.", "Eco de pedra, silêncio atento.", "clipe", "", ""),
 ("08b", "ep08/m08-cafarnaum", None, "1º sinal · O maná",
  "(devagar, solene) “Eu sou o pão vivo descido do céu. Quem comer deste pão viverá para sempre. E o pão que eu darei é a minha carne para a vida do mundo.”",
  "“EU SOU O <b>PÃO VIVO</b>”",
  '<div class="quadro-nat" style="top:56%">“EU SOU O <b>PÃO VIVO</b><br>DESCIDO DO CÉU”</div><div class="car" style="top:88%">JOÃO 6,51</div>',
  "A mesma cena, mais perto de Jesus. A frase entra em serifa, com PÃO VIVO em dourado.",
  "Câmera aproxima devagar do rosto; a mão esquerda se abre um pouco mais.", "A trilha sustenta uma nota longa.", "clipe", "",
  "Redação da citação: nota 5."),
 ("09a", "ep08/m07-colhendo", "lapis", "1º sinal · O maná", "(firme) O maná alimentava por um dia.",
  "POR <b>UM DIA</b>", '<div class="meio" style="left:8%;top:6%">FIGURA · O MANÁ</div>',
  "A colheita do maná, agora em lápis (a figura).", "A cor sai da imagem e fica o desenho.", "Lápis riscando.", "grafico", "", ""),
 ("09b", "ep06/p24-comunhao", None, "1º sinal · O maná", "O pão de Jesus alimenta para sempre.",
  "PARA <b>SEMPRE</b>", '<div class="meio ouro" style="left:8%;top:6%">REALIDADE · A EUCARISTIA</div><div class="car" style="top:88%">CATECISMO 1094</div>',
  "A comunhão do Ep. 05 (reuso): o padre apresenta a hóstia e a fiel se inclina para receber.",
  "Em cores cheias, em contraste com o lápis do plano anterior.", "Sino suave.", "imagem", "",
  "Catecismo 1094: “o maná do deserto prefigurava a Eucaristia, «o verdadeiro Pão do céu»”."),
 ("10", "ep08/l10-elias-foge", None, "2º sinal · O pão de Elias",
  "(mais baixo) O segundo sinal é mais silencioso. Elias era um profeta de Deus, e por causa disso vivia sendo perseguido.",
  "ELIAS, <b>PERSEGUIDO</b>", '<div class="contador">2º SINAL</div>',
  "Elias corre pelo deserto ao entardecer, o cajado na mão direita, o braço esquerdo solto, o rosto assustado olhando para o lado; ao longe, no horizonte, os muros de uma cidade. Poeira atrás dos pés.",
  "Ele corre em direção à câmera; a poeira sobe.", "Passos corridos, respiração ofegante.", "clipe", "", ""),
 ("11", "ep08/l11-elias-arvore", None, "2º sinal · O pão de Elias",
  "Fugiu para o deserto, sentou-se debaixo de uma árvore e pediu para morrer. (devagar) Ele estava no limite. Sem força, sem companhia, sem futuro.",
  "NO <b>LIMITE</b>",
  '<div class="meio" style="left:8%;top:6%">SEM FORÇA</div><div class="meio" style="left:8%;top:12%">SEM COMPANHIA</div><div class="meio" style="left:8%;top:18%">SEM FUTURO</div><div class="car" style="top:88%">1 REIS 19,4</div>',
  "Elias sentado no chão, encostado no tronco de um arbusto do deserto com flores brancas, a cabeça baixa, as duas mãos caídas sobre as pernas com as palmas para cima; o cajado largado no chão. Pôr do sol.",
  "A cabeça dele cai um pouco mais; o sol desce. Câmera parada.", "A trilha quase some; vento.", "clipe", "",
  "A Ave-Maria e o lecionário dizem “junípero”; o autor escreveu “árvore”. A imagem serve às duas."),
 ("12", "ep08/l12-anjo", None, "2º sinal · O pão de Elias", "(suave) Foi então que um anjo o tocou e disse: “Levanta-te e come”.",
  "“<b>LEVANTA-TE</b> E COME”", '<div class="balao" style="left:36%;top:15%">LEVANTA-TE E COME</div>',
  "Noite de lua. Elias deitado de lado, as duas mãos sob a cabeça, abrindo os olhos; o anjo ajoelhado atrás dele toca o ombro de Elias com a mão direita, a esquerda sobre o próprio joelho. Brilho dourado em volta do anjo.",
  "A mão do anjo pousa no ombro; Elias abre os olhos devagar.", "Um brilho suave; a trilha volta com uma nota quente.", "clipe", "", ""),
 ("13", "ep08/l13-pao", None, "2º sinal · O pão de Elias",
  "Elias abriu os olhos e viu, ali ao lado, um pão assado sobre pedras e uma jarra de água.",
  "UM PÃO E <b>UMA JARRA</b>", '<div class="car" style="top:88%">1 REIS 19,6</div>',
  "Rente ao chão: um pão redondo, recém-assado, sobre cinzas e brasas cercadas de pedras, com um fio de vapor; à direita, uma jarra de barro. Ao fundo, fora de foco, Elias deitado sob a árvore.",
  "O vapor sobe do pão; as brasas pulsam. Câmera aproxima devagar.", "Brasa estalando.", "imagem", "",
  "“Sobre pedras” ou “debaixo da cinza”: nota 7."),
 ("14", "ep08/l14-dorme", None, "2º sinal · O pão de Elias", "(seco, sorrindo) Comeu, bebeu e deitou-se de novo.",
  "E DEITOU-SE <b>DE NOVO</b>", '<div class="balao" style="left:10%;top:36%">Zzz…</div><div class="selo" style="left:60%;top:8%">+ 5 MINUTINHOS</div>',
  "Elias dormindo de barriga para cima, a boca aberta, as duas mãos cruzadas sobre a barriga; ao lado da cabeça, o pão mordido e a jarra. O anjo de pé, as duas mãos na cintura, olha para ele com meio sorriso e uma sobrancelha erguida (humor).",
  "Elias ronca; o anjo balança a cabeça devagar.", "Ronco; um suspiro do anjo.", "clipe", "",
  "Humor leve (Zzz e o selo): nota 9."),
 ("15", "ep08/l12-anjo", None, "2º sinal · O pão de Elias",
  "O anjo voltou, tocou nele outra vez e disse: (firme) “Levanta-te e come, porque tens um longo caminho a percorrer”.",
  "UM <b>LONGO CAMINHO</b>",
  '<div class="balao" style="left:14%;top:13%">LEVANTA-TE E COME:<br>TENS UM LONGO CAMINHO</div><div class="car" style="top:88%">1 REIS 19,5-7</div>',
  "O anjo toca o ombro de Elias pela segunda vez (reuso do plano 12, com outro trecho do clipe).",
  "Outro trecho do mesmo clipe; a câmera, na montagem, vem do lado oposto.", "O mesmo brilho, um tom acima.", "clipe", "",
  "No plano 14 Elias dorme de barriga para cima e aqui está de lado: se incomodar, é uma imagem nova no Canva."),
 ("16", "ep08/l16-horeb", None, "2º sinal · O pão de Elias",
  "(impressionado) E o texto diz algo impressionante: com a força daquele único alimento, Elias caminhou quarenta dias e quarenta noites até chegar ao monte de Deus.",
  "<b>40 DIAS</b> E 40 NOITES",
  '<div class="crono">DIA 40</div><div class="selo" style="left:8%;top:5%">1 REFEIÇÃO · 40 DIAS</div><div class="car" style="top:88%">1 REIS 19,8</div>',
  "Elias de costas, pequeno, caminhando firme por uma trilha sinuosa rumo a um monte enorme com o cume dourado pelo sol; o cajado na mão direita, o braço esquerdo solto; a fila de pegadas atrás dele. Contador de dias no canto.",
  "Ele caminha; o contador corre de DIA 1 a DIA 40 e o céu alterna dia e noite.", "Passos firmes; a trilha cresce.", "clipe", "", ""),
 ("17", "ep08/l13-pao", None, "A Eucaristia",
  "(olhando para quem assiste) Perceba o detalhe. Não era só um pão: era um pão que sustentava o impossível. Um pão que dava para quarenta dias de caminhada.",
  "SUSTENTAVA O <b>IMPOSSÍVEL</b>", '<div class="meio" style="left:8%;top:6%">FIGURA · O PÃO DE ELIAS</div>',
  "O pão sobre as brasas (reuso do plano 13), bem de perto.", "Câmera aproxima do pão até ele encher o quadro.", "Brasa estalando; a trilha segura.", "imagem", "", ""),
 ("18", "ep06/p22-consagracao", None, "A Eucaristia",
  "(devagar, caloroso) É exatamente isso que a Eucaristia faz com a gente: um alimento pequeno, simples, que sustenta uma vida inteira de caminhada.",
  "UMA <b>VIDA INTEIRA</b> DE CAMINHADA",
  '<div class="meio ouro" style="left:8%;top:6%">REALIDADE · A EUCARISTIA</div><div class="car" style="top:88%">ECCLESIA DE EUCHARISTIA 61</div>',
  "O pão redondo vira a hóstia elevada pelo padre no altar (reuso do Ep. 05), no mesmo lugar do quadro.",
  "Fusão do pão para a hóstia; depois a câmera abre até os fiéis de joelhos.", "Sino de consagração.", "imagem", "",
  "Por que a encíclica e não o Catecismo: nota 8."),
 ("18b", "ep08/t20-templo", None, "Levado à perfeição",
  "E tem mais um esboço: os sacrifícios do Templo. Todo dia, o sacerdote repetia os mesmos sacrifícios. (sorrindo) Sem folga, sem feriado.",
  "TODO DIA, <b>OS MESMOS</b> SACRIFÍCIOS",
  '<div class="selo" style="left:8%;top:5%">ACRÉSCIMO · NOTA 12</div><div class="meio" style="left:8%;top:11%">FIGURA · OS SACRIFÍCIOS</div><div class="balao" style="left:50%;top:20%">PRÓXIMO…</div><div class="car" style="top:88%">HEBREUS 10,11</div>',
  "Pátio do Templo. À direita, o sacerdote cansado: a mão esquerda na testa, a direita na borda do altar com o fogo aceso. À esquerda, uma fila que some pelo portão, cada pessoa com um cordeirinho no colo. Nenhum animal ferido.",
  "Ele enxuga a testa; a fila dá um passo; a fumaça sobe. Câmera parada.", "Balidos, fogo e um suspiro comprido.", "clipe", "",
  "Plano novo. O humor fica aqui e para antes da cruz."),
 ("18c", "credo01/c15b-cruz", None, "Levado à perfeição",
  "(sério, devagar) Jesus levou tudo isso à perfeição: um único sacrifício, na cruz, uma vez para sempre.",
  "<b>UMA VEZ</b> PARA SEMPRE",
  '<div class="meio ouro" style="left:8%;top:6%">REALIDADE · A CRUZ</div><div class="car" style="top:88%">HEBREUS 10,10-12 · CATECISMO 614</div>',
  "A cruz ao pôr do sol (a imagem aprovada do Credo · Ep. 01, versão moderada). Sem balão, sem selo de humor. UMA VEZ PARA SEMPRE entra devagar, em dourado.",
  "Câmera sobe devagar do pé da cruz até o rosto; as nuvens se movem.", "A trilha para; uma nota grave e longa. Silêncio de um segundo antes da frase seguinte.", "imagem", "",
  "Catecismo 614: “Este sacrifício de Cristo é único, leva à perfeição e ultrapassa todos os sacrifícios.”"),
 ("18d", "ep06/p22-consagracao", None, "Levado à perfeição",
  "(firme) Por isso, na missa, Jesus não morre de novo. Não é um sacrifício novo, nem um complemento: é o mesmo sacrifício da cruz, tornado presente no altar, sem derramamento de sangue.",
  "O <b>MESMO</b> SACRIFÍCIO",
  '<div class="meio" style="left:8%;top:6%"><s>DE NOVO</s> · <s>OUTRO</s> · <s>COMPLEMENTO</s></div><div class="meio ouro" style="left:8%;top:12%">O MESMO · TORNADO PRESENTE</div><div class="car" style="top:88%">CATECISMO 1366 · 1367</div>',
  "A consagração (reuso). DE NOVO, OUTRO e COMPLEMENTO entram e são riscadas no tempo da fala; por último acende O MESMO · TORNADO PRESENTE.",
  "Fusão da cruz para a hóstia, no mesmo ponto do quadro.", "Sino de consagração; a trilha volta baixa.", "grafico", "",
  "Catecismo 1367: “de modo incruento”. Nota 12."),
 ("18e", "ep06/p12-adoracao", None, "Levado à perfeição",
  "(olhando para quem assiste) E repara: não é um símbolo, nem uma simples lembrança. (devagar) É Ele mesmo: presença real.",
  "É ELE MESMO: <b>PRESENÇA REAL</b>",
  '<div class="meio" style="left:30%;top:5%"><s>SÍMBOLO</s></div><div class="meio" style="left:30%;top:10%"><s>SIMPLES LEMBRANÇA</s></div><div class="car" style="top:88%">CATECISMO 1374</div>',
  "A capela do sacrário do Ep. 05 (reuso): a lâmpada e as velas acesas, dois jovens de joelhos diante do sacrário dourado. SÍMBOLO e SIMPLES LEMBRANÇA entram riscadas; a luz do sacrário cresce em “É Ele mesmo”.",
  "Câmera aproxima devagar do sacrário; as chamas das velas oscilam.", "Silêncio de capela; uma nota aguda e limpa em “presença real”.", "imagem", "",
  "Catecismo 1374: “verdadeira, real e substancialmente”, o corpo, o sangue, a alma e a divindade de Jesus Cristo."),
 ("19", "ep07/e15-bordao", None, "Bordão e logo", "(sorrindo) E foi assim que eu aprendi. E agora você também.",
  "E AGORA <b>VOCÊ TAMBÉM</b>", "",
  "O Lucas no quarto (a mesma imagem da parte 1): mão direita no peito, a esquerda sobre a Bíblia. Aponta em “você” com a mesma mão; congela no fim de “também”; cartão da logo com o Amém.",
  "Mão direita no peito até “E agora”; aponta em “você”; parado em “também”; congela.", "Record scratch no congelamento; Amém e sino da vinheta.", "clipe", "",
  "Um clipe serve às duas partes. Quem diz o bordão: nota 2."),
]


def palavras(t):
    return len(re.sub(r"\([^)]*\)", "", t).split())


RITMO, CAUDA = 444 / 144.0, 5.3  # palavras por segundo do Ep. 04 já acelerado (1,3x); cauda do cartão final
cores = {"Gancho": "#7A2E22", "O esboço": "#6B5418", "Tipologia": "#3E2A5C", "As figuras": "#1E4E6B",
         "Gancho para a parte 2": "#1E6B5A", "Retomada": "#7A2E22", "1º sinal · O maná": "#6B5418",
         "2º sinal · O pão de Elias": "#3E2A5C", "A Eucaristia": "#1E6B3A", "Levado à perfeição": "#8A3A1E", "Bordão e logo": "#5C3A1A"}


def mmss(x):
    return f"{int(x // 60)}:{int(round(x % 60)):02d}"


def narr_html(fala):
    return re.sub(r"\(([^)]+)\)", r"<em>(\1)</em>", e(fala))


vistos = {}  # imagem -> (parte, plano) onde apareceu primeiro


def montar(P, parte):
    total = sum(palavras(p[4]) for p in P)
    t = 0.0
    tempos = []
    for p in P:
        d = palavras(p[4]) / RITMO or 1.5
        if p[3] == "Bordão e logo":
            d += CAUDA
        tempos.append((t, d)); t += d
    dur = t
    blocos = []
    for p, (ini, d) in zip(P, tempos):
        if not blocos or blocos[-1][0] != p[3]:
            blocos.append([p[3], ini, d])
        else:
            blocos[-1][2] += d
    html_tempo = "".join(
        f'<a href="#p{parte}b{i}" style="flex:{d:.2f};background:{cores[bl]}">{e(bl)}<span>{mmss(ini)}</span></a>'
        for i, (bl, ini, d) in enumerate(blocos))
    cards = []
    bloco_atual, bi, novas = None, -1, 0
    for (num, img, ef, bl, fala, leg, extra, natela, mov, som, tipo, cls, nota), (ini, d) in zip(P, tempos):
        if bl != bloco_atual:
            bloco_atual = bl; bi += 1
            cards.append(f'<div class="bloco-titulo" id="p{parte}b{bi}"><h3>{e(bl)}</h3><span>{mmss(ini)}</span></div>')
        reuso = ""
        if img in vistos:
            pp, nn = vistos[img]
            reuso = f' <span class="reuso">(mesma imagem do plano {nn}{"" if pp == parte else " da parte " + str(pp)})</span>'
        elif not img.startswith(("ep07/", "ep08/")):
            origem = "Credo · Ep. 01" if img.startswith("credo01/") else "Ep. 05"
            reuso = f' <span class="reuso">(imagem do {origem})</span>'
        else:
            novas += 1
        vistos.setdefault(img, (parte, num))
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
    clipes = len({p[1] for p in P if p[10] == "clipe"})
    return dict(total=total, dur=dur, tempo=html_tempo, cards="".join(cards), planos=len(P), novas=novas, clipes=clipes)


A = montar(P1, 1)
B = montar(P2, 2)


def roteiro_html(arq):
    bloco = (RAIZ / arq).read_text(encoding="utf-8").split("```")[1].strip()
    out = []
    for ln in bloco.splitlines():
        ln = ln.strip()
        if not ln:
            continue
        if ln.startswith("[") and ln.endswith("]"):
            out.append(f"<h4>{e(ln.strip('[]'))}</h4>"); continue
        if ln.startswith("(tom:"):
            out.append(f'<p class="tom">{e(ln.strip("()"))}</p>'); continue
        x = e(ln).replace("‖", '<span class="pz">‖</span>').replace("|", '<span class="pz">|</span>')
        out.append("<p>" + re.sub(r"\(([^)]+)\)", r"<em>(\1)</em>", x) + "</p>")
    return "\n".join(out)

# ---------- notas de revisão ----------
notas = """
<li><h4>Divisão em duas partes e as frases de ligação</h4>
<p><span class="decide">DECIDIR</span>O texto é o seu, palavra por palavra. Para dividir, mexi em três pontos:</p>
<ul>
<li><b>Parte 1, plano 14a:</b> “<s>Hoje</s> nós vamos olhar para uma dessas figuras.” ficou “Nós vamos olhar para uma dessas figuras.”</li>
<li><b>Parte 1, plano 14b:</b> “<s>Hoje</s> nós vamos procurar…” ficou “<b>Na parte 2,</b> nós vamos procurar, dentro do Antigo Testamento, os sinais que apontam para a Eucaristia.”</li>
<li><b>Parte 2, plano 01:</b> frase nova, para quem não viu a parte 1: “Na parte 1, a gente viu: o Antigo Testamento é o esboço a lápis; o Novo traz as cores.” Em seguida vem a sua frase original, com o “Hoje”.</li>
</ul>
<p>As referências entre parênteses (Ex 16,4; Jo 6,51; 1Rs 19,5-7; 1Rs 19,8) não são lidas: entram como carimbo na tela. Os travessões viraram vírgula ou dois pontos.</p></li>
<li><h4>Quem diz o bordão</h4>
<p><span class="decide">DECIDIR</span>Você escolheu “sem personagem fixo”. Como o bordão precisa de alguém, propus o <b>Lucas</b>: ele abre a parte 1 entediado com a Bíblia e fecha as duas partes já desperto, com a mão no peito. <b>A:</b> Lucas (como está; 2 imagens novas, 1 clipe de bordão para as duas partes). <b>B:</b> o Davi, da série do Credo. <b>C:</b> Priscila e Leandro, como no Ep. 04. Trocar é refazer 2 imagens no Canva, sem custo de fal.ai.</p></li>
<li><h4>Título do episódio e das partes</h4>
<p><span class="decide">DECIDIR</span>Usei <b>“Sinais da Eucaristia no Antigo Testamento”</b> para o episódio, <b>“O esboço a lápis”</b> para a parte 1 e <b>“O pão que veio antes”</b> para a parte 2 (com o subtítulo “O maná · O pão de Elias”). Os nomes entram na capa, nas pastas do Drive e na legenda; trocar agora não custa nada.</p></li>
<li><h4>Parte 1, plano 8: a frase de Santo Agostinho</h4>
<p>No Catecismo (n. 129) o texto é: <q>o Novo Testamento está oculto no Antigo, enquanto o Antigo é desvendado no Novo</q> e, em seguida, <q>O Novo está oculto no Antigo, e o Antigo está patente no Novo</q>. O corpo do parágrafo diz “Segundo um velho adágio”; o nome de Santo Agostinho está na nota 110 (Quaestiones in Heptateuchum 2, 73). A sua redação (“escondido” e “se torna claro”) é uma paráfrase fiel e ficou como você escreveu; o carimbo é SANTO AGOSTINHO · CATECISMO 129. <span class="decide">SE QUISER</span>trocar pelas palavras do Catecismo (“oculto” e “patente”) muda duas palavras da narração.</p></li>
<li><h4>Parte 2, planos 4 e 8b: a redação das citações</h4>
<p><span class="decide">CONFERIR</span>As duas citações estão como você escreveu, mas não achei essa redação nas traduções que consegui ler:</p>
<ul>
<li><b>Ex 16,4.</b> Seu texto: “Eis que vou fazer chover pão do céu sobre vós”. Bíblia Ave-Maria: <q>Vou fazer chover pão do alto do céu.</q></li>
<li><b>Jo 6,51.</b> Seu texto: “…viverá para sempre. E o pão que eu darei é a minha carne para a vida do mundo”. Lecionário: <q>Eu sou o pão vivo descido do céu. Quem comer deste pão viverá eternamente. E o pão que eu darei é a minha carne dada para a vida do mundo.</q></li>
</ul>
<p>Se a sua Bíblia (CNBB ou Jerusalém, que não consegui abrir daqui) traz a sua redação, fica como está. Caso contrário, me diga qual tradução seguir e eu ajusto a narração e a tela antes da gravação.</p></li>
<li><h4>Parte 2, plano 6: “maná quer dizer ‘que é isto?’”</h4>
<p><span class="decide">CONFERIR</span>Ex 16,15 diz: <q>“Que é isso?”, pois não sabiam o que era</q>, e Ex 16,31: <q>Os israelitas deram a esse alimento o nome de maná.</q> A explicação de que o nome vem da pergunta não está no texto das traduções lidas (costuma vir em nota de rodapé), e eu não consegui ler uma fonte que a traga. <b>A:</b> manter, depois de você conferir na nota da sua Bíblia. <b>B:</b> trocar por “…e perguntava: ‘Que é isto?’. E o pão ficou com o nome de maná.” (afirma apenas o que o texto diz).</p></li>
<li><h4>Parte 2, planos 11 e 13: a árvore e o pão “sobre pedras”</h4>
<p><span class="decide">CONFERIR</span>A Ave-Maria diz <q>um pão cozido debaixo da cinza e um vaso de água</q>; o lecionário, <q>um pão assado debaixo da cinza e um jarro de água</q>. “Sobre pedras” não aparece nas duas. A imagem mostra o pão sobre cinzas e brasas cercadas de pedras, e serve às duas redações. A árvore, nas duas traduções, é um <q>junípero</q>; “árvore” está correto e ficou. O monte, no lecionário, é <q>o monte de Deus</q> (Horeb), como você escreveu.</p></li>
<li><h4>Parte 2, plano 18: Elias e a Eucaristia</h4>
<p>O Catecismo <b>não</b> apresenta o pão de Elias como figura da Eucaristia (procurei em todas as páginas; a palavra “maná” aparece nos números 1094 e 1334, e Elias em outros contextos). A ligação é sustentada por duas fontes conferidas: a <b>liturgia</b> do 19º Domingo do Tempo Comum, ano B, que lê 1Rs 19,4-8 junto com Jo 6,41-51, e <b>São João Paulo II</b>, Ecclesia de Eucharistia, n. 61: <q>temos a Eucaristia e, na sua presença, podemos ouvir no fundo do coração, como que dirigidas a nós, as mesmas palavras que ouviu o profeta Elias: «Levanta-te e come, porque ainda tens um caminho longo a percorrer»</q>. Por isso o carimbo cita a encíclica. A sua narração não atribui nada ao Catecismo: nada a mudar.</p></li>
<li><h4>Toques de humor</h4>
<p><span class="decide">DECIDIR</span>Depois do seu pedido (“não esqueça do humor leve”), entraram mais três: a borracha dispensada pelo pincel (parte 1, plano 09c, com frase nova), o selo 1 REFEIÇÃO · 40 DIAS (parte 2, plano 16) e o sacerdote do Templo com a fila de cordeirinhos e o “Sem folga, sem feriado” (plano 18b). Na cruz, na missa e no sacrário (planos 18c, 18d e 18e) não há piada. Os anteriores, todos de montagem (sem custo): o Lucas com o balão de sono (parte 1, plano 1); o povo com o balão CADÊ A COMIDA? e um ronco de barriga (parte 2, plano 3); Elias roncando com o selo + 5 MINUTINHOS e o anjo de mãos na cintura (plano 14). A narração não muda. Se achar que o tema pede mais sobriedade, saem os balões e ficam as imagens.</p></li>
<li><h4>Parte 1, planos 11b e 12: as referências</h4>
<p>“Israel já anunciava a Igreja”: o Catecismo 762 diz que, pela sua eleição, <q>Israel deve ser o sinal da reunião futura de todas as nações</q>. Cordeiro: n. 608 (<q>o cordeiro pascal, símbolo da redenção de Israel na primeira Páscoa</q>; a nota remete a Ex 12,3-14). Profeta e rei: n. 436 (eram ungidos os reis, os sacerdotes e, <q>em raros casos</q>, os profetas; Jesus realiza a <q>tríplice função de sacerdote, profeta e rei</q>). Mar Vermelho e Batismo: n. 1221 (<q>É sobretudo a travessia do Mar Vermelho […] que anuncia a libertação operada pelo Baptismo</q>).</p></li>
<li><h4>Imagens e reusos</h4>
<p><span class="feito">FEITO</span>27 imagens novas no Canva (13 na parte 1, 14 na parte 2; as duas últimas, o Sermão da Montanha e o Templo, vieram com os acréscimos da nota 12), conferidas uma a uma em resolução cheia: quantas pessoas, quantos braços e mãos, qual mão segura o quê, nenhum texto na imagem. Reusos: Santo Agostinho (Credo · Ep. 01) e a consagração e a comunhão do Ep. 05, que têm o Thiago e a Clara de costas ou de lado. Se preferir uma missa sem personagens de outro episódio, são 2 imagens novas no Canva.</p></li>
<li><h4>Acréscimos de 14/12: as sugestões do áudio</h4>
<p><span class="decide">DECIDIR</span>Ouvi o áudio e coloquei no episódio os quatro pontos que ele pede. O texto destes planos é meu (o do resto continua o seu, palavra por palavra): leia e troque o que quiser antes de gravar.</p>
<ul>
<li><b>“Não vim abolir a Lei, mas levá-la à perfeição”</b> (parte 1, plano 09b). Mt 5,17 na Bíblia Ave-Maria: <q>Não julgueis que vim abolir a Lei ou os profetas. Não vim para os abolir, mas sim para levá-los à perfeição.</q> O Catecismo 577 cita o mesmo versículo. Em seguida, a frase nova do plano 09c: “Jesus não passou a borracha no esboço. Ele pintou o quadro.”</li>
<li><b>Os sacrifícios do Templo levados à perfeição pelo sacrifício único da cruz</b> (parte 2, planos 18b e 18c). Hb 10,11-12: <q>todo sacerdote se ocupa diariamente com o seu ministério e repete inúmeras vezes os mesmos sacrifícios que, todavia, não conseguem apagar os pecados, Cristo ofereceu pelos pecados um único sacrifício</q>. Hb 10,10: <q>uma vez para sempre</q>. Catecismo 614: <q>Este sacrifício de Cristo é único, leva à perfeição e ultrapassa todos os sacrifícios.</q></li>
<li><b>Não morre de novo; não é um sacrifício novo nem um complemento; é atualizado de forma incruenta</b> (plano 18d). Catecismo 1366: a Eucaristia <q>representa (torna presente) o sacrifício da cruz</q>. 1367: <q>O sacrifício de Cristo e o sacrifício da Eucaristia são um único sacrifício</q>; o mesmo Cristo que se ofereceu <q>de modo cruento sobre o altar da cruz, agora está contido e é imolado de modo incruento</q>. Na narração, “incruento” virou “sem derramamento de sangue”, para quem nunca ouviu a palavra; se preferir o termo, ele cabe.</li>
<li><b>Presença real, não simbólica</b> (plano 18e). Catecismo 1374: estão <q>contidos, verdadeira, real e substancialmente, o corpo e o sangue, conjuntamente com a alma e a divindade de nosso Senhor Jesus Cristo</q>.</li>
</ul>
<p>Três cuidados de redação. <b>Primeiro:</b> no áudio ele diz que a Eucaristia “não representa” Jesus e “não é uma coisa espiritual”. O Catecismo usa justamente “representa (torna presente)” e chama a Eucaristia de memorial (1330, 1366); por isso escrevi “não é um símbolo, nem uma simples lembrança”, que diz o que ele quis dizer sem contradizer o texto oficial. <b>Segundo:</b> “peso eterno e infinito” ficou “uma vez para sempre” (Hb 10,10; Hb 9,12 fala em <q>redenção eterna</q>); “infinito” não está nos textos que li. <b>Terceiro:</b> você tinha escolhido “apenas maná e Elias”. Os sacrifícios do Templo não entraram como terceiro sinal: são o fecho que amarra os dois à cruz e à missa. Se preferir sem o Templo, sai o plano 18b e o 18c começa em “Jesus levou tudo isso à perfeição”.</p>
<p>Com os acréscimos, a parte 1 ganhou cerca de 12 segundos e a parte 2, cerca de 28; as duas continuam abaixo dos 3 minutos do Shorts.</p></li>
"""

SLUG = "Sinais da Eucaristia no Antigo Testamento"
pagina = f"""<meta charset="utf-8">
<title>Storyboard Ep. 06 · partes 1 e 2</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Montserrat:wght@500;700;800&display=swap">
<style>{css}</style>
<div class="pagina">
  <header>
    <div class="olho">Narrador Católico · Ep. 06 · em duas partes</div>
    <h1>Sinais da Eucaristia <span>no Antigo Testamento</span></h1>
    <p class="lead">O Antigo Testamento como o esboço a lápis de um quadro que o Novo vem colorir. Na parte 1, a ideia de tipologia e as grandes figuras (o mar Vermelho, Israel, o cordeiro, o profeta, o rei) que apontam para Jesus Cristo. Na parte 2, dois sinais da Eucaristia: o maná do deserto e o pão que o anjo deu a Elias. Texto do autor, enviado em 14/12; narração direta sobre cenas bíblicas, com o Lucas abrindo e fechando. Imagens de cena geradas no Canva e conferidas uma a uma. Os textos da tela entram na montagem. A narração está em cada plano (linha “Narração”) e inteira, com as rubricas, depois dos planos.</p>
    <div class="ficha-ep">
      <span class="chip">Parte 1: <b>{mmss(A['dur'])}</b> · {A['planos']} planos · {A['total']} palavras</span>
      <span class="chip">Parte 2: <b>{mmss(B['dur'])}</b> · {B['planos']} planos · {B['total']} palavras</span>
      <span class="chip"><b>27</b> imagens novas · <b>5</b> reusos</span>
      <span class="chip">Bordão: <b>Lucas</b> (a decidir)</span>
      <span class="chip">Fecho: congela no fim de <b>“também”</b></span>
      <span class="chip">Notas com decisão: <b>1, 2, 3, 5, 6, 7, 9 e 12</b></span>
    </div>
  </header>
  <section id="elenco">
    <div class="olho">Elenco</div>
    <div class="elenco">{html_elenco}</div>
  </section>
  <section id="parte1">
    <div class="parte-cab"><h2><small>EP. 06 · PARTE 1</small>O esboço a lápis</h2><p class="lead" style="margin-top:4px">O Lucas acha que o Antigo Testamento é um livro de histórias antigas. Não é: é o esboço que Deus desenhou antes de dar a realidade. A Igreja chama isso de tipologia. Termina com o convite para a parte 2.</p></div>
    <div class="tempo">{A['tempo']}</div>
    <div class="tempo-legenda"><span>0:00</span><span>{mmss(A['dur'])}</span></div>
    <div class="planos">{A['cards']}</div>
  </section>
  <section class="quebra parte-sep" id="parte2">
    <div class="parte-cab"><h2><small>EP. 06 · PARTE 2</small>O pão que veio antes</h2><p class="lead" style="margin-top:4px">Dois sinais da Eucaristia no Antigo Testamento. O maná: pão do alto, de graça, todos os dias, até Jesus dizer em Cafarnaum “Eu sou o pão vivo descido do céu”. E o pão de Elias: um alimento pequeno que sustenta quarenta dias de caminhada. No fim, o que as figuras anunciavam: o sacrifício único da cruz, tornado presente na missa, e a presença real.</p></div>
    <div class="tempo">{B['tempo']}</div>
    <div class="tempo-legenda"><span>0:00</span><span>{mmss(B['dur'])}</span></div>
    <div class="planos">{B['cards']}</div>
  </section>
  <section class="quebra" id="narracao">
    <div class="olho">Narração completa para gravar</div>
    <p class="lead">O seu texto com as rubricas, dividido nas duas partes (mudanças na nota 1), mais os acréscimos da nota 12: duas frases no fim do bloco Tipologia da parte 1 e o bloco Levado à perfeição da parte 2. Ritmo natural, como nos episódios anteriores; depois eu acelero e sincronizo a legenda. As duas partes cabem numa gravação única ou em duas, como preferir. | = respiro curto · ‖ = respiro longo.</p>
    <article class="roteiro"><h3>Ep. 06 · Parte 1 · “O esboço a lápis”</h3>{roteiro_html("docs/ep07-roteiro.md")}</article>
    <article class="roteiro" style="margin-top:18px"><h3>Ep. 06 · Parte 2 · “O pão que veio antes”</h3>{roteiro_html("docs/ep08-roteiro.md")}</article>
  </section>
  <section class="quebra" id="notas">
    <div class="olho">Notas de revisão</div>
    <p class="lead">Catecismo conferido no texto oficial (vatican.va) e Bíblia na tradução Ave-Maria e no lecionário, em 14/12, com as frases entre aspas copiadas de lá. Em amarelo, o que espera a sua decisão ou conferência antes da gravação; em verde, o que já está feito.</p>
    <ol class="notas">{notas}</ol>
  </section>
  <section class="quebra" id="producao">
    <div class="olho">Produção</div>
    <ol class="passos-prod">
      <li>O autor aprova o storyboard e responde às notas em amarelo (1, 2, 3, 5, 6, 7, 9 e 12), ou pede ajuste em qualquer plano.</li>
      <li>Gravação da narração com as rubricas; o áudio vem para mim.</li>
      <li>Clipes no fal.ai, apenas depois da autorização do autor: {A['clipes']} na parte 1 e {B['clipes']} na parte 2 ({A['clipes'] + B['clipes']} no total; o do bordão serve às duas). Estimativa: entre US$ {(A['clipes'] + B['clipes']) * 5 * 0.14:.0f} e US$ {(A['clipes'] + B['clipes']) * 10 * 0.14:.0f}, de 5 a 10 s por clipe, a cerca de US$ 0,14/s. Trilha e sonoplastia, também com autorização.</li>
      <li>Montagem no mesmo motor dos episódios anteriores: legenda karaokê, carimbos, sépia, efeito “do lápis à cor”, fecho padrão com o congelamento conferido; prévia de cada parte para o autor aprovar.</li>
    </ol>
  </section>
  <p class="fontes">Fontes conferidas em 14/12. Catecismo da Igreja Católica (texto oficial em português, vatican.va): n. 128, 129 e 130 (tipologia; o adágio de Santo Agostinho na nota 110 do n. 129), 436 (reis, sacerdotes e profetas ungidos; a tríplice função de Jesus), 608 (o cordeiro pascal), 762 (Israel, sinal da reunião futura de todas as nações), 1094 (as figuras; “o maná do deserto prefigurava a Eucaristia”), 1221 (a travessia do mar Vermelho e o Batismo), 1334 (o maná e o pão da Palavra de Deus); para os acréscimos da nota 12: 577 (Mt 5,17), 614 (o sacrifício único), 1366 e 1367 (o mesmo sacrifício, tornado presente, de modo incruento) e 1374 (a presença real). Bíblia (Ave-Maria, bibliaonline.com.br): Ex 16,4.14.15.31; Jo 6,32.49.51.59; 1Rs 19,4-8; 1Cor 10,1-4; Mt 5,17; Hb 7,27; Hb 9,12; Hb 10,1.10-12.14. Lecionário do 19º Domingo do Tempo Comum, ano B (1Rs 19,4-8; Jo 6,41-51), lido na Liturgia Diária da Canção Nova. São João Paulo II, Ecclesia de Eucharistia (2003), n. 61, e Bento XVI, homilia de Corpus Christi de 22/05/2008 (vatican.va). Não conferido: a origem do nome “maná” e as traduções CNBB e Jerusalém (notas 5, 6 e 7).</p>
</div>
"""
(RAIZ / "docs/ep07-08-storyboard.html").write_text(pagina, encoding="utf-8")
print("ok", len(pagina) // 1024, "KB;", "parte 1:", A['planos'], "planos,", A['total'], "palavras,", mmss(A['dur']), A['clipes'], "clipes;",
      "parte 2:", B['planos'], "planos,", B['total'], "palavras,", mmss(B['dur']), B['clipes'], "clipes")
