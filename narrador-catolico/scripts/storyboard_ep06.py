#!/usr/bin/env python3
"""Uso: python3 -I scripts/storyboard_ep06.py

Gera docs/ep06-storyboard.html (Ep. 05 · "Os 7 erros na missa") com as imagens de cena de assets/img/ep06
(Nano Banana Pro, com o elenco como referência), no visual dos storyboards do ep. 3 e do Natal."""
import base64
import html
import io
import pathlib
import json
import re

from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parent.parent
IMG = RAIZ / "assets/img/ep06"
css = (RAIZ / "docs/ep03-04-storyboard.html").read_text(encoding="utf-8")
css = css[css.find("<style>") + 7: css.find("</style>")]
css += """
.quadro .tela { position: absolute; left: 22%; right: 22%; top: 9.5%; height: 15%; background: rgba(255,255,255,0.0); color: #1A1424; font-weight: 800; font-size: 5.5px; line-height: 1.25; display: flex; flex-direction: column; justify-content: center; gap: 1px; padding: 0 3px; z-index: 3; }
.quadro .tela b { color: #8A2E22; }
.quadro .x { position: absolute; z-index: 4; color: #FF5A4E; font-weight: 800; font-size: 26px; line-height: 1; text-shadow: 0 0 3px #000; }
.quadro .contador { position: absolute; right: 6%; top: 4%; z-index: 4; font-family: var(--legenda, Montserrat); font-weight: 800; font-size: 8px; letter-spacing: 0.06em; color: #fff; background: rgba(150,22,18,0.92); border: 1px solid #FFD9CF; padding: 3px 6px; }
.quadro .contador.ok { background: rgba(30,107,58,0.92); border-color: #CFF5DA; }
.refazer { font-size: 11px; font-weight: 700; color: #FF8A7E; }
.quadro .quadro-nat { position: absolute; left: 10%; right: 10%; top: 30%; text-align: center; font-family: var(--serifa); font-weight: 700; font-size: 9px; letter-spacing: 0.08em; color: var(--creme); background: rgba(18,13,10,0.82); border: 1px solid #A8832E; padding: 4px 6px; z-index: 4; }
.quadro .quadro-nat b { color: var(--ouro); }
.quadro.escuro .foto { filter: brightness(0.45); }
.reuso { font-size: 11px; font-weight: 700; color: var(--apagado); }
.pessoa .fotos img { object-position: 50% 12%; }
"""

def b64(caminho, larg, alt=None, recorte=None):
    im = Image.open(caminho).convert("RGB")
    if recorte:
        w, h = im.size
        im = im.crop(tuple(int(v) for v in (recorte[0] * w, recorte[1] * h, recorte[2] * w, recorte[3] * h)))
    if alt is None:
        alt = int(im.height * larg / im.width)
    im = im.resize((larg, alt), Image.LANCZOS)
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=80, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()

e = html.escape

# ---------- elenco ----------
elenco = [
    ("Thiago", IMG / "ref-thiago.png", (0.08, 0.02, 0.92, 0.5),
     "Uns 17 anos, irmão da Clara. Comete os sete erros e corrige um por um. Quem mais apanha do humor: a bolha de chiclete, o banco virado sofá, o abraço antes da hora, a largada na bênção.", "NOVO · ESCOLHIDO DE 2 OPÇÕES"),
    ("Clara", IMG / "ref-clara.png", (0.08, 0.02, 0.92, 0.5),
     "Uns 19 anos, irmã mais velha do Thiago. Também erra (celular na leitura, chiclete), e é por ela que o episódio mostra a confissão e a comunhão. Roupa da missa: blusa de manga com gola alta, costas cobertas, saia midi.", "NOVA · ESCOLHIDA DE 2 OPÇÕES"),
    ("O Padre", IMG / "ref-padre.png", (0.1, 0.0, 0.9, 0.5),
     "Novo neste episódio, parecido com o padre da paróquia (pedido do autor, 03/12, a partir das fotos que ele enviou). Celebra a missa de casula branca; confessa de estola roxa.", "NOVO · APROVADO PELO AUTOR"),
    ("Fátima", RAIZ / "assets/img/ep03/recorte-fatima.png", (0.1, 0.0, 0.9, 0.5),
     "A mesma do ep. 2 e 3. No banco da frente, olha feio para o pé do Thiago e depois sorri aliviada.", "REFERÊNCIA PRONTA"),
]
html_elenco = "\n".join(
    f'<div class="pessoa"><div class="fotos"><img alt="{e(n)}" src="{b64(c, 320, 400, r)}"></div><h3>{e(n)}</h3><p>{e(t)}</p><span class="estado">{e(st)}</span></div>'
    for n, c, r, t, st in elenco)

