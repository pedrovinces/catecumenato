#!/usr/bin/env python3
"""Slides do catecumenato no telão do teatro, Credo · Ep. 01 (planos 6 e 10 do storyboard).

Uso: python3 -I scripts/slides_credo01.py

Mesmo visual dos slides do Ep. 04 (scripts/slides_telao.py: fundo azul-claro, seta vermelha, rodapé da Paróquia São
Judas Tadeu com a logo do Catecumenato). A câmera dos dois clipes fica parada (telão medido com slide_no_clipe.medir em
todos os segundos: variação de até 7 px no plano 6 e nenhuma no 10), então o retângulo é fixo. O slide entra só onde o
clipe mostra o telão branco (chave de branco com borda suave): quem passa na frente (a cabeça do Davi no começo do
plano 6) continua por cima do slide.

Saída: assets/video/credo01/telao/<clipe>.mp4 (o plano usa "telao/<clipe>") e assets/img/credo01/storyboard/slide-*.png.
"""
import json
import os
import pathlib
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageFilter

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
from slides_telao import LOGO, data_uri, html_slide  # noqa: E402

# clipe de origem, retângulo do telão (x0, y0, x1, y1) em 1080 x 1916 e o corpo do slide
SLIDES = {
    "c06-teatro-davi": ("limpo/c06-teatro-davi", (295, 340, 781, 688),
        # texto todo na faixa de cima: o Leandro e a Priscila ficam na frente da metade de baixo do telão
        '<style>body { padding-top: 14px !important; }</style>'
        '<div class="tag" style="font-size:34px">O Credo, frase por frase</div>'
        '<div class="grande" style="margin-top:10px;font-size:50px;line-height:1.08">Creio em Deus Pai<br><b>Todo-Poderoso</b></div>'
        '<div class="ref"></div>'),
    "c10-teatro-plateia": ("c10-teatro-plateia", (119, 310, 948, 811),
        '<div class="tag">Creio</div>'
        '<div class="grande" style="text-align:left;margin-left:12%"><b>RAZÃO</b> → Deus existe<br><b>FÉ</b> → Deus falou</div>'
        '<div class="ref">Catecismo 36 · 50 · Hb 1,1-2</div>'),
}


def fotografar(trabalhos):
    tmp = pathlib.Path(trabalhos[0]["html"]).parent
    js = tmp / "fotografar.js"
    js.write_text("""const { chromium } = require('playwright');
(async () => { const t = JSON.parse(process.argv[2]); const b = await chromium.launch();
  for (const j of t) { const p = await b.newPage({ viewport: { width: j.w, height: j.h } });
    await p.goto('file://' + j.html, { waitUntil: 'networkidle' }).catch(() => {}); await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: j.png }); await p.close(); }
  await b.close(); })();""", encoding="utf-8")
    caminhos = [str(RAIZ / "node_modules"), os.environ.get("NODE_PATH", "")]
    subprocess.run(["node", str(js), json.dumps(trabalhos)], check=True, cwd=RAIZ,
                   env={**os.environ, "NODE_PATH": os.pathsep.join(c for c in caminhos if c)})


def colar(clipe: pathlib.Path, slide: Image.Image, rect, saida: pathlib.Path):
    x0, y0, x1, y1 = rect
    m = 6  # folga: o retângulo medido fica um pouco para dentro da borda do telão
    x0, y0, x1, y1 = x0 - m, y0 - m, x1 + m, y1 + m
    w, h = x1 - x0, y1 - y0
    s = np.asarray(slide.convert("RGB").resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.7))).astype(float)
    yy, xx = np.mgrid[0:h, 0:w]
    r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
    s = np.clip(s * (1.04 - 0.10 * np.clip(r, 0, 1.4))[..., None], 0, 255)  # centro do projetor mais claro
    W, H = 1080, 1916
    ler = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(clipe), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    gravar = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24", "-i", "-",
                               "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p", str(saida)], stdin=subprocess.PIPE)
    n = 0
    while True:
        b = ler.stdout.read(W * H * 3)
        if len(b) < W * H * 3:
            break
        q = np.frombuffer(b, np.uint8).reshape(H, W, 3).copy()
        reg = q[y0:y1, x0:x1].astype(float) / 255
        mx, mn = reg.max(-1), reg.min(-1)
        chave = np.clip((mx - 0.70) / 0.10, 0, 1) * np.clip((0.18 - (mx - mn)) / 0.06, 0, 1)  # branco e sem cor = telão
        chave = np.asarray(Image.fromarray((chave * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))).astype(float)[..., None] / 255
        q[y0:y1, x0:x1] = (reg * 255 * (1 - chave) + s * chave).astype(np.uint8)
        gravar.stdin.write(q.tobytes())
        n += 1
    gravar.stdin.close()
    gravar.wait()
    ler.wait()
    print(f"  {saida.relative_to(RAIZ)}  ({n} quadros)")


def main():
    logo = Image.open(LOGO).convert("RGB")
    selo = logo.crop((200, 880, 290, 970)).resize((240, 240), Image.LANCZOS)
    logo_uri = data_uri(logo.resize((logo.width // 4, logo.height // 4)), "JPEG")
    selo_uri = data_uri(selo)
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="slides-credo-"))
    trabalhos = []
    for nome, (_, (x0, y0, x1, y1), corpo) in SLIDES.items():
        w, h = (x1 - x0) * 2, (y1 - y0) * 2  # desenha em 2x para ficar nítido
        (tmp / f"{nome}.html").write_text(html_slide(corpo, w, h, logo_uri, selo_uri), encoding="utf-8")
        trabalhos.append({"html": str(tmp / f"{nome}.html"), "png": str(tmp / f"{nome}.png"), "w": w, "h": h})
    fotografar(trabalhos)
    (RAIZ / "assets/img/credo01/storyboard").mkdir(parents=True, exist_ok=True)
    (RAIZ / "assets/video/credo01/telao").mkdir(parents=True, exist_ok=True)
    for nome, (origem, rect, _) in SLIDES.items():
        slide = Image.open(tmp / f"{nome}.png")
        slide.save(RAIZ / f"assets/img/credo01/storyboard/slide-{nome}.png")
        colar(RAIZ / f"assets/video/credo01/{origem}.mp4", slide, rect, RAIZ / f"assets/video/credo01/telao/{nome}.mp4")


if __name__ == "__main__":
    main()
