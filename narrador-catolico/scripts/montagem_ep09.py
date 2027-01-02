#!/usr/bin/env python3
"""Monta o Ep. 07 (partes 1 e 2, códigos ep09 e ep10) a partir do storyboard aprovado.

Uso: python3 -I scripts/montagem_ep09.py

Lê a narração de cada plano em scripts/storyboard_ep09.py (P1 e P2, o mesmo texto dos roteiros docs/ep09-roteiro.md e
docs/ep10-roteiro.md) e grava, para cada parte:
  roteiro/<cod>-sete-momentos-parte-N.json   cenas (locução, gatilhos, títulos, efeitos e os grafismos em "quadro")
  roteiro/<cod>-planos.json                  qual clipe ou imagem entra em cada frase
Copia para assets/img/<cod>/ e assets/video/<cod>/ as imagens e os clipes reaproveitados (Ep. 05 e parte 1).

Os grafismos especiais (relógio da contagem, cruzinhas desenhadas atrás do polegar, balões, carimbos das fontes,
pontos do sinal da cruz, palavras riscadas) ficam na lista "quadro" de cada cena e são desenhados por
src/filme/GraficosEp09.tsx; o contador "MOMENTOS: n/7" sai sozinho do evento "conta" de cada momento.
Enquanto a narração nova não chega, os tempos vêm da guia (scripts/guia_espeak.py).
"""
import json
import pathlib
import shutil

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SB = RAIZ / "scripts" / "storyboard_ep09.py"
g = {"__file__": str(SB)}
exec(SB.read_text(encoding="utf-8").split("W = json.loads")[0], g)
P1, P2 = g["P1"], g["P2"]


def close(x, y, w, de=0.94):
    """Câmera que enquadra o recorte (x, y, largura) da imagem 1080 x 1920, com aproximação lenta até ele."""
    z = 1 / w
    cx, cy = (x + w / 2) * 1080, (y + w / 2) * 1920
    para = {"z": round(z, 3), "x": round(-(cx - 540) * z), "y": round(-(cy - 960) * z)}
    zd = z * de
    dep = {"z": round(zd, 3), "x": round(-(cx - 540) * zd), "y": round(-(cy - 960) * zd)}
    return {"de": dep, "para": para}


LENTO = {"de": {"z": 1.0}, "para": {"z": 1.1}}
FECHO_SFX = {"arquivo": "vinheta-amen-realce", "gatilho": "E agora você também", "volume": 0, "ancora": "fim", "deslocamento": 3}
ASSINATURA = {"conteudo": "SIGA @narradorcatolico", "entrada": "pop", "palavra": "E agora você também", "ancora": "fim", "deslocamento": 3, "posicao": "assinatura"}
CONGELA = {"palavra": "também", "evento": "congela", "ancora": "fim", "duracao": 7.5, "semLimite": True}

