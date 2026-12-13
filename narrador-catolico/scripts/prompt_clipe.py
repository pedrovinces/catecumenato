#!/usr/bin/env python3
"""Monta e confere o prompt de cada clipe do fal.ai (Kling) antes do envio. Pedido do autor, 07/12:
"você está usando prompts meio genéricos ... sem dar as ordens exatas para o modelo ... tendo que refazer o trabalho".

Todo clipe novo leva, em roteiro/<cod>-clipes.json, um bloco "direcao" no lugar do "prompt" livre:

  "direcao": {
    "personagens": {"THE WOMAN": "the curly-haired woman on the LEFT of the frame, red T-shirt with a white print"},
    "quadro_inicial": "o que a imagem mostra: pose de cada um, qual mão está onde (direita/esquerda), objetos",
    "batidas": [                       # ações com tempo, cobrindo de 0 até a duração, sem buraco
      {"de": 0, "ate": 0.8, "acao": "THE WOMAN holds ..."},
      {"de": 0.8, "ate": 1.5, "acao": "THE WOMAN bends her right elbow and ..."}
    ],
    "quadro_final": "a pose que fica parada no fim (o quadro que o Remotion pode congelar)",
    "fixo": ["o que NÃO se mexe: o outro braço, o objeto na mesa, o fundo ..."],
    "camera": "Static, locked-off camera: no zoom, no pan, no cut."
  }

Opcionais: "pessoas" na direção, a contagem escrita quando a cena tem gente sem rótulo (assembleia, plateia, discípulos;
sem ela o prompt diz "Exactly N people" com N = rótulos e apagaria o resto); "estilo" no clipe, que substitui o do
episódio (a cruz realista do Credo Ep. 01, imóvel, não pode receber "breathing, blinking").

Por que cada parte (guia de prompt do Kling 3.0 no blog do fal, fev. 2026, https://blog.fal.ai/kling-3-0-prompting-guide):
- direção de cena, não lista de objetos; personagens apresentados no começo com rótulo único e constante (nada de
  "he"/"she" soltos nem sinônimos), para o modelo saber quem faz o quê;
- movimento explícito, em ordem, com palavras de ligação ("then", "at the same time"); a câmera também;
- image-to-video: a imagem é a âncora; o prompt diz como a cena evolui a partir dela.
Lições do projeto: dizer SEMPRE qual mão (direita/esquerda) e onde fica a outra (ep. 3: braço a mais no abraço; ep. 4:
o Leandro trocou de mão no bordão e o Kling se perdeu); uma ação por membro de cada vez; mão saindo de cima da
estampa faz o Kling inventar letras: preferir o sentido que COBRE a estampa e inverter o clipe ("inverter": true).

Uso: python3 -I scripts/prompt_clipe.py <cod> [id ...]   mostra o prompt montado e os problemas, sem enviar nada.
"""
import json
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent

# palavras que deixam a ação por conta do modelo (inglês, a língua do prompt)
VAGAS = [
    "naturally", "natural movement", "some ", "something", "a bit", "a little", "slightly animated", "etc",
    "and so on", "various", "random", "maybe", "perhaps", "moves around", "interacts", "does a gesture",
    "makes a gesture", "gestures", "dynamic camera", "cinematic camera", "lively", "as needed", "whatever",
]
MEMBROS = re.compile(r"\b(hand|hands|arm|arms|finger|fingers|elbow|elbows|palm|palms|wrist|thumb|leg|legs|foot|feet)\b", re.I)
LADO_EXPLICITO = re.compile(r"\b(right|left)\b", re.I)
POSICAO = re.compile(r"\b(left|right|center|centre|middle|foreground|background|front|behind)\b", re.I)
CAMERA_OK = re.compile(r"\b(static|locked-off|locked off|push in|pull out|pan|tilt|dolly|track|orbit|zoom in|zoom out|crane)\b", re.I)


