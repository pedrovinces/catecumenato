#!/usr/bin/env python3
"""Troca a logo que o Kling redesenhou na camisa por a logo real, acompanhando o tronco quadro a quadro (Ep. 04).

Uso: python3 -I scripts/logo_no_clipe.py <cod> <id do clipe>

Quando a mão sai de cima do peito, o Kling inventa o pedaço da logo que estava escondido e as letras saem erradas
(no bordão do casal, 07/12: "CAIA CUUL NAJO" no lugar de "CATE CUME NATO"), justo no quadro que fica congelado
7,5 s. Este script:
1. mede, para cada pessoa, o movimento do tronco em relação a um quadro de referência (ECC afim do OpenCV, de quadro
   em quadro a partir da referência, para não perder o fio nos quadros de movimento rápido);
2. apaga a logo deformada: dentro da caixa da logo antiga, o que destoa do vermelho liso da camisa (traço branco,
   dourado, texto) vira a cor da camisa ao redor (média ponderada só com pixels de tecido, que leva a sombra junto);
   mãos e cabelo ficam de fora (pele e cabelo grandes, medidos em cada quadro);
3. cola a logo real (mesma do estampa_logo.py: fundo transparente, só sobre o tecido vermelho, com as dobras e a
   sombra da camisa) na posição definida no quadro de referência, levada pelo movimento medido.

Configuração em roteiro/<cod>-estampa.json, chave "_clipes" → "<id>": {"de": quadro, "ate": quadro,
"referencia": quadro, "pessoas": [{"rastreio": [x0, y0, x1, y1], "apagar": [x0, y0, x1, y1], polígono [[x, y], ...] ou
{"formas": [caixa, polígono ou {"circulo": [cx, cy, r]}, ...]},
"desvio": 28 (opcional), "oclusao": true (opcional: o que passa na frente da estampa, como a mão ou um garfo caindo,
medido contra a referência alinhada, não é apagado),
"logo": [centro_x, topo, largura]}]}, em pixels do clipe no quadro de referência. Entrada:
assets/video/<cod>/<id>.mp4 (o bruto do Kling, intocado); saída: assets/video/<cod>/logo/<id>.mp4 (os quadros fora
do intervalo saem iguais), que o plano usa como "logo/<id>".
"""
import json
import pathlib
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageFilter

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
from estampa_logo import logo_transparente  # noqa: E402


def hsv01(q):
    return cv2.cvtColor(q, cv2.COLOR_RGB2HSV_FULL).astype(np.float32) / 255


def tecido(hsv):
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    return ((h < 0.04) | (h > 0.95)) & (s > 0.62) & (v > 0.22) & (v < 0.92)


def blobs(m, minimo, dilata):
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), 8)
    keep = np.isin(lab, [k for k in range(1, n) if st[k, 4] > minimo])
    if dilata:
        keep = cv2.dilate(keep.astype(np.uint8), np.ones((2 * dilata + 1, 2 * dilata + 1), np.uint8)) > 0
    return keep


def protegidos(hsv, folga=(2, 3)):
    """Mãos, braços e cabelo: ficam como estão (a logo antiga só é apagada no tecido). folga: dilatação de pele e cabelo."""
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    pele = (h > 0.035) & (h < 0.085) & (s > 0.45) & (v > 0.5)
    # cabelo castanho: bem saturado e escuro; o trigo dourado da logo (s ~0,65, v até 0,76) fica de fora
    cabelo = (h > 0.044) & (h < 0.075) & (s > 0.75) & (v < 0.6)
    return blobs(pele, 3000, folga[0]) | blobs(cabelo, 3000, folga[1])


def fundo_liso(q, m, sigma):
    """Cor do tecido sem a estampa: média gaussiana só com os pixels de tecido (normalized convolution)."""
    qf = q.astype(np.float32)
    w = cv2.GaussianBlur(m.astype(np.float32), (0, 0), sigma)
    acc = cv2.GaussianBlur(qf * m[..., None], (0, 0), sigma)
    return acc / np.maximum(w[..., None], 1e-4), w


def rastrear(v, ref, de, ate, caixa):
    """Matriz afim 2x3 (referência → quadro i) para cada quadro de de..ate, encadeada a partir da referência."""
    x0, y0, x1, y1 = caixa
    esc = 0.5
    def cinza(i):
        g = cv2.cvtColor(v[i], cv2.COLOR_RGB2GRAY).astype(np.float32)
        return cv2.resize(g, None, fx=esc, fy=esc, interpolation=cv2.INTER_AREA)
    gr = cinza(ref)
    mask = np.zeros(gr.shape, np.uint8)
    mask[int(y0 * esc):int(y1 * esc), int(x0 * esc):int(x1 * esc)] = 255
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6)
    A = {ref: np.eye(2, 3, dtype=np.float32)}
    for passo, faixa in ((-1, range(ref - 1, de - 1, -1)), (1, range(ref + 1, ate + 1))):
        ant = np.eye(2, 3, dtype=np.float32)
        for i in faixa:
            m = ant.copy()
            try:
                _, m = cv2.findTransformECC(gr, cinza(i), m, cv2.MOTION_AFFINE, crit, mask, 5)
            except cv2.error:
                m = ant
            ant = m
            mm = m.copy()
            mm[:, 2] /= esc  # translação de volta à resolução cheia
            A[i] = mm
    return A


