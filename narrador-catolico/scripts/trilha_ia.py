#!/usr/bin/env python3
"""Trilha contínua por cena (padrão aprovado pelo autor no ep. 3 parte 1, 30/11).

Uso: python3 -I scripts/trilha_ia.py <cod> [--gerar] [--niveis]
  --gerar   pede a música ao ElevenLabs Music v2.5 (fal.ai) com um composition_plan e guarda o original em
            assets/trilha/<cod>-bruta.mp3 (não refaz se já existe; apague para gerar de novo)
  --niveis  grava assets/trilha/<cod>-cenas.wav: a bruta com o nível de cada cena embutido (rampas de ~2 s)
  sem opção: as duas coisas.

Lê roteiro/<cod>-trilha.json:
  {"base": [estilos comuns], "negativos": [...], "niveis": {cena: dB relativo}, "blocos": [
     {"cena": "abertura", "frase": "Lembra do Lucas" (opcional; sem frase = início da cena), "estilos": [...]}, ...]}
Cada bloco começa no início da frase (tempos de out/<cod>-linha-do-tempo.json, rode antes scripts/linha-do-tempo.ts)
e vai até o próximo; blocos com menos de 3 s (mínimo do modelo) são fundidos ao anterior. O primeiro bloco ganha
"one clear, memorable main theme..." e os outros "continuing the same piece...", para a peça soar como uma só.
Nada de nome de estúdio ou artista nos estilos: o filtro do ElevenLabs recusa ("Pixar-style" foi recusado).
Depois: no roteiro, "audio.trilha": "trilha/<cod>-cenas.wav" e "audio.trilhaNivel" (ep. 3: -6).
"""
import base64
import json
import os
import pathlib
import re
import subprocess
import sys
import time
import unicodedata

import numpy as np
import requests
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FILA = "https://queue.fal.run"
MODELO = "elevenlabs/music/v2.5"
H = {"Authorization": f"Key {os.environ.get('FAL_KEY') or 'proxy-injected'}", "Content-Type": "application/json"}  # FAL_KEY fora da nuvem; na nuvem o proxy injeta a chave
SR = 48000
MIN_MS = 3000


def norm(s: str) -> str:
    return re.sub(r"[^a-z ]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode()).strip()


def tempo_da_frase(cena: dict, frase: str | None) -> float:
    if not frase:
        return cena["inicio"] / 30
    ws = [norm(w["texto"]) for w in cena["palavras"]]
    alvo = norm(frase).split()
    for i in range(len(ws)):
        if ws[i : i + len(alvo)] == alvo:
            return (cena["inicio"] + cena["palavras"][i]["inicio"]) / 30
    sys.exit(f"frase não achada na cena {cena['id']}: {frase!r}")


def chamar(entrada: dict) -> dict:
    r = requests.post(f"{FILA}/{MODELO}", headers=H, json=entrada, timeout=120)
    r.raise_for_status()
    j = r.json()
    t0 = time.time()
    while requests.get(j["status_url"], headers=H, timeout=60).json().get("status") != "COMPLETED":
        if time.time() - t0 > 900:
            sys.exit("tempo esgotado no fal.ai")
        time.sleep(4)
    rr = requests.get(j["response_url"], headers=H, timeout=120)
    if rr.status_code >= 400:
        sys.exit(f"fal.ai recusou ({rr.status_code}): {rr.text[:500]}")
    return rr.json()


def main():
    cod = sys.argv[1]
    opc = set(sys.argv[2:]) or {"--gerar", "--niveis"}
    cfg = json.loads((RAIZ / "roteiro" / f"{cod}-trilha.json").read_text(encoding="utf-8"))
    linha = json.loads((RAIZ / "out" / f"{cod}-linha-do-tempo.json").read_text(encoding="utf-8"))
    dur = linha["duracao"] / linha["fps"]
    cenas = {c["id"]: c for c in linha["cenas"]}
    pasta = RAIZ / "assets" / "trilha"
    pasta.mkdir(exist_ok=True)
    bruta = pasta / f"{cod}-bruta.mp3"

    if "--gerar" in opc and not bruta.exists():
        blocos = []
        for b in cfg["blocos"]:
            blocos.append([tempo_da_frase(cenas[b["cena"]], b.get("frase")), list(b["estilos"])])
        blocos[0][0] = 0.0
        blocos.sort(key=lambda x: x[0])
        fins = [x[0] for x in blocos[1:]] + [dur]
        chunks = []
        for (ini, est), fim in zip(blocos, fins):
            ms = round((fim - ini) * 1000)
            if chunks and ms < MIN_MS:  # curto demais: entra no anterior, com a virada descrita
                chunks[-1]["duration_ms"] += ms
                chunks[-1]["positive_styles"] += ["then " + e for e in est[:2]]
                continue
            chunks.append({"text": "", "duration_ms": ms, "positive_styles": list(est), "negative_styles": cfg["negativos"]})
        if chunks[0]["duration_ms"] < MIN_MS and len(chunks) > 1:
            chunks[1]["duration_ms"] += chunks[0]["duration_ms"]
            chunks.pop(0)
        chunks[0]["positive_styles"] = cfg["base"] + ["one clear, memorable main theme that will return throughout the whole piece"] + chunks[0]["positive_styles"]
        for c in chunks[1:]:
            c["positive_styles"] = ["continuing the same piece: same main theme, same instrumentation, seamless transition from the previous section, no pause"] + c["positive_styles"]
        if len(chunks) > 30:
            sys.exit(f"{len(chunks)} blocos; o modelo aceita até 30")
        print(f"{len(chunks)} blocos, {sum(c['duration_ms'] for c in chunks) / 1000:.1f} s (US$ 0,60 por minuto, arredondado para cima)")
        res = chamar({"composition_plan": {"chunks": chunks}, "output_format": "mp3_48000_192"})
        url = res["audio"]["url"] if isinstance(res.get("audio"), dict) else res["audio_url"]["url"]
        bruta.write_bytes(requests.get(url, timeout=300).content)
        (pasta / f"{cod}-plano.json").write_text(json.dumps({"chunks": chunks}, ensure_ascii=False, indent=1), encoding="utf-8")
        print("bruta:", bruta.relative_to(RAIZ))

    if "--niveis" in opc:
        tmp = pasta / f"{cod}-tmp.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(bruta), "-ar", str(SR), "-ac", "2", "-af", f"apad=whole_dur={dur},atrim=0:{dur}", str(tmp)], check=True)
        _, x = wavfile.read(tmp)
        tmp.unlink()
        x = x.astype(np.float64) / 32768.0
        n = int(dur * SR)
        x = np.pad(x[:n], ((0, max(0, n - len(x))), (0, 0)))
        db = lambda y: 10 * np.log10(np.mean(y ** 2) + 1e-12)
        g = np.zeros(n)
        for c in linha["cenas"]:
            a, b = int(c["inicio"] / 30 * SR), min(n, int((c["inicio"] + c["duracao"]) / 30 * SR))
            seg = x[a:b]
            seg = seg[np.abs(seg).mean(1) > 1e-4]
            g[a:b] = cfg["niveis"][c["id"]] - (db(seg) if len(seg) else -60)
        g = uniform_filter1d(g, size=2 * SR)
        g -= g.max()
        y = x * (10 ** (g / 20))[:, None]
        y /= np.abs(y).max() / 0.89
        wavfile.write(pasta / f"{cod}-cenas.wav", SR, (y * 32767).astype(np.int16))
        print("com níveis por cena:", (pasta / f"{cod}-cenas.wav").relative_to(RAIZ))


if __name__ == "__main__":
    main()
