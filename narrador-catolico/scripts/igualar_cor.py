#!/usr/bin/env python3
"""Mede a cor de cada plano (clipe do fal.ai ou imagem do Canva) e calcula a correção que o leva à média do episódio.

Uso: python3 -I scripts/igualar_cor.py <cod>   → roteiro/<cod>-cor.json

Os clipes do Kling saem cada um com exposição, temperatura e saturação um pouco diferentes; isso denuncia que são
pedaços gerados em separado. Para cada plano: luminância média (Y), calor (R-B relativo) e saturação média, em
quadros amostrados a 2 por segundo. Só se igualam planos do MESMO cenário: planos seguidos (na ordem do
<cod>-planos.json) cuja paleta (histograma de matiz x saturação) se parece (interseção >= 0,6) formam um grupo, e
cada um vai para a mediana do grupo. Plano de cenário único não muda: o clima de cada lugar é escolha (noite azul no
quarto, dourado no Éden, pergaminho) e fica. A "cena" do roteiro não serve para isso, porque mistura lugares.
Correção parcial (70% do caminho) e limitada (±0,2 stop, temperatura ±0,12, saturação final 0,9 a 1,04 do original, medida; grupo = paleta parecida com a média do grupo e brilho a menos de 0,6 stop). Não há graduação
global por cima (GRADE neutra, gravada no JSON): o autor achou o padre saturado com contraste e vibrance.
Saída: roteiro/<cod>-cor.json e cópias corrigidas em assets/cor/<cod>/ (clipe .mp4 ou imagem .png, fora do git),
que o Filme usa com a opção "acabamento". A correção é feita aqui com filtros do ffmpeg (exposure, colortemperature,
eq, vibrance) e não com o colorCorrection() do @remotion/effects: sem placa de vídeo, o WebGL do Chromium roda em
software e deixou planos pretos no teste de 29/11. Calibração da temperatura: cada 1000 K a menos esquenta ~0,044
na medida de "calor"; o ajuste de -0,2 a +0,2 vira 6500 K ∓ ~1800 K.
"""
import json
import pathlib
import shutil
import subprocess
import sys

import numpy as np

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def quadros(caminho: pathlib.Path, video: bool) -> np.ndarray:
    return quadros_com(caminho, "fps=2,scale=160:-2" if video else "scale=160:-2")


