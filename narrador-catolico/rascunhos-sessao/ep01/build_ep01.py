"""Storyboard do ep. 1 (episódio pronto): frames reais do vídeo final, fala de cada plano com as rubricas,
narração completa com as pausas. Uso: python3 build_ep01.py <scratch_ep01> <raiz_narrador> <template_ep03>"""
import base64
import html
import json
import re
import sys

S, RAIZ, TPL = sys.argv[1], sys.argv[2], sys.argv[3]
FPS = 30
linha = json.load(open(f"{S}/linha.json", encoding="utf-8"))
rot = json.load(open(f"{RAIZ}/roteiro/ep01-cores-liturgicas.json", encoding="utf-8"))
imgs = {x["id"]: re.split(r"(?<=[.;])\s", x["prompt"])[0].rstrip(";") .rstrip(".") + "." for x in json.load(open(f"{RAIZ}/roteiro/ep01-imagens.json", encoding="utf-8"))["imagens"]}
css = re.search(r"<style>(.*?)</style>", open(TPL, encoding="utf-8").read(), re.S).group(1)

ANIM = {
    "p01-espelho": "Clipe: diante do espelho da sacristia, o Padre segura a casula rosa na frente da verde, vira de um lado e do outro e ergue o cabide com um sorriso satisfeito; aproximação lenta.",
    "p02-influencer": "Clipe: o influenciador gira trocando de roupa, as roupas voam e ele tira uma selfie sorrindo.",
    "p03-surpreso": "Clipe: o Padre arregala os olhos de surpresa, com o cabide vazio tremendo na mão; câmera parada.",
    "p04-sobrancelha": "Clipe: close no Padre, que ergue uma sobrancelha e abre um meio sorriso de quem entendeu tudo; aproximação bem lenta.",
    "p05-caneca": "Clipe: de manhã cedo, o Padre sonolento bebe café e olha o armário de casulas sem saber qual escolher; a câmera desliza até o armário.",
    "p06-livro": "Imagem parada; aproximação lenta, descendo até o livro.",
    "p07-livro-aberto": "Imagem parada; a câmera recua devagar até mostrar o livro aberto.",
    "p08-celular": "Imagem parada; aproximação com deslize para a direita.",
    "p09-regando": "Clipe: no jardim da igreja, o Padre de verde rega a muda; a água espirra e as folhas tremem.",
    "p10-arvore": "Clipe: o Padre olha a árvore crescida, surpreso, de mãos abertas; a luz passa entre as folhas e a câmera sobe.",
    "p11-banco": "Clipe: na missa, o homem do último banco relaxa, olha os vitrais e suspira, satisfeito.",
    "p12-medalha": "Clipe: o mesmo homem, de pé no banco, comemora de braços erguidos com a medalha verde no peito, sob chuva de confete.",
    "p13-coroa": "Imagem parada; aproximação com deslize em direção às velas.",
    "p16-manjedoura": "Imagem parada; aproximação lenta.",
    "p14-torcedor": "Clipe: na arquibancada, o Padre de estola roxa toca a corneta roxa e vibra com a torcida.",
    "p15-estola": "Clipe: na arquibancada, o Padre junta as mãos e reza de olhos fechados; os torcedores em volta se entreolham.",
    "p17-festa-branco": "Imagem parada; aproximação lenta, subindo.",
    "p18-multidao": "Clipe: a multidão vestida de branco ergue e balança ramos de palmeira sob luz dourada; a câmera sobe devagar.",
    "p19-comercial": "Imagem parada; aproximação com deslize para a esquerda.",
    "p20-joinha": "Clipe: no estúdio de comercial dos anos 90, o Padre de casula branca e dourada apoia a mão na caixa de sabão, faz joinha e pisca.",
    "p21-martires": "Clipe: silhuetas dos primeiros mártires, com ramos de palmeira, num morro contra o céu vermelho e dourado; a câmera avança bem devagar.",
    "p22-cenaculo": "Clipe: no Cenáculo, línguas de fogo sobre os apóstolos e Maria, que ergue os olhos em oração; a câmera se aproxima de Maria.",
    "p21-martires-b": "Segunda parte do clipe dos mártires, em close num deles.",
    "p23-extintor": "Imagem parada com aproximação leve; em “pegou fogo” a placa entra e a imagem congela em sépia.",
    "p24-rosa": "Clipe: na igreja iluminada, o Padre de casula rosa abre os braços e gira de leve para mostrar a veste; a câmera contorna.",
    "p13-coroa-b": "Reaproveita a coroa do Advento, em close na vela rosa.",
    "p25-porta": "Clipe: na porta da igreja, ao pôr do sol, o Padre de rosa cumprimenta os fiéis enquanto dois paroquianos cochicham olhando para ele.",
    "p26-oculos": "Clipe: o Padre de rosa, de óculos escuros pixelados, cruza os braços e ergue o queixo; os dois paroquianos ficam de boca aberta.",
    "p27-cabideiro": "Imagem parada; a câmera desliza de um lado para o outro do cabideiro de casulas.",
    "p00-padre-referencia": "Clipe: o Padre olha para a câmera, sorri e faz um aceno de cabeça de quem sabe das coisas; em “Agora você também” a imagem congela em sépia.",
}
TELA = {
    "p01-espelho": "Título POR QUE O PADRE MUDA DE COR?; legenda karaokê.",
    "p02-influencer": "Legenda.",
    "p03-surpreso": "Congela em sépia em “Eu também não”.",
    "p04-sobrancelha": "Aproximação no rosto em “Até descobrir”.",
    "p05-caneca": "Legenda.",
    "p06-livro": "Carimbo IGMR, n. 346.",
    "p07-livro-aberto": "O carimbo IGMR, n. 346 continua na tela.",
    "p08-celular": "Carimbo IGMR, n. 346; o celular com a paleta de cores.",
    "p09-regando": "Rótulo VERDE · TEMPO COMUM; título TEMPO COMUM = VERDE; subtítulo 33 OU 34 SEMANAS POR ANO.",
    "p10-arvore": "Rótulo e título do bloco.",
    "p11-banco": "Rótulo do bloco.",
    "p12-medalha": "Legenda.",
    "p13-coroa": "Rótulo ROXO · ADVENTO E QUARESMA; título ADVENTO E QUARESMA = ROXO.",
    "p16-manjedoura": "Subtítulo 1º DOMINGO DO ADVENTO: 29/11.",
    "p14-torcedor": "Legenda.",
    "p15-estola": "Barra de carregamento MODO PREPARAÇÃO.",
    "p17-festa-branco": "Rótulo BRANCO · FESTAS; título FESTAS = BRANCO; etiquetas NATAL, PÁSCOA, NOSSA SENHORA e SANTOS NÃO MÁRTIRES.",
    "p18-multidao": "Carimbo Ap 7,14.",
    "p19-comercial": "Legenda.",
    "p20-joinha": "Rótulo GRAÇA DE DEUS na caixa de sabão, com brilho no polegar.",
    "p21-martires": "Rótulo VERMELHO · PAIXÃO, MÁRTIRES E PENTECOSTES; título MÁRTIRES E PENTECOSTES = VERMELHO.",
    "p22-cenaculo": "Carimbo At 2,3.",
    "p21-martires-b": "Legenda.",
    "p23-extintor": "Placa NÃO É ESSE FOGO; congela em sépia.",
    "p24-rosa": "Rótulo ROSA · GAUDETE E LAETARE; títulos GAUDETE = ALEGRAI-VOS 13/12/2026 e LAETARE = ALEGRA-TE 07/03/2027.",
    "p13-coroa-b": "Barra de carregamento FALTA POUCO.",
    "p25-porta": "Balões PERDEU APOSTA? e MUDOU DE TIME?",
    "p26-oculos": "Letreiro É LITURGIA.",
    "p27-cabideiro": "Título NA MISSA, ATÉ A ROUPA PREGA.",
    "p00-padre-referencia": "Legenda; congela em sépia.",
}
SOM = {
    "alarme-industrial": "alarme", "aplausos": "aplausos", "blip": "blip", "bocejo": "bocejo", "chamas": "chamas",
    "clack": "clack", "cochichos": "cochichos", "confete": "confete", "coro": "coro", "extintor": "jato de extintor",
    "fanfarra": "fanfarra", "jingle-retro": "jingle de comercial retrô", "licenciado-turn-down-for-what": "trecho de música licenciada",
    "loading": "som de carregamento", "pagina": "página virando", "plim": "plim", "record-scratch": "disco arranhando",
    "sino": "sino", "thud-livro": "livro batendo na mesa", "ting": "ting", "torcida-corneta": "torcida e corneta",
    "vinheta-amen": "vinheta Amém", "whoosh": "whoosh",
}
BLOCOS = {
    "abertura": ("Abertura", "#7A4B22"), "regra": ("A regra", "#55473A"), "verde": ("Verde", "#2E7D32"),
    "roxo": ("Roxo", "#5E2B7E"), "branco": ("Branco", "#8C857A"), "vermelho": ("Vermelho", "#B71C1C"),
    "rosa": ("Rosa", "#B0507A"), "fechamento": ("Fechamento", "#4A3A5C"), "marca": ("Marca", "#1F1A2C"),
}
NOME_SECAO = {"abertura": "ABERTURA", "regra": "A REGRA", "verde": "VERDE", "roxo": "ROXO", "branco": "BRANCO",
              "vermelho": "VERMELHO", "rosa": "ROSA", "fechamento": "FECHAMENTO"}