REFAZER = {}

def cont(n, ok=False):
    return f'<div class="contador{" ok" if ok else ""}">ERROS: {n}/7</div>'

# ---------- planos ----------
# (img, bloco, narração exibida, legenda curta (HTML), sobreposições HTML, na tela, movimento, som, tipo, classes extra)
P = [
 ("p01-gancho", "Gancho", "Tem SETE erros nesta missa. Aposto que você comete pelo menos três.",
  "OS 7 ERROS <b>NA MISSA</b>", '<div class="tit">OS <b>7 ERROS</b><br>NA MISSA</div>' + cont(0),
  "Título e contador desde o primeiro quadro (muita gente começa sem som). Os dois entram correndo pelo corredor: ele de bermuda de praia, regata e chinelo, bola de chiclete; ela de regata de alcinha e short, olhando o celular.", "Os dois correm em direção à câmera; o povo vira a cabeça.", "Começa a trilha, divertida; um “tic-tac” de jogo.", "clipe", ""),
 ("p01-gancho", "Gancho", "O Thiago e a Clara cometem os sete. Conta comigo.",
  "CONTA <b>COMIGO</b>", cont(0),
  "Congela em sépia com os dois no meio do corredor; círculos vermelhos pulsam no chiclete, no celular, no chinelo.", "Congelamento curto (efeito da série).", "Record scratch.", "imagem", "congela"),
 ("p02-relogio", "1 · Em cima da hora", "Um: chegar correndo, com o canto de entrada já no meio.",
  "1 · <b>EM CIMA DA HORA</b>", '<div class="rot">1 · EM CIMA DA HORA</div>' + cont(1),
  "O relógio marca 9h03; os dois entram atrasados. O contador sobe para 1/7.", "O ponteiro dos segundos anda; os dois passam correndo ao fundo.", "Som de “erro” de jogo no contador; canto de entrada ao fundo.", "clipe", ""),
 ("p03-cedo", "1 · Em cima da hora", "A missa começa ANTES da procissão: chegue cedo, acalme o coração, faça uma oração.",
  "CHEGUE <b>CEDO</b>", '<div class="car" style="top:12%">◀◀ REBOBINA</div>' + cont(1),
  "Rebobina: igreja quase vazia, os dois chegam cedo e rezam em silêncio.", "Aproximação lenta.", "Fita rebobinando; depois, silêncio de igreja.", "imagem", ""),
 ("p04-entrevista", "1 · Em cima da hora", "Ninguém entra em entrevista de emprego derrapando.",
  "ENTREVISTA DE EMPREGO <b>DERRAPANDO</b>", cont(1),
  "Corte cômico: o Thiago de terno entra derrapando numa sala de entrevista, papéis voando.", "Ele escorrega; a entrevistadora ergue a sobrancelha.", "Freada de tênis, papel voando.", "clipe", ""),
 ("p05-roupas", "2 · A roupa", "Dois: roupa de praia. Deus te ama de qualquer jeito, mas é questão de respeito.",
  "2 · <b>A ROUPA</b>", '<div class="rot">2 · A ROUPA</div>' + cont(2),
  "As roupas na cama, sem ninguém dentro delas (ilustra sem expor): à esquerda, bermuda de praia, regata, chinelo, blusa de alcinha e short; à direita, as roupas da missa.", "Câmera desce sobre a cama.", "Som de “erro” no contador.", "imagem", ""),
 ("p02-relogio", "2 · A roupa", "Você se arruma pra faculdade, pro trabalho… e pra casa do Senhor vai de qualquer jeito?",
  "PRA CASA DO SENHOR <b>DE QUALQUER JEITO?</b>", '<div class="car" style="top:12%">◀◀ VOLTA</div>' + cont(2),
  "Volta a cena da chegada: os dois de roupa de praia entrando na igreja.", "Imagem parada, zoom lento nas roupas.", "Trilha leve; um “hmm” de dúvida.", "imagem", ""),
 ("p05-roupas", "2 · A roupa", "Não precisa ser chique, muito menos caro: precisa ser RESPEITOSO.",
  "PRECISA SER <b>RESPEITOSO</b>", '<div class="tit">NÃO PRECISA SER CHIQUE<br><b>PRECISA SER RESPEITOSO</b></div>' + cont(2),
  "Cartela em serifa sobre as roupas.", "Imagem parada.", "Trilha leve.", "grafico", "escuro"),
 ("p05-roupas", "2 · A roupa", "Ele: calça, nada de bermuda e regata. Ela: busto e costas cobertos, roupa modesta.",
  "BUSTO E COSTAS <b>COBERTOS</b>", '<div class="x" style="left:14%;top:30%">✕</div><div class="x" style="left:14%;top:62%">✕</div>' + cont(2),
  "X vermelho na pilha da esquerda e visto verde na da direita, peça por peça, no ritmo da fala.", "Os X e os vistos carimbam um a um.", "Carimbo seco a cada peça.", "imagem", ""),
 ("p06-espelho", "2 · A roupa", "O Catecismo pede que até o traje mostre respeito e alegria por esse encontro.",
  "RESPEITO E <b>ALEGRIA</b>", '<div class="car" style="top:57%">CATECISMO 1387</div>' + cont(2),
  "Os dois prontos para sair, bem vestidos, sorrindo.", "Ela ajeita a gola dele.", "Trilha leve.", "imagem", ""),
 ("p07-chiclete", "3 · O chiclete", "Três: o chiclete.",
  "3 · <b>O CHICLETE</b>", '<div class="rot">3 · O CHICLETE</div>' + cont(3),
  "A bola de chiclete da Clara estoura na cara dela.", "A bola cresce e estoura; ela congela, sem graça.", "“Ploc” da bola; som de “erro” no contador.", "clipe", ""),
 ("p08-jejum", "3 · O chiclete", "Quem vai comungar faz jejum: uma hora antes, nada de comida nem bebida. Água e remédio estão liberados.",
  "<b>UMA HORA</b> ANTES", '<div class="car" style="top:57%">CÂN. 919</div>' + cont(3),
  "Na cozinha, o relógio marca 8h (missa às 9h); o Thiago com o copo d'água olhando o pão de queijo. Na tela: “1 HORA ANTES”, copo d'água e remédio com visto.", "Ele olha o pão de queijo e engole seco.", "Tic-tac do relógio da cozinha.", "imagem", ""),
 ("p08-jejum", "3 · O chiclete", "Uma hora. Dá para aguentar.",
  "DÁ PARA <b>AGUENTAR</b>", cont(3),
  "A Clara rindo do drama do irmão.", "Zoom rápido na cara de sofrimento dele.", "“Glup” discreto.", "imagem", ""),
 ("p09-direto", "4 · O Dono da casa", "Quatro: entrar sem cumprimentar o Dono da casa. No sacrário, Jesus está presente de verdade.",
  "4 · <b>O DONO DA CASA</b>", '<div class="rot">4 · O DONO DA CASA</div>' + cont(4),
  "Os dois passam direto pelo sacrário, de olho no celular; a lamparina vermelha acesa ao lado.", "Eles atravessam o quadro; a câmera fica no sacrário.", "Som de “erro” no contador.", "clipe", ""),
 ("p10-genuflexao", "4 · O Dono da casa", "Diante dele, genuflexão: joelho direito no chão.",
  "<b>GENUFLEXÃO</b>", '<div class="car" style="top:12%">SACRÁRIO → GENUFLEXÃO</div><div class="car" style="top:57%">IGMR 274</div>' + cont(4),
  "Rebobina: o Thiago faz a genuflexão diante do sacrário, joelho direito no chão.", "O joelho desce e sobe, devagar.", "Fita rebobinando; um toque de órgão.", "clipe", ""),
 ("p11-venia", "4 · O Dono da casa", "Diante do altar, vênia: uma inclinação profunda do corpo.",
  "<b>VÊNIA</b>", '<div class="car" style="top:12%">ALTAR → VÊNIA</div><div class="car" style="top:57%">IGMR 275</div>' + cont(4),
  "A Clara faz a inclinação profunda diante do altar.", "Ela se inclina e se levanta, devagar.", "Órgão suave.", "clipe", ""),
 ("p12-adoracao", "4 · O Dono da casa", "E antes de tomar o lugar, visite o Santíssimo: gesto bonito, piedoso e muito recomendado.",
  "VISITE O <b>SANTÍSSIMO</b>", cont(4),
  "Os dois ajoelhados diante do sacrário, na capela, com velas.", "Aproximação lenta; chamas das velas.", "Coro bem baixo.", "imagem", ""),
 ("p13-esparramado", "5 · Banco não é sofá", "Cinco: tratar o banco como sofá. Esparramado, pé no banco da frente, conversa paralela.",
  "5 · <b>BANCO NÃO É SOFÁ</b>", '<div class="rot">5 · BANCO NÃO É SOFÁ</div>' + cont(5),
  "O Thiago esparramado, o tênis no banco da frente; a Fátima olhando feio para o pé.", "Ele se espreguiça; ela vira devagar.", "Som de “erro” no contador; “hmpf” da Fátima.", "clipe", ""),
 ("p14-sentado", "5 · Banco não é sofá", "Igreja é lugar de silêncio, porque o Sagrado está ali, diante de nós.",
  "LUGAR DE <b>SILÊNCIO</b>", '<div class="car" style="top:12%">SILÊNCIO</div><div class="car" style="top:57%">IGMR 45</div>' + cont(5),
  "Os dois sentados direito, atentos; a Fátima sorri, aliviada.", "Imagem parada, luz dos vitrais.", "A trilha baixa; quase silêncio.", "imagem", ""),
 ("p15-celular", "6 · O celular", "Seis: celular na hora das leituras. Ali é DEUS falando com você:",
  "6 · <b>O CELULAR</b>", '<div class="rot">6 · O CELULAR</div>' + cont(6),
  "A Clara rolando o feed durante a leitura; o leitor no ambão ao fundo.", "O polegar rola a tela; notificações pipocando.", "Som de “erro”; vibração de celular.", "clipe", ""),
 ("p16-ambao", "6 · O celular", "“Nem só de pão vive o homem, mas de toda palavra que sai da boca de Deus.”",
  "DE TODA <b>PALAVRA</b>", '<div class="tit">NEM SÓ DE PÃO <b>VIVE O HOMEM</b></div><div class="car" style="top:57%">MT 4,4</div>' + cont(6),
  "O Lecionário aberto no ambão; o celular virado para baixo no banco. A frase em serifa.", "Aproximação lenta do Lecionário.", "Trilha some; um acorde sustentado.", "imagem", ""),
 ("p17-ofertorio", "6 · O celular", "A notificação espera. No ofertório, também.",
  "A NOTIFICAÇÃO <b>ESPERA</b>", cont(6),
  "Ofertório: o Padre eleva a patena; os dois atentos, sem celular à vista.", "O Padre ergue a patena.", "Vibração de celular abafada, ignorada.", "clipe", ""),
 ("p20-largada", "7 · A pressa", "Sete: a pressa. A bênção final não é tiro de largada: até porque o padre diz “o Senhor vos acompanhe”, e não “o Senhor vos alcance”.",
  "7 · <b>NÃO É TIRO DE LARGADA</b>", '<div class="rot">7 · A PRESSA</div><div class="balao" style="left:4%;top:12%;max-width:44%">IDE EM PAZ, E O SENHOR VOS ACOMPANHE!</div>' + cont(7),
  "Na bênção final, os dois agachados no corredor em posição de largada; balão do Padre: “Ide em paz, e o Senhor vos acompanhe!”. O contador sobe para 7/7.", "Eles se preparam para correr; o Padre abençoa. Na piada (“vos alcance”), os dois se entreolham, sem graça.", "Apito de largada, cortado no meio.", "clipe", ""),
 ("p21-saida", "7 · A pressa", "a gente deixa o lugar depois que o padre sai do altar.",
  "DEPOIS QUE O <b>PADRE SAI</b>", '<div class="car" style="top:12%">◀◀ REBOBINA</div>' + cont(7),
  "Rebobina: o Padre sai em procissão; os dois, de pé, esperam ele passar.", "A procissão atravessa o corredor.", "Fita rebobinando; canto final.", "clipe", ""),
 ("p18-paz-cedo", "Bônus · O abraço da paz", "E um bônus, que pega muita gente: o abraço da paz. O padre já começou o “Cordeiro de Deus” e o povo sai se abraçando? Calma.",
  "BÔNUS · <b>O ABRAÇO DA PAZ</b>", '<div class="rot">BÔNUS · O ABRAÇO DA PAZ</div><div class="balao" style="left:58%;top:24%">CALMA</div>' + cont(7).replace("ERROS: 7/7", "ERROS: 7/7 + BÔNUS"),
  "O contador ganha “+ BÔNUS”. O Thiago de braços abertos na hora do “Cordeiro de Deus”; o Padre ainda rezando; o povo olhando, confuso. Balão “CALMA” no “Calma” da narração.", "Ele abre os braços; ninguém retribui.", "Som de “erro”; grilo cômico.", "clipe", ""),
 ("p18b-convite", "Bônus · O abraço da paz", "A saudação da paz só acontece quando o padre convida. Se ele não convidar, a gente segue rezando.",
  "SÓ QUANDO O <b>PADRE CONVIDA</b>", '<div class="car" style="top:57%">IGMR 154</div>' + cont(7).replace("ERROS: 7/7", "ERROS: 7/7 + BÔNUS"),
  "O Padre atrás do altar, de braços abertos, convida para a paz; os dois esperam de pé, mãos juntas.", "Aproximação lenta do altar.", "Trilha leve.", "imagem", ""),
 ("p19-paz", "Bônus · O abraço da paz", "E quando ele convidar: um cumprimento simples, para quem está perto.",
  "PARA <b>QUEM ESTÁ PERTO</b>", '<div class="car" style="top:57%">IGMR 82</div>' + cont(7).replace("ERROS: 7/7", "ERROS: 7/7 + BÔNUS"),
  "Cumprimento sóbrio com quem está do lado.", "Aperto de mão, aceno de cabeça.", "Trilha leve.", "imagem", ""),
 ("p22-consagracao", "O que não é detalhe", "Agora, o que não entra em lista. Na consagração, o pão e o vinho se tornam o Corpo e o Sangue de Cristo: Jesus inteiro, corpo, sangue, alma e divindade.",
  "CORPO · SANGUE · <b>ALMA · DIVINDADE</b>", '<div class="car" style="top:57%">CATECISMO 1374</div>',
  "O contador SOME. A hóstia elevada, luz dourada, todos de joelhos. As quatro palavras entram uma a uma. Sem piada.", "Aproximação lenta da hóstia.", "Trilha cai; sino da consagração; coro bem baixo.", "clipe", ""),
 ("p22-consagracao", "O que não é detalhe", "De joelhos, olhos no altar. Todo respeito é pouco.",
  "TODO RESPEITO <b>É POUCO</b>", '<div class="tit">TODO RESPEITO <b>É POUCO</b></div>',
  "Título em serifa sobre a imagem.", "Imagem parada.", "Silêncio, só o coro.", "imagem", "escuro"),
 ("p23-confissao", "O que não é detalhe", "Na comunhão, primeiro a consciência: quem está em pecado grave se confessa antes.",
  "PRIMEIRO, <b>A CONSCIÊNCIA</b>", '<div class="car" style="top:57%">CATECISMO 1385</div>',
  "A Clara na fila do confessionário (o mesmo do ep. 3, parte 2).", "Aproximação lenta.", "Velas crepitando.", "imagem", ""),
 ("p24-comunhao", "O que não é detalhe", "Na fila, recolhimento. Uma reverência, “Amém”, e comungue ali mesmo, diante do ministro.",
  "UMA REVERÊNCIA, <b>“AMÉM”</b>", '<div class="balao" style="left:8%;top:30%">AMÉM</div><div class="car" style="top:57%">IGMR 160 · 161</div>',
  "A Clara inclina a cabeça diante do Padre, que mostra a hóstia; balão “AMÉM”.", "Ela se inclina; o Padre ergue a hóstia.", "Silêncio; coro baixíssimo.", "clipe", ""),
 ("p25-gracas", "O que não é detalhe", "De volta ao banco, silêncio e gratidão: Jesus está em você.",
  "JESUS <b>ESTÁ EM VOCÊ</b>", '<div class="car" style="top:57%">IGMR 88</div>',
  "Os dois de joelhos no banco, olhos fechados.", "Luz dourada cresce devagar.", "Coro sustentado.", "imagem", ""),
 ("p12-adoracao", "Fechamento", "Sete erros, uma razão: ELE está ali. E o corpo também reza.",
  "SETE ERROS, <b>UMA RAZÃO</b>", '<div class="tit">SETE ERROS,<br><b>UMA RAZÃO</b></div>' + cont(7, True).replace("ERROS: 7/7", "7/7 CORRIGIDOS"),
  "O contador vira “7/7 CORRIGIDOS”, verde. Retomada dos dois diante do sacrário.", "Aproximação lenta do sacrário.", "Sino de “moral da história” (padrão da série).", "imagem", ""),
 ("p26-bordao", "Bordão e logo", "E foi assim que eu aprendi. E agora você também.",
  "E AGORA <b>VOCÊ TAMBÉM</b>", "",
  "O Thiago e a Clara lado a lado dizem o bordão juntos, os dois com a mão no peito. Congela em “E agora”, com o gesto assentado; cartão da logo desenhada em linha.", "Os dois põem a mão no peito, depois apontam juntos para a câmera.", "Record scratch no congelamento; Amém com o sino único.", "clipe", "congela"),
]

