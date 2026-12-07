#!/usr/bin/env python3
"""Refaz o tempo de um clipe quadro a quadro, para um gesto cair exatamente numa palavra da narração.

Uso:
  python3 -I scripts/retemporizar.py <entrada.mp4> <saida.mp4> --mapa "0:36,32:62,47:82,77:120" [--total 260] [--fps 30]

--mapa: pares quadro_de_saida:quadro_de_entrada (a saída a --fps; a entrada no fps do arquivo); entre os pares o tempo
é linear, então o trecho entre dois pares corre na velocidade que a conta der (ex.: 15 quadros de saída para 20 de
entrada = 1,6x mais rápido). Usa sempre o quadro mais próximo da entrada; com --borrao, onde corre mais de 1,2x, mistura
os dois vizinhos (borrão de movimento), mas com cabeça mexendo isso duplica o rosto (bordão do Ep. 4): evitar. Depois do último par, segura o último quadro até --total
(o Plano.tsx desacelera clipe mais curto que o plano: o arquivo precisa cobrir o plano inteiro).

Primeiro uso: bordão do Ep. 4 (07/12), mão no peito até "aprendi" e o gesto de apontar acelerado para assentar antes
do congelamento em "E agora" (assets/video/ep05/s17c-casal-bordao-gesto.mp4).
"""
import subprocess
import sys

import cv2
import numpy as np


def main():
    a = sys.argv[1:]
    if len(a) < 2 or "--mapa" not in a:
        sys.exit(__doc__)
    entrada, saida = a[0], a[1]
    opc = lambda n, p: a[a.index(n) + 1] if n in a else p  # noqa: E731
    pares = sorted((int(s), float(e)) for s, e in (x.split(":") for x in opc("--mapa", "").split(",")))
    fps = float(opc("--fps", 30))
    cap = cv2.VideoCapture(entrada)
    quadros = []
    while True:
        ok, q = cap.read()
        if not ok:
            break
        quadros.append(q)
    if not quadros:
        sys.exit("não li nenhum quadro")
    total = int(opc("--total", pares[-1][0] + 1))
    h, w = quadros[0].shape[:2]
    ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", f"{fps:g}",
                           "-i", "-", "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", saida], stdin=subprocess.PIPE)
    so = [p[0] for p in pares]
    en = [p[1] for p in pares]
    for k in range(total):
        e = float(np.interp(k, so, en))
        i = next((j for j in range(len(so) - 1) if so[j] <= k < so[j + 1]), None)
        rapido = "--borrao" in a and i is not None and (en[i + 1] - en[i]) / max(so[i + 1] - so[i], 1) > 1.2
        e = min(max(e, 0), len(quadros) - 1)
        if rapido and e != int(e):
            b = int(e)
            t = e - b
            q = cv2.addWeighted(quadros[b], 1 - t, quadros[min(b + 1, len(quadros) - 1)], t, 0)
        else:
            q = quadros[int(round(e))]
        ff.stdin.write(q.tobytes())
    ff.stdin.close()
    if ff.wait():
        sys.exit("ffmpeg falhou")
    print(f"{saida}: {total} quadros a {fps:g} fps; pares {pares}")


if __name__ == "__main__":
    main()
