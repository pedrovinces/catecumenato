#!/usr/bin/env python3
"""Uso: python3 -I scripts/storyboard_ep05.py [pasta com imagens que substituem as do repositório]

Gera docs/ep05-storyboard.html (Ep. 04 · Natal) com as imagens reais dos planos, no visual do storyboard do ep. 3."""
import base64
import html
import io
import pathlib
import re
import sys

from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parent.parent
# Imagens: as de cena em assets/img/ep05/ (Canva + logo nas camisas); as que aparecem apenas no storyboard (retratos do
# elenco e teatro com o slide colado no telão por slides_telao.py) em assets/img/ep05/storyboard/. Uma pasta passada
# como argumento tem prioridade sobre as duas.
PASTAS = [pathlib.Path(a) for a in sys.argv[1:2]] + [RAIZ / "assets/img/ep05", RAIZ / "assets/img/ep05/storyboard"]


def imagem(nome: str) -> pathlib.Path:
    for pasta in PASTAS:
        if (pasta / nome).exists():
            return pasta / nome
    sys.exit(f"imagem {nome} não encontrada em: " + ", ".join(map(str, PASTAS)))


css = (RAIZ / "docs/ep03-04-storyboard.html").read_text(encoding="utf-8")
css = css[css.find("<style>") + 7: css.find("</style>")]
css += """
.quadro .tela { position: absolute; left: 22%; right: 22%; top: 9.5%; height: 15%; background: rgba(255,255,255,0.0); color: #1A1424; font-weight: 800; font-size: 5.5px; line-height: 1.25; display: flex; flex-direction: column; justify-content: center; gap: 1px; padding: 0 3px; z-index: 3; }
.quadro .tela b { color: #8A2E22; }
.quadro .x { position: absolute; z-index: 4; color: #FF5A4E; font-weight: 800; font-size: 26px; line-height: 1; text-shadow: 0 0 3px #000; }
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
    ("Lucas", RAIZ / "assets/img/ep04/s32-lucas-bordao.png", (0.1, 0.0, 0.9, 0.55),
     "O mesmo dos ep. 3. Faz a pergunta que abre o episódio (“Se Jesus é Deus, pra que virar bebê?”), põe o Menino na manjedoura à meia-noite e diz o bordão.", "REFERÊNCIA PRONTA"),
    ("A mãe do Lucas", RAIZ / "assets/img/ep03/s01-mae-chamando.png", (0.15, 0.0, 0.95, 0.5),
     "A dona da casa, ao fundo da ceia. Sem avental na noite de Natal.", "REFERÊNCIA PRONTA"),
    ("Priscila, a madrinha", imagem("esposa-D.png"), (0.0, 0.05, 1.0, 0.76),
     "Coordena o catecumenato da paróquia com o marido. Muito emocionada: sempre chora nos temas sensíveis. Larga o garfo e responde à pergunta do Lucas. Na formação, segura o passador de slides.", "ESCOLHIDA (D) · MAIS CHEINHA, MESMO ROSTO (30/11)"),
    ("Leandro, o padrinho", imagem("marido-G.png"), (0.0, 0.05, 1.0, 0.76),
     "Coordena o catecumenato com a Priscila. Pega o Menino do presépio e o põe ao lado do crucifixo. De óculos na formação, sem óculos em casa. Os dois com a logo do Catecumenato na camisa. Na formação, sempre tem um lenço para a Priscila. Meia cabeça mais alto que ela.", "ESCOLHIDO (G) · MAIS MORENO E UM POUCO MAIS FORTE (30/11)"),
    ("O tio do pavê", imagem("tio-ref.png"), (0.1, 0.02, 0.9, 0.5),
     "Gorro de Papai Noel, bigode grisalho, polo verde. Faz a piada “inédita” de todo ano e, no fim, fica sem piada.", "NOVO"),
    ("Jesus", imagem("s07-jesus-prega.png"), (0.15, 0.05, 0.85, 0.42),
     "O mesmo do ep. 2 e do ep. 3. Prega o Reino e leva a cruz por vontade própria, sereno, sem sangue.", "REFERÊNCIA PRONTA"),
]
html_elenco = "\n".join(
    f'<div class="pessoa"><div class="fotos"><img alt="{e(n)}" src="{b64(c, 320, 400, r)}"></div><h3>{e(n)}</h3><p>{e(t)}</p><span class="estado">{e(st)}</span></div>'
    for n, c, r, t, st in elenco)

# ---------- planos ----------
# (img, bloco, narração exibida, legenda curta (HTML), sobreposições HTML, ficha: na tela, movimento, som, tipo, classes extra)
P = [
 ("s01-ceia", "Abertura", "Ceia de Natal na casa do Lucas. Pisca-pisca piscando,",
  "CEIA DE NATAL NA <b>CASA DO LUCAS</b>", "",
  "Plano aberto da mesa: Lucas, a mãe, Priscila, Leandro e o tio do pavê.", "Câmera aproxima devagar; pisca-pisca pulsando.", "Trilha de Natal suave, sininhos discretos.", "clipe", ""),
 ("s02-tio-pave", "Abertura", "(irônico) o tio do pavê fazendo a piada inédita de todo ano…",
  "A PIADA <b>INÉDITA</b> DE TODO ANO", '<div class="balao" style="left:8%;top:9%">É PAVÊ OU PACOMÊ?</div>',
  "Balão do tio. Lucas revira os olhos, a mãe põe a mão na testa.", "O tio ergue a travessa, orgulhoso.", "Batida de piada (“ba-dum-tss”) bem baixa.", "clipe", ""),
 ("s03-lucas-presepio", "Abertura", "quando o Lucas olha para o presépio e solta: “Se Jesus é Deus, pra que virar bebê?”",
  "<b>PRA QUE</b> VIRAR BEBÊ?", '<div class="balao" style="left:6%;top:10%">SE JESUS É DEUS,<br>PRA QUE VIRAR BEBÊ?</div>',
  "O presépio sem o Menino (a manjedoura vazia é o gancho do fim).", "Lucas aponta o presépio, sobrancelha erguida.", "Plim curto na pergunta.", "clipe", ""),
 ("s04-silencio", "Abertura", "Silêncio na mesa. Até o tio largou o pavê.",
  "ATÉ O TIO <b>LARGOU O PAVÊ</b>", "",
  "Todos congelados de olhos arregalados; o tio com a colher de pavê parada a meio caminho da boca.", "Congelamento curto em sépia (efeito da série).", "Record scratch e a trilha some.", "imagem", "congela"),
 ("s05-priscila-garfo", "Abertura", "Aí a madrinha dele, a Priscila, largou o garfo.",
  "A MADRINHA, <b>PRISCILA</b>", "",
  "Priscila larga o garfo e levanta o dedo, sorriso de quem vai explicar.", "O garfo cai no prato; o dedo sobe.", "Tilintar do garfo no prato.", "clipe", ""),
 ("t1-teatro-aberto-abertura", "Abertura", "Detalhe: ela e o Leandro, o padrinho, coordenam o catecumenato da paróquia, a preparação de adultos para o Batismo.",
  "COORDENAM O <b>CATECUMENATO</b>", '<div class="car" style="top:57%">CATECISMO 1247</div>',
  "Corte para o teatro da paróquia (igual à foto). No telão, o slide da formação: \u201cPor que o Verbo se fez carne?\u201d, com rodapé da Paróquia São Judas Tadeu e a logo do Catecumenato. A logo também na camisa dos dois.", "Leandro explica com o microfone; Priscila troca o slide.", "Ambiente de auditório, eco leve.", "clipe", ""),
 ("s01-ceia", "Abertura", "O Lucas escolheu a pior mesa para fazer essa pergunta. Ou a melhor.",
  "A PIOR MESA. <b>OU A MELHOR.</b>", "",
  "De volta à ceia: a mesa inteira olhando o Lucas, que se encolhe na cadeira.", "Zoom rápido no Lucas, efeito cômico.", "“Glup” discreto.", "imagem", ""),
 ("s07-jesus-prega", "1. Não veio a passeio", "Primeiro: Jesus não veio a passeio.",
  "NÃO VEIO <b>A PASSEIO</b>", '<div class="car verm" style="top:12%">A PASSEIO?</div><div class="x" style="left:44%;top:9%">✕</div>',
  "Placa “A PASSEIO?” com X vermelho.", "A placa entra e o X carimba por cima.", "Carimbo seco.", "clipe", ""),
 ("s07b-tio-ofendido", "1. Não veio a passeio", "Não foi visita de fim de ano, que chega, come o pavê e vai embora.",
  "VISITA DE <b>FIM DE ANO</b>", '<div class="balao" style="left:52%;top:9%">EU, HEIN?</div>',
  "Corte para o tio, ofendido, abraçado à travessa de pavê.", "Ele aperta a travessa contra o peito e vira o rosto.", "“Hmpf” cômico; volta a trilha.", "clipe", ""),
 ("s07-jesus-prega", "1. Não veio a passeio", "Veio com uma missão: pregar e nos apresentar o Reino dos Céus,",
  "PREGAR O <b>REINO DOS CÉUS</b>", '<div class="rot">1 · PREGAR O REINO</div><div class="car" style="top:40%">MC 1,15 · CATECISMO 541</div>',
  "O primeiro passo da missão.", "Jesus abre os braços para a multidão; brisa no capim.", "Trilha cresce, mais solene.", "clipe", ""),
 ("s08-porta-ceu", "1. Não veio a passeio", "e nos salvar pela sua Paixão, abrindo para nós as portas do Céu.",
  "AS <b>PORTAS DO CÉU</b>", '<div class="rot">2 · SALVAR PELA PAIXÃO</div><div class="car" style="top:40%">CATECISMO 1026</div>',
  "O segundo passo; a porta dourada abre.", "A porta se abre e a luz invade o quadro.", "Coro suave subindo.", "clipe", ""),
 ("s09-jesus-cruz", "1. Não veio a passeio", "E a cruz NÃO foi acidente de percurso. Ele mesmo disse: “Ninguém me tira a vida, mas eu a dou livremente.”",
  "<b>NINGUÉM</b> ME TIRA A VIDA", '<div class="car verm" style="top:12%">ACIDENTE DE PERCURSO?</div><div class="x" style="left:44%;top:9%">✕</div><div class="car" style="top:40%">JO 10,18</div>',
  "Placa “ACIDENTE DE PERCURSO?” com X vermelho; a frase de Jesus na tela.", "Jesus caminha com a cruz, passo firme, olhar sereno.", "Tambor grave, um toque por passo.", "clipe", ""),
 ("s09-jesus-cruz", "1. Não veio a passeio", "O Catecismo diz com todas as letras: a Paixão é a razão de ser da Encarnação.",
  "A RAZÃO DE SER DA <b>ENCARNAÇÃO</b>", '<div class="tit">A PAIXÃO É A <b>RAZÃO DE SER</b> DA ENCARNAÇÃO</div><div class="car" style="top:40%">CATECISMO 607</div>',
  "Título em serifa sobre a imagem escurecida.", "Imagem parada, leve aproximação.", "Silêncio da trilha por um instante.", "grafico", "escuro"),
 ("t2-teatro-telao-motivos", "2. Os quatro motivos (no teatro)", "No catecumenato, tem até slide. São os quatro motivos que o Catecismo dá: para nos salvar, reconciliando-nos com Deus; para conhecermos o amor de Deus; para ser o nosso modelo de santidade; e para nos fazer participantes da natureza divina.",
  "<b>QUATRO MOTIVOS</b>", "",
  "\u201cTem até slide\u201d: os quatro motivos no telão, no fundo, sem passar na frente de ninguém (no vídeo, entram um a um).", "Leandro fala ao microfone; Priscila avança o slide a cada motivo.", "Um clique de passador a cada item.", "clipe", ""),
 ("t2-teatro-telao-credo", "2b. Antes do presépio", "Mas não pense que Jesus começou a existir no presépio. Dizer que o Filho foi criado é heresia antiga, e a Igreja respondeu lá em Niceia: gerado, não criado, consubstancial ao Pai.",
  "GERADO, <b>NÃO CRIADO</b>", '<div class="car verm" style="top:4%">HERESIA DE ÁRIO, 325</div>',
  "Slide do Credo no telão: \u201cGerado, não criado, consubstancial ao Pai\u201d (Niceia, 325 · Catecismo 465).", "Priscila aponta o telão; Leandro fala ao microfone.", "Trilha some; um acorde grave.", "clipe", ""),
 ("t1-teatro-aberto-credo2", "2b. Antes do presépio", "\u201cNo princípio era o Verbo, e o Verbo estava junto de Deus, e o Verbo era Deus. Ele estava no princípio junto de Deus.\u201d",
  "NO PRINCÍPIO <b>ERA O VERBO</b>", '<div class="car" style="top:57%">JO 1,1-2</div>',
  "Plano aberto do teatro, o slide do Credo ao fundo; o versículo em serifa, palavra por palavra, enquanto a narração lê.", "Câmera recua devagar pela plateia.", "Coro suave, sustentado.", "clipe", ""),
 ("natividade", "2b. Antes do presépio", "E no Natal, \u201co Verbo se fez carne e habitou entre nós.\u201d",
  "O VERBO SE FEZ <b>CARNE</b>", '<div class="car" style="top:5%">JO 1,14 · CATECISMO 423</div>',
  "A gruta de Belém: Maria, José e o Menino na manjedoura, a estrela lá fora.", "Luz dourada cresce a partir do Menino.", "Sininhos e coro, bem baixo.", "clipe", ""),
 ("t3-priscila-chora-verbo", "2b. Antes do presépio", "Nessa parte da formação, a Priscila sempre chora. Todo ano. E o Leandro já leva o lenço.",
  "A PRISCILA <b>SEMPRE CHORA</b>", '<div class="balao" style="left:64%;top:47%">*SNIF*</div>',
  "De volta ao teatro, slide de Jo 1,14 no telão. Leandro segue falando para a plateia e, sem olhar, estende a caixinha de lenços; Priscila chora de emoção, lenço no olho, mão no peito.", "Ele estende os lenços sem parar de falar; ela pega um e funga.", "Fungada cômica, curtinha.", "clipe", ""),
 ("s11-leandro-menino", "3. Por que bebê", "Aí o Leandro pegou o Menino, que esperava a meia-noite guardado na gaveta, e pôs ao lado do crucifixo da sala.",
  "O MENINO <b>AO LADO DA CRUZ</b>", "",
  "De volta à ceia: Leandro com o Menino nas mãos, o crucifixo na parede.", "Ele leva o Menino até o crucifixo.", "Gaveta rangendo; trilha volta, suave.", "clipe", ""),
 ("s12-menino-crucifixo", "3. Por que bebê", "Esse bebê é verdadeiro Deus e verdadeiro homem: uma única Pessoa, com duas naturezas.",
  "VERDADEIRO DEUS E <b>VERDADEIRO HOMEM</b>", '<div class="quadro-nat">1 PESSOA · <b>2 NATUREZAS</b><br>DIVINA E HUMANA</div><div class="car" style="top:46%">CALCEDÔNIA, 451 · CATECISMO 467</div>',
  "Quadro “1 PESSOA · 2 NATUREZAS”.", "Aproximação lenta do Menino ao crucifixo.", "Coro em sustentação, baixo.", "imagem", ""),
 ("s12b-tio-confuso", "3. Por que bebê", "A Igreja chama isso de união hipostática. Palavra difícil, verdade simples.",
  "UNIÃO <b>HIPOSTÁTICA</b>", '<div class="balao" style="left:46%;top:9%">HIPO... O QUÊ?</div>',
  "O tio coçando a cabeça; a expressão “união hipostática” escrita na tela.", "Ele coça a cabeça por baixo do gorro; os olhos se cruzam.", "“Boing” discreto.", "clipe", ""),
 ("s13-manjedoura-cruz", "3. Por que bebê", "Deus se fez homem de verdade para dar a vida por nós. Da manjedoura até a cruz, é o mesmo Jesus.",
  "DA <b>MANJEDOURA</b> ATÉ A <b>CRUZ</b>", '<div class="car" style="top:40%">CATECISMO 544 · 468</div>',
  "A sombra da cruz atrás da manjedoura vazia.", "A luz cresce e a sombra da cruz se firma.", "Um sino grave, uma vez.", "clipe", ""),
 ("s14-meia-noite", "Fechamento", "À meia-noite, quem pôs o Menino na manjedoura foi o Lucas.",
  "À <b>MEIA-NOITE</b>", "",
  "Lucas põe o Menino na manjedoura; a família e os padrinhos em volta.", "As mãos do Lucas pousam o Menino.", "Sininhos de Natal.", "clipe", ""),
 ("s15-tio-sem-piada", "Fechamento", "E o tio do pavê, pela primeira vez em trinta Natais, ficou sem piada.",
  "PELA PRIMEIRA VEZ, <b>SEM PIADA</b>", '<div class="balao vazio" style="left:8%;top:9%">…</div>',
  "Balão vazio do tio; Priscila e Leandro rindo.", "O tio abre a boca, levanta o dedo e desiste.", "Grilo cômico, curtinho.", "clipe", ""),
 ("s16-tio-volta", "Fechamento", "Durou até servirem o pavê.",
  "DUROU <b>ATÉ O PAVÊ</b>", '<div class="balao dir" style="left:3%;top:36%">É PAVÊ OU<br>PACOMÊ?</div>',
  "O tio volta com a travessa erguida e a mesma piada; a família revira os olhos, rindo.", "A travessa sobe; todos levam a mão à testa.", "“Ba-dum-tss” de novo, a piada recorrente.", "clipe", ""),
 ("s12-menino-crucifixo", "Fechamento", "Moral da história: aquele menino nasceu com a cruz no horizonte, para abrir o Céu para você.",
  "NASCEU COM A <b>CRUZ NO HORIZONTE</b>", '<div class="rot">MORAL DA HISTÓRIA</div>',
  "Retomada do Menino ao lado do crucifixo.", "Aproximação lenta, luz quente.", "Sino de “moral da história” (padrão da série).", "imagem", ""),
 ("s01-ceia", "Fechamento", "Da próxima vez que você olhar para um presépio, ou se reunir com a sua família no Natal, lembre o verdadeiro motivo de tudo isso.",
  "O VERDADEIRO <b>MOTIVO</b> DE TUDO ISSO", '<div class="tit">O VERDADEIRO <b>MOTIVO</b><br>DE TUDO ISSO</div>',
  "Título em serifa sobre a ceia (o chamado pedido pelo autor).", "A câmera se afasta da mesa, devagar.", "Trilha de Natal no auge, suave.", "clipe", ""),
 ("s17-lucas-bordao", "Bordão e logo", "E foi assim que eu aprendi. E agora você também.",
  "E AGORA <b>VOCÊ TAMBÉM</b>", "",
  "Lucas, mão no peito, depois aponta. Congela em “E agora”, com o gesto já assentado (conferir_congela.py); cartão da logo desenhada em linha.", "Mão no peito, depois aponta para a câmera.", "Record scratch no congelamento; Amém com o sino único.", "clipe", "congela"),
]

def palavras(t):
    return len(re.sub(r"\([^)]*\)", "", t).split())

total = sum(palavras(p[2]) for p in P)
FALA, CAUDA = 144.0, 5.3
t = 0.0
tempos = []
for p in P:
    d = palavras(p[2]) / total * FALA
    if p[1] == "Bordão e logo":
        d += CAUDA
    tempos.append((t, d)); t += d
DUR = t

def mmss(x):
    return f"{int(x // 60)}:{int(round(x % 60)):02d}"

cores = {"Abertura": "#7A2E22", "1. Não veio a passeio": "#6B5418", "2. Os quatro motivos (no teatro)": "#3E2A5C", "2b. Antes do presépio": "#4A2A6B",
         "3. Por que bebê": "#1E4E6B", "Fechamento": "#1E6B3A", "Bordão e logo": "#5C3A1A"}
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
    vistos.setdefault(img, n)
    src = b64(imagem(f"{img}.png"), 360, 640)
    tipo_txt = {"clipe": "clipe animado", "imagem": "imagem com movimento", "grafico": "gráfico"}[tipo]
    quadro = (f'<div class="quadro {cls}"><img class="foto" alt="{e(img)}" src="{src}">{extra}'
              f'<div class="leg">{leg}</div></div>')
    cards.append(
        f'<article class="plano">{quadro}<div><div class="cab"><span class="num">{n:02d}</span><span class="hora">{mmss(ini)} a {mmss(ini + d)}</span>'
        f'<span class="tipo {tipo}">{tipo_txt}</span>{reuso}</div>'
        f'<p class="fala">{e(fala)}</p><dl class="ficha"><dt>Na tela</dt><dd>{e(natela)}</dd><dt>Movimento</dt><dd>{e(mov)}</dd>'
        f'<dt>Som</dt><dd>{e(som)}</dd></dl></div></article>')

# ---------- narração completa ----------
rot = (RAIZ / "docs/ep05-roteiro.md").read_text(encoding="utf-8")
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
<title>Storyboard Ep. 04 · Natal</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Montserrat:wght@500;700;800&display=swap">
<style>{css}</style>
<div class="pagina">
  <header>
    <div class="olho">Narrador Católico · Episódio 04 · Natal</div>
    <h1>O motivo <span>de tudo isso</span></h1>
    <p class="lead">Por que o Verbo se fez carne e habitou entre nós. Ceia de Natal na casa do Lucas, a pergunta que deixa a mesa em silêncio (até o tio do pavê) e a resposta dos padrinhos, a Priscila e o Leandro, que coordenam o catecumenato da paróquia. Plano a plano: o que aparece, o que se mexe, o que está escrito e o que se ouve. Tudo narrado; as falas dos personagens ficam nos balões. As imagens já são as de cena, geradas no Canva com o elenco; os textos da tela entram na montagem.</p>
    <div class="ficha-ep">
      <span class="chip">Duração estimada <b>{mmss(DUR)}</b></span>
      <span class="chip"><b>{len(P)}</b> planos · <b>{len(vistos)}</b> imagens</span>
      <span class="chip">Bordão: <b>Lucas</b></span>
      <span class="chip">Fecho padrão: congela em <b>“E agora”</b></span>
    </div>
  </header>
  <section id="elenco">
    <div class="olho">Elenco</div>
    <div class="elenco">{html_elenco}</div>
  </section>
  <section>
    <div class="parte-cab"><h2><small>LINHA DO TEMPO</small>Ep. 04 · O motivo de tudo isso</h2></div>
    <div class="tempo">{html_tempo}</div>
    <div class="tempo-legenda"><span>0:00</span><span>{mmss(DUR)}</span></div>
    <div class="planos">{''.join(cards)}</div>
  </section>
  <section class="quebra" id="narracao">
    <div class="olho">Narração completa para gravar</div>
    <p class="lead">O texto exato, com as rubricas. Ritmo natural, como nos episódios anteriores; depois eu acelero e sincronizo a legenda. | = respiro curto · ‖ = respiro longo.</p>
    <article class="roteiro"><h3>Ep. 04 · “O motivo de tudo isso”</h3>{html_rot}</article>
  </section>
  <section class="quebra" id="producao">
    <div class="olho">Produção</div>
    <ol class="passos-prod">
      <li>Você aprova o storyboard ou pede ajuste em qualquer plano.</li>
      <li>Grava a narração com as rubricas e me manda o áudio.</li>
      <li>Com o áudio sincronizado, gero os clipes no fal.ai no tempo de cada fala (o plano da meia-noite é refeito com o tio de polo verde).</li>
      <li>Montagem no mesmo motor dos episódios anteriores: legenda karaokê, carimbos, sépia, slides no telão, fecho padrão com o congelamento conferido; prévia para você aprovar.</li>
    </ol>
  </section>
  <p class="fontes">Fontes do conteúdo, conferidas no Catecismo oficial enviado pelo autor: n. 456 (o Credo), 457 a 460 (os quatro motivos da Encarnação), 464 (verdadeiro Deus e verdadeiro homem), 466 e 467 (Éfeso, 431; Calcedônia, 451: duas naturezas em uma pessoa e uma hipóstase), 468, 541 (Mc 1,15: o Reino dos céus inaugurado na terra), 544 (desde a manjedoura até a cruz), 607 (a Paixão é a razão de ser da Encarnação; cita Jo 12,27), 609 (cita Jo 10,18), 1026 (Jesus nos abriu o Céu), 242 e 465 (Niceia, 325: gerado, não criado, consubstancial ao Pai; condenação de Ário), 291 e 423 (Jo 1,1-3 e Jo 1,14), 1232 e 1247 (o catecumenato, preparação para o Batismo). Jo 1,14: “o Verbo se fez carne e habitou entre nós”.</p>
</div>
"""
(RAIZ / "docs/ep05-storyboard.html").write_text(pagina, encoding="utf-8")
print("ok", len(pagina) // 1024, "KB;", len(P), "planos;", f"duração {mmss(DUR)}")