def palavras(t):
    return len(re.sub(r"\([^)]*\)", "", t).split())

# Tempos reais: palavras da narração gravada (06/12, já tratada por voz_estudio.py), transcritas com tempo por palavra
# (faster-whisper, roteiro/ep06-palavras-whisper.json) e divididas por 1,3 (a aceleração usada na série).
import unicodedata
FATOR, CAUDA = 1.3, 5.3
def norm(x):
    x = unicodedata.normalize("NFD", x.lower())
    return re.sub(r"[^a-z0-9 ]", "", "".join(c for c in x if unicodedata.category(c) != "Mn"))
W = json.loads((RAIZ / "roteiro/ep06-palavras-whisper.json").read_text(encoding="utf-8"))
WN = [norm(w["p"]) for w in W]
pos, inicios = 0, []
for p in P:
    alvo = norm(p[2]).split()[:4]
    melhor = max(range(pos, len(W)), key=lambda i: (sum(1 for k, a in enumerate(alvo) if i + k < len(W) and WN[i + k] == a), -i))
    inicios.append(0.0 if not inicios else W[melhor]["i"] / FATOR)
    pos = melhor + 1
fim_fala = W[-1]["f"] / FATOR
tempos = [(a, (b if b is not None else fim_fala + CAUDA) - a) for a, b in zip(inicios, inicios[1:] + [None])]
DUR = fim_fala + CAUDA

