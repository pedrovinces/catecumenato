#!/usr/bin/env python3
"""Uso: python3 -I scripts/cruzinha_peito.py   (Ep. 07, parte 1: cruzinha no peito)

O Kling abre os dedos ou a camisa neste gesto (3 tentativas, 28/12). Aqui o punho da imagem g28 anda em cruz por deslocamento
suave da própria imagem: primeiro de cima para baixo, depois de um lado ao outro. Sem custo. O caminho do polegar (px do quadro
1080 x 1912, por quadro a 24 fps) fica em roteiro/ep09-cruzinha-peito.json, para o Remotion desenhar a cruz atrás do dedo."""
import json
import pathlib
import subprocess

import cv2
import numpy as np

RAIZ = pathlib.Path(__file__).resolve().parent.parent
im = cv2.resize(cv2.imread(str(RAIZ / "assets/img/ep09/g28-polegar-peito.png")), (1080, 1912), interpolation=cv2.INTER_AREA)
H, W = im.shape[:2]
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV)
pele = ((hsv[..., 0] < 22) & (hsv[..., 1] > 90)).astype(np.uint8)
pele[: int(.42 * H)] = 0
pele = cv2.morphologyEx(pele, cv2.MORPH_CLOSE, np.ones((25, 25), np.uint8))
n, rot, st, _ = cv2.connectedComponentsWithStats(pele)
pele = (rot == 1 + int(np.argmax(st[1:, 4]))).astype(np.uint8)
peso = cv2.GaussianBlur(cv2.dilate(pele, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (71, 71))).astype(np.float32), (0, 0), 26)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
peso *= np.clip(xx / 330, 0, 1) ** 1.0  # o antebraço fica preso na borda esquerda
ys, xs = np.nonzero(pele)
ponta = (int(xs.max()), int(ys[xs > xs.max() - 25].mean()))
# 29/12: gesto mais curto (2 s, era 3,3 s), para caber em "e no peito." com a narração acelerada
chaves = [(0, 0, -48), (3, 0, -48), (15, 0, 48), (18, 0, 48), (23, -46, -8), (25, -46, -8), (37, 50, -8), (48, 50, -8)]  # quadro, dx, dy


def pos(q):
    for (a, x0, y0), (b, x1, y1) in zip(chaves, chaves[1:]):
        if a <= q <= b:
            t = (q - a) / (b - a); t = t * t * (3 - 2 * t)
            return x0 + (x1 - x0) * t, y0 + (y1 - y0) * t


saida = RAIZ / "assets/video/ep09/v31-polegar-peito.mp4"
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "24", "-i", "-", "-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", str(saida)], stdin=subprocess.PIPE)
cam = []
for q in range(chaves[-1][0]):
    dx, dy = pos(q)
    p.stdin.write(cv2.remap(im, xx - peso * dx, yy - peso * dy, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).tobytes())
    cam.append([round(ponta[0] + dx, 1), round(ponta[1] + dy, 1)])
p.stdin.close(); p.wait()
(RAIZ / "roteiro/ep09-cruzinha-peito.json").write_text(json.dumps({"fps": 24, "vertical": [chaves[1][0], chaves[2][0]], "horizontal": [chaves[5][0], chaves[6][0]], "ponta": cam}))
print("ok", ponta, st[1:, 4].max())
