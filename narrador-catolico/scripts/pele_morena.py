"""Ep. 04 (Natal), 30/11: pedido do autor, "o Leonardo é um pouco mais moreno". A IA mudava o rosto junto com a pele; aqui o retrato aprovado fica igual e só a pele escurece.

Deixa a pele de um personagem mais morena sem mexer em mais nada (rosto, olhos, cabelo, roupa e fundo intactos).

Uso: python3 -I pele.py <entrada.png> <saida.png> <intensidade 0..1> [mascara.png]
"""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ent, sai, k = sys.argv[1], sys.argv[2], float(sys.argv[3])
a = np.asarray(Image.open(ent).convert("RGB")).astype(float) / 255
mx, mn = a.max(-1), a.min(-1)
v = mx; s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
d = np.maximum(mx - mn, 1e-6)
h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
# pele: laranja-rosada, saturação média; fora: camisa vermelha (s alta, h~0), fundo creme (s baixa), cabelo escuro (v baixo)
pele = (h > 0.015) & (h < 0.11) & (s > 0.28) & (s < 0.72) & (v > 0.30)
semente = ndimage.binary_opening(pele, iterations=5)
# pele = tudo o que não é fundo, camisa, jeans, cabelo ou relógio; mantém só as regiões que contêm pele clara de verdade
fundo = (s < 0.25) & (v > 0.70)
camisa = ((h < 0.04) | (h > 0.93)) & (s > 0.50)
azul = (h > 0.45) & (h < 0.75) & (s > 0.15)
cand = ~fundo & ~camisa & ~azul & (v > 0.22)
cand = ndimage.binary_opening(cand, iterations=4)
lab, n = ndimage.label(cand)
ids = np.unique(lab[semente & (lab > 0)])
tam = ndimage.sum(cand, lab, ids) if len(ids) else []
cand = np.isin(lab, [i for i, t in zip(ids, tam) if t > 6000])
cand = ndimage.binary_fill_holes(ndimage.binary_closing(cand, iterations=3))
claro_neutro = (s < 0.22) & (v > 0.72)                      # branco dos olhos e dentes
escuro = np.clip((v - 0.25) / 0.22, 0, 1)                   # cabelo, sobrancelha e pupila quase não mudam
m = (cand & ~claro_neutro) * escuro
m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5))).astype(float) / 255
pele = cand
if len(sys.argv) > 4:
    Image.fromarray((m * 255).astype(np.uint8)).save(sys.argv[4])
# tom moreno: escurece e aquece (mais vermelho-dourado, menos azul), preservando sombras e brilhos relativos
alvo = a * np.array([1 - 0.16 * k, 1 - 0.26 * k, 1 - 0.36 * k])
out = a * (1 - m[..., None]) + alvo * m[..., None]
Image.fromarray((out * 255).clip(0, 255).astype(np.uint8)).save(sai)
print("pele:", round(pele.mean() * 100, 1), "% da imagem")