def mmss(x):
    return f"{int(x // 60)}:{int(round(x % 60)):02d}"

cores = {"Gancho": "#7A2E22", "1 · Em cima da hora": "#8A4B1E", "2 · A roupa": "#6B5418", "3 · O chiclete": "#7A2E5C", "4 · O Dono da casa": "#3E2A5C",
         "5 · Banco não é sofá": "#1E4E6B", "6 · O celular": "#1E5A4E", "7 · A pressa": "#5C3A1A", "Bônus · O abraço da paz": "#7A5A1E", "O que não é detalhe": "#2A2016", "Fechamento": "#1E6B3A", "Bordão e logo": "#5C3A1A"}
blocos = []
for (img, bl, *_), (ini, d) in zip(P, tempos):
    if not blocos or blocos[-1][0] != bl:
        blocos.append([bl, ini, d])
    else:
        blocos[-1][2] += d
html_tempo = "".join(
    f'<a href="#b{i}" style="flex:{d:.2f};background:{cores[bl]}">{e(bl)}<span>{mmss(ini)}</span></a>' for i, (bl, ini, d) in enumerate(blocos))

vistos = {}
cards = []
bloco_atual = None
bi = -1
for n, ((img, bl, fala, leg, extra, natela, mov, som, tipo, cls), (ini, d)) in enumerate(zip(P, tempos), 1):
    if bl != bloco_atual:
        bloco_atual = bl; bi += 1
        cards.append(f'<div class="bloco-titulo" id="b{bi}"><h3>{e(bl)}</h3><span>{mmss(ini)}</span></div>')
    reuso = f' <span class="reuso">(mesma imagem do plano {vistos[img]})</span>' if img in vistos else ""
    if img in REFAZER and img not in vistos:
        reuso += f' <span class="refazer">({e(REFAZER[img])})</span>'
    vistos.setdefault(img, n)
    src = b64(IMG / f"{img}.png", 360, 640)
    tipo_txt = {"clipe": "clipe animado", "imagem": "imagem com movimento", "grafico": "gráfico"}[tipo]
    quadro = (f'<div class="quadro {cls}"><img class="foto" alt="{e(img)}" src="{src}">{extra}'
              f'<div class="leg">{leg}</div></div>')
    cards.append(
        f'<article class="plano">{quadro}<div><div class="cab"><span class="num">{n:02d}</span><span class="hora">{mmss(ini)} a {mmss(ini + d)}</span>'
        f'<span class="tipo {tipo}">{tipo_txt}</span>{reuso}</div>'
        f'<p class="fala">{e(fala)}</p><dl class="ficha"><dt>Na tela</dt><dd>{e(natela)}</dd><dt>Movimento</dt><dd>{e(mov)}</dd>'
        f'<dt>Som</dt><dd>{e(som)}</dd></dl></div></article>')

