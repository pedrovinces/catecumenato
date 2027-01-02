#!/usr/bin/env python3
"""Uso: python3 -I scripts/cruzinha_peito.py   (Ep. 07, parte 1: cruzinha no peito)

02/01: o autor recusou a versão antiga (a imagem g28 deslocada por script: "a camisa toda distorcida, o polegar não é visto").
Agora a base é o clipe do Kling v31b-polegar-peito (imagem g28b, polegar inteiro sobre a camisa, camisa parada). Nas duas
tentativas o Kling fez bem o risco para baixo e dobrou o polegar no risco de lado (quadros 36 a 49). Então:
  - quadros 0 a 35 do clipe: o risco para baixo, com o polegar à vista (acelerado para caber em 1 s);
  - o mesmo trecho ao contrário até a altura do braço da cruz;
  - o polegar fica parado ali enquanto o Remotion desenha o traço horizontal nascendo na ponta dele (como na testa e na boca).
Saída: assets/video/ep09/v31-polegar-peito.mp4 (24 fps) e roteiro/ep09-cruzinha-peito.json (px do quadro 1080 x 1920)."""
import json
import pathlib
import subprocess
import sys

import cv2
import numpy as np

RAIZ = pathlib.Path(__file__).resolve().parent.parent
BRUTO = RAIZ / "assets/video/ep09/v31b-polegar-peito.mp4"
SAIDA = RAIZ / "assets/video/ep09/v31-polegar-peito.mp4"
MAPA = [(0, 0), (3, 0), (27, 35), (37, 17), (48, 17)]  # quadro de saída: quadro do clipe (24 fps)
TOTAL = 72


def ponta_do_polegar(f):
    """Ponto mais alto da mão (a ponta do polegar esticado)."""
    H = f.shape[0]
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    pele = ((hsv[..., 0] < 22) & (hsv[..., 1] > 90)).astype(np.uint8)
    pele[: int(0.40 * H)] = 0
    n, rot, st, _ = cv2.connectedComponentsWithStats(pele)
    i = 1 + int(np.argmax(st[1:, 4]))
    ys, xs = np.nonzero(rot == i)
    top = ys.min()
    return float(xs[ys < top + 12].mean()), float(top)


cap = cv2.VideoCapture(str(BRUTO))
quadros = []
while True:
    ok, f = cap.read()
    if not ok:
        break
    quadros.append(f)
if len(quadros) < 50:
    sys.exit("clipe curto demais")
pontas = [ponta_do_polegar(f) for f in quadros]


def entrada(q):
    for (a, x0), (b, x1) in zip(MAPA, MAPA[1:]):
        if a <= q <= b:
            return round(x0 + (x1 - x0) * (q - a) / (b - a))
    return MAPA[-1][1]


H, W = quadros[0].shape[:2]
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                      "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(SAIDA)], stdin=subprocess.PIPE)
trilha = []
for q in range(TOTAL):
    i = entrada(q)
    p.stdin.write(quadros[i].tobytes())
    trilha.append([round(pontas[i][0], 1), round(pontas[i][1], 1)])
p.stdin.close()
p.wait()
# a cruz: vertical da ponta no alto (saída 3) até a ponta embaixo (saída 27); horizontal a 30% da altura, nascendo na ponta
x0, y0 = trilha[3]
_, y1 = trilha[27]
hy = y0 + (y1 - y0) * 0.30
xm = trilha[40][0]
larg = (y1 - y0) * 0.66
trilha[38] = [round(xm - larg / 2, 1), round(hy, 1)]
trilha[47] = [round(xm + larg / 2, 1), round(hy, 1)]
json.dump({"fps": 24, "vertical": [3, 27], "horizontal": [38, 47], "ponta": trilha}, open(RAIZ / "roteiro/ep09-cruzinha-peito.json", "w"))
print("ok:", SAIDA.relative_to(RAIZ), "cruz", (x0, y0, y1, hy, larg))