def frases(texto: str) -> list[str]:
    return [f.strip() for f in re.split(r"(?<=[.;!?])\s+", texto) if f.strip()]


def conferir(c: dict) -> tuple[list[str], list[str]]:
    """Devolve (erros, avisos). Com erro, o fal_clipes.py não envia."""
    erros, avisos = [], []
    d = c.get("direcao")
    if not d:
        return ["sem bloco \"direcao\" (prompt livre não é mais aceito para clipe novo)"], []
    dur = float(c.get("duracao", 0))
    if not 3 <= dur <= 15:
        erros.append(f"duração {dur} s fora de 3 a 15 s (Kling 3)")
    pers = d.get("personagens") or {}
    if not pers:
        erros.append("faltam os personagens (rótulo em maiúsculas → descrição com a posição no quadro)")
    for rot, desc in pers.items():
        if rot != rot.upper():
            erros.append(f"rótulo {rot!r} deve ser em maiúsculas (ex.: THE WOMAN) e usado igual em todas as batidas")
        if not POSICAO.search(desc):
            erros.append(f"{rot}: diga onde fica no quadro (LEFT, RIGHT, CENTER, foreground...)")
    for campo in ("quadro_inicial", "quadro_final", "camera"):
        if not str(d.get(campo, "")).strip():
            erros.append(f"falta \"{campo}\"")
    if d.get("camera") and not CAMERA_OK.search(d["camera"]):
        erros.append("câmera sem instrução concreta (static/locked-off, ou pan/tilt/dolly/push in com direção)")
    bat = d.get("batidas") or []
    if not bat:
        erros.append("faltam as batidas (ações com tempo)")
    t = 0.0
    for i, b in enumerate(bat):
        de, ate, acao = float(b.get("de", -1)), float(b.get("ate", -1)), str(b.get("acao", ""))
        if abs(de - t) > 1e-6:
            erros.append(f"batida {i + 1}: começa em {de} s, mas a anterior terminou em {t} s (sem buraco nem sobreposição)")
        if ate <= de:
            erros.append(f"batida {i + 1}: fim {ate} s não é depois do início {de} s")
        t = ate
        if len(acao.split()) < 8:
            erros.append(f"batida {i + 1}: ação curta demais para ser exata ({acao!r})")
        if pers and not any(r in acao for r in pers) and not re.search(r"\b(Both|Nobody|Everyone)\b", acao):
            erros.append(f"batida {i + 1}: nomeie quem age com o rótulo ({', '.join(pers)}) ou 'Both'")
        for f in frases(acao):
            if MEMBROS.search(f) and not LADO_EXPLICITO.search(f) and not re.search(r"\b(both hands|same hand|that hand|that same)\b", f, re.I):
                erros.append(f"batida {i + 1}: diga qual lado (right/left) em: {f!r}")
        movem = {r for r in pers for f in frases(acao) if r in f and MEMBROS.search(f) and not re.search(r"\b(keeps?|holds?|stays?|rest(s|ing)?)\b", f, re.I)}
        if len(movem) > 1:
            avisos.append(f"batida {i + 1}: {', '.join(sorted(movem))} mudam o braço ao mesmo tempo; no bordão do casal (07/12) o Kling "
                          "juntou as mãos e deformou os braços nessa passagem: prefira uma pessoa por vez ou planeje um corte")
    if bat and abs(t - dur) > 1e-6:
        erros.append(f"as batidas terminam em {t} s, mas o clipe tem {dur} s")
    tudo = " ".join([str(d.get("quadro_inicial", "")), str(d.get("quadro_final", ""))] + [str(b.get("acao", "")) for b in bat] + list(d.get("fixo", [])))
    for v in VAGAS:
        if re.search(r"(?<![a-z])" + re.escape(v.strip()) + r"(?![a-z])", tudo, re.I):
            erros.append(f"termo vago {v.strip()!r}: troque pela ação exata")
    if len(pers) > 1 and re.search(r"(^|[.;,]\s+|\b(and|then)\s+)(he|she|they)\b", " ".join(str(b.get("acao", "")) for b in bat), re.I):
        avisos.append("pronome solto numa batida com mais de um personagem: confira se não fica ambíguo")
    if len(pers) > 1 and not d.get("fixo"):
        avisos.append("com mais de uma pessoa, diga em \"fixo\" onde ficam os braços que não agem")
    if not c.get("fim") and not c.get("inverter"):
        avisos.append("sem imagem final: a pose do fim depende só do texto (use \"fim\" quando houver a imagem)")
    return erros, avisos