# ---------- narração completa ----------
rot = (RAIZ / "docs/ep06-roteiro.md").read_text(encoding="utf-8")
bloco = rot.split("```")[1].split("MAIÚSCULAS = ênfase")[1].strip()
linhas_html = []
for ln in bloco.splitlines():
    ln = ln.strip()
    if not ln:
        continue
    if ln.startswith("[") and ln.endswith("]") and "pausa" not in ln:
        linhas_html.append(f"<h4>{e(ln.strip('[]'))}</h4>"); continue
    if ln.startswith("(tom:"):
        linhas_html.append(f'<p class="tom">{e(ln.strip("()"))}</p>'); continue
    x = e(ln)
    x = re.sub(r"\[pausa longa\]", '<span class="pz">‖</span>', x)
    x = re.sub(r"\[pausa\]", '<span class="pz">|</span>', x)
    x = re.sub(r"\(([^)]+)\)", r"<em>(\1)</em>", x)
    linhas_html.append(f"<p>{x}</p>")
html_rot = "\n".join(linhas_html)

pagina = f"""<meta charset="utf-8">
<title>Storyboard Ep. 05 · Os 7 erros na missa</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Montserrat:wght@500;700;800&display=swap">
<style>{css}</style>
<div class="pagina">
  <header>
    <div class="olho">Narrador Católico · Episódio 05 · A postura na Santa Missa</div>
    <h1>Os 7 erros <span>na missa</span></h1>
    <p class="lead">O Thiago e a Clara cometem os sete erros numa missa de domingo e o vídeo conta cada um, como num jogo, com o contador na tela. A cada erro a cena rebobina e mostra o jeito certo. Depois do sétimo, o contador some: consagração e comunhão não entram em lista, e não têm piada. Plano a plano: o que aparece, o que se mexe, o que está escrito e o que se ouve. As imagens já são as de cena; os textos da tela entram na montagem.</p>
    <div class="ficha-ep">
      <span class="chip">Duração estimada <b>{mmss(DUR)}</b></span>
      <span class="chip"><b>{len(P)}</b> planos · <b>{len(vistos)}</b> imagens</span>
      <span class="chip">Bordão: <b>os dois juntos</b></span>
      <span class="chip">Fecho padrão: congela em <b>“E agora”</b></span>
    </div>
  </header>
  <section id="elenco">
    <div class="olho">Elenco</div>
    <div class="elenco">{html_elenco}</div>
  </section>
  <section>
    <div class="parte-cab"><h2><small>LINHA DO TEMPO</small>Ep. 05 · Os 7 erros na missa</h2></div>
    <div class="tempo">{html_tempo}</div>
    <div class="tempo-legenda"><span>0:00</span><span>{mmss(DUR)}</span></div>
    <div class="planos">{''.join(cards)}</div>
  </section>
  <section class="quebra" id="narracao">
    <div class="olho">Narração completa para gravar</div>
    <p class="lead">O texto exato, com as rubricas. Ritmo natural, como nos episódios anteriores; depois eu acelero e sincronizo a legenda. | = respiro curto · ‖ = respiro longo.</p>
    <article class="roteiro"><h3>Ep. 05 · “Os 7 erros na missa”</h3>{html_rot}</article>
  </section>
  <section class="quebra" id="producao">
    <div class="olho">Produção</div>
    <ol class="passos-prod">
      <li>Você aprova o storyboard e o elenco (Thiago e Clara) ou pede ajuste em qualquer plano.</li>
      <li>Refaço as duas imagens marcadas (relógio e saída de casa) e confiro mãos e braços de todas em resolução cheia.</li>
      <li>Você grava a narração com as rubricas e me manda o áudio.</li>
      <li>Com o áudio sincronizado: clipes no fal.ai no tempo de cada fala, narração no Chatterbox, trilha por cena e sonoplastia; montagem com o contador de erros, carimbos, sépia e fecho padrão; prévia para você aprovar.</li>
    </ol>
  </section>
  <p class="fontes">Fontes conferidas no site do Vaticano: Catecismo n. 1387 (gestos e traje que traduzem respeito, solenidade e alegria; jejum prescrito), 1374 (Cristo presente em corpo, sangue, alma e divindade), 1378 (adoração ajoelhando ou inclinando-se profundamente), 1385 (pecado grave: confissão antes da comunhão), 1324 (a Eucaristia, fonte e cume da vida cristã); Código de Direito Canônico, cân. 919 § 1 (jejum de uma hora, exceto água e remédios); Mt 4,4. Instrução Geral do Missal Romano, n. 43, 45, 82, 88, 154, 160, 161, 274 e 275, conferidos na tradução para o Brasil da edição típica de 2002 (texto da CNBB hospedado no site Clerus, da Congregação para o Clero); a redação do Missal de 2023 ainda não foi lida. No Brasil: de joelhos na consagração (n. 43); de pé ou de joelhos, na boca ou na mão, à escolha do fiel (n. 160 e 161); a CNBB não fixou qual reverência antes de comungar, por isso a narração diz só “uma reverência”. “Diante do ministro” vem da Redemptionis Sacramentum n. 92 (citada no Diretório da Arquidiocese de São Paulo), não da IGMR.</p>
</div>
"""
(RAIZ / "docs/ep06-storyboard.html").write_text(pagina, encoding="utf-8")
print("ok", len(pagina) // 1024, "KB;", len(P), "planos;", f"duração {mmss(DUR)}")