fmt = lambda fr: f"{int(fr / FPS) // 60}:{int(fr / FPS) % 60:02d}"
e = html.escape

# tokens da locução de cada cena (palavras faladas, rubricas e pausas)
cenas_rot = {c["id"]: c for c in rot["cenas"]}
cenas_lin = {c["id"]: c for c in linha["cenas"]}
TOK = re.compile(r"\[pausa longa\]|\[pausa\]|\([^)]*\)|\S+")
falas_por_cena = {}
for cid, c in cenas_lin.items():
    toks = TOK.findall(cenas_rot[cid]["locucao"])
    faladas = [i for i, t in enumerate(toks) if not t.startswith("[") and not t.startswith("(")]
    assert len(faladas) == len(c["palavras"]), (cid, len(faladas), len(c["palavras"]))
    falas_por_cena[cid] = (toks, faladas)


def fala_do_plano(cid, ini, fim, ultimo_da_cena):
    toks, faladas = falas_por_cena[cid]
    base = cenas_lin[cid]["inicio"]
    idx = [k for k, w in enumerate(cenas_lin[cid]["palavras"]) if ini <= base + w["inicio"] < fim or (ultimo_da_cena and base + w["inicio"] >= fim)]
    if not idx:
        return ""
    a, b = faladas[idx[0]], faladas[idx[-1]]
    while a > 0 and toks[a - 1].startswith("("):  # rubrica que abre a fala
        a -= 1
    out = []
    for t in toks[a:b + 1]:
        if t.startswith("["):
            continue
        out.append(f"<em>{e(t)}</em>" if t.startswith("(") else e(t))
    return " ".join(out)