# Cada entrada, na ordem do storyboard: cena, plano (id do clipe ou da imagem; None = continua o anterior) e extras:
#   chave, camera, trecho (s), textos (títulos do Sobreposicoes), quadro (grafismos do GraficosEp09),
#   gatilhos, sfx, extra (planos a mais dentro da mesma frase: [(palavra, id, {opções})])
E1 = [
    ("gancho", "v01-gancho", {
        "textos": [{"conteudo": "QUAL {JOELHO?}", "palavra": "Pense rápido", "ate": "Três,", "y": 400}],
        "quadro": [{"tipo": "opcoes", "palavra": "o direito", "ate": "Três,", "itens": ["DIREITO?", "ESQUERDO?"], "y": 520}],
        "sfx": [{"arquivo": "blip", "gatilho": "Pense rápido", "volume": -8}]}),
    ("gancho", "v02-joelhos", {"quadro": [{"tipo": "relogio", "palavra": "Três,", "y": 400}], "sfx": [{"arquivo": "tique-taque", "gatilho": "Três,", "volume": 2, "saida": 0.3}]}),
    ("gancho", "v03-joelho-direito", {
        "quadro": [{"tipo": "certo", "texto": "✓ DIREITO", "palavra": "O direito!", "ate": "E aí,", "y": 420}],
        "sfx": [{"arquivo": "moeda-jogo", "gatilho": "O direito!", "volume": -6}]}),
    ("gancho", "v04-acertou", {"quadro": [{"tipo": "balao", "texto": "EU ACERTEI!", "palavra": "acertou?", "ate": "Então fica", "cx": 700, "y": 400, "alvo": [600, 560]}]}),
    ("gancho", "v05-segredo", {
        "textos": [{"conteudo": "{7 MOMENTOS}\nDA MISSA", "palavra": "sete momentos", "ate": "São duas partes", "y": 400}],
        "quadro": [{"tipo": "segredo", "palavra": "uma palavra", "ate": "São duas partes", "y": 1000}]}),
    ("gancho", "g22-palavra", {"camera": LENTO, "quadro": [{"tipo": "lista", "palavra": "São duas partes", "titulo": "PARTE 1",
        "itens": [["O JOELHO", "nesta"], ["A INCLINAÇÃO", "começar"], ["O SINAL DA CRUZ", "pelos três"]]}]}),
    ("joelho", "v07-em-pe", {
        "gatilhos": [{"palavra": "Esse gesto", "evento": "conta"}],
        "textos": [{"conteudo": "{GENUFLEXÃO}", "palavra": "genuflexão,", "ate": "que é aquele", "y": 400}],
        "sfx": [{"arquivo": "moeda-jogo", "gatilho": "Esse gesto", "volume": -6}]}),
    ("joelho", "v08-sacrario", {"textos": [{"conteudo": "O {SACRÁRIO}\nONDE JESUS ESTÁ", "palavra": "que é aquele", "ate": "Com o corpo", "y": 400}]}),
    ("joelho", "v09-genuflexao", {"trecho": 0.9}),
    ("joelho", "v03-joelho-direito", {"chave": "v03-joelho-direito-b"}),
    ("joelho", "v09-genuflexao-inv", {"textos": [{"conteudo": "SEM {PRESSA}", "palavra": "sem pressa.", "ate": "Sabe por que", "y": 400}]}),
    ("joelho", "p12-adoracao", {"camera": LENTO, "quadro": [{"tipo": "carimbo", "texto": "CATECISMO 1378", "palavra": "é um gesto", "ate": "É por isso", "baixo": True}],
        "textos": [{"conteudo": "UM GESTO DE {ADORAÇÃO}", "palavra": "gesto de adoração,", "ate": "É por isso", "y": 400}]}),
    ("joelho", "v12-olhar", {"quadro": [{"tipo": "carimbo", "texto": "IGMR 274", "palavra": "reservada ao Santíssimo,", "ate": "Mas com calma", "baixo": True}]}),
    ("joelho", "v14-academia", {
        "quadro": [{"tipo": "x", "palavra": "não é agachamento", "x": 120, "y": 410}, {"tipo": "balao", "texto": "AI, MEU DEUS DO CÉU...", "palavra": "não é agachamento", "cx": 640, "y": 400, "alvo": [700, 640]}],
        "sfx": [{"arquivo": "claque-curta", "gatilho": "não é agachamento", "volume": -8}]}),
    ("inclinacao", "p11-venia-parada", {"camera": LENTO, "extra": [("que é quando", "p11-venia-inclina", {})],
        "gatilhos": [{"palavra": "Aí você pergunta:", "evento": "conta"}],
        "textos": [{"conteudo": "INCLINAÇÃO {PROFUNDA}", "palavra": "a inclinação profunda,", "y": 400}],
        "quadro": [{"tipo": "carimbo", "texto": "IGMR 275", "palavra": "a inclinação profunda,", "baixo": True}],
        "sfx": [{"arquivo": "moeda-jogo", "gatilho": "Aí você pergunta:", "volume": -6}]}),
    ("inclinacao", "v16-jesus-inv", {
        "textos": [{"conteudo": "{JESUS}", "palavra": "de JESUS.", "ate": "Repara", "y": 410}],
        "sfx": [{"arquivo": "sino", "gatilho": "de JESUS.", "volume": -8}]}),
    ("inclinacao", "v17-espia", {"trecho": 0.6}),
    ("inclinacao", "v18-credo", {"quadro": [{"tipo": "frase", "linhas": ["“...e {se encarnou}", "pelo Espírito Santo...”"], "palavra": "e se encarnou", "ate": "porque ali", "y": 410},
                                             {"tipo": "carimbo", "texto": "IGMR 137", "palavra": "a igreja inteira", "ate": "E no Natal"}]}),
    ("inclinacao", None, {}),
    ("inclinacao", "g06-credo", {"camera": close(0, 0.36, 0.6), "textos": [{"conteudo": "DEUS SE FEZ {HOMEM}", "palavra": "Deus se fez", "ate": "E no Natal", "y": 400}]}),
    ("inclinacao", "v21-natal", {"textos": [{"conteudo": "NO NATAL,\n{TODO MUNDO SE AJOELHA}", "palavra": "todo mundo se ajoelha.", "y": 400}]}),
    ("sinal", "v22a-mosquito", {
        "gatilhos": [{"palavra": "O terceiro", "evento": "conta"}],
        "sfx": [{"arquivo": "moeda-jogo", "gatilho": "O terceiro", "volume": -6}],
        "extra": [("Porque tem gente", "v22b-assim-meu-filho", {})],
        "quadro": [{"tipo": "balao", "texto": "É ASSIM, MEU FILHO!", "palavra": "espantando mosquito.", "cx": 640, "y": 400, "alvo": [560, 600]}]}),
    ("sinal", "v23-juntos", {"quadro": [{"tipo": "certo", "texto": "MÃO DIREITA", "palavra": "Mão direita.", "y": 420}]}),
    ("sinal", "v24-testa-inv", {"quadro": [{"tipo": "ponto", "n": 1, "palavra": "Na testa:", "x": 860, "y": 470}]}),
    ("sinal", "v25c-testa-peito-rapido", { "quadro": [{"tipo": "ponto", "n": 2, "palavra": "No peito:", "x": 760, "y": 1000}]}),
    ("sinal", "v26-ombro-esq", {"trecho": 1.4, "quadro": [{"tipo": "ponto", "n": 3, "palavra": "No ombro", "x": 860, "y": 910}]}),
    ("sinal", "v27-ombro-dir", {"quadro": [{"tipo": "ponto", "n": 4, "palavra": "e depois no direito:", "x": 190, "y": 910}]}),
    ("sinal", "v28-calma", {"textos": [{"conteudo": "COM {CALMA}", "palavra": "com calma?", "ate": "E antes", "y": 400}]}),
    ("sinal", "g27-polegar-testa", {"camera": {"de": {"z": 1.0}, "para": {"z": 1.0}}, "quadro": [{"tipo": "carimbo", "texto": "IGMR 134", "palavra": "E antes do Evangelho", "ate": "É como pedir"}, {"tipo": "cruz", "caminho": "testa", "palavra": "na testa,"}],
        "extra": [("na testa,", "v29-polegar-testa", {})]}),
    # (a cruzinha da testa entra pela lista "quadro" logo abaixo)
    ("sinal", "v30-polegar-boca", {"quadro": [{"tipo": "cruz", "caminho": "boca", "palavra": "na boca"}]}),
    ("sinal", "v31-polegar-peito", {"quadro": [{"tipo": "cruz", "caminho": "peito", "palavra": "e no peito.", "ate": "entre na cabeça,"}]}),
    # "entre na cabeça, saia pela boca e more no coração": os três closes do gesto de novo, cada um na sua palavra (autor, 02/01)
    ("sinal", "v29-polegar-testa", {"chave": "v29-polegar-testa-b", "palavra_plano": "entre na cabeça,",
        "quadro": [{"tipo": "cruz", "caminho": "testa", "palavra": "entre na cabeça,", "ate": "saia pela boca"}, {"tipo": "cruz", "caminho": "boca", "palavra": "saia pela boca", "ate": "more no"},
                   {"tipo": "cruz", "caminho": "peito", "palavra": "more no"}],
        "extra": [("saia pela boca", "v30-polegar-boca", {"chave": "v30-polegar-boca-b"}), ("more no", "v31-polegar-peito", {"chave": "v31-polegar-peito-b"})]}),
    ("fecho", "v33-qual-voce", {"quadro": [{"tipo": "lista", "palavra": "E esses foram", "titulo": "PARTE 1", "fundo": False, "ok": True,
        "itens": [["O JOELHO", "E esses"], ["A INCLINAÇÃO", "três primeiros"], ["O SINAL DA CRUZ", "momentos."]], "ate": "Me conta"}],
        "gatilhos": [{"palavra": "E esses foram", "evento": "ok"}]}),
    ("fecho", "v05-segredo", {"chave": "v05-segredo-b", "trecho": 2.5, "textos": [{"conteudo": "PARTE {2}", "palavra": "na parte 2,", "ate": "E foi assim", "y": 400}],
        "quadro": [{"tipo": "segredo", "palavra": "a palavra", "ate": "E foi assim", "y": 1000}]}),
    ("fecho", "v35-bordao-padre-gesto", {"trecho": 0.0, "gatilhos": [CONGELA], "textos": [ASSINATURA], "sfx": [FECHO_SFX]}),
]

