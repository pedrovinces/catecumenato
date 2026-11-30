#!/usr/bin/env python3
"""Estampa a logo do Catecumenato (img/logo-catecumenato.jpg, na raiz do repositório) na camisa vermelha de quem veste.

Uso: python3 -I scripts/estampa_logo.py <pasta de entrada> <pasta de saída> <config.json>

Pedido do autor (30/11): a logo da pastoral na blusa da Patrícia e do Leonardo, como na camisa de verdade (a foto
mostra a estampa grande, no lado esquerdo de quem veste, começando na altura do peito). A IA desenha logo com letra
errada, então a estampa é colada aqui, com a logo real:
- o fundo vermelho da logo vira transparente (a camisa é do mesmo vermelho);
- a logo entra com 42% da largura do tronco, CENTRADA na camisa (autor, 30/11: "a logo não está no meio"; o centro
  vem do vermelho do tecido na faixa do peito) e com o topo no peito;
- só aparece onde o pixel é vermelho de camisa (matiz vermelho, saturado): mão, braço, cabelo e mesa ficam por cima;
- leva as dobras e a sombra do tecido (a luminância da camisa modula a cor da logo).
config.json: {"<imagem sem .png>": [[x0, x1, topo, fundo, (centro opcional)], ...]}, em % da imagem: x0 e x1 limitam o tronco na
horizontal, topo é a linha do peito, fundo é onde a camisa acaba (mesa, saia, corte do quadro).
"""
import json
import pathlib
import sys

import numpy as np
from PIL import Image, ImageFilter

RAIZ = pathlib.Path(__file__).resolve().parent.parent
LOGO = RAIZ.parent / "img" / "logo-catecumenato.jpg"


def logo_transparente() -> Image.Image:
    a = np.asarray(Image.open(LOGO).convert("RGB")).astype(float)
    cantos = np.concatenate([a[:40, :40].reshape(-1, 3), a[:40, -40:].reshape(-1, 3), a[-40:, :40].reshape(-1, 3), a[-40:, -40:].reshape(-1, 3)])
    fundo = np.median(cantos, axis=0)
    alfa = np.clip((np.sqrt(((a - fundo) ** 2).sum(-1)) - 18) / 50, 0, 1)
    im = Image.fromarray(np.dstack([a, alfa * 255]).astype(np.uint8), "RGBA")
    return im.crop(im.getbbox())


def mascara_camisa(rgb: np.ndarray) -> np.ndarray:
    hsv = np.asarray(Image.fromarray(rgb.astype(np.uint8)).convert("HSV")).astype(float) / 255
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    m = (((h < 0.04) | (h > 0.95)) & (s > 0.62) & (v > 0.22) & (v < 0.92)).astype(float)  # tecido: vermelho saturado; pele e lábios ficam de fora
    return np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(float) / 255


def estampar(img: Image.Image, figuras, logo: Image.Image) -> Image.Image:
    base = np.asarray(img.convert("RGB")).astype(float)
    H, W, _ = base.shape
    saida = base.copy()
    lum_total = base @ np.array([0.299, 0.587, 0.114])
    for fig in figuras:
        x0, x1, topo, fundo = fig[:4]
        cx_fixo = fig[4] if len(fig) > 4 else None  # % da imagem: centro do corpo (pessoa cortada ou atrás de alguém)
        larg_tronco = (x1 - x0) / 100 * W
        lw = max(8, int(0.42 * larg_tronco))
        lh = int(lw * logo.height / logo.width)
        # centro da camisa: centróide das colunas vermelhas de tecido na faixa do peito (o autor pediu a logo no meio)
        bx0, bx1 = int(x0 / 100 * W), int(x1 / 100 * W)
        by0 = int(topo / 100 * H); by1 = min(H, by0 + max(4, int((fundo - topo) / 100 * H * 0.45)))
        faixa = mascara_camisa(base[by0:by1, bx0:bx1])
        col = faixa.sum(0)
        cx = (bx0 + (col * np.arange(len(col))).sum() / col.sum()) if col.sum() > 30 else (bx0 + bx1) / 2
        if cx_fixo is not None:
            cx = cx_fixo / 100 * W
        left, top = int(cx - lw / 2), int(topo / 100 * H)
        l = logo.resize((lw, lh), Image.LANCZOS).filter(ImageFilter.GaussianBlur(max(0.3, lw / 900)))
        la = np.asarray(l).astype(float)
        # recorte da logo que cai dentro da imagem e acima do fim da camisa
        ya, yb = max(0, top), min(H, top + lh, int(fundo / 100 * H))
        xa, xb = max(0, left), min(W, left + lw)
        if ya >= yb or xa >= xb:
            continue
        reg = base[ya:yb, xa:xb]
        lreg = la[ya - top:yb - top, xa - left:xb - left]
        m = mascara_camisa(reg)
        lum = lum_total[ya:yb, xa:xb]
        ref = np.median(lum[m > 0.5]) if (m > 0.5).sum() > 20 else lum.mean()
        fator = np.clip(lum / max(ref, 1), 0.55, 1.25)[..., None]
        cor = np.clip(lreg[..., :3] * fator, 0, 255)
        a = (lreg[..., 3:] / 255) * m[..., None] * 0.96
        saida[ya:yb, xa:xb] = reg * (1 - a) + cor * a
    return Image.fromarray(saida.astype(np.uint8))


def main():
    entrada, saida, cfg = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), json.loads(pathlib.Path(sys.argv[3]).read_text(encoding="utf-8"))
    saida.mkdir(parents=True, exist_ok=True)
    logo = logo_transparente()
    for nome, figuras in cfg.items():
        if nome.startswith("_"):
            continue
        estampar(Image.open(entrada / f"{nome}.png"), figuras, logo).save(saida / f"{nome}.png")
        print(f"  {nome}: {len(figuras)} camisa(s)")


if __name__ == "__main__":
    main()
