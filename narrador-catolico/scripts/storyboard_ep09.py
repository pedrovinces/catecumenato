#!/usr/bin/env python3
"""Uso: python3 -I scripts/storyboard_ep09.py

Gera docs/ep09-storyboard.html (Ep. 07 · "7 momentos da missa") a partir da narração aprovada em 28/12
(docs/ep09-roteiro.md), com as imagens do Canva em assets/img/ep09 e reusos do Ep. 05 (assets/img/ep06).
PDFs: node scripts/storyboard_pdf.cjs <html> <celular.pdf> <A4.pdf>."""
import base64
import html
import io
import json
import pathlib
import re

from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parent.parent
IMG = RAIZ / "assets/img"
css = (RAIZ / "docs/ep07-08-storyboard.html").read_text(encoding="utf-8")
css = css[css.find("<style>") + 7: css.find("</style>")]
css += """
.quadro.escuro .foto { filter: brightness(0.45); }
.quadro .contador { background: rgba(62,42,92,0.94); border-color: #EBCB86; }
.quadro .contador.ok { background: rgba(30,107,58,0.92); border-color: #CFF5DA; }
.quadro .conta { position: absolute; z-index: 5; left: 50%; transform: translateX(-50%); width: 34px; height: 34px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-family: var(--sans); font-weight: 800; font-size: 19px; color: #1A1424; background: #F2C14E; border: 2px solid #fff; box-shadow: 0 2px 6px rgba(0,0,0,0.5); }
.quadro .opc { position: absolute; z-index: 5; font-family: var(--sans); font-weight: 800; font-size: 8.5px; letter-spacing: 0.04em; color: #fff; background: rgba(18,13,10,0.86); border: 1px solid #EBCB86; border-radius: 4px; padding: 3px 6px; white-space: nowrap; }
.quadro .opc.certo { background: #1E6B3A; border-color: #CFF5DA; }
.quadro .ponto { position: absolute; z-index: 5; width: 17px; height: 17px; margin: -8px 0 0 -8px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-family: var(--sans); font-weight: 800; font-size: 10px; color: #1A1424; background: #F2C14E; border: 1.5px solid #fff; }
.quadro .frase { position: absolute; left: 6%; right: 6%; z-index: 4; text-align: center; font-family: var(--serifa); font-weight: 700; font-size: 7px; line-height: 1.6; color: #fff; background: rgba(18,13,10,0.84); border: 1px solid #A8832E; border-radius: 5px; padding: 5px 5px; }
.quadro .frase b { color: #1A1424; background: #F2C14E; padding: 0 3px; border-radius: 2px; }
.quadro .risco { position: absolute; z-index: 5; font-family: var(--serifa); font-weight: 700; font-size: 21px; color: #fff; text-shadow: 0 0 4px #000; text-decoration: line-through; text-decoration-color: #E0241B; text-decoration-thickness: 4px; }
"""
e = html.escape