E2 = [
    ("gancho", "v05-segredo", {
        "textos": [{"conteudo": "A PALAVRA {ERRADA}", "palavra": "Pense rápido", "ate": "Três,", "y": 400}],
        "quadro": [{"tipo": "segredo", "palavra": "Pense rápido", "ate": "Três,", "y": 1000}],
        "sfx": [{"arquivo": "blip", "gatilho": "Pense rápido", "volume": -8}]}),
    ("gancho", "w02-shhh", {"quadro": [{"tipo": "relogio", "palavra": "Três,", "y": 400}], "sfx": [{"arquivo": "tique-taque", "gatilho": "Três,", "volume": 2, "saida": 0.3}]}),
    ("gancho", "w03-inquieta", {"quadro": [{"tipo": "balao", "texto": "VOU CONTAR, HEIN...", "palavra": "Fica comigo,", "cx": 640, "y": 400, "alvo": [560, 620]}]}),
    ("gancho", "v03-joelho-direito", {"chave": "rec-joelho", "trecho": 1.6, "extra": [("da inclinação", "v16-jesus-inv", {"chave": "rec-inclina", "trecho": 2.0}),
        ("do sinal da", "v28-calma", {"chave": "rec-sinal"}), ("e agora vêm", "g22-palavra", {"camera": LENTO})],
        # a cena do sinal da cruz é curta: a seta mostra o caminho inteiro da mão (autor, 02/01)
        "quadro": [{"tipo": "percurso", "palavra": "do sinal da", "ate": "e agora vêm", "quadros": 18, "pontos": [[540, 590], [540, 1170], [800, 990], [330, 990]]}],
        "textos": [{"conteudo": "{7 MOMENTOS}\nDA MISSA · PARTE 2", "palavra": "e agora vêm", "y": 400}]}),
    ("palavras", "w05-pai-nosso", {
        "gatilhos": [{"palavra": "O quarto", "evento": "conta"}],
        "sfx": [{"arquivo": "moeda-jogo", "gatilho": "O quarto", "volume": -6}],
        "quadro": [{"tipo": "frase", "linhas": ["perdoai as nossas ofensas?"], "palavra": "“perdoai as nossas", "ate": "Então falta", "y": 410}]}),
    ("palavras", "w06-falta-nos", {"quadro": [{"tipo": "frase", "linhas": ["perdoai-{NOS}", "as nossas ofensas"], "palavra": "“perdoai-NOS", "y": 410}],
        "sfx": [{"arquivo": "blip", "gatilho": "“perdoai-NOS", "volume": -6}]}),
    ("palavras", "p12-adoracao", {"camera": LENTO, "quadro": [{"tipo": "frase", "linhas": ["...ao santíssimo e", "[digníssimo] Sacramento"], "palavra": "ao santíssimo", "risco": "Sacramento”.", "ate": "Digníssimo,", "baixo": True}]}),
    # "Digníssimo, não:": carimbo NÃO grande com batida de carimbo (autor, 02/01); no alto, fora do sacrário
    ("palavras", "v08-sacrario", {"quadro": [{"tipo": "carimbao", "texto": "NÃO", "palavra": "não:", "ate": "é DIVINÍSSIMO!", "y": 420, "tam": 160},
        {"tipo": "frase", "linhas": ["...ao santíssimo e", "{DIVINÍSSIMO} Sacramento"], "palavra": "é DIVINÍSSIMO!", "y": 410}],
        "sfx": [{"arquivo": "carimbo-mesa", "gatilho": "não:", "volume": 2}, {"arquivo": "sino", "gatilho": "é DIVINÍSSIMO!", "volume": -6}]}),
    ("palavras", "w08-deus-entende", {"quadro": [{"tipo": "balao", "texto": "MAS DEUS ENTENDE!", "palavra": "ah, mas Deus", "ate": "O problema", "cx": 400, "y": 400, "alvo": [380, 620]}]}),
    ("palavras", "w09-estacionamento", {"textos": [{"conteudo": "A CABEÇA NO\n{ESTACIONAMENTO}", "palavra": "no estacionamento,", "y": 1490}]}),  # embaixo: fora do balão e do rosto
    ("receba", "w10-hum", {
        "gatilhos": [{"palavra": "O quinto", "evento": "conta"}],
        "sfx": [{"arquivo": "moeda-jogo", "gatilho": "O quinto", "volume": -6}],
        "quadro": [{"tipo": "balao", "texto": "HUM, HUM, HUM...", "palavra": "fala enrolado,", "ate": "Sabe quando", "cx": 640, "y": 400, "alvo": [560, 640]}]}),
    ("receba", "w11-orai", {"quadro": [{"tipo": "frase", "linhas": ["“Orai, irmãos e irmãs...”"], "palavra": "“Orai, irmãos", "ate": "Percebeu", "baixo": True}]}),
    ("receba", "p18b-convite", {"camera": LENTO, "quadro": [{"tipo": "frase", "linhas": ["o {MEU} e o {VOSSO}"], "palavra": "o meu e", "baixo": True}]}),
    ("receba", "g13-responde", {"camera": LENTO, "quadro": [{"tipo": "carimbo", "texto": "IGMR 95 · 146", "palavra": "você está oferecendo", "ate": "“Receba"}],
        "textos": [{"conteudo": "VOCÊ ESTÁ {OFERECENDO}", "palavra": "você está oferecendo", "ate": "“Receba", "y": 400}]}),
    ("receba", "w13-responde", {"quadro": [{"tipo": "frase", "linhas": ["Receba o Senhor por tuas mãos", "este sacrifício,", "para glória do seu nome,", "para nosso bem", "e de toda a sua santa Igreja."],
        "palavras": ["“Receba o Senhor", "este sacrifício,", "para glória", "para nosso bem", "e de toda"], "tam": 44, "y": 400}]}),
    ("receba", "w15-folheto", {"quadro": [{"tipo": "balao", "texto": "TÁ NO FOLHETO!", "palavra": "agora já sabe", "cx": 800, "y": 880, "alvo": [600, 660]}]}),
    ("maos", "w16-maos", {
        "gatilhos": [{"palavra": "O sexto", "evento": "conta"}],
        "sfx": [{"arquivo": "moeda-jogo", "gatilho": "O sexto", "volume": -6}],
        "textos": [{"conteudo": "LEVANTA OU\n{NÃO LEVANTA?}", "palavra": "levanta as mãos", "ate": "Pense rápido", "y": 400}]}),
    ("maos", None, {"quadro": [{"tipo": "relogio", "palavra": "três,", "y": 400}], "sfx": [{"arquivo": "tique-taque", "gatilho": "três,", "volume": 2, "saida": 0.3}]}),
    ("maos", "w18-padre", {"quadro": [{"tipo": "carimbo", "texto": "IGMR 152", "palavra": "O Missal manda", "baixo": True}]}),
    ("maos", "g13-responde", {"chave": "g13-responde-b", "camera": LENTO, "textos": [{"conteudo": "NEM MANDA,\n{NEM PROÍBE}", "palavra": "nem manda,", "y": 400}]}),
    ("maos", "v16-jesus-inv", {"chave": "v16-jesus-inv-b", "quadro": [{"tipo": "frase", "linhas": ["CONVIDOU? {LEVANTE}", "NÃO CONVIDOU? {MÃOS JUNTAS}"], "palavras": ["se ele convidar,", "se não convidar,"], "y": 410}]}),
    ("maos", "w22-olhar-torto", {"textos": [{"conteudo": "NADA DE {OLHAR TORTO}", "palavra": "olhar torto", "y": 400}]}),
    ("amem", "w23-silencio", {
        "gatilhos": [{"palavra": "E chegamos", "evento": "conta"}],
        "sfx": [{"arquivo": "moeda-jogo", "gatilho": "E chegamos", "volume": -6}]}),
    ("amem", "w24-amem-inv", {"textos": [{"conteudo": "{AMÉM!}", "palavra": "Amém!", "ate": "Mas no", "y": 410}]}),
    ("amem", "w25-nao-tem", {"quadro": [{"tipo": "risco", "texto": "AMÉM", "palavra": "NÃO diz", "y": 410}]}),
    ("amem", "w26-padre-continua", {"quadro": [{"tipo": "carimbo", "texto": "IGMR 81 · 153", "palavra": "a oração ainda", "baixo": True}],
        "textos": [{"conteudo": "A ORAÇÃO\n{NÃO ACABOU}", "palavra": "a oração ainda", "ate": "O padre continua", "y": 400}]}),
    ("amem", "w14-responde2", {"quadro": [{"tipo": "frase", "linhas": ["Vosso é o {reino},", "o {poder} e a {glória}", "para sempre"], "palavra": "“Vosso é", "y": 400}]}),
    ("amem", "w27-em-casa", {"quadro": [{"tipo": "certo", "texto": "✓ AMÉM", "palavra": "aí sim,", "y": 420}]}),
    ("fecho", "p12-adoracao", {"chave": "p12-adoracao-b", "camera": {"de": {"z": 1.0}, "para": {"z": 1.15}}, "gatilhos": [{"palavra": "Viu como", "evento": "ok"}],
        "textos": [{"conteudo": "QUAL VOCÊ\n{NÃO SABIA?}", "palavra": "qual desses", "y": 400}]}),
    ("fecho", "w29-seu-lado", {}),
    ("fecho", "w30-bordao-fatima-gesto", {"trecho": 0.93, "gatilhos": [CONGELA], "textos": [ASSINATURA], "sfx": [FECHO_SFX]}),
]

