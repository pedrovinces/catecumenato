#!/usr/bin/env python3
"""Deixa um personagem um pouco mais encorpado alargando o corpo na horizontal, do pescoço para baixo; a cabeça fica intacta.

Ep. 04 (Natal), 30/11: o autor pediu o Leonardo "um pouco mais forte, mas não muito" e achou forte demais o que a IA
gerou ("quero menos"). Aqui a medida é exata: o corpo do retrato aprovado ganha uma porcentagem fixa de largura
(ombros, tronco, braços), com transição suave no pescoço. Serve para retratos de fundo liso (o fundo esticado não aparece).

Uso: python3 -I scripts/alargar_corpo.py <entrada.png> <saida.png> <porcentagem, ex. 6> <linha do queixo em px> [centro x]
"""
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

ent, sai, pct, y_queixo = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
a = np.asarray(Image.open(ent).convert("RGB")).astype(float)
H, W, _ = a.shape
if len(sys.argv) > 5:
    cx = float(sys.argv[5])
else:  # centro da camisa vermelha na altura do peito
    q = a[int(H * 0.6)] / 255
    verm = (q[:, 0] > 0.45) & (q[:, 0] > 2.2 * q[:, 1]) & (q[:, 0] > 2.2 * q[:, 2])
    xs = np.where(verm)[0]
    cx = (xs.min() + xs.max()) / 2
y = np.arange(H, dtype=float)
t = np.clip((y - (y_queixo + 40)) / 260, 0, 1)
t = t * t * (3 - 2 * t)                    # rampa suave do pescoço até os ombros
s = 1 + pct / 100 * t                       # fator de largura por linha
yy, xx = np.mgrid[0:H, 0:W].astype(float)
xs = cx + (xx - cx) / s[:, None]
out = np.stack([ndimage.map_coordinates(a[..., c], [yy, xs], order=3, mode="nearest") for c in range(3)], -1)
Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(sai)
print(f"centro x={cx:.0f}; +{pct}% de largura abaixo de y={y_queixo + 300}")
