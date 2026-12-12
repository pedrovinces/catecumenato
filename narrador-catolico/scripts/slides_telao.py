#!/usr/bin/env python3
"""Monta os slides da formação do Catecumenato DENTRO do telão do teatro (Ep. 04, Natal).

Uso: python3 -I scripts/slides_telao.py <pasta com as imagens estampadas> <pasta de saída>

Pedido do autor (30/11): o slide fica no fundo, no telão, e não por cima do braço do Leandro; rodapé com a logo
do Catecumenato e o selo da Paróquia São Judas Tadeu (com o machado). O visual imita os slides reais das formações
(fotos do autor): fundo azul-claro, seta vermelha antes do título, texto escuro. O slide é desenhado em HTML no
tamanho exato do telão (medido na imagem), fotografado pelo Chromium e colado no retângulo, com o brilho do projetor
(centro mais claro) e um leve desfoque, para parecer projetado. Logos: img/logo-catecumenato.jpg (raiz do repositório)
e o selo recortado dela. No vídeo, o Remotion faz o mesmo sobre o clipe (o telão fica parado; ninguém passa na frente).
"""
import base64
import io
import json
import os
import pathlib
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageFilter

RAIZ = pathlib.Path(__file__).resolve().parent.parent
LOGO = RAIZ.parent / "img" / "logo-catecumenato.jpg"

# telão medido em cada imagem: (x0, y0, x1, y1) em pixels de 1536 x 2720 (remedido em 30/11, cenas com o casal ajustado)
TELAO = {"t1-teatro-aberto": (418, 630, 1105, 1122), "t2-teatro-telao": (166, 440, 1348, 1149), "t3-priscila-chora": (165, 437, 1348, 1147)}

SLIDES = {
    "slide-abertura": ("t1-teatro-aberto",
        '<div class="tag">Formação de Advento</div>'
        '<div class="grande">Por que o Verbo<br>se fez carne?</div>'
        '<div class="ref">Jo 1,14</div>'),
    "slide-motivos": ("t2-teatro-telao",
        '<div class="tag">Por que o Verbo se fez carne?</div>'
        '<ol><li>Para nos <b>salvar</b>, reconciliando-nos com Deus</li>'
        '<li>Para conhecermos o <b>amor</b> de Deus</li>'
        '<li>Para ser nosso <b>modelo</b> de santidade</li>'
        '<li>Para nos tornar <b>participantes</b> da natureza divina</li></ol>'
        '<div class="ref">Catecismo da Igreja Católica, 457 a 460</div>'),
    "slide-credo": ("t2-teatro-telao",
        '<div class="tag">O Credo</div>'
        '<div class="grande">Gerado, não criado,<br><b>consubstancial ao Pai</b></div>'
        '<div class="ref">Concílio de Niceia, 325 · Catecismo 465</div>'),
    "slide-verbo": ("t3-priscila-chora",
        '<div class="tag">João 1,14</div>'
        '<div class="grande">E o Verbo se fez carne<br><b>e habitou entre nós</b></div>'
        '<div class="ref">Catecismo da Igreja Católica, 423</div>'),
    "slide-credo2": ("t1-teatro-aberto",
        '<div class="tag">O Credo</div>'
        '<div class="grande">Gerado, não criado,<br><b>consubstancial ao Pai</b></div>'
        '<div class="ref">Concílio de Niceia, 325 · Catecismo 465</div>'),
}


def data_uri(im: Image.Image, fmt="PNG") -> str:
    buf = io.BytesIO(); im.save(buf, fmt)
    return f"data:image/{fmt.lower()};base64," + base64.b64encode(buf.getvalue()).decode()