CENAS = {
    "ep09": [("gancho", "EP. 07 · PARTE 1", 0.4), ("joelho", "1 · O JOELHO", 0.5), ("inclinacao", "2 · A INCLINAÇÃO", 0.5), ("sinal", "3 · O SINAL DA CRUZ", 0.5), ("fecho", None, 5.3)],
    "ep10": [("gancho", "EP. 07 · PARTE 2", 0.4), ("palavras", "4 · AS PALAVRAS CERTAS", 0.5), ("receba", "5 · RECEBA O SENHOR", 0.5), ("maos", "6 · AS MÃOS", 0.5), ("amem", "7 · O AMÉM", 0.5), ("fecho", None, 5.3)],
}
META = {
    "ep09": dict(episodio=7, slug="ep09-sete-momentos-parte-1", titulo="7 momentos da missa · Parte 1", arquivo="ep09-sete-momentos-parte-1.json", capa="g01-qual-joelho"),
    "ep10": dict(episodio=7, slug="ep10-sete-momentos-parte-2", titulo="7 momentos da missa · Parte 2", arquivo="ep10-sete-momentos-parte-2.json", capa="g17-amem"),
}
# Narração regravada pelo Gustavo em 01/01 (narracao-0101-bruta.m4a), tratada com voz_estudio.py (pausa máx. 0,5 s).
# Ele leu a parte 1 mais depressa (176 palavras/min) que a parte 2 (158): fatores diferentes deixam as duas no ritmo
# dos episódios anteriores (~200 palavras/min depois de acelerar).
ACELERA = {"ep09": "1.15", "ep10": "1.3"}
# reaproveitados: (origem, destino) dentro de assets/
COPIAS = {
    "ep09": ["img/ep06/p12-adoracao.png", "img/ep06/p16-ambao.png", "video/ep06/p11-venia-inclina.mp4"],
    "ep10": ["img/ep06/p12-adoracao.png", "img/ep06/p18b-convite.png", "img/ep09/g22-palavra.png", "img/ep09/g13-responde.png", "img/ep09/g17-amem.png",
             "video/ep09/v05-segredo.mp4", "video/ep09/v03-joelho-direito.mp4", "video/ep09/v16-jesus-inv.mp4", "video/ep09/v28-calma.mp4", "video/ep09/v08-sacrario.mp4"],
}