def b64(caminho, larg, alt=None, recorte=None):
    im = Image.open(caminho).convert("RGB")
    if recorte:
        w, h = im.size
        im = im.crop(tuple(int(v) for v in (recorte[0] * w, recorte[1] * h, recorte[2] * w, recorte[3] * h)))
    im = im.resize((larg, alt or int(im.height * larg / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=80, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


elenco = [
    ("Thiago", "ep06/ref-thiago", (0.08, 0.02, 0.92, 0.5), "O mesmo do Ep. 05. É quem erra: a dúvida do joelho, o agachamento, o mosquito, a cabeça no estacionamento e o Amém que escapa.", "DO EP. 05"),
    ("Clara", "ep06/ref-clara", (0.08, 0.02, 0.92, 0.5), "A mesma do Ep. 05. É ela quem mostra o sinal da cruz, a vênia e a Ave-Maria.", "DO EP. 05"),
    ("Dona Fátima", "ep09/g18-bordao-fatima", (0.08, 0.12, 0.92, 0.6), "A tia carola da igreja: fita vermelha com medalha, terço enrolado no punho, bolsa cheia de santinho. Sabe tudo de cor, reza por todo mundo, corrige com bronca e carinho. Está em sete situações e fecha o episódio.", "FECHA O EPISÓDIO"),
    ("O Padre", "ep06/ref-padre", (0.1, 0.0, 0.9, 0.5), "O mesmo do Ep. 05. Sem piada nas cenas do altar.", "DO EP. 05"),
]
html_elenco = "\n".join(
    f'<div class="pessoa"><div class="fotos"><img alt="{e(n)}" src="{b64(IMG / f"{c}.png", 320, 400, r)}"></div><h3>{e(n)}</h3><p>{e(t)}</p><span class="estado">{e(s)}</span></div>'
    for n, c, r, t, s in elenco)


def cont(n, ok=False):
    return f'<div class="contador{" ok" if ok else ""}">MOMENTOS: {n}/7</div>'


def rot(t):
    return f'<div class="rot">{t}</div>'


def car(t, top="57%"):
    return f'<div class="car" style="top:{top}">{t}</div>'


B = ["Gancho", "1 · O joelho", "2 · A inclinação", "3 · O sinal da cruz", "4 · As palavras certas", "5 · Receba o Senhor", "6 · As mãos", "7 · O Amém", "Fecho e bordão"]
# (imagem, bloco, narração, legenda, sobreposições, na tela, movimento, som, tipo, classes)
P = [
 ("ep09/g01-qual-joelho", 0, "Qual joelho vai ao chão na igreja: o direito ou o esquerdo?", "DIREITO OU <b>ESQUERDO?</b>",
  '<div class="tit" style="top:5%">QUAL <b>JOELHO?</b></div><div class="opc" style="left:8%;top:14.5%">DIREITO?</div><div class="opc" style="left:51%;top:14.5%">ESQUERDO?</div>',
  "A pergunta já está escrita no primeiro quadro (muita gente começa sem som). O Thiago olha para os próprios joelhos, a Clara também não sabe; atrás, a Dona Fátima, de terço na mão, olha para o céu e pede paciência.", "Ele olha de um joelho para o outro; a Dona Fátima suspira, olhando para o alto.", "Trilha divertida, tique-taque de programa de perguntas.", "clipe", ""),
 ("ep09/g01-qual-joelho", 0, "Três, dois, um.", "TRÊS, DOIS, <b>UM</b>",
  '<div class="conta" style="top:3%">3</div><div class="opc" style="left:8%;top:14.5%">DIREITO?</div><div class="opc" style="left:51%;top:14.5%">ESQUERDO?</div>',
  "A contagem 3, 2, 1 no alto, um número por palavra.", "Aproximação rápida nos joelhos.", "Três bipes e um sinal de fim de tempo.", "imagem", ""),
 ("ep06/p10-genuflexao", 1, "O direito. Até tocar o chão.", "O <b>DIREITO</b>",
  rot("1 · O JOELHO") + cont(1) + '<div class="opc certo" style="left:46%;top:84%">✓ DIREITO</div>',
  "A resposta: o Thiago faz a genuflexão diante do sacrário. Selo verde DIREITO longe do sacrário.", "O joelho desce até o chão, devagar (clipe do Ep. 05).", "Som de acerto; um toque de órgão.", "clipe", ""),
 ("ep06/p10-genuflexao", 1, "São sete gestos da missa. E no último tem uma palavra que você NÃO deve dizer.", "UMA PALAVRA QUE VOCÊ <b>NÃO DEVE DIZER</b>",
  '<div class="tit" style="top:6%"><b>7 MOMENTOS</b><br>DA MISSA</div><div class="risco" style="left:51%;top:52%">? ? ?</div>',
  "Título do episódio e uma palavra escondida, riscada. É a promessa que segura até o fim.", "Imagem escurecida, zoom lento.", "Nota de suspense.", "grafico", "escuro"),
 ("ep06/p12-adoracao", 1, "Genuflexão é adoração. Por isso ela é reservada ao Santíssimo. Passou diante do sacrário? Joelho direito no chão.", "GENUFLEXÃO É <b>ADORAÇÃO</b>",
  car("IGMR 274", "12%") + cont(1), "Os dois diante do sacrário. Nenhum letreiro sobre ele.", "Aproximação lenta; chamas das velas.", "Coro bem baixo.", "clipe", ""),
 ("ep09/g03-academia", 1, "Devagar. Não é agachamento de academia.", "NÃO É <b>AGACHAMENTO</b>",
  cont(1) + '<div class="x" style="left:8%;top:12%">✕</div><div class="balao" style="left:42%;top:14%">REZANDO POR ELE...</div>', "Corte cômico: o Thiago agacha na academia com a roupa da missa, e a Dona Fátima, sentada no banco de musculação como se fosse o da igreja, reza o terço por ele. A piada fica fora da igreja, longe do Santíssimo.", "Ele treme de esforço; ela passa as contas do terço e abre um olho para ver se ele melhorou.", "Gemido de esforço; cochicho de reza.", "clipe", ""),
 ("ep06/p11-venia", 2, "Dois: diante do altar não é joelho. É inclinação profunda.", "ALTAR: <b>INCLINAÇÃO PROFUNDA</b>",
  rot("2 · A INCLINAÇÃO") + cont(2) + car("IGMR 275", "84%"), "A Clara faz a inclinação diante do altar.", "Ela se inclina e se levanta, devagar (clipe do Ep. 05).", "Som do contador; órgão suave.", "clipe", ""),
 ("ep09/g05-nome-jesus", 2, "E tem duas que quase ninguém faz. Inclinar a cabeça ao nome de JESUS.", "AO NOME DE <b>JESUS</b>",
  cont(2) + '<div class="tit" style="top:14%"><b>JESUS</b></div>' + car("IGMR 275", "84%"), "O nome JESUS entra no alto e, na mesma hora, os dois baixam a cabeça.", "As cabeças se inclinam e voltam.", "Um sino pequeno no nome.", "clipe", ""),
 ("ep09/g06-credo", 2, "E, no Creio, em “e se encarnou”, a igreja inteira se inclina.", "A IGREJA INTEIRA <b>SE INCLINA</b>",
  cont(2) + '<div class="frase" style="top:12%">“...e <b>se encarnou</b>...”</div>' + car("IGMR 137", "23%"), "A igreja inteira se inclina ao mesmo tempo.", "A inclinação percorre os bancos como uma onda.", "Vozes rezando o Creio, ao fundo.", "clipe", ""),
 ("ep09/g07-natal", 2, "No Natal, nessa hora, a gente ajoelha.", "NO NATAL, <b>A GENTE AJOELHA</b>",
  cont(2) + car("IGMR 137", "13%"), "Missa de Natal: os dois de joelhos, o presépio aceso ao fundo.", "Aproximação lenta; luzes piscando.", "Caixinha de música, bem baixa.", "imagem", ""),
 ("ep09/g08-sinal", 3, "Três: o sinal da cruz. Mão direita: testa, peito, ombro esquerdo, ombro direito.", "TESTA, PEITO, <b>OMBRO, OMBRO</b>",
  rot("3 · O SINAL DA CRUZ") + cont(3) + "@PONTOS@", "Os quatro pontos numerados acendem um a um, no ritmo da fala. O ombro esquerdo dela aparece à direita de quem assiste.", "A mão direita percorre os quatro pontos, sem pressa; a imagem é a do terceiro.", "Uma nota de sino para cada ponto.", "clipe", ""),
 ("ep09/g09-mosquito", 3, "Aquele rabisco no ar parece mais espantar mosquito.", "ESPANTANDO <b>MOSQUITO</b>",
  cont(3) + '<div class="balao" style="left:40%;top:15%">É ASSIM, MEU FILHO!</div>', "O Thiago faz o sinal correndo, espantando um mosquito; a Dona Fátima segura o pulso dele e refaz o gesto com calma, como se faz com criança.", "A mão abana; ela agarra o pulso e leva até a testa; o mosquito foge.", "Zumbido de mosquito, cortado quando ela segura a mão.", "clipe", ""),
 ("ep09/g10-cruzinhas", 3, "No Evangelho são três cruzinhas, com o polegar: na testa, na boca e no peito.", "COM O <b>POLEGAR</b>",
  cont(3) + car("IGMR 134", "12%"), "O Thiago traça as três cruzinhas com o polegar; a imagem é a da segunda, na boca.", "O polegar vai da testa à boca e da boca ao peito, um ponto por palavra.", "Três notas subindo.", "clipe", ""),
 ("ep09/g05-nome-jesus", 3, "A Palavra na mente, nos lábios e no coração.", "",
  '<div class="frase" style="top:26%">NA <b>MENTE</b><br>NOS <b>LÁBIOS</b><br>NO <b>CORAÇÃO</b></div>', "As três palavras entram em coluna, sobre a imagem escurecida.", "Imagem parada.", "Trilha serena.", "grafico", "escuro"),
 ("ep06/p25-gracas", 4, "Quatro: as palavras. É “perdoai-NOS as nossas ofensas”. É “venha A nós o vosso reino”.", "",
  cont(4) + '<div class="frase" style="top:14%">perdoai-<b>NOS</b> as nossas ofensas<br>venha <b>A</b> nós o vosso reino</div>', "As duas frases do Pai-nosso, com a palavra certa em destaque.", "A palavra certa pulsa quando é falada.", "Som do contador; um “plim” em cada palavra.", "imagem", ""),
 ("ep09/g11-ave-maria", 4, "E na Ave-Maria: “bendita sois VÓS entre as mulheres”, “bendito é o fruto DO vosso ventre, Jesus”.", "",
  cont(4) + '<div class="frase" style="top:67%">bendita sois <b>VÓS</b> entre as mulheres<br>bendito é o fruto <b>DO</b> vosso ventre</div>', "A Clara reza com um terço comum; a Dona Fátima, com um terço gigante que chega ao chão. As frases ficam abaixo dos rostos.", "A Clara olha de canto para o terço gigante; velas tremulando.", "Harpa suave; “plim” em cada palavra.", "imagem", ""),
 ("ep09/g12-estacionamento", 4, "No automático a boca reza e a cabeça fica no estacionamento.", "A CABEÇA NO <b>ESTACIONAMENTO</b>",
  "", "O Thiago reza com o olhar perdido; no balão, ele procura o carro. O contador sai para não cobrir o balão.", "A boca mexe; no balão, ele coça a cabeça.", "Alarme de carro abafado.", "clipe", ""),
 ("ep06/p18b-convite", 5, "Cinco. O padre diz: “Orai, irmãos e irmãs, para que o MEU e o VOSSO sacrifício seja aceito”.", "",
  rot("5 · RECEBA O SENHOR") + cont(5) + '<div class="frase" style="top:68%">o <b>MEU</b> e o <b>VOSSO</b> sacrifício</div>', "O padre no altar, voltado para o povo. A frase fica embaixo, sobre os bancos.", "Aproximação lenta do altar.", "Som do contador; a trilha fica solene.", "imagem", ""),
 ("ep09/g13-responde", 5, "O meu e o vosso: você também está oferecendo. Por isso a gente fica de pé e responde:", "VOCÊ TAMBÉM <b>ESTÁ OFERECENDO</b>",
  cont(5) + car("IGMR 146", "13%"), "O povo de pé, mãos juntas. A Dona Fátima responde de cor, de olhos fechados, mais alto que todos; os vizinhos se afastam.", "O povo se levanta.", "Bancos rangendo, todos de pé.", "clipe", ""),
 ("ep09/g13-responde", 5, "“Receba o Senhor por tuas mãos este sacrifício, para glória do seu nome, para nosso bem e de toda a sua santa Igreja.”", "",
  '<div class="frase" style="top:12%;font-size:7.5px">Receba o Senhor por tuas mãos<br>este sacrifício,<br>para glória do seu nome,<br>para nosso bem<br>e de toda a sua santa Igreja.</div>', "A resposta inteira na tela, linha por linha, para a pessoa aprender. A legenda sai para não repetir.", "Cada linha acende na hora da fala.", "Vozes do povo, bem baixas, junto com a narração.", "clipe", ""),
 ("ep09/g14-resmungo", 5, "Quem respondia “hum, hum, hum... santa Igreja” agora sabe a letra.", "“HUM, HUM, HUM...”",
  cont(5) + '<div class="balao" style="left:5%;top:11%">HUM, HUM, HUM...</div><div class="balao" style="left:47%;top:17%">TÁ NO FOLHETO!</div>', "O Thiago resmunga de boca fechada; a Dona Fátima debruça no ombro dele e aponta a linha no folheto.", "Ele olha de lado; o dedo dela bate no folheto, impaciente.", "Murmúrio abafado; três batidinhas no papel.", "clipe", ""),
 ("ep09/g15-maos", 6, "Seis: no Pai-nosso, levanta as mãos ou não levanta? Três, dois, um.", "LEVANTA OU <b>NÃO LEVANTA?</b>",
  cont(6) + '<div class="conta" style="top:14%">3</div>', "Ele de mãos abertas, ela de mãos juntas, um olhando para o outro. Contagem 3, 2, 1.", "Ele sobe e desce as mãos, em dúvida.", "Os mesmos bipes do gancho.", "clipe", ""),
 ("ep09/g16-padre-orante", 6, "O Missal manda o PADRE estender as mãos. Para o povo, ele não manda.", "O MISSAL MANDA O <b>PADRE</b>",
  cont(6) + car("IGMR 152", "84%"), "O padre de mãos estendidas no altar. O carimbo fica na frente do altar, longe dele, do cálice e da patena.", "Imagem parada, luz do vitral.", "Trilha serena.", "imagem", ""),
 ("ep09/g05-nome-jesus", 6, "Então siga o padre da sua paróquia: se ele convidar, levante. Sem convite, mãos juntas e o coração no Pai.", "",
  cont(6) + '<div class="frase" style="top:12.5%">CONVIDOU? <b>LEVANTE</b><br>SEM CONVITE? <b>MÃOS JUNTAS</b></div>', "Os dois de mãos juntas. A regra em duas linhas, sem chamar ninguém de errado.", "Aproximação lenta.", "Coro suave.", "imagem", ""),
 ("ep09/g17-amem", 7, "Sete: a palavra que você não diz. No Pai-nosso da missa NÃO tem Amém.", "NÃO TEM <b>AMÉM</b>",
  cont(7) + '<div class="risco" style="left:33%;top:9%">AMÉM</div><div class="balao" style="left:42%;top:19%">SHHH!</div>', "A palavra escondida do começo aparece: AMÉM, riscado. O Thiago soltou sozinho e a igreja olhou; a Dona Fátima manda ficar quieto.", "Ele tapa a boca; as cabeças viram; o dedo dela vai aos lábios.", "Silêncio total, um “amém” solitário ecoando, e o “shhh!” dela.", "clipe", ""),
 ("ep09/g16-padre-orante", 7, "Porque a oração ainda não acabou. O padre continua sozinho: “Livrai-nos de todos os males, ó Pai”.", "A ORAÇÃO <b>NÃO ACABOU</b>",
  cont(7) + car("IGMR 81 · 153", "84%"), "O padre continua, de mãos estendidas.", "Zoom lento.", "Trilha cresce devagar.", "clipe", ""),
 ("ep09/g13-responde", 7, "E o povo fecha: “Vosso é o reino, o poder e a glória para sempre”.", "",
  cont(7) + '<div class="frase" style="top:12.5%">Vosso é o <b>reino</b>,<br>o <b>poder</b> e a <b>glória</b><br>para sempre</div>', "O povo responde junto, com força.", "Luz dourada cresce.", "Vozes do povo; acorde cheio.", "clipe", ""),
 ("ep09/g03-academia", 8, "Gesto sem sentido é ginástica.", "SEM SENTIDO, É <b>GINÁSTICA</b>", cont(7, True), "Volta a academia, por um segundo.", "Imagem parada.", "Apito curto.", "imagem", ""),
 ("ep06/p12-adoracao", 8, "Gesto com sentido é oração. Manda para quem senta do seu lado na missa.", "COM SENTIDO, É <b>ORAÇÃO</b>", cont(7, True), "Volta a adoração. O contador fica verde.", "Aproximação lenta do sacrário.", "Sino da moral da história (padrão da série).", "imagem", ""),
 ("ep09/g18b-bordao-fatima-aponta", 8, "E foi assim que eu aprendi. E agora você também.", "E AGORA <b>VOCÊ TAMBÉM</b>", "",
  "A Dona Fátima diz o bordão: quem “senta do seu lado na missa” é ela. Mão no peito até “E agora”, aponta em “você” e a imagem congela no FIM de “também”; cartão da logo.", "A mão direita sai do peito e aponta para a câmera (a imagem é a do quadro que congela).", "Disco arranhado no congelamento; Amém com o sino.", "clipe", "congela"),
]
# testa, peito, ombro esquerdo dela (direita da tela), ombro direito dela (esquerda da tela), em % do quadro
PONTOS = [(50, 27), (47, 64), (75, 50), (24, 54)]
pontos = "".join(f'<div class="ponto" style="left:{x}%;top:{y}%">{i}</div>' for i, (x, y) in enumerate(PONTOS, 1))
P = [tuple(c.replace("@PONTOS@", pontos) if isinstance(c, str) else c for c in p) for p in P]

# ritmo medido na narração do Ep. 05 (palavras por segundo, já acelerada 1,3x)
W = json.loads((RAIZ / "roteiro/ep06-palavras-whisper.json").read_text(encoding="utf-8"))
RITMO = len(W) / (W[-1]["f"] / 1.3)
tempos, t = [], 0.0
for p in P:
    d = len(p[2].split()) / RITMO + (0.8 if "dois, um" in p[2] else 0)
    if p is P[-1]:
        d += 5.3
    tempos.append((t, d)); t += d
DUR = t


def mmss(x):
    x = int(round(x))
    return f"{x // 60}:{x % 60:02d}"


cores = ["#7A2E22", "#3E2A5C", "#1E4E6B", "#6B5418", "#1E5A4E", "#7A2E5C", "#8A4B1E", "#5C1A1A", "#1E6B3A"]
blocos = []
for p, (ini, d) in zip(P, tempos):
    if not blocos or blocos[-1][0] != p[1]:
        blocos.append([p[1], ini, d])
    else:
        blocos[-1][2] += d
html_tempo = "".join(f'<a href="#b{b}" style="flex:{d:.2f};background:{cores[b]}">{e(B[b])}<span>{mmss(i)}</span></a>' for b, i, d in blocos)
vistos, cards, atual = {}, [], None
for n, ((img, bl, fala, leg, extra, natela, mov, som, tipo, cls), (ini, d)) in enumerate(zip(P, tempos), 1):
    if bl != atual:
        atual = bl
        cards.append(f'<div class="bloco-titulo" id="b{bl}"><h3>{e(B[bl])}</h3><span>{mmss(ini)}</span></div>')
    reuso = f' <span class="reuso">(mesma imagem do plano {vistos[img]})</span>' if img in vistos else (' <span class="reuso">(imagem do Ep. 05)</span>' if img.startswith("ep06") else "")
    vistos.setdefault(img, n)
    tt = {"clipe": "clipe animado", "imagem": "imagem com movimento", "grafico": "gráfico"}[tipo]
    cards.append(
        f'<article class="plano"><div class="quadro {cls}"><img class="foto" alt="{e(img)}" src="{b64(IMG / f"{img}.png", 360, 640)}">{extra}{f'<div class="leg">{leg}</div>' if leg else ""}</div>'
        f'<div><div class="cab"><span class="num">{n:02d}</span><span class="hora">{mmss(ini)} a {mmss(ini + d)}</span><span class="tipo {tipo}">{tt}</span>{reuso}</div>'
        f'<p class="fala">{e(fala)}</p><dl class="ficha"><dt>Na tela</dt><dd>{e(natela)}</dd><dt>Movimento</dt><dd>{e(mov)}</dd><dt>Som</dt><dd>{e(som)}</dd></dl></div></article>')

# narração completa, direto do roteiro
rt = (RAIZ / "docs/ep09-roteiro.md").read_text(encoding="utf-8").split("```")[1].split("MAIÚSCULAS = ênfase.")[1].strip()
L = []
for ln in filter(None, map(str.strip, rt.splitlines())):
    if ln.startswith("["):
        L.append(f"<h4>{e(ln.strip('[]'))}</h4>")
    elif ln.startswith("(tom:"):
        L.append(f'<p class="tom">{e(ln.strip("()"))}</p>')
    else:
        L.append("<p>" + re.sub(r"\(([^)]+)\)", r"<em>(\1)</em>", e(ln)) + "</p>")
# o texto dos planos tem de ser o do roteiro, palavra por palavra
so = lambda s: re.sub(r"[^\w]+", " ", s.lower()).split()
falado = so(" ".join(re.sub(r"\([^)]*\)", "", x) for x in rt.splitlines() if not x.startswith("[")))
planos = so(" ".join(p[2] for p in P))
assert falado == planos, next((i, falado[i:i + 6], planos[i:i + 6]) for i in range(len(falado)) if falado[i:i + 1] != planos[i:i + 1])

novas = len([v for v in vistos if v.startswith("ep09")])
pagina = f"""<meta charset="utf-8">
<title>Storyboard Ep. 07 · 7 momentos da missa</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Montserrat:wght@500;700;800&display=swap">
<style>{css}</style>
<div class="pagina">
  <header>
    <div class="olho">Narrador Católico · Episódio 07</div>
    <h1>7 momentos <span>da missa</span></h1>
    <p class="lead">O Thiago e a Clara voltam, agora com o porquê de cada momento, e a Dona Fátima, a tia carola que sabe tudo de cor, corrige os dois até fechar o episódio. O vídeo abre com uma pergunta e uma contagem, promete uma palavra que não se diz e entrega essa palavra no sétimo item. As piadas ficam fora do altar e do sacrário.</p>
    <div class="ficha-ep">
      <span class="chip">Duração estimada <b>{mmss(DUR)}</b></span>
      <span class="chip"><b>{len(P)}</b> planos · <b>{len(vistos)}</b> imagens (<b>{novas}</b> novas)</span>
      <span class="chip">Bordão: <b>Dona Fátima</b></span>
      <span class="chip">Congela no fim de <b>“também”</b></span>
    </div>
  </header>
  <section id="elenco"><div class="olho">Elenco</div><div class="elenco">{html_elenco}</div></section>
  <section>
    <div class="parte-cab"><h2><small>LINHA DO TEMPO</small>Ep. 07 · 7 momentos da missa</h2></div>
    <div class="tempo">{html_tempo}</div>
    <div class="tempo-legenda"><span>0:00</span><span>{mmss(DUR)}</span></div>
    <div class="planos">{''.join(cards)}</div>
  </section>
  <section class="quebra" id="narracao">
    <div class="olho">Narração completa para gravar</div>
    <p class="lead">O texto aprovado, com as rubricas. Ritmo natural; depois eu acelero e sincronizo. Deixe um respiro depois de cada “três, dois, um”.</p>
    <article class="roteiro"><h3>Ep. 07 · “7 momentos da missa”</h3>{''.join(L)}</article>
  </section>
  <section class="quebra" id="pendencias">
    <div class="olho">Antes de gravar</div>
    <ol class="notas">
      <li><h4>A resposta “Receba o Senhor”</h4><p><span class="decide">CONFERIR</span>O texto do Missal de 2023 não está aberto na internet. A maioria das transcrições traz “de toda a <b>sua</b> santa Igreja”; duas trazem “de toda a santa Igreja”. Confira no folheto da paróquia ou no Missal.</p></li>
      <li><h4>O título</h4><p><span class="decide">DECIDIR</span>“7 momentos da missa” é provisório. A Clara e o Thiago também falam e respondem, então outra opção é “7 coisas da missa que ninguém te explicou”.</p></li>
    </ol>
  </section>
  <p class="fontes">Fontes lidas: Instrução Geral do Missal Romano, tradução brasileira da edição típica de 2002, n. 81, 134, 137, 146, 152, 153, 274 e 275; Catecismo n. 2157; Compêndio do Catecismo, Orações comuns (Pai-nosso e Ave-Maria). A forma do sinal da cruz entra como costume do rito latino e o sentido das três cruzinhas como explicação de catequese, os dois sem carimbo de documento. Sobre as mãos do povo no Pai-nosso, a Instrução não diz nada; o vídeo orienta a seguir o padre da paróquia.</p>
</div>
"""
(RAIZ / "docs/ep09-storyboard.html").write_text(pagina, encoding="utf-8")
print("ok", len(pagina) // 1024, "KB;", len(P), "planos;", len(vistos), "imagens;", mmss(DUR), f"ritmo {RITMO:.2f}")