def b64(caminho):
    return "data:image/jpeg;base64," + base64.b64encode(open(caminho, "rb").read()).decode()


planos = linha["planos"]
cards = []
for i, p in enumerate(planos):
    ini, fim = p["inicio"], p["fim"]
    if p["chave"] == "p00-padre-referencia":
        fim = 2976
    ultimo = i + 1 == len(planos) or planos[i + 1]["cena"] != p["cena"]
    sons = sorted({SOM.get(s["arquivo"], s["arquivo"]) for s in linha["sfx"] if ini <= s["quadro"] < fim})
    reuso = {"p21-martires-b": "Mesma imagem do plano 21.", "p13-coroa-b": "Mesma imagem do plano 13 (a coroa do Advento)."}
    cards.append({
        "n": i + 1, "cena": p["cena"], "ini": ini, "fim": fim, "tipo": "clipe" if p["video"] else "imagem",
        "foto": f"{S}/q/{i + 1:02d}-{p['chave']}.jpg", "fala": fala_do_plano(p["cena"], ini, fim, ultimo),
        "img": reuso.get(p["chave"], imgs.get(p["id"], "")), "anim": ANIM[p["chave"]], "tela": TELA[p["chave"]],
        "som": (", ".join(sons).capitalize() + ".") if sons else "Narração e tapete musical.",
    })
cards.append({"n": len(planos) + 1, "cena": "marca", "ini": 2976, "fim": linha["duracao"], "tipo": "grafico",
              "foto": f"{S}/q/31-marca.jpg", "fala": "<em>(vinheta Amém)</em>",
              "img": "A imagem congelada do Padre escurece por trás.",
              "anim": "Auréola, microfone e cruz se desenham a traço de ouro no ritmo da vinheta; entra NARRADOR CATÓLICO.",
              "tela": "Logo e SIGA @narradorcatolico.", "som": "Vinheta Amém."})

# blocos da linha do tempo
ordem = []
for c in cards:
    if not ordem or ordem[-1][0] != c["cena"]:
        ordem.append([c["cena"], c["ini"], c["fim"]])
    ordem[-1][2] = c["fim"]
total = linha["duracao"]
tempo_html = "".join(
    f'<a href="#b-{cid}" style="flex:{fi - ini};background:{BLOCOS[cid][1]}" title="{BLOCOS[cid][0]} ({fmt(ini)} a {fmt(fi)})">{BLOCOS[cid][0]}<span>{fmt(ini)}</span></a>'
    for cid, ini, fi in ordem)

