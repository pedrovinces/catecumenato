#!/usr/bin/env python3
"""Uso: python3 -I scripts/storyboard_ep09.py

Gera docs/ep09-10-storyboard.html (Ep. 07 em duas partes, "7 momentos da missa") a partir da narração de 28/12
(docs/ep09-roteiro.md e docs/ep10-roteiro.md), com as imagens do Canva em assets/img/ep09 e reusos do Ep. 05 (assets/img/ep06).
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
    ("Dona Fátima", "ep09/g18-bordao-fatima", (0.08, 0.12, 0.92, 0.6), "A tia carola da igreja: fita vermelha com medalha, terço enrolado no punho, bolsa cheia de santinho. Sabe tudo de cor, reza por todo mundo, corrige com bronca e carinho. Aparece ao longo das duas partes e diz o bordão da parte 2.", "FECHA A PARTE 2"),
    ("O Padre", "ep06/ref-padre", (0.1, 0.0, 0.9, 0.5), "O mesmo do Ep. 05. Sem piada nas cenas do altar. Diz o bordão da parte 1.", "DO EP. 05"),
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


B = {0: "Gancho", 1: "1 · O joelho", 2: "2 · A inclinação", 3: "3 · O sinal da cruz", 4: "4 · As palavras certas", 5: "5 · Receba o Senhor", 6: "6 · As mãos", 7: "7 · O Amém", 8: "Fecho e bordão"}
TIPOS = {"clipe": "animada · clipe pronto", "cont": "animada · usa um clipe já pronto", "reuso": "animada · clipe pronto do Ep. 05", "imagem": "parada, com movimento de câmera", "grafico": "parada, com letreiro animado"}


def tit(t, top="6%"):
    return f'<div class="tit" style="top:{top}">{t}</div>'


def fra(t, top="12.5%", tam=""):
    return f'<div class="frase" style="top:{top}{tam}">{t}</div>'


def bal(t, x, y):
    return f'<div class="balao" style="left:{x}%;top:{y}%">{t}</div>'


def conta(top="3%"):
    return f'<div class="relogio" style="top:{top}"><i></i><b>3</b></div>'


OPC = '<div class="opc" style="left:8%;top:14.5%">DIREITO?</div><div class="opc" style="left:51%;top:14.5%">ESQUERDO?</div>'
def cruz(x, y):
    # a cruz sai do dedo: primeiro o risco de cima para baixo, depois o de um lado para o outro (aqui, pela metade)
    est = 'stroke="#FFD76A" stroke-width="{}" stroke-linecap="round" fill="none"'
    v, h = '<path d="M20 4V48"/>', '<path d="M6 18H34"/>'
    m = lambda d: f'<svg viewBox="0 0 40 52"><g {est.format(5)}>{d}</g></svg>'
    return (f'<svg class="traco" style="left:{x}%;top:{y}%" viewBox="0 0 40 52"><g style="filter:drop-shadow(0 0 3px #FFB300)" {est.format(4)}>{v}<path d="M6 18H22"/></g></svg>'
            f'<div class="etapas">{m('<path d="M20 4V26"/>')}{m(v)}{m(v + h)}</div>')


CLOSE = '<div class="closetag">CLOSE</div>'
# Cada plano: (imagem[#x,y,largura do recorte, para os closes], bloco, narração, legenda, sobreposições, o que acontece, movimento, som, tipo, classes)
P1 = [
 ("ep09/g01-qual-joelho", 0, "Pense rápido: qual joelho vai ao chão na igreja, o direito ou o esquerdo?", "DIREITO OU <b>ESQUERDO?</b>", tit("QUAL <b>JOELHO?</b>", "5%") + OPC,
  "O Thiago olha para os próprios joelhos, a Clara também não sabe. Atrás, a Dona Fátima, de terço na mão, pede paciência ao céu. A pergunta já está escrita no primeiro quadro.", "Ele olha de um joelho para o outro; a Dona Fátima suspira.", "Trilha divertida, tique-taque de programa de perguntas.", "clipe", ""),
 ("ep09/g01-qual-joelho#0.02,0.44,0.5", 0, "Três, dois, um...", "TRÊS, DOIS, <b>UM</b>", CLOSE + conta(), "Close nos dois joelhos do Thiago, com a contagem na tela.", "As mãos dele batem num joelho e no outro, indeciso; a câmera fecha.", "Três bipes.", "cont", ""),
 ("ep09/g29-joelho", 1, "O direito! Até tocar o chão.", "O <b>DIREITO!</b>", CLOSE + '<div class="opc certo" style="left:44%;top:60%">✓ DIREITO</div>', "Close, com a câmera rente ao chão: o Thiago se ajoelha de verdade, com o joelho direito, na luz do vitral.", "Começa com a perna em pé; o joelho direito desce até encostar na pedra.", "Som de acerto; o toque do joelho na pedra.", "clipe", ""),
 ("ep09/g18-bordao-fatima", 1, "E aí, acertou?", "E AÍ, <b>ACERTOU?</b>", bal("EU ACERTEI!", 48, 9), "A Dona Fátima, toda orgulhosa, com a mão no peito.", "Ela ergue o queixo e balança a cabeça, satisfeita.", "Um “plim” vaidoso.", "clipe", ""),
 ("ep09/g22-palavra", 1, "Então fica comigo, que a gente vai falar de sete momentos da missa, e no último tem uma palavra que você NÃO deve dizer, e muita gente fala.", "UMA PALAVRA QUE VOCÊ <b>NÃO DEVE DIZER</b>", tit("<b>7 MOMENTOS</b><br>DA MISSA", "5%") + '<div class="risco" style="left:36%;top:16%">? ? ?</div>',
  "Título do episódio. Os três quase deixam a palavra escapar: ele e ela tapam a boca, a Dona Fátima manda guardar segredo.", "As mãos sobem até a boca; o dedo da Dona Fátima vai aos lábios.", "Nota de suspense; “shhh”.", "clipe", ""),
 ("ep09/g22-palavra", 1, "São duas partes, e nesta a gente vai começar pelos três primeiros.", "", '<div class="frase" style="top:12%">PARTE 1<br><b>O JOELHO</b><br><b>A INCLINAÇÃO</b><br><b>O SINAL DA CRUZ</b></div>', "Os três momentos desta parte entram um a um.", "Letreiros entrando.", "Três toques.", "grafico", "escuro"),
 ("ep09/g20-em-pe", 1, "Esse gesto do joelho se chama genuflexão, e é assim que a gente faz: você para de frente para o sacrário,", "<b>GENUFLEXÃO</b>", cont(1) + rot("1 · O JOELHO"), "Passo 1: o Thiago chega e para em pé diante do sacrário, corpo reto.", "Ele dá o último passo, junta os pés e endireita as costas.", "Passos na pedra; órgão suave.", "clipe", ""),
 ("ep09/g34-sacrario", 1, "que é aquele lugar onde Jesus fica guardado, presente na Eucaristia.", "", CLOSE + tit("O <b>SACRÁRIO</b><br>ONDE JESUS ESTÁ", "9%"), "Close no sacrário, para explicar o que ele é: o lugar onde Jesus está, na Eucaristia. O título fica no alto, longe dele.", "A luz cresce devagar por trás da porta fechada; as chamas tremulam.", "A trilha abaixa; coro bem suave.", "clipe", ""),
 ("ep09/g21-descendo", 1, "Com o corpo reto, você vai descendo devagar,", "DESCENDO <b>DEVAGAR</b>", cont(1), "Passo 2: ele desce, com as costas retas e os olhos no sacrário.", "O corpo desce num movimento contínuo.", "Tecido da roupa; órgão.", "clipe", ""),
 ("ep09/g29-joelho", 1, "até o joelho direito tocar o chão,", "ATÉ <b>TOCAR O CHÃO</b>", CLOSE + cont(1), "Passo 3, em close: o joelho direito encosta na pedra.", "O joelho pousa, sem bater.", "O toque leve na pedra.", "cont", ""),
 ("ep06/p10-genuflexao", 1, "e depois se levanta, sem pressa.", "SEM <b>PRESSA</b>", cont(1), "Passo 4: ele fica um instante ajoelhado e se levanta.", "Do joelho no chão até ficar em pé de novo.", "Órgão resolve o acorde.", "reuso", ""),
 ("ep06/p12-adoracao", 1, "Sabe por que a gente faz isso? Porque a genuflexão é um gesto de adoração, e a gente adora Deus, e mais ninguém.", "UM GESTO DE <b>ADORAÇÃO</b>", cont(1) + car("CATECISMO 1378", "84%"), "Os dois rezam diante do sacrário. Nenhum letreiro sobre ele.", "Respiração, chamas das velas; aproximação lenta.", "Coro bem baixo.", "clipe", ""),
 ("ep09/g20-em-pe#0,0.08,0.6", 1, "É por isso que ela é reservada ao Santíssimo, que está ali no sacrário. Então, toda vez que você passar na frente dele, joelho direito no chão.", "RESERVADA AO <b>SANTÍSSIMO</b>", CLOSE + car("IGMR 274", "84%"), "Close no sacrário e na lamparina acesa, com o olhar do Thiago.", "A chama vermelha da lamparina tremula; a câmera chega devagar.", "Coro sustentado.", "clipe", ""),
 ("ep09/g03-academia", 1, "Mas com calma, tá? Que isso não é agachamento de academia.", "NÃO É <b>AGACHAMENTO</b>", cont(1) + '<div class="x" style="left:8%;top:12%">✕</div>' + bal("AI, MEU DEUS DO CÉU...", 33, 14), "Corte cômico: o Thiago agacha na academia; a Dona Fátima, sentada no aparelho como se fosse banco de igreja, ri dele com a mão na cabeça: “ai, meu Deus do céu, esse garoto!”.", "Ele treme de esforço; ela leva a mão à cabeça e balança de tanto rir.", "Gemido de esforço dele; risada gostosa dela.", "clipe", ""),
 ("ep06/p11-venia", 2, "Aí você pergunta: e diante do altar, eu também ajoelho? Não, para o altar o gesto é outro: a gente faz a inclinação profunda, que é quando você dobra o corpo, a partir da cintura.", "INCLINAÇÃO <b>PROFUNDA</b>", rot("2 · A INCLINAÇÃO") + cont(2) + car("IGMR 275", "84%"), "A Clara faz a inclinação diante do altar, dobrando o corpo a partir da cintura.", "Ela se inclina, espera um instante e volta.", "Som do contador; órgão.", "reuso", ""),
 ("ep09/g05-nome-jesus", 2, "E tem duas inclinações que quase ninguém faz. A primeira é inclinar a cabeça toda vez que a gente fala o nome de JESUS.", "O NOME DE <b>JESUS</b>", cont(2) + tit("<b>JESUS</b>", "14%") + car("IGMR 275", "84%"), "O nome JESUS aparece e, na mesma hora, os dois baixam a cabeça.", "De cabeça erguida para cabeça inclinada, juntos.", "Um sino pequeno no nome.", "clipe", ""),
 ("ep09/g05-nome-jesus#0.03,0.2,0.52", 2, "Repara no próximo domingo, você vai ver.", "REPARA NO <b>DOMINGO</b>", CLOSE + cont(2), "Close no Thiago de cabeça inclinada; ele abre um olho e espia se alguém mais fez.", "Um olho abre, vai para o lado e fecha de novo.", "Notinha cômica.", "clipe", ""),
 ("ep09/g30-credo-de-pe", 2, "E a outra é no meio do Creio: quando a gente reza “e se encarnou pelo Espírito Santo”,", "", cont(2) + fra("“...e <b>se encarnou</b><br>pelo Espírito Santo...”", "12%"), "A igreja inteira de pé, virada para o altar, rezando o Creio. A câmera está atrás, nos últimos bancos.", "O povo reza de pé; as cabeças começam a baixar em “se encarnou”.", "Vozes rezando o Creio.", "clipe", ""),
 ("ep09/g06-credo", 2, "a igreja inteira se inclina,", "A IGREJA INTEIRA <b>SE INCLINA</b>", cont(2) + car("IGMR 137", "13%"), "Todos se inclinam para a frente, na direção do altar.", "Do corpo reto à inclinação profunda, num movimento contínuo, todos juntos.", "Tecido das roupas; o coro entra.", "cont", ""),
 ("ep09/g06-credo#0,0.36,0.6", 2, "porque ali a gente está dizendo que Deus se fez homem, por nós.", "DEUS SE FEZ <b>HOMEM</b>", CLOSE + cont(2), "Close no Thiago e na Clara inclinados para a frente, virados para o altar.", "Eles terminam de se inclinar e ficam um instante; a luz do vitral passa sobre eles.", "Coro.", "cont", ""),
 ("ep09/g07-natal", 2, "E no Natal é ainda mais bonito: nessa hora, todo mundo se ajoelha.", "NO NATAL, <b>TODO MUNDO SE AJOELHA</b>", cont(2) + car("IGMR 137", "13%"), "Missa de Natal, de noite: os dois de joelhos, o presépio aceso ao fundo.", "Eles se ajoelham; as luzes piscam.", "Caixinha de música.", "clipe", ""),
 ("ep09/g09-mosquito", 3, "O terceiro você faz desde criança: o sinal da cruz. Mas me diz uma coisa: você faz com calma, ou faz correndo? Porque tem gente que parece que está espantando mosquito.", "ESPANTANDO <b>MOSQUITO</b>", rot("3 · O SINAL DA CRUZ") + cont(3) + bal("É ASSIM, MEU FILHO!", 42, 22), "O Thiago faz o sinal correndo, abanando a mão; a Dona Fátima segura o pulso dele e refaz, como se faz com criança.", "A mão abana; ela agarra o pulso e leva até a testa; o mosquito foge.", "Zumbido de mosquito, cortado quando ela segura a mão.", "clipe", ""),
 ("ep09/g25a-convida", 3, "Então vamos fazer juntos? Mão direita.", "VAMOS FAZER <b>JUNTOS?</b>", cont(3) + '<div class="opc certo" style="left:5%;top:14%">MÃO DIREITA</div>', "A Clara olha para quem assiste e mostra a mão direita. Convite para a pessoa fazer junto.", "Ela sorri, acena com a cabeça e gira a mão direita erguida.", "A trilha abaixa, fica calma.", "clipe", ""),
 ("ep09/g24-testa#0.12,0.06,0.78", 3, "Na testa: em nome do Pai.", "EM NOME DO <b>PAI</b>", CLOSE + '<div class="ponto" style="left:74%;top:12%">1</div>', "De perfil, com o braço inteiro à vista: a mão dela mesma sobe e a ponta dos dedos toca a testa.", "A mão sobe e pousa na testa; os olhos se fecham.", "Primeira nota de sino.", "clipe", ""),
 ("ep09/g25-peito#0.14,0.36,0.6", 3, "No peito: e do Filho.", "E DO <b>FILHO</b>", CLOSE + '<div class="ponto" style="left:80%;top:30%">2</div>', "Close no peito: a mesma mão dela desceu da testa e toca o centro.", "A câmera desce junto com a mão, da testa até o peito.", "Segunda nota.", "clipe", ""),
 ("ep09/g08-sinal#0.34,0.3,0.6", 3, "No ombro esquerdo,", "E DO <b>ESPÍRITO</b>", CLOSE + '<div class="ponto" style="left:78%;top:20%">3</div>', "Close no ombro esquerdo dela, que fica à direita de quem assiste.", "A mão cruza do peito até o ombro esquerdo; a câmera acompanha.", "Terceira nota.", "clipe", ""),
 ("ep09/g26-ombro-direito#0.04,0.3,0.6", 3, "e depois no direito: e do Espírito Santo.", "<b>SANTO</b>", CLOSE + '<div class="ponto" style="left:40%;top:20%">4</div>', "Close no ombro direito dela.", "A mão atravessa de um ombro ao outro, sem pressa.", "Quarta nota, que fica soando.", "clipe", ""),
 ("ep09/g26-ombro-direito", 3, "Viu como é diferente quando a gente faz com calma?", "COM <b>CALMA</b>", cont(3), "A câmera abre: a Clara junta as mãos e sorri. Uma linha dourada desenha a cruz pelos quatro pontos.", "As mãos se juntam; a linha de luz liga testa, peito e ombros.", "Acorde cheio, sereno.", "cont", ""),
 ("ep09/g27-polegar-testa#0.1,0.08,0.74", 3, "E antes do Evangelho são três cruzinhas, com o polegar: na testa,", "NA <b>TESTA</b>", CLOSE + car("IGMR 134", "3%") + cruz(67, 21), "De perfil, com o braço inteiro à vista: o Thiago traça uma cruzinha na própria testa com o polegar.", "O polegar desce: aparece o risco de cima para baixo. O polegar vai de um lado ao outro: aparece o outro risco, e a cruz se completa.", "Nota aguda 1.", "clipe", ""),
 ("ep09/g10-cruzinhas#0.13,0.13,0.56", 3, "na boca", "NA <b>BOCA</b>", CLOSE + cruz(60, 44), "Close: a segunda cruzinha, nos lábios.", "Do mesmo jeito: primeiro o risco de cima para baixo, depois o de um lado ao outro, sempre atrás do dedo.", "Nota aguda 2.", "clipe", ""),
 ("ep09/g28-polegar-peito", 3, "e no peito.", "NO <b>PEITO</b>", CLOSE + cruz(66, 53), "Close: a terceira cruzinha, no peito.", "Os dois riscos aparecem na camisa conforme o polegar passa; no fim, a cruz inteira brilha.", "Nota aguda 3.", "clipe", ""),
 ("ep06/p16-ambao#0.1,0.02,0.68", 3, "É como pedir que a Palavra de Deus entre na cabeça, saia pela boca e more no nosso coração.", "", fra("ENTRE NA <b>CABEÇA</b><br>SAIA PELA <b>BOCA</b><br>MORE NO <b>CORAÇÃO</b>", "11%"), "O livro aberto no ambão, na luz do vitral. As três frases entram uma a uma, no alto.", "Aproximação lenta; poeira dourada na luz.", "Harpa suave.", "imagem", ""),
 ("ep09/g01-qual-joelho", 8, "E esses foram os três primeiros momentos. Me conta aqui nos comentários: qual deles você não sabia?", "QUAL VOCÊ <b>NÃO SABIA?</b>", cont(3, True) + fra("O JOELHO · A INCLINAÇÃO<br>O SINAL DA CRUZ", "13%"), "Volta a cena do começo; agora o Thiago aponta, sem dúvida, para o joelho direito.", "Ele endireita o corpo e aponta o joelho certo; a Dona Fátima aprova com a cabeça.", "Trilha alegre.", "clipe", ""),
 ("ep09/g22-palavra", 8, "E fica de olho na parte 2, que tem mais quatro, e é lá que eu te conto a palavra que você não deve dizer.", "NA <b>PARTE 2</b>", tit("PARTE <b>2</b>", "6%") + '<div class="risco" style="left:36%;top:14%">? ? ?</div>', "Os três de boca tapada, guardando o segredo.", "O Thiago quase fala; a Dona Fátima faz “shhh”.", "Suspense, cortado.", "cont", ""),
 ("ep09/g35b-bordao-padre-aponta", 8, "E foi assim que eu aprendi. E agora você também.", "E AGORA <b>VOCÊ TAMBÉM</b>", "", "O Padre diz o bordão da parte 1: mão no peito até “E agora”, aponta em “você” e a imagem congela no fim de “também”; cartão da logo.", "A mão direita sai do peito e aponta para a câmera.", "Disco arranhado no congelamento; Amém com o sino.", "clipe", "congela"),
]
P2 = [
 ("ep09/g22-palavra", 0, "Pense rápido: tem uma palavra que muita gente fala na missa, na hora errada. Qual é?", "QUAL É A <b>PALAVRA?</b>", tit("A PALAVRA <b>ERRADA</b>", "5%") + '<div class="risco" style="left:36%;top:13%">? ? ?</div>', "Os três de boca tapada, com cara de culpa, olhando para quem assiste. A pergunta já está no primeiro quadro.", "As mãos sobem até a boca; os olhos arregalam.", "Trilha divertida, tique-taque.", "cont", ""),
 ("ep09/g22-palavra#0.3,0.24,0.44", 0, "Três, dois, um...", "TRÊS, DOIS, <b>UM</b>", CLOSE + conta(), "Close na Dona Fátima com o dedo nos lábios.", "Ela aperta os olhos e balança a cabeça: não conta.", "Três bipes.", "cont", ""),
 ("ep09/g33-fatima-inquieta", 0, "Não vale olhar nos comentários, hein? Fica comigo, que no final eu te conto.", "NÃO VALE <b>OLHAR!</b>", bal("VOU CONTAR, HEIN...", 38, 9), "A Dona Fátima está louca para contar: inquieta, apertando as mãos, segurando o riso.", "Ela esfrega as mãos, olha para um lado e para o outro, quase fala, segura e ri.", "Notinha cômica.", "clipe", ""),
 ("ep09/g26-ombro-direito", 0, "Na parte 1 a gente falou do joelho, da inclinação e do sinal da cruz, e agora vêm os outros quatro momentos da missa.", "MAIS <b>QUATRO</b>", tit("<b>7 MOMENTOS</b><br>DA MISSA · PARTE 2", "5%"), "Lembrança rápida da parte 1: três cortes (joelho, inclinação, sinal da cruz).", "Três trechos dos clipes da parte 1.", "Três toques, um por corte.", "cont", ""),
 ("ep09/g32-pai-nosso-de-pe", 4, "O quarto é prestar atenção nas palavras que a gente reza. No Pai-nosso, você fala “perdoai as nossas ofensas”?", "", cont(4) + fra("perdoai as nossas ofensas?", "17%"), "O Thiago e a Clara de pé, como se reza o Pai-nosso na missa; a frase escrita como muita gente fala.", "Lábios rezando, olhos fechados.", "Som do contador; trilha leve.", "clipe", ""),
 ("ep09/g32-pai-nosso-de-pe#0,0.13,0.57", 4, "Então falta um pedacinho, porque é “perdoai-NOS as nossas ofensas”.", "", CLOSE + fra("perdoai-<b>NOS</b><br>as nossas ofensas", "5%"), "Close no Thiago, de pé; o NOS cai do alto e encaixa na frase.", "Ele abre os olhos, surpreso, e corrige.", "“Plim” no encaixe.", "clipe", ""),
 ("ep06/p12-adoracao", 4, "E tem outra que eu ouço muito, na adoração: “Graças e louvores sejam dados a todo momento ao santíssimo e digníssimo Sacramento”.", "", cont(4) + fra("...ao santíssimo e<br><s>digníssimo</s> Sacramento", "74%"), "O Thiago e a Clara em adoração, de joelhos diante do sacrário. A frase escrita como muita gente fala; “digníssimo” é riscado.", "Respiração, chamas das velas; aproximação lenta.", "Coro bem baixo; risco seco no “digníssimo”.", "cont", ""),
 ("ep09/g34-sacrario", 4, "Digníssimo, não: é DIVINÍSSIMO! Porque digna, qualquer pessoa é. Mas ali é o próprio Deus.", "", CLOSE + fra("...ao santíssimo e<br><b>DIVINÍSSIMO</b> Sacramento", "8%"), "Close no sacrário. A palavra certa entra no alto, longe dele.", "As chamas tremulam; a porta fica fechada e parada; DIVINÍSSIMO brilha.", "Um sino suave no DIVINÍSSIMO; silêncio em “o próprio Deus”.", "cont", ""),
 ("ep09/g14-resmungo", 4, "Aí você me diz: ah, mas Deus entende! Entende, claro que entende.", "DEUS <b>ENTENDE!</b>", bal("MAS DEUS ENTENDE!", 4, 12), "O Thiago dá a desculpa; a Dona Fátima, atrás, mostra o folheto mesmo assim.", "Ele encolhe os ombros; ela concorda, mas bate o dedo no papel.", "Risadinha.", "clipe", ""),
 ("ep09/g12-estacionamento", 4, "O problema é que, no automático, a boca vai rezando e a cabeça já está lá no estacionamento, procurando o carro.", "A CABEÇA NO <b>ESTACIONAMENTO</b>", "", "O Thiago reza com o olhar perdido; no balão, ele procura o carro.", "A boca mexe sozinha; no balão, ele coça a cabeça e gira.", "Alarme de carro abafado.", "clipe", ""),
 ("ep09/g14-resmungo#0.02,0.24,0.5", 5, "O quinto é uma resposta que muita gente fala enrolado, porque não sabe direito a letra.", "", CLOSE + bal("HUM, HUM, HUM...", 30, 7), "Close no Thiago resmungando de boca fechada, olhando de lado.", "Os lábios se mexem sem abrir; uma gota de suor.", "Murmúrio abafado.", "clipe", ""),
 ("ep06/p18b-convite", 5, "Sabe quando o padre diz: “Orai, irmãos e irmãs, para que o meu e o vosso sacrifício seja aceito”?", "ORAI, IRMÃOS E <b>IRMÃS</b>", rot("5 · RECEBA O SENHOR") + cont(5), "O padre no altar, voltado para o povo, abre e junta as mãos.", "Ele abre os braços e une as mãos.", "A trilha fica solene.", "clipe", ""),
 ("ep06/p18b-convite", 5, "Percebeu que ele fala o meu e o VOSSO?", "", cont(5) + fra("o <b>MEU</b> e o <b>VOSSO</b>", "68%"), "As duas palavras em destaque, embaixo, sobre os bancos.", "O VOSSO cresce e vai na direção do povo.", "Dois toques.", "cont", ""),
 ("ep09/g13-responde", 5, "Quer dizer que você não está ali assistindo: você está oferecendo junto com ele. Por isso a gente fica de pé e responde, com vontade:", "VOCÊ ESTÁ <b>OFERECENDO</b>", cont(5) + car("IGMR 95 · 146", "13%"), "O povo de pé, mãos juntas.", "Todos se levantam e juntam as mãos.", "Bancos rangendo, todos de pé.", "clipe", ""),
 ("ep09/g13-responde", 5, "“Receba o Senhor por tuas mãos este sacrifício, para glória do seu nome, para nosso bem e de toda a sua santa Igreja.”", "", fra("Receba o Senhor por tuas mãos<br>este sacrifício,<br>para glória do seu nome,<br>para nosso bem<br>e de toda a sua santa Igreja.", "8%"), "A resposta inteira na tela, linha por linha, para a pessoa aprender. A Dona Fátima responde mais alto que todos; os vizinhos se assustam.", "As bocas falam juntas; a Dona Fátima fecha os olhos e solta a voz.", "Vozes do povo, junto com a narração.", "clipe", ""),
 ("ep09/g14-resmungo#0.22,0.2,0.52", 5, "E você era do time do “hum, hum, hum, santa Igreja”, agora já sabe a letra.", "AGORA <b>SABE A LETRA</b>", CLOSE + bal("TÁ NO FOLHETO!", 40, 5), "Close na Dona Fátima apontando a linha no folheto.", "O dedo bate três vezes no papel.", "Três batidinhas.", "cont", ""),
 ("ep09/g15-maos", 6, "O sexto dá discussão até na porta da igreja: no Pai-nosso, levanta as mãos ou não levanta?", "LEVANTA OU <b>NÃO LEVANTA?</b>", rot("6 · AS MÃOS") + cont(6), "Ele de mãos abertas, ela de mãos juntas, um olhando para o outro.", "Ele sobe e desce as mãos, em dúvida.", "Som do contador.", "clipe", ""),
 ("ep09/g15-maos", 6, "Pense rápido: três, dois, um...", "TRÊS, DOIS, <b>UM</b>", cont(6) + conta("14%"), "A contagem de novo, para a pessoa responder.", "Os dois olham para a câmera, esperando a resposta.", "Os mesmos bipes do começo.", "cont", ""),
 ("ep09/g16-padre-orante", 6, "Depende! Deixa eu te explicar. O Missal manda o PADRE rezar de mãos estendidas.", "O MISSAL MANDA O <b>PADRE</b>", cont(6) + car("IGMR 152", "84%"), "O padre de mãos estendidas no altar. O carimbo fica embaixo, longe dele, do cálice e da patena.", "As mãos se abrem; ele reza, olhando para o alto.", "Órgão.", "clipe", ""),
 ("ep09/g13-responde", 6, "Para o povo, ele não diz nada: nem manda, nem proíbe.", "NEM MANDA, <b>NEM PROÍBE</b>", cont(6), "O povo reza junto.", "Aproximação lenta.", "Trilha serena.", "imagem", ""),
 ("ep09/g05-nome-jesus", 6, "Então siga o padre da sua paróquia: se ele convidar, levante as mãos; se não convidar, mãos juntas e o coração no Pai.", "", cont(6) + fra("CONVIDOU? <b>LEVANTE</b><br>NÃO CONVIDOU? <b>MÃOS JUNTAS</b>"), "Os dois de mãos juntas. A regra em duas linhas.", "Eles juntam as mãos e baixam a cabeça.", "Coro suave.", "clipe", ""),
 ("ep09/g23-olhar-torto", 6, "E nada de olhar torto para quem faz diferente, combinado?", "NADA DE <b>OLHAR TORTO</b>", cont(6), "A Dona Fátima, de braços cruzados, olha torto para a mão do Thiago.", "O olhar dela vai da mão dele para a câmera; pega no flagra, ela disfarça e olha para o teto.", "Trilha para; assobio de disfarce.", "clipe", ""),
 ("ep09/g17-amem", 7, "E chegamos ao sétimo, que eu te prometi lá no início: a palavra que você não deve dizer.", "A PALAVRA QUE <b>NÃO SE DIZ</b>", rot("7 · O AMÉM") + cont(7), "A igreja em silêncio, no fim do Pai-nosso. O Thiago ainda com a boca coberta.", "As cabeças viram na direção dele.", "Som do contador; silêncio.", "clipe", ""),
 ("ep09/g17-amem", 7, "Quando acaba o Pai-nosso, qual é a palavra que vem na ponta da língua? Amém!", "<b>AMÉM!</b>", cont(7) + tit("<b>AMÉM!</b>", "13%"), "O Thiago solta o Amém sozinho, no meio do silêncio, e tapa a boca.", "A boca abre no “Amém”; a mão sobe e tapa.", "Um “amém” solitário, com eco.", "clipe", ""),
 ("ep09/g17-amem#0.27,0.24,0.46", 7, "Mas no Pai-nosso da missa a gente NÃO diz Amém.", "<b>NÃO</b> TEM AMÉM", CLOSE + '<div class="risco" style="left:33%;top:3%">AMÉM</div>', "Close na Dona Fátima mandando ficar quieto. O AMÉM é riscado.", "O dedo vai aos lábios; ela franze a testa.", "“Shhh!” dela; risco seco.", "cont", ""),
 ("ep09/g16-padre-orante", 7, "E sabe por quê? Porque a oração ainda não acabou. O padre continua, sozinho: “Livrai-nos de todos os males, ó Pai”,", "A ORAÇÃO <b>NÃO ACABOU</b>", cont(7) + car("IGMR 81 · 153", "84%"), "O padre continua a oração, de mãos estendidas.", "Ele reza; a luz do vitral cresce.", "Trilha cresce devagar.", "clipe", ""),
 ("ep09/g13-responde", 7, "e quem termina é o povo, todo mundo junto: “Vosso é o reino, o poder e a glória para sempre”.", "", cont(7) + fra("Vosso é o <b>reino</b>,<br>o <b>poder</b> e a <b>glória</b><br>para sempre"), "O povo responde junto, com força, a Dona Fátima mais que todos.", "Todos respondem; a luz dourada enche a igreja.", "Vozes do povo; acorde cheio.", "clipe", ""),
 ("ep09/g11-ave-maria#0.38,0.26,0.6", 7, "Agora, rezando em casa, aí sim, você termina com o Amém.", "EM CASA, <b>AMÉM!</b>", CLOSE + '<div class="opc certo" style="left:8%;top:9%">✓ AMÉM</div>', "Close na Clara e na Dona Fátima terminando o terço; o da Dona Fátima é gigante.", "As duas abrem os olhos e sorriem uma para a outra.", "Sino suave.", "cont", ""),
 ("ep06/p12-adoracao", 8, "Viu como tudo muda quando a gente sabe por que está fazendo? Então me conta aqui nos comentários: qual desses você não sabia?", "QUAL VOCÊ <b>NÃO SABIA?</b>", cont(7, True), "Os dois diante do sacrário, em oração. O contador fica verde.", "Aproximação lenta; velas.", "Sino da moral da história (padrão da série).", "cont", ""),
 ("ep09/g23-olhar-torto#0.26,0.24,0.5", 8, "E manda para quem senta do seu lado na missa.", "QUEM <b>SENTA DO SEU LADO</b>", CLOSE, "Close na Dona Fátima: quem senta do lado é ela.", "Ela percebe a câmera, desfaz a cara feia e sorri.", "Notinha cômica.", "cont", ""),
 ("ep09/g18b-bordao-fatima-aponta", 8, "E foi assim que eu aprendi. E agora você também.", "E AGORA <b>VOCÊ TAMBÉM</b>", "", "A Dona Fátima diz o bordão da parte 2: mão no peito, aponta em “você” e a imagem congela no fim de “também”; cartão da logo.", "A mão direita sai do peito e aponta para a câmera.", "Disco arranhado no congelamento; Amém com o sino.", "clipe", "congela"),
]
W = json.loads((RAIZ / "roteiro/ep06-palavras-whisper.json").read_text(encoding="utf-8"))
RITMO = len(W) / (W[-1]["f"] / 1.3)  # palavras por segundo na narração do Ep. 05, já acelerada
PRECO = 0.14  # US$/s, teto do Kling 3 (scripts/fal_clipes.py)
cores = ["#7A2E22", "#3E2A5C", "#1E4E6B", "#6B5418", "#1E5A4E", "#7A2E5C", "#8A4B1E", "#5C1A1A", "#1E6B3A"]


def mmss(x):
    x = int(round(x))
    return f"{x // 60}:{x % 60:02d}"


def imagem(spec):
    nome, _, rec = spec.partition("#")
    if not rec:
        return b64(IMG / f"{nome}.png", 360, 640)
    x, y, l = map(float, rec.split(","))
    return b64(IMG / f"{nome}.png", 360, 640, (x, y, min(1, x + l), min(1, y + l)))


so = lambda s: re.sub(r"[^\w]+", " ", s.lower()).split()
primeira = {}


def parte(k, P, arquivo, titulo):
    rt = (RAIZ / arquivo).read_text(encoding="utf-8").split("```")[1].split("banco da igreja.")[1].strip()
    falado = so(" ".join(re.sub(r"\([^)]*\)", "", x) for x in rt.splitlines() if not x.startswith("[") and "‖" not in x))
    planos = so(" ".join(p[2] for p in P))
    assert falado == planos, next((i, falado[i:i + 6], planos[i:i + 6]) for i in range(max(len(falado), len(planos))) if falado[i:i + 1] != planos[i:i + 1])
    tempos, t = [], 0.0
    for p in P:
        d = len(p[2].split()) / RITMO + (0.8 if "dois, um" in p[2] else 0) + (5.3 if p is P[-1] else 0)
        tempos.append((t, d)); t += d
    segs = [max(3, int(d - (5.3 if p is P[-1] else 0) + 1.99)) for p, (_, d) in zip(P, tempos) if p[8] == "clipe"]
    cards, atual = [], None
    for n, ((img, bl, fala, leg, extra, natela, mov, som, tipo, cls), (ini, d)) in enumerate(zip(P, tempos), 1):
        if bl != atual:
            atual = bl
            cards.append(f'<div class="bloco-titulo" id="p{k}b{bl}"><h3>{e(B[bl])}</h3><span>{mmss(ini)}</span></div>')
        cor = "clipe" if tipo in ("clipe", "cont", "reuso") else tipo
        cards.append(
            f'<article class="plano"><div class="quadro {cls}"><img class="foto" alt="{e(img)}" src="{imagem(img)}">{extra}{f"<div class=leg>{leg}</div>" if leg else ""}</div>'
            f'<div><div class="cab"><span class="num">{n:02d}</span><span class="hora">{mmss(ini)} a {mmss(ini + d)}</span><span class="tipo {cor}">{TIPOS[tipo]}</span></div>'
            f'<p class="fala">{e(fala)}</p><dl class="ficha"><dt>O que acontece</dt><dd>{e(natela)}</dd><dt>Movimento</dt><dd>{e(mov)}</dd><dt>Som</dt><dd>{e(som)}</dd></dl></div></article>')
    blocos = []
    for p, (ini, d) in zip(P, tempos):
        if not blocos or blocos[-1][0] != p[1]:
            blocos.append([p[1], ini, d])
        else:
            blocos[-1][2] += d
    barra = "".join(f'<a href="#p{k}b{b}" style="flex:{d:.2f};background:{cores[b]}">{e(B[b])}<span>{mmss(i)}</span></a>' for b, i, d in blocos)
    L = []
    for ln in filter(None, map(str.strip, rt.splitlines())):
        if ln.startswith("["):
            L.append(f"<h4>{e(ln.strip('[]'))}</h4>")
        elif ln.startswith("(tom:"):
            L.append(f'<p class="tom">{e(ln.strip("()"))}</p>')
        else:
            L.append("<p>" + re.sub(r"\(([^)]+)\)", r"<em>(\1)</em>", e(ln)) + "</p>")
    anim = sum(p[8] in ("clipe", "cont", "reuso") for p in P)
    secao = (f'<section class="quebra"><div class="parte-cab"><h2><small>PARTE {k} · {mmss(t)} · {len(P)} PLANOS, {anim} ANIMADOS</small>{e(titulo)}</h2></div><div class="tempo">{barra}</div>'
             f'<div class="tempo-legenda"><span>0:00</span><span>{mmss(t)}</span></div><div class="planos">{"".join(cards)}</div></section>')
    narr = f'<article class="roteiro"><h3>Ep. 07 · Parte {k} · {e(titulo)}</h3>{"".join(L)}</article>'
    return secao, narr, dict(dur=t, planos=len(P), anim=anim, clipes=len(segs), segs=sum(segs), closes=sum("closetag" in p[4] for p in P))


s1, n1, i1 = parte(1, P1, "docs/ep09-roteiro.md", "O joelho, a inclinação e o sinal da cruz")
s2, n2, i2 = parte(2, P2, "docs/ep10-roteiro.md", "A palavra que não se diz")
tot = {k: i1[k] + i2[k] for k in i1}
custo = tot["segs"] * PRECO
pagina = f"""<meta charset="utf-8">
<title>Storyboard Ep. 07 · 7 momentos da missa</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Montserrat:wght@500;700;800&display=swap">
<style>{css}
.roteiro + .roteiro {{ break-before: page; page-break-before: always; }}
.quadro .closetag {{ position: absolute; left: 5%; bottom: 3%; z-index: 6; font-family: var(--sans); font-weight: 800; font-size: 7px; letter-spacing: 0.12em; color: #1A1424; background: #fff; border-radius: 3px; padding: 2px 5px; }}
.quadro .frase s {{ color: #FF8A7E; }}
.quadro .relogio {{ position: absolute; z-index: 5; left: 50%; transform: translateX(-50%); width: 46px; height: 46px; border-radius: 50%; background: conic-gradient(rgba(18,13,10,0.55) 0 34%, #E0241B 34% 100%); box-shadow: 0 2px 8px rgba(0,0,0,0.55); }}
.quadro .relogio b {{ position: absolute; inset: 5px; border-radius: 50%; display: flex; align-items: center; justify-content: center; background: #F2C14E; border: 2px solid #fff; box-sizing: border-box; font-family: var(--sans); font-weight: 800; font-size: 19px; color: #1A1424; }}
.quadro .relogio i {{ position: absolute; left: 50%; top: 50%; width: 3px; height: 25px; margin: -25px 0 0 -1.5px; background: #fff; border-radius: 2px; transform-origin: 50% 100%; transform: rotate(122deg); }}
.quadro .traco {{ position: absolute; z-index: 5; width: 26px; height: 34px; transform: translate(-50%, -38%); overflow: visible; }}
.quadro .etapas {{ position: absolute; z-index: 6; right: 4%; bottom: 3%; display: flex; gap: 3px; }}
.quadro .etapas svg {{ width: 19px; height: 24px; background: rgba(18,13,10,0.85); border: 1px solid #EBCB86; border-radius: 3px; }}
</style>
<div class="pagina">
  <header>
    <div class="olho">Narrador Católico · Episódio 07 · duas partes · versão para regravar</div>
    <h1>7 momentos <span>da missa</span></h1>
    <p class="lead">O Thiago e a Clara aprendem o porquê de cada momento, e a Dona Fátima, a tia carola que sabe tudo de cor, corrige os dois. Quase tudo é animado, com closes nos gestos. Em cada plano: a miniatura, o que acontece, o trecho da narração e se a cena é animada ou parada.</p>
    <div class="ficha-ep">
      <span class="chip">Parte 1 <b>{mmss(i1['dur'])}</b> · {i1['planos']} planos</span>
      <span class="chip">Parte 2 <b>{mmss(i2['dur'])}</b> · {i2['planos']} planos</span>
      <span class="chip"><b>{tot['anim']}</b> de {tot['planos']} animados · <b>{tot['closes']}</b> closes</span>
      <span class="chip">Bordão: <b>o Padre</b> na parte 1, <b>a Dona Fátima</b> na parte 2</span>
    </div>
  </header>
  <section id="elenco"><div class="olho">Elenco</div><div class="elenco">{html_elenco}</div></section>
  {s1}
  {s2}
  <section class="quebra" id="narracao">
    <div class="olho">Narração completa para gravar</div>
    <p class="lead">Um áudio para cada parte. Fale como quem conversa; depois eu acelero e sincronizo. Deixe um respiro depois de cada “três, dois, um”. Errou? Não pare: respire e repita a frase inteira, que eu corto a errada.</p>
    {n1}{n2}
  </section>
  <section class="quebra" id="pendencias">
    <div class="olho">Antes de gravar</div>
    <ol class="notas">
      <li><h4>O que mudou nesta versão</h4><p><span class="feito">FEITO</span>Parte 2, cenas 7 e 8: sai a Ave-Maria e entra “santíssimo e DIVINÍSSIMO Sacramento”. Parte 1: “você vai ver” e “no nosso coração”, do jeito que saiu naturalmente na primeira gravação. Todos os clipes já estão prontos; não há custo novo de imagem.</p></li>
      <li><h4>Palavras para articular bem</h4><p><span class="decide">AO GRAVAR</span>Parte 1: genuflexão, inclinação, sacrário, Santíssimo. Parte 2: perdoai-NOS, di-vi-NÍS-si-mo, povo, olhar torto, diferente. A conversão de voz embola palavra falada depressa.</p></li>
      <li><h4>“Receba o Senhor”: exatamente assim</h4><p><span class="decide">AO GRAVAR</span>“Receba <b>o</b> Senhor por tuas mãos este sacrifício, <b>para glória</b> do seu nome, <b>para nosso bem</b> e de toda a <b>sua</b> santa Igreja.” Sem “para a glória” nem “para o nosso bem”.</p></li>
    </ol>
  </section>
  <p class="fontes">Fontes lidas: Instrução Geral do Missal Romano, tradução brasileira da edição típica de 2002, n. 81, 95, 134, 137, 146, 152, 153, 274 e 275; Catecismo n. 1378 (genuflexão e inclinação em sinal de adoração) e 2157; Compêndio do Catecismo, Orações comuns; Manual das Indulgências (“santíssimo e diviníssimo Sacramento”). A genuflexão também se faz à santa Cruz, da Sexta-feira da Paixão à Vigília pascal (IGMR 274): vai na legenda do post. Entram sem carimbo de documento, como costume ou explicação de catequese: o passo a passo da genuflexão, a forma do sinal da cruz, o motivo da inclinação no Creio e o sentido das três cruzinhas. Sobre as mãos do povo no Pai-nosso, a Instrução não diz nada.</p>
</div>
"""
(RAIZ / "docs/ep09-10-storyboard.html").write_text(pagina, encoding="utf-8")
print("ok", len(pagina) // 1024, "KB", i1, i2, f"US$ {custo:.2f}")