def main():
    cod, cid = sys.argv[1], sys.argv[2]
    cfg = json.loads((RAIZ / "roteiro" / f"{cod}-estampa.json").read_text(encoding="utf-8"))["_clipes"][cid]
    entrada = RAIZ / "assets" / "video" / cod / f"{cid}.mp4"
    saida = RAIZ / "assets" / "video" / cod / "logo" / f"{cid}.mp4"
    saida.parent.mkdir(parents=True, exist_ok=True)
    info = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate",
                                      "-of", "json", str(entrada)], capture_output=True, text=True, check=True).stdout)["streams"][0]
    W, H, fps = info["width"], info["height"], info["r_frame_rate"]
    bruto = subprocess.run(["ffmpeg", "-v", "error", "-i", str(entrada), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    v = np.frombuffer(bruto, np.uint8).reshape(-1, H, W, 3)
    de, ate, ref = cfg["de"], min(cfg["ate"], len(v) - 1), cfg["referencia"]
    oclusao = bool(cfg.get("oclusao"))  # algo passa na frente da estampa (garfo caindo): protegido quadro a quadro
    logo = logo_transparente()
    pessoas = []
    for p in cfg["pessoas"]:
        cx, topo, larg = p["logo"]
        lh = int(round(larg * logo.height / logo.width))
        l = logo.resize((larg, lh), Image.LANCZOS).filter(ImageFilter.GaussianBlur(max(0.3, larg / 900)))
        camada = np.zeros((H, W, 4), np.float32)  # a logo no quadro de referência, em coordenadas do quadro
        left, top = int(round(cx - larg / 2)), int(round(topo))
        la = np.asarray(l).astype(np.float32)
        ya, yb, xa, xb = max(0, top), min(H, top + lh), max(0, left), min(W, left + larg)
        camada[ya:yb, xa:xb] = la[ya - top:yb - top, xa - left:xb - left]
        ap = p["apagar"]
        area = np.zeros((H, W), np.uint8)
        formas = ap["formas"] if isinstance(ap, dict) else [ap]
        for f in formas:
            if isinstance(f, dict):  # {"circulo": [cx, cy, r]}: o círculo da logo, sem pegar o cabelo em volta
                cxc, cyc, r = f["circulo"]
                cv2.circle(area, (int(cxc), int(cyc)), int(r), 1, -1)
            elif isinstance(f[0], list):  # polígono (ex.: a divisa entre os dois corpos não pode ser apagada)
                cv2.fillPoly(area, [np.array(f, np.int32)], 1)
            else:
                area[f[1]:f[3], f[0]:f[2]] = 1
        # máscara da logo deformada, medida UMA vez no quadro de referência e levada pelo movimento do tronco
        # (assim ela não pisca de um quadro para o outro)
        qr = v[ref]
        hsv = hsv01(qr)
        tec = tecido(hsv)
        prot = protegidos(hsv)
        liso, _ = fundo_liso(qr, tec & ~prot, 18)
        desvio = np.sqrt(((qr.astype(np.float32) - liso) ** 2).sum(-1))
        velha = (area > 0) & ~prot & ((desvio > p.get("desvio", 28)) | ~tec)
        velha = cv2.dilate(velha.astype(np.uint8), np.ones((7, 7), np.uint8)) * area
        # vizinhança onde a logo deformada pode estar nos quadros de movimento (o Kling a entorta quando o corpo se mexe)
        perto = cv2.dilate(velha, np.ones((31, 31), np.uint8)) * area
        A = rastrear(v, ref, de, ate, p["rastreio"])
        pessoas.append((camada, velha.astype(np.float32), perto.astype(np.float32), p.get("desvio", 28), A))
        print(f"  pessoa {len(pessoas)}: rastreio de {de} a {ate} (ref {ref}); deslocamento máx. "
              f"{max(abs(A[i][0, 2]) + abs(A[i][1, 2]) for i in A):.1f} px; logo antiga: {int(velha.sum())} px")
    out = v.copy()
    for i in range(de, ate + 1):
        q = v[i].copy()
        for camada, velha, perto, lim, A in pessoas:
            m = A[i]
            hq = hsv01(q)
            prot = protegidos(hq)
            mv = cv2.warpAffine(velha, m, (W, H), flags=cv2.INTER_LINEAR) > 0.3
            if oclusao:  # objeto largo que passa na frente da estampa (garfo, dedos) fica como está: compara com a
                # referência alinhada; a abertura morfológica descarta as bordas finas da estampa que só tremem
                alinhada = cv2.warpAffine(np.ascontiguousarray(v[ref]), m, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
                dif = (np.abs(q.astype(np.int16) - alinhada.astype(np.int16)).max(-1) > 50).astype(np.uint8)
                dif = cv2.morphologyEx(dif, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))  # tira só o tremor de 1 px; os dentes do garfo ficam
                prot = prot | (cv2.dilate(dif, np.ones((7, 7), np.uint8)) > 0)
            if i != ref:  # mais o que destoa do tecido neste quadro, perto de onde a logo estava
                tec = tecido(hq)
                liso, _ = fundo_liso(q, tec & ~prot, 18)
                desvio = np.sqrt(((q.astype(np.float32) - liso) ** 2).sum(-1))
                extra = (cv2.warpAffine(perto, m, (W, H), flags=cv2.INTER_NEAREST) > 0.5) & ((desvio > lim) | ~tec)
                mv |= cv2.dilate(extra.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
            mv &= ~prot
            ys, xs = np.where(mv)
            if len(ys):
                # reconstrói o tecido a partir da borda (acompanha a sombra e as dobras), só num recorte em volta;
                # mão e cabelo vizinhos viram vermelho de camisa na cópia de trabalho, para a pele não escorrer no tecido
                ya, yb = max(0, ys.min() - 20), min(H, ys.max() + 21)
                xa, xb = max(0, xs.min() - 20), min(W, xs.max() + 21)
                trab = q[ya:yb, xa:xb].copy()
                viz = protegidos(hq[ya:yb, xa:xb], (8, 8))
                tec_c = tecido(hq[ya:yb, xa:xb]) & ~mv[ya:yb, xa:xb]
                if tec_c.sum() > 50:
                    trab[viz] = np.median(trab[tec_c], axis=0)
                rec = cv2.inpaint(np.ascontiguousarray(trab), mv[ya:yb, xa:xb].astype(np.uint8), 7, cv2.INPAINT_TELEA)
                q[ya:yb, xa:xb][mv[ya:yb, xa:xb]] = rec[mv[ya:yb, xa:xb]]
            # logo real, levada pelo movimento do tronco, só sobre o tecido
            lg = cv2.warpAffine(camada, m, (W, H), flags=cv2.INTER_LINEAR)
            # borrão de movimento igual ao do quadro (obturador de meio quadro), na direção do deslocamento do tronco
            viz_i = A.get(i - 1, A.get(i + 1))
            vel = np.array([m[0, 2] - viz_i[0, 2], m[1, 2] - viz_i[1, 2]]) if viz_i is not None else np.zeros(2)
            comp = float(np.hypot(*vel)) * 0.5
            if comp >= 1.5:
                n = int(np.ceil(comp)) | 1
                ker = np.zeros((n, n), np.float32)
                d = vel / np.hypot(*vel)
                for t in np.linspace(-(n - 1) / 2, (n - 1) / 2, 4 * n):
                    ker[int(round((n - 1) / 2 + t * d[1])), int(round((n - 1) / 2 + t * d[0]))] = 1
                lg = cv2.filter2D(lg, -1, ker / ker.sum())
            a = lg[..., 3] / 255
            if a.max() <= 0:
                continue
            hsv = hsv01(q)
            mt = cv2.GaussianBlur(tecido(hsv).astype(np.float32), (0, 0), 1.5)
            lum = q.astype(np.float32) @ np.array([0.299, 0.587, 0.114], np.float32)
            area = (a > 0.05) & (mt > 0.5)
            refl = np.median(lum[area]) if area.sum() > 20 else lum.mean()
            fator = np.clip(lum / max(refl, 1), 0.55, 1.25)[..., None]
            cor = np.clip(lg[..., :3] * fator, 0, 255)
            al = (a * mt * 0.96)[..., None]
            q = (q.astype(np.float32) * (1 - al) + cor * al).astype(np.uint8)
        out[i] = q
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", fps, "-i", "-",
                            "-c:v", "libx264", "-crf", "14", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(saida)],
                           stdin=subprocess.PIPE)
    enc.stdin.write(out.tobytes())
    enc.stdin.close()
    enc.wait()
    print(f"ok {saida.relative_to(RAIZ)} (quadros {de} a {ate} com a logo real)")


if __name__ == "__main__":
    main()