def quadros_com(caminho: pathlib.Path, filtro: str) -> np.ndarray:
    bruto = subprocess.run(["ffmpeg", "-v", "error", "-i", str(caminho), "-vf", filtro, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           capture_output=True, check=True).stdout
    sonda = subprocess.run(["ffmpeg", "-v", "error", "-i", str(caminho), "-vf", filtro, "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                           capture_output=True, check=True).stdout
    w = 160
    h = len(sonda) // (w * 3)
    return np.frombuffer(bruto, np.uint8).reshape(-1, h, w, 3).astype(np.float64) / 255.0


# Sem contraste nem vibrance globais: em plano escuro, contrast 1,03 subia a saturação em 7% e vibrance 0,12 em mais 10%
# (o autor achou o padre do ep03 "muito saturado"). Cada filtro entra apenas quando o plano precisa dele; o plano
# que já está na média do episódio fica idêntico ao original (cópia direta, sem recodificar).
GRADE = {"contrast": 1.0, "vibrance": 0.0}


def filtro_ffmpeg(a: dict) -> str:
    partes = []
    if abs(a["exposure"]) >= 0.005:
        partes.append(f"exposure=exposure={a['exposure']:.3f}")
    if abs(a["temperature"]) >= 0.005:
        kelvin = int(np.clip(6500 - a["temperature"] / 2.5 / 0.044 * 1000, 4500, 8500))
        partes.append(f"colortemperature=temperature={kelvin}:pl=1")
    if abs(GRADE["contrast"] - 1) >= 0.005 or abs(a["saturation"] - 1) >= 0.005:
        partes.append(f"eq=contrast={GRADE['contrast']}:saturation={a['saturation']:.3f}")
    if GRADE["vibrance"]:
        partes.append(f"vibrance=intensity={GRADE['vibrance']}")
    return ",".join(partes) or "null"


def origem_plano(cod: str, pid: str) -> tuple[pathlib.Path, bool]:
    v = RAIZ / "assets" / "video" / cod / f"{pid}.mp4"
    return (v, True) if v.exists() else (RAIZ / "assets" / "img" / cod / f"{pid}.png", False)


def gerar_copia(cod: str, pid: str, a: dict) -> None:
    pasta = RAIZ / "assets" / "cor" / cod
    pasta.mkdir(parents=True, exist_ok=True)
    v = RAIZ / "assets" / "video" / cod / f"{pid}.mp4"
    filtro = filtro_ffmpeg(a)
    origem = v if v.exists() else RAIZ / "assets" / "img" / cod / f"{pid}.png"
    destino = pasta / origem.name
    if filtro == "null":
        shutil.copyfile(origem, destino)
    elif v.exists():
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(v), "-vf", filtro, "-an", "-c:v", "libx264", "-crf", "14",
                        "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(destino)], check=True)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(origem), "-vf", filtro, str(destino)], check=True)


def paleta(px: np.ndarray) -> np.ndarray:
    """Histograma 12 matizes x 3 faixas de saturação, normalizado (pixels muito escuros não contam)."""
    mx, mn = px.max(-1), px.min(-1)
    d = mx - mn
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    h = np.where(d < 1e-6, 0, np.where(mx == r, ((g - b) / np.maximum(d, 1e-6)) % 6,
                 np.where(mx == g, (b - r) / np.maximum(d, 1e-6) + 2, (r - g) / np.maximum(d, 1e-6) + 4))) / 6
    s = np.where(mx > 1e-3, d / np.maximum(mx, 1e-3), 0)
    ok = mx > 0.08
    hist, _, _ = np.histogram2d(h[ok], s[ok], bins=[12, 3], range=[[0, 1], [0, 1]])
    return (hist / max(hist.sum(), 1)).ravel()


def medir(px: np.ndarray) -> dict:
    r, g, b = px[..., 0], px[..., 1], px[..., 2]
    y = 0.2126 * r + 0.7152 * g + 0.0722 * b
    mx, mn = px.max(-1), px.min(-1)
    sat = np.where(mx > 1e-3, (mx - mn) / np.maximum(mx, 1e-3), 0)
    return {"y": float(y.mean()), "calor": float(((r - b) / (r + g + b + 1e-3)).mean()), "sat": float(sat.mean()), "paleta": paleta(px)}


def main():
    cod = sys.argv[1]
    planos = json.loads((RAIZ / "roteiro" / f"{cod}-planos.json").read_text(encoding="utf-8"))
    planos = planos["planos"] if isinstance(planos, dict) else planos
    medidas, ordem = {}, []
    for p in planos:
        pid = p["id"]
        if pid not in ordem:
            ordem.append(pid)
        if pid in medidas:
            continue
        v = RAIZ / "assets" / "video" / cod / f"{pid}.mp4"
        i = RAIZ / "assets" / "img" / cod / f"{pid}.png"
        if v.exists():
            medidas[pid] = medir(quadros(v, True))
        elif i.exists():
            medidas[pid] = medir(quadros(i, False))
    med = {k: float(np.median([m[k] for m in medidas.values()])) for k in ("y", "calor", "sat")}
    ordem = [pid for pid in ordem if pid in medidas]
    grupo_de, grupos = {}, []
    for i, pid in enumerate(ordem):
        # mesmo cenário: paleta parecida com a MÉDIA do grupo (não só com o plano anterior, para o grupo não "derivar"
        # por lugares diferentes) e brilho parecido (menos de ~0,6 stop da mediana do grupo)
        if i and grupos:
            g = grupos[-1]
            media = np.mean([medidas[q]["paleta"] for q in g], axis=0)
            y_g = float(np.median([medidas[q]["y"] for q in g]))
            if np.minimum(media, medidas[pid]["paleta"]).sum() >= 0.6 and abs(np.log2(medidas[pid]["y"] / max(y_g, 1e-3))) < 0.6:
                g.append(pid)
                grupo_de[pid] = len(grupos) - 1
                continue
        grupos.append([pid])
        grupo_de[pid] = len(grupos) - 1
    med_grupo = [{k: float(np.median([medidas[q][k] for q in g])) for k in ("y", "calor", "sat")} for g in grupos]
    cor = {}
    for pid in ordem:
        m = medidas[pid]
        g = grupo_de[pid]
        ref = med_grupo[g] if len(grupos[g]) > 1 else m
        exp = float(np.clip(0.7 * np.log2(ref["y"] / max(m["y"], 1e-3)), -0.2, 0.2))
        temp = float(np.clip(0.7 * (ref["calor"] - m["calor"]) * 2.5, -0.12, 0.12))
        sat = float(np.clip(1 + 0.7 * (ref["sat"] / max(m["sat"], 1e-3) - 1), 0.9, 1.04))
        # O colortemperature também satura (esquentar 0,12 somava até +15%): a saturação do eq é calibrada medindo o
        # resultado real nos quadros amostrados, para o plano final ficar em sat × o original (nunca acima de +4%).
        # Mede em resolução cheia e já em yuv420p (como a cópia final sai): reduzir antes, ou ignorar a subamostragem de
        # cor, errava em até 7 pontos. A resposta ao eq é íngreme (a média de saturação pesa os pixels escuros) e
        # sempre crescente, então a busca é por bisseção, não por razão (que oscilava e não convergia).
        a = {"exposure": round(exp, 3), "temperature": round(temp, 3), "saturation": round(sat, 3)}
        alvo, final = m["sat"] * sat, m["sat"]
        if filtro_ffmpeg(a) != "null":
            fonte, video = origem_plano(cod, pid)

            def apos(eq: float) -> float:
                f = filtro_ffmpeg({**a, "saturation": eq})
                cadeia = (f"fps=2,{f},format=yuv420p,scale=160:-2" if video else f"{f},scale=160:-2").replace("null,", "")
                return medir(quadros_com(fonte, cadeia))["sat"]

            lo, hi = 0.6, 1.1
            for _ in range(8):
                meio = (lo + hi) / 2
                if apos(meio) > alvo:
                    hi = meio
                else:
                    lo = meio
            a["saturation"] = round(lo, 3)  # o lado de baixo: nunca acima do alvo
            final = apos(lo)
        cor[pid] = {**a, "satAlvo": round(sat, 3), "grupo": g, "medido": {k: round(m[k], 4) for k in ("y", "calor", "sat")},
                    "satFinal": round(final, 4)}
        print(f"grupo {g:2d} {pid:26s} Y {m['y']:.3f} calor {m['calor']:+.3f} sat {m['sat']:.3f} → exp {exp:+.2f} temp {temp:+.2f}"
              f" sat ×{sat:.2f} (eq {a['saturation']:.3f}; medido {final / m['sat']:.3f})")
    for pid, a in cor.items():
        gerar_copia(cod, pid, a)
    print(f"cópias corrigidas: assets/cor/{cod}/ ({len(cor)} arquivos)")
    saida = RAIZ / "roteiro" / f"{cod}-cor.json"
    saida.write_text(json.dumps({"_comentario": __doc__.strip().splitlines()[0], "grade": GRADE, "mediana": med, "grupos": grupos, "planos": cor},
                                ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"mediana do episódio: Y {med['y']:.3f} calor {med['calor']:+.3f} sat {med['sat']:.3f} → {saida.relative_to(RAIZ)}")


if __name__ == "__main__":
    main()
