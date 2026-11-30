#!/usr/bin/env python3
"""Devolve a uma cena refeita pela IA o rosto da versão anterior da MESMA cena (mesmo enquadramento).

Ep. 04 (Natal), 30/11: ao refazer as cenas com a Patrícia mais cheinha, a IA às vezes arredonda o rosto dela ou
muda o do Leonardo; o autor quer o rosto de antes ("o rosto antes estava bom"). Como a cena refeita mantém o
enquadramento, o rosto antigo é colado dentro de uma elipse de borda suave, depois de um alinhamento fino.
Opcional: escurecer a pele colada (Leonardo mais moreno), na mesma medida de scripts/pele_morena.py.

Uso: python3 -I scripts/rosto_original.py <cena antiga.png> <cena nova.png> <saída.png> <cx> <cy> <rx> <ry> [pele 0..1]
     (cx, cy, rx, ry: centro e semieixos da elipse em px, cobrindo o rosto da cena NOVA)
"""
import sys
import numpy as np
from PIL import Image, ImageFilter

ant, nova, sai = sys.argv[1:4]
cx, cy, rx, ry = map(float, sys.argv[4:8])
k = float(sys.argv[8]) if len(sys.argv) > 8 else 0.0
A = np.asarray(Image.open(ant).convert("RGB")).astype(float)
B = np.asarray(Image.open(nova).convert("RGB")).astype(float)
H, W, _ = B.shape
# alinhamento fino (deslocamento inteiro) numa janela em volta da elipse
y0, y1 = int(max(cy - ry * 1.3, 0)), int(min(cy + ry * 1.3, H))
x0, x1 = int(max(cx - rx * 1.3, 0)), int(min(cx + rx * 1.3, W))
ref = B[y0:y1, x0:x1].mean(-1)
melhor = (1e9, 0, 0)
for dy in range(-24, 25, 2):
    for dx in range(-24, 25, 2):
        if y0 + dy < 0 or x0 + dx < 0 or y1 + dy > H or x1 + dx > W:
            continue
        e = np.abs(A[y0 + dy:y1 + dy, x0 + dx:x1 + dx].mean(-1) - ref).mean()
        if e < melhor[0]:
            melhor = (e, dy, dx)
_, dy, dx = melhor
A2 = np.roll(np.roll(A, -dy, 0), -dx, 1)
yy, xx = np.mgrid[0:H, 0:W]
d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2
m = np.clip((1.0 - d) / 0.25, 0, 1)                     # borda suave nos últimos ~12% do raio
m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(float) / 255
if k > 0:
    a = A2 / 255
    mx, mn = a.max(-1), a.min(-1)
    s = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    dd = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, ((g - b) / dd) % 6, np.where(mx == g, (b - r) / dd + 2, (r - g) / dd + 4)) / 6
    pele = (h > 0.0) & (h < 0.12) & (s > 0.2) & ~((s < 0.22) & (mx > 0.72))
    w = pele * np.clip((mx - 0.25) / 0.22, 0, 1)
    w = np.asarray(Image.fromarray((w * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2))).astype(float) / 255
    alvo = A2 * np.array([1 - 0.16 * k, 1 - 0.26 * k, 1 - 0.36 * k])
    A2 = A2 * (1 - w[..., None]) + alvo * w[..., None]
out = A2 * m[..., None] + B * (1 - m[..., None])
Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(sai)
print(f"deslocamento da cena antiga: dy={dy} dx={dx} (erro {melhor[0]:.1f})")