def html_slide(corpo: str, w: int, h: int, logo_uri: str, selo_uri: str) -> str:
    u = h / 100  # unidade proporcional à altura do telão
    return f"""<meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@500;700;800&display=swap">
<style>
html, body {{ margin: 0; width: {w}px; height: {h}px; overflow: hidden; }}
body {{ font-family: Montserrat, sans-serif; color: #1E2A3A; background: linear-gradient(160deg, #EAF3FC 0%, #CFE2F5 100%);
  display: flex; flex-direction: column; padding: {6*u}px {7*u}px 0; box-sizing: border-box; }}
.tag {{ display: flex; align-items: center; gap: {2*u}px; font-weight: 800; font-size: {6.2*u}px; }}
.tag::before {{ content: ""; width: {9*u}px; height: {5.2*u}px; background: #C8302E; clip-path: polygon(0 0, 78% 0, 100% 50%, 78% 100%, 0 100%); }}
.grande {{ margin-top: {9*u}px; font-weight: 800; font-size: {11*u}px; line-height: 1.12; text-align: center; }}
.grande b {{ color: #B3262A; }}
ol {{ margin: {5*u}px 0 0; padding-left: {7*u}px; font-weight: 500; font-size: {6.4*u}px; line-height: 1.45; }}
ol b {{ color: #B3262A; font-weight: 800; }}
.ref {{ margin-top: auto; margin-bottom: {3*u}px; text-align: center; font-weight: 700; font-size: {4.6*u}px; color: #46556A; }}
.rodape {{ display: flex; align-items: center; gap: {2.4*u}px; border-top: 2px solid #C8302E; padding: {2*u}px 0 {2.4*u}px; font-size: {3.8*u}px; font-weight: 700; color: #46556A; }}
.rodape .selo {{ width: {10*u}px; height: {10*u}px; border-radius: 50%; }}
.rodape .logo {{ height: {12*u}px; border-radius: {0.8*u}px; margin-left: auto; }}
</style>
{corpo}
<div class="rodape"><img class="selo" src="{selo_uri}"><span>Paróquia São Judas Tadeu<br>Catecumenato · Iniciação Cristã de Adultos</span><img class="logo" src="{logo_uri}"></div>
"""


def projetar(cena: Image.Image, slide: Image.Image, rect) -> Image.Image:
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    s = np.asarray(slide.convert("RGB").resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.7))).astype(float)
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    brilho = (1.04 - 0.10 * np.clip(r, 0, 1.4))[..., None]  # centro do projetor mais claro
    base = np.asarray(cena.convert("RGB")).astype(float)
    reg = base[y0:y1, x0:x1]
    # borda suave de 3 px para não ficar recortado
    m = np.ones((h, w))
    for k in range(3):
        a = (k + 1) / 4
        m[k, :] = np.minimum(m[k, :], a); m[-1 - k, :] = np.minimum(m[-1 - k, :], a)
        m[:, k] = np.minimum(m[:, k], a); m[:, -1 - k] = np.minimum(m[:, -1 - k], a)
    out = base.copy()
    out[y0:y1, x0:x1] = reg * (1 - m[..., None]) + np.clip(s * brilho, 0, 255) * m[..., None]
    return Image.fromarray(out.astype(np.uint8))


def main():
    entrada, saida = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    saida.mkdir(parents=True, exist_ok=True)
    logo = Image.open(LOGO).convert("RGB")
    selo = logo.crop((200, 880, 290, 970)).resize((240, 240), Image.LANCZOS)
    logo_uri = data_uri(logo.resize((logo.width // 4, logo.height // 4)), "JPEG")
    selo_uri = data_uri(selo)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="slides-"))
    trabalhos = []
    for nome, (cena, corpo) in SLIDES.items():
        x0, y0, x1, y1 = TELAO[cena]
        # desenha em 2x para ficar nítido e reduz na colagem
        w, h = (x1 - x0) * 2, (y1 - y0) * 2
        (tmp / f"{nome}.html").write_text(html_slide(corpo, w, h, logo_uri, selo_uri), encoding="utf-8")
        trabalhos.append({"html": str(tmp / f"{nome}.html"), "png": str(tmp / f"{nome}.png"), "w": w, "h": h})
    js = tmp / "fotografar.js"
    js.write_text("""const { chromium } = require('playwright');
(async () => { const t = JSON.parse(process.argv[2]); const b = await chromium.launch();
  for (const j of t) { const p = await b.newPage({ viewport: { width: j.w, height: j.h } });
    await p.goto('file://' + j.html, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: j.png }); await p.close(); }
  await b.close(); })();""", encoding="utf-8")
    # o fotografar.js mora em /tmp: o Node procura o playwright a partir de lá, então apontamos o node_modules do projeto
    caminhos = [str(RAIZ / "node_modules"), os.environ.get("NODE_PATH", "")]
    subprocess.run(["node", str(js), json.dumps(trabalhos)], check=True, cwd=RAIZ,
                   env={**os.environ, "NODE_PATH": os.pathsep.join(c for c in caminhos if c)})
    for nome, (cena, _) in SLIDES.items():
        slide = Image.open(tmp / f"{nome}.png")
        slide.save(saida / f"{nome}.png")
        projetar(Image.open(entrada / f"{cena}.png"), slide, TELAO[cena]).save(saida / f"{cena}-{nome.split('-')[1]}.png")
        print(f"  {cena}-{nome.split('-')[1]}.png")


if __name__ == "__main__":
    main()
