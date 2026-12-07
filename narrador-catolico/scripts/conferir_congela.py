#!/usr/bin/env python3
"""Confere o congelamento final: a imagem tem de parar com o gesto do bordão já assentado e antes de "você".

Uso: python3 -I scripts/conferir_congela.py <cod> [<cod> ...]   (depois de `npx tsx scripts/linha-do-tempo.ts <cod>`)

Regra do autor (29/11): o congelamento entra em "E agora", para que ao ouvir "você" a imagem já esteja parada; e
nunca no meio do gesto (no ep. 3 parte 2 congelou com a mão do Lucas borrada, antes de ele apontar). Para cada
episódio: o quadro do congelamento, a que instante do clipe ele corresponde, quanto a imagem se move ali e a
sugestão de ajuste: "deslocamento" do gatilho congela (quadros depois de "E") e "trecho" do último plano (segundos
pulados do clipe), para o congelamento cair MARGEM quadros antes de "você" com o gesto parado.

Exceção do Ep. 4 (autor, 07/12: "eles só devem apontar ... falando você também, e no também congelar a imagem"):
quando o gatilho congela do roteiro está em "também" (com "ancora": "fim"), o limite passa a ser o fim de "também"
(os dois apontam em "você também" e o gesto tem de estar assentado ali).
"""
import json
import pathlib
import subprocess
import sys

import numpy as np

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FPS = 30
MARGEM = 6          # quadros entre o congelamento e "você"
PARADO = 3.0        # movimento médio (0-255, cinza 135x240) abaixo do qual o gesto conta como parado; o borrão
                    # aparece acima de ~5 (a mão do Lucas no meio do gesto deu 21; sorriso mudando, 2 a 3)
FOLGA = 0.1         # segundos depois de o gesto assentar


def achar(legendas, frase):
    """Quadros de início das palavras da última ocorrência da frase nas legendas."""
    alvo = frase.upper().split()
    achado = None
    for g in legendas:
        ws = [w["texto"].upper().strip(".,!?…") for w in g["palavras"]]
        for i in range(len(ws) - len(alvo) + 1):
            if ws[i:i + len(alvo)] == alvo:
                achado = [w["inicio"] for w in g["palavras"][i:i + len(alvo)]]
    return achado


def movimento(arq):
    fps = eval(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate",
                               "-of", "csv=p=0", str(arq)], capture_output=True, text=True, check=True).stdout.strip())
    b = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-vf", "scale=135:240", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                       capture_output=True, check=True).stdout
    v = np.frombuffer(b, np.uint8).reshape(-1, 240, 135).astype(float)
    mov = np.array([0.0] + [np.abs(v[i] - v[i - 1]).mean() for i in range(1, len(v))])
    return float(fps), mov, len(v) / float(fps)


def conferir(cod):
    L = json.loads((RAIZ / "out" / f"{cod}-linha-do-tempo.json").read_text(encoding="utf-8"))
    fecho = [c for c in L["cenas"] if c["id"] == "fecho"][0]
    F = fecho["inicio"] + fecho["congelas"][-1]["inicio"]
    e, agora, voce, tambem = achar(L["legendas"], "E agora você também")
    roteiros = [a for a in (RAIZ / "roteiro").glob(f"{cod}-*.json") if "slug" in json.loads(a.read_text(encoding="utf-8"))]
    gat = [g for c in json.loads(roteiros[0].read_text(encoding="utf-8"))["cenas"] if c["id"] == "fecho"
           for g in c.get("gatilhos", []) if g["evento"] == "congela"][-1]
    em_tambem = gat["palavra"].strip().lower() == "também"
    fim_tambem = [w for g in L["legendas"] for w in g["palavras"]
                  if w["texto"].upper().strip(".,!?…") == "TAMBÉM" and w["inicio"] == tambem][-1]["fim"]
    base = fim_tambem if gat.get("ancora") == "fim" else tambem
    limite, alvo, nome = (base + 1, base, "'também'") if em_tambem else (voce - 2, voce - MARGEM, "'você'")
    planos = json.loads((RAIZ / "roteiro" / f"{cod}-planos.json").read_text(encoding="utf-8"))
    planos = planos["planos"] if isinstance(planos, dict) else planos
    p = planos[-1]
    inicio = achar(L["legendas"], p["palavra"])[0] + p.get("deslocamento", 0)
    trecho = p.get("trecho", 0)
    arq = RAIZ / "assets" / "cor" / cod / f"{p['id']}.mp4"
    if not arq.exists():
        arq = RAIZ / "assets" / "video" / cod / f"{p['id']}.mp4"
    fps_c, mov, dur = movimento(arq)
    disponivel = int(dur * FPS - round(trecho * FPS)) - 1
    quadros = L["duracao"] - inicio
    taxa = 1 if disponivel >= quadros else (disponivel / quadros if disponivel / quadros >= 0.68 else 1)
    t_de = lambda q: trecho + (q - inicio) / FPS * taxa
    mov_em = lambda t: float(mov[max(0, min(int(round(t * fps_c)), len(mov) - 1))])
    # gesto assentado: depois do último pico (> 5), primeiro instante com 4 quadros seguidos abaixo de PARADO
    picos = [i for i in range(len(mov)) if mov[i] > 5]
    ini_busca = picos[-1] if picos else 0
    assenta = next((i for i in range(ini_busca, len(mov) - 4) if all(mov[i:i + 4] < PARADO)), len(mov) - 1) / fps_c
    ok = mov_em(t_de(F)) < PARADO and F <= limite
    print(f"{cod} ({p['id']}): congela no quadro {F} ('E' {e}, 'você' {voce}, 'também' {tambem}; limite {nome}) → clipe "
          f"{t_de(F):.2f} s, movimento {mov_em(t_de(F)):.1f} → {'OK' if ok else 'AJUSTAR'}")
    novo_trecho = round(assenta + FOLGA - (alvo - inicio) / FPS, 2)
    print(f"   gesto parado a partir de {assenta:.2f} s do clipe; sugestão: congela no quadro {alvo} "
          f"(deslocamento {alvo - (base if em_tambem else e)} sobre '{gat['palavra']}'), trecho do plano {novo_trecho} s "
          f"(hoje {trecho} s)")
    return ok


if __name__ == "__main__":
    resultados = [conferir(c) for c in sys.argv[1:]]
    sys.exit(0 if all(resultados) else 1)
