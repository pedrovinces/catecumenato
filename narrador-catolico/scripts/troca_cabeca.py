"""Ep. 04 (Natal), 30/11: o autor achou a Patrícia magra demais, mas reprovou o rosto engordado pela IA ("o rosto antes estava bom"). A IA gera o corpo mais cheio no mesmo enquadramento e este script devolve a cabeça aprovada por cima.

Uso: python3 -I scripts/troca_cabeca.py <retrato aprovado.png> <corpo novo.png> <saída.png> [linha inicial da busca da gola, abaixo da boca; padrão 1000]

Transplanta a cabeça (rosto, cabelo, brincos, pescoço) do retrato aprovado para um corpo novo, no mesmo enquadramento."""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
import colorsys

cab_png, corpo_png, saida = sys.argv[1:4]
INI = int(sys.argv[4]) if len(sys.argv) > 4 else 1000
D = np.asarray(Image.open(cab_png).convert("RGB")).astype(float) / 255
B = np.asarray(Image.open(corpo_png).convert("RGB")).astype(float) / 255
H, W, _ = D.shape

def hsv(a):
    mx, mn = a.max(-1), a.min(-1)
    v = mx; s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) / 6
    return h, s, v

def vermelho(a):
    h, s, v = hsv(a)
    return ((h < 0.03) | (h > 0.95)) & (s > 0.55) & (v > 0.25)

def fundo(a):
    h, s, v = hsv(a)
    return (s < 0.29) & (v > 0.80)

def vermelho_largo(a):  # inclui o brilho alaranjado da borda do ombro
    h, s, v = hsv(a)
    return ((h < 0.055) | (h > 0.93)) & (s > 0.50) & (v > 0.30)

rD, rB, fD = vermelho(D), vermelho_largo(B), fundo(D)
rD = ndimage.binary_opening(rD, iterations=3)
rB = ndimage.binary_opening(rB, iterations=3)
# linha da camisa de D por coluna: primeiro vermelho abaixo da boca
ycut = np.full(W, H, int)
for x in range(W):
    ys = np.where(rD[INI:, x])[0]
    if len(ys): ycut[x] = INI + ys[0]
ycut = ndimage.median_filter(ycut, 15)
yy = np.arange(H)[:, None]
acima = yy < (ycut[None, :] - 8)   # 8 px acima da gola de D: a emenda cai na pele do pescoço
# silhueta limpa de cabelo + rosto + pescoço de D (sem o ruído da borda do cabelo com o fundo)
cab = ndimage.binary_closing(~fD & ~rD & acima, iterations=6)
cab = ndimage.binary_fill_holes(cab)
lab, n = ndimage.label(cab)
if n:
    tam = ndimage.sum(cab, lab, range(1, n + 1))
    cab = lab == (int(np.argmax(tam)) + 1)
# camisa do corpo novo = tudo abaixo da primeira linha vermelha de cada coluna (pega também o brilho da borda do ombro)
yB = np.full(W, H, int)
for x in range(W):
    ys = np.where(rB[INI - 100:, x])[0]
    if len(ys): yB[x] = INI - 100 + ys[0]
yB = ndimage.median_filter(yB, 9)
rBl = yy >= (yB[None, :] - 6)
# acima da gola: D, a não ser onde D é fundo e o corpo novo tem camisa (ombro mais largo)
m = acima & (cab | ~rBl)
m = m.astype(float)
m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(float) / 255
out = D * m[..., None] + B * (1 - m[..., None])
Image.fromarray((out * 255).clip(0, 255).astype(np.uint8)).save(saida)
print("ok", saida, "linha da camisa no centro:", ycut[W // 2])