rotulo = {"clipe": "Clipe animado", "imagem": "Imagem + câmera", "grafico": "Grafismo"}
planos_html = []
for cid, ini, fi in ordem:
    planos_html.append(f'<div class="bloco-titulo" id="b-{cid}"><h3>{BLOCOS[cid][0]}</h3><span>{fmt(ini)} a {fmt(fi)}</span></div>')
    for c in [x for x in cards if x["cena"] == cid]:
        congela = " congelado" if "congela" in c["tela"] or "congela" in c["anim"] else ""
        planos_html.append(f"""<article class="plano">
  <div class="quadro tem-foto" role="img" aria-label="Quadro real do plano {c['n']}"><img class="foto" src="{b64(c['foto'])}" alt=""></div>
  <div style="min-width:0">
    <div class="cab"><span class="num">{c['n']:02d}</span><span class="hora">{fmt(c['ini'])} a {fmt(c['fim'])}</span><span class="tipo {c['tipo']}">{rotulo[c['tipo']]}</span></div>
    <p class="fala">{c['fala']}</p>
    <dl class="ficha">
      <dt>Imagem</dt><dd>{e(c['img'])}</dd>
      <dt>Animação</dt><dd>{e(c['anim'])}</dd>
      <dt>Na tela</dt><dd>{e(c['tela'])}</dd>
      <dt>Som</dt><dd>{e(c['som'])}</dd>
    </dl>
  </div>
</article>""")


def linha_narracao(l):
    l = e(l)
    l = l.replace("[pausa longa]", '<span class="pz pl">pausa longa</span>').replace("[pausa]", '<span class="pz">pausa</span>')
    l = re.sub(r"\(([^)]+)\)", r"<em>(\1)</em>", l)
    l = re.sub(r"(^|[\s“\"])([A-ZÁÉÍÓÚÂÊÔÃÕÇ]{3,})(?=[\s.,:;!?…”\"]|$)", r"\1<strong>\2</strong>", l)
    return l


narr = []
palavras_total = 0
for c in rot["cenas"]:
    if c["id"] not in cenas_lin:
        continue
    palavras_total += len(falas_por_cena[c["id"]][1])
    frases = re.split(r"(?<=\[pausa longa\])\s+", c["locucao"])
    narr.append(f"<h4>{NOME_SECAO[c['id']]}</h4>" + "".join(f"<p>{linha_narracao(f)}</p>" for f in frases))
narr_html = "".join(narr)
n_clipes = sum(1 for c in cards if c["tipo"] == "clipe")

doc = f"""<meta charset="utf-8">
<title>Storyboard Ep. 01</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700&family=Montserrat:wght@500;700;800&display=swap">
<style>{css}
.roteiro.unico {{ max-width: 760px; }}
</style>
<div class="pagina">
  <header>
    <div class="olho">Narrador Católico · Episódio 01</div>
    <h1>Por que o padre muda de cor? <span>Storyboard</span></h1>
    <p class="lead">O episódio pronto, plano a plano: o quadro é um frame real do vídeo final, com títulos, carimbos e legenda; ao lado, a fala de cada plano com as rubricas, o que se mexe, o que aparece escrito e o que se ouve. No fim, a narração completa como foi gravada, com as pausas.</p>
    <div class="ficha-ep">
      <span class="chip">Duração <b>{fmt(total)}</b></span>
      <span class="chip">Planos <b>{len(cards)}</b></span>
      <span class="chip">Clipes animados <b>{n_clipes}</b></span>
      <span class="chip">Imagens do Canva <b>27</b></span>
      <span class="chip">Narração <b>1,25x</b></span>
    </div>
  </header>

  <section>
    <div class="olho">Linha do tempo</div>
    <nav class="tempo" aria-label="Blocos do episódio">{tempo_html}</nav>
    <div class="tempo-legenda"><span>0:00</span><span>{fmt(total / 2)}</span><span>{fmt(total)}</span></div>
  </section>

  <section class="planos" aria-label="Planos">{''.join(planos_html)}</section>

  <section class="quebra" id="narracao">
    <div class="olho">Narração completa, com as rubricas</div>
    <article class="roteiro unico" style="margin-top:14px">
      <h3>Ep. 01 · Por que o padre muda de cor?</h3>
      <p class="sub">{palavras_total} palavras · {fmt(cards[-2]['fim'] - 6)} de narração no vídeo, acelerada 1,25x</p>
      <p class="legenda-pz">[pausa] = respiro curto · [pausa longa] = um segundo · MAIÚSCULAS = ênfase</p>
      {narr_html}
    </article>
    <p class="fontes" style="margin-top:14px">A cena pós-créditos do roteiro (“E o preto? Existe. Mas fica para outro episódio.”) ficou fora do vídeo e entrou como a última linha da legenda do post.</p>
  </section>

  <p class="fontes">Fontes do conteúdo: Instrução Geral do Missal Romano, n. 346; Ap 7,14; At 2,3. Datas citadas: 1º Domingo do Advento em 29/11/2026; Gaudete em 13/12/2026; Laetare em 07/03/2027.</p>
</div>
"""
open(f"{RAIZ}/docs/ep01-storyboard.html", "w", encoding="utf-8").write(doc)
print(len(cards), "cartões;", palavras_total, "palavras;", len(doc) // 1024, "KB")
for c in cards[:4]:
    print(c["n"], re.sub("<[^>]+>", "", c["fala"]))
