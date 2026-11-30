#!/usr/bin/env python3
"""Cola o slide da formação no telão de um clipe do fal.ai, acompanhando o telão quadro a quadro (Ep. 04, Natal).

Uso: python3 -I scripts/slide_no_clipe.py <clipe.mp4> <slide.png> <saida.mp4>

O Kling não deixa a câmera totalmente parada (no teste de 30/11 ela se aproximou ~5% em 5 s), então o retângulo do
telão é medido em cada quadro: a maior região branca e sem cor da imagem (o telão sai em branco no clipe). As
medidas passam por um ajuste suave no tempo (polinômio de grau 2), para o slide não tremer, e o slide é redimensionado
para o retângulo de cada quadro, com borda suave e o brilho do projetor (centro mais claro), como em slides_telao.py.
Também salva <saida>.json com o retângulo de cada quadro, para o Remotion usar se preciso.
"""
import json
import pathlib
import subprocess
import sys

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage


def medir(q: np.ndarray):
    a = q.astype(float) / 255
    mx, mn = a.max(-1), a.min(-1)
    branco = (mx > 0.78) & ((mx - mn) < 0.14)
    lab, k = ndimage.label(branco)
    if k == 0:
        return None
    tam = ndimage.sum(branco, lab, range(1, k + 1))
    ys, xs = np.where(lab == int(np.argmax(tam)) + 1)
    return [np.percentile(xs, 0.5), np.percentile(ys, 0.5), np.percentile(xs, 99.5), np.percentile(ys, 99.5)]


def main():
    clipe, slide_png, saida = map(pathlib.Path, sys.argv[1:4])
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate",
                                      "-of", "json", str(clipe)], capture_output=True, text=True, check=True).stdout)["streams"][0]
    W, H, fps = info["width"], info["height"], info["r_frame_rate"]
    bruto = subprocess.run(["ffmpeg", "-v", "error", "-i", str(clipe), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(bruto, np.uint8).reshape(-1, H, W, 3)
    n = len(v)
    med = [medir(q) for q in v]
    ok = [i for i, m in enumerate(med) if m is not None]
    t = np.array(ok, float)
    ajuste = [np.polyval(np.polyfit(t, [med[i][k] for i in ok], 2), np.arange(n)) for k in range(4)]
    rects = [[int(round(ajuste[k][i])) for k in range(4)] for i in range(n)]
    slide = Image.open(slide_png).convert("RGB")
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", fps, "-i", "-",
                             "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(saida)], stdin=subprocess.PIPE)
    for q, (x0, y0, x1, y1) in zip(v, rects):
        w, h = x1 - x0, y1 - y0
        s = np.asarray(slide.resize((w, h), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))).astype(float)
        yy, xx = np.mgrid[0:h, 0:w]
        r = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)
        s = np.clip(s * (1.04 - 0.10 * np.clip(r, 0, 1.4))[..., None], 0, 255)
        m = np.ones((h, w))
        for k in range(3):
            a = (k + 1) / 4
            m[k, :] = np.minimum(m[k, :], a); m[-1 - k, :] = np.minimum(m[-1 - k, :], a)
            m[:, k] = np.minimum(m[:, k], a); m[:, -1 - k] = np.minimum(m[:, -1 - k], a)
        out = q.astype(float).copy()
        out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - m[..., None]) + s * m[..., None]
        proc.stdin.write(out.astype(np.uint8).tobytes())
    proc.stdin.close(); proc.wait()
    pathlib.Path(str(saida) + ".json").write_text(json.dumps({"largura": W, "altura": H, "telao": rects}), encoding="utf-8")
    d = np.array(rects)
    print(f"{n} quadros; telão de {rects[0]} a {rects[-1]} (desvio máx. da medida ao ajuste: "
          f"{max(abs(med[i][k] - rects[i][k]) for i in ok for k in range(4)):.1f} px)")


if __name__ == "__main__":
    main()