def norm(s):
    import unicodedata
    s = unicodedata.normalize("NFD", s)
    return "".join(c for c in s.lower() if c.isalnum() and not unicodedata.combining(c))


def ocorrencia(loc_antes: str, frase: str) -> int:
    """Quantas vezes a frase aparece até aqui (inclusive) na locução, contando como o acharFrase do Remotion."""
    base = [norm(w) for w in loc_antes.split()]
    alvo = [norm(w) for w in frase.split()]
    return sum(1 for i in range(len(base) - len(alvo) + 1) if base[i:i + len(alvo)] == alvo)


def palavras_de(loc: str):
    """Palavras da locução como o tokenizar do Remotion: sem as marcações [..] e (..)."""
    import re
    return [norm(w) for w in re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", loc).split() if norm(w)]


def achar(ws, frase, desde):
    """Primeira ocorrência da frase a partir do índice `desde`; devolve (índice, número da ocorrência na cena)."""
    alvo = [norm(w) for w in frase.split() if norm(w)]
    achados = [i for i in range(len(ws) - len(alvo) + 1) if ws[i:i + len(alvo)] == alvo]
    depois = [i for i in achados if i >= desde]
    assert depois, f"'{frase}' não aparece a partir da palavra {desde}"
    return depois[0], achados.index(depois[0]) + 1


def montar(cod, P, E):
    assert len(P) == len(E), (cod, len(P), len(E))
    cenas = {c: {"id": c, "cor": "sepia", "cauda": cauda, **({"selo": {"cor": s, "tempo": ""}} if s else {}), "locucao": "", "gatilhos": [], "textos": [], "sfx": [], "quadro": []}
             for c, s, cauda in CENAS[cod]}
    planos = []
    pendentes = []
    # primeira(s) palavra(s) da frase seguinte na mesma cena, para o fim padrão dos grafismos
    proxima = {}
    for k, ((_i, _b, _n, *_), (cena, _p, x)) in enumerate(zip(P, E)):
        if k + 1 < len(E) and E[k + 1][0] == cena:
            proxima[id(x)] = " ".join(P[k + 1][2].split()[:3])
    for (img, _b, narr, *_), (cena, plano, x) in zip(P, E):
        c = cenas[cena]
        inicio_cena = not c["locucao"]
        c["locucao"] = (c["locucao"] + " [pausa] " + narr) if c["locucao"] else narr
        palavra = " ".join(narr.split()[:3])
        if plano:
            p = {"id": plano, "cena": cena}
            if x.get("chave"):
                p["chave"] = x["chave"]
            if x.get("palavra_plano"):
                palavra = x["palavra_plano"]
            if not inicio_cena:
                p["palavra"] = palavra
                n = ocorrencia(c["locucao"], palavra)
                if n > 1:
                    p["ocorrencia"] = n
                p["deslocamento"] = -3
            for k in ("camera", "trecho"):
                if k in x:
                    p[k] = x[k]
            planos.append(p)
        for pal_extra, pid, opc in x.get("extra", []):
            q = {"id": pid, "cena": cena, "palavra": pal_extra, "deslocamento": -3, **opc}
            n = ocorrencia(c["locucao"], pal_extra)
            if n > 1:
                q["ocorrencia"] = n
            planos.append(q)
        ent = len(palavras_de(c["locucao"])) - len(palavras_de(narr))  # índice da 1ª palavra desta frase na cena
        prox = proxima.get(id(x))
        for k in ("gatilhos", "textos", "sfx", "quadro"):
            for item in x.get(k, []):
                item = dict(item)
                if k == "textos" and item.get("posicao") != "assinatura":
                    # títulos viram grafismo do GraficosEp09 (aceita ocorrência no "ate"; o Sobreposicoes não aceita)
                    k2, item = "quadro", {"tipo": "titulo", "texto": item["conteudo"], **{a: item[a] for a in ("palavra", "ate", "y") if a in item}}
                else:
                    k2 = k
                if k == "textos" and k2 == "textos":
                    item.setdefault("entrada", "pop")
                c[k2].append(item)
                pendentes.append((c, item, ent, prox, k2))
    # depois de toda a locução montada: ocorrência certa de cada palavra (a partir da frase em que o item nasce) e,
    # sem "ate", o item sai no começo da frase seguinte da mesma cena
    for c, item, ent, prox, k2 in pendentes:
        ws = palavras_de(c["locucao"])
        campo = "gatilho" if "gatilho" in item else "palavra"
        i0 = ent
        if campo in item:
            i0, n = achar(ws, item[campo], ent)
            if n > 1:
                item["ocorrencia"] = n
        for w in item.get("palavras", []):
            achar(ws, w, ent)
        if k2 == "quadro" and item.get("tipo") != "relogio":
            if "ate" not in item and prox and item.get("tipo") not in ("cruz",):
                item["ate"] = prox
            if "ate" in item:
                _, n = achar(ws, item["ate"], i0 + 1)
                if n > 1:
                    item["ateOcorrencia"] = n
            if item.get("tipo") == "cruz" and prox and "ate" not in item:
                item["ate"] = prox
                _, n = achar(ws, prox, i0 + 1)
                if n > 1:
                    item["ateOcorrencia"] = n
    for c in cenas.values():
        if not c["quadro"]:
            del c["quadro"]
        # sonoplastia por IA (scripts/foley_ia.py), se já foi gerada para a cena
        if (RAIZ / "assets" / "sfx" / f"foley-{cod}-{c['id']}.wav").exists():
            c["sfx"].append({"arquivo": f"foley-{cod}-{c['id']}", "inicio": 0, "volume": -4})
    m = META[cod]
    audio = {"narracao": f"audio/{cod}/narracao-{ACELERA[cod]}x.wav", "original": f"audio/{cod}/narracao.wav", "guia": f"audio/{cod}/narracao-guia.wav", "voz": "estudio"}
    if (RAIZ / "assets" / "trilha" / f"{cod}-cenas.wav").exists():  # trilha por cena (scripts/trilha_ia.py)
        audio |= {"trilha": f"trilha/{cod}-cenas.wav", "trilhaNivel": -8}
    roteiro = {
        "episodio": m["episodio"], "codigo": cod, "slug": m["slug"], "titulo": m["titulo"], "handle": "@narradorcatolico",
        "capa": {"titulo": m["titulo"], "episodio": "07", "imagem": m["capa"], "enquadre": {"escala": 1.06, "x": 0, "y": 120}, "cores": []},
        "audio": audio,
        "legenda": {"destaque": "exata", "minPalavras": 2, "maxPalavras": 4},
        "glossario": ["Thiago", "Clara", "Fátima", "sacrário", "genuflexão", "Santíssimo", "IGMR", "diviníssimo"],
        "pronuncia": {},
        "notas": ["Montagem de 29/12 (scripts/montagem_ep09.py, a partir do storyboard aprovado). Narração do Gustavo gravada em 01/01, tratada (voz_estudio.py), sincronizada, refinada e acelerada (ACELERA no script)."],
        "cenas": list(cenas.values()),
    }
    (RAIZ / "roteiro" / m["arquivo"]).write_text(json.dumps(roteiro, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (RAIZ / "roteiro" / f"{cod}-planos.json").write_text(json.dumps({"_comentario": f"Planos do Ep. 07 ({'Parte 1' if cod == 'ep09' else 'Parte 2'}), gerados por scripts/montagem_ep09.py; não editar à mão.", "planos": planos}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for orig in COPIAS[cod]:
        o = RAIZ / "assets" / orig
        tipo = orig.split("/")[0]
        d = RAIZ / "assets" / tipo / cod / o.name
        if not d.exists() or d.stat().st_size != o.stat().st_size:
            shutil.copy2(o, d)
    print(cod, len(planos), "planos,", len(cenas), "cenas:", ", ".join(f"{c['id']} {len(c['locucao'].split())} palavras" for c in cenas.values()))


montar("ep09", P1, E1)
montar("ep10", P2, E2)