LIMITE = 2500  # caracteres do campo prompt na API oficial da Kling; acima disso o pedido pode ser recusado ou cortado


def conferir_montado(c: dict, plano: dict) -> tuple[list[str], list[str], str | None]:
    """Confere a direção e o prompt já montado (tamanho). Devolve (erros, avisos, prompt ou None)."""
    erros, avisos = conferir(c)
    if erros:
        return erros, avisos, None
    p = montar(c, plano)
    if len(p) > LIMITE:
        erros.append(f"prompt com {len(p)} caracteres (máximo {LIMITE}): tire repetições entre quadro inicial, batidas e fixo")
        return erros, avisos, None
    return erros, avisos, p


def montar(c: dict, plano: dict) -> str:
    """Prompt final em inglês: elenco, quadro inicial, batidas com tempo, quadro final, o que fica parado, câmera, estilo."""
    d = c["direcao"]
    pers = d["personagens"]
    dur = float(c["duracao"])
    n = len(pers)
    partes = []
    elenco = "; ".join(f"{r} is {desc}" for r, desc in pers.items())
    if d.get("pessoas"):  # cena com gente além dos rótulos (assembleia, plateia, discípulos): a contagem vem escrita
        partes.append(f"{d['pessoas'].rstrip('.')}. {elenco}. Use these names consistently.")
    elif n > 1:
        partes.append(f"Exactly {n} people in the shot. {elenco}. Use these names consistently.")
    else:
        partes.append(f"{elenco}.")
    partes.append(f"The image is the first frame: {d['quadro_inicial'].rstrip('.')}.")
    for b in d["batidas"]:
        fim = "the end of the clip" if abs(float(b["ate"]) - dur) < 1e-6 else f"{float(b['ate']):g} s"
        partes.append(f"From {float(b['de']):g} s to {fim}: {b['acao'].rstrip('.')}.")
    partes.append(f"Final pose, held still until the last frame: {d['quadro_final'].rstrip('.')}.")
    fixo = list(d.get("fixo", []))
    if d.get("pessoas"):
        fixo.append("nobody appears or disappears and nobody gains an extra arm or hand")
    elif n > 1:
        fixo.append("no other people, arms or hands appear")
    if fixo:
        partes.append("Throughout the clip: " + "; ".join(x.rstrip(".") for x in fixo) + ".")
    partes.append(d["camera"].rstrip(".") + ".")
    partes.append(c.get("estilo", plano.get("estilo", "")))  # "estilo" no clipe substitui o do episódio
    return " ".join(p for p in partes if p).strip()


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    cod, ids = args[0], set(args[1:])
    plano = json.loads((RAIZ / "roteiro" / f"{cod}-clipes.json").read_text(encoding="utf-8"))
    for c in plano["clipes"]:
        if ids and c["id"] not in ids:
            continue
        if not ids and "direcao" not in c:
            continue
        erros, avisos, p = conferir_montado(c, plano)
        print(f"== {c['id']} ({c['duracao']} s)")
        if p:
            print(p)
            print(f"   [{len(p)} caracteres]")
        for e in erros:
            print(f"   ERRO: {e}")
        for a in avisos:
            print(f"   aviso: {a}")


if __name__ == "__main__":
    main()
