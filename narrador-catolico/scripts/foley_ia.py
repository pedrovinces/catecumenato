#!/usr/bin/env python3
"""Sonoplastia por cena gerada a partir do vídeo (MMAudio v2 no fal.ai; padrão aprovado no ep. 3 parte 1, 30/11).

Uso: python3 -I scripts/foley_ia.py <cod> [--refazer cena]
Lê roteiro/<cod>-trilha.json, campo "foley": {cena: "descrição em inglês dos sons da cena"}, e o vídeo mudo
out/<cod>-video-mudo.mp4 (renderizado, ou a imagem do vídeo final). Para cada cena (até 30 s por pedido; cena maior
é dividida), grava assets/sfx/foley-<cod>-<cena>.wav já com o silêncio dos congelamentos (trilhaMuda) e
acrescenta ao roteiro o efeito {"arquivo": "foley-<cod>-<cena>", "inicio": 0, "volume": -4} e o nome em
src/sfx-disponiveis.json. Custo: US$ 0,001 por segundo. A página do modelo diz "Commercial use permitted".
"""
import base64
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import time

import numpy as np
import requests
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FILA = "https://queue.fal.run"
MODELO = "fal-ai/mmaudio-v2"
H = {"Authorization": f"Key {os.environ.get('FAL_KEY') or 'proxy-injected'}", "Content-Type": "application/json"}  # FAL_KEY fora da nuvem; na nuvem o proxy injeta a chave
SR = 48000
NEG = "music, melody, singing, speech, voice, talking, narration"


def gerar(video: pathlib.Path, prompt: str, dur: float) -> np.ndarray:
    url = "data:video/mp4;base64," + base64.b64encode(video.read_bytes()).decode()
    r = requests.post(f"{FILA}/{MODELO}", headers=H, json={"video_url": url, "prompt": prompt, "negative_prompt": NEG, "duration": round(dur, 2), "num_steps": 25, "cfg_strength": 4.5}, timeout=180)
    r.raise_for_status()
    j = r.json()
    t0 = time.time()
    while requests.get(j["status_url"], headers=H, timeout=60).json().get("status") != "COMPLETED":
        if time.time() - t0 > 900:
            sys.exit("tempo esgotado no fal.ai")
        time.sleep(4)
    res = requests.get(j["response_url"], headers=H, timeout=120).json()
    with tempfile.TemporaryDirectory() as tmp:
        mp4 = pathlib.Path(tmp) / "f.mp4"
        mp4.write_bytes(requests.get(res["video"]["url"], timeout=300).content)
        wav = pathlib.Path(tmp) / "f.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-vn", "-ar", str(SR), "-ac", "2", str(wav)], check=True)
        _, x = wavfile.read(wav)
    return x.astype(np.float64) / 32768.0


def main():
    cod = sys.argv[1]
    refazer = set(sys.argv[sys.argv.index("--refazer") + 1 :]) if "--refazer" in sys.argv else set()
    cfg = json.loads((RAIZ / "roteiro" / f"{cod}-trilha.json").read_text(encoding="utf-8"))
    linha = json.loads((RAIZ / "out" / f"{cod}-linha-do-tempo.json").read_text(encoding="utf-8"))
    video = RAIZ / "out" / f"{cod}-video-mudo.mp4"
    for c in linha["cenas"]:
        dest = RAIZ / "assets" / "sfx" / f"foley-{cod}-{c['id']}.wav"
        if dest.exists() and c["id"] not in refazer:
            continue
        ini, d = c["inicio"] / 30, c["duracao"] / 30
        partes = int(np.ceil(d / 29.5))
        pedaco = d / partes
        sons = []
        with tempfile.TemporaryDirectory() as tmp:
            for k in range(partes):
                seg = pathlib.Path(tmp) / f"s{k}.mp4"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{ini + k * pedaco:.3f}", "-t", f"{pedaco:.3f}", "-i", str(video), "-vf", "scale=360:640", "-c:v", "libx264", "-crf", "30", "-an", str(seg)], check=True)
                sons.append(gerar(seg, cfg["foley"][c["id"]], pedaco)[: int(pedaco * SR)])
        x = np.concatenate(sons)[: int(d * SR)]
        f = min(len(x) // 2, int(0.15 * SR))
        r = np.linspace(0, 1, f)[:, None]
        x[:f] *= r
        x[-f:] *= r[::-1]
        mudo = np.ones(len(x))
        for m in linha["trilhaMuda"]:
            a, b = int((m["inicio"] - c["inicio"]) / 30 * SR), int((m["fim"] - c["inicio"]) / 30 * SR)
            if b > 0 and a < len(x):
                mudo[max(0, a) : min(len(x), b)] = 0
        x *= uniform_filter1d(mudo, size=int(0.3 * SR))[:, None]
        x /= max(1e-6, np.abs(x).max()) / 0.7
        wavfile.write(dest, SR, (x * 32767).astype(np.int16))
        print("sonoplastia:", dest.relative_to(RAIZ), f"{d:.1f} s")
    # efeitos no roteiro e lista de disponíveis
    rot = next(p for p in sorted((RAIZ / "roteiro").glob(f"{cod}-*.json")) if "cenas" in (d := json.loads(p.read_text(encoding="utf-8"))) and "slug" in d)
    d = json.loads(rot.read_text(encoding="utf-8"))
    for c in d["cenas"]:
        c["sfx"] = [s for s in c.get("sfx", []) if not s["arquivo"].startswith("foley-")]
        c["sfx"].append({"arquivo": f"foley-{cod}-{c['id']}", "inicio": 0, "volume": -4})
    rot.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lista = RAIZ / "src" / "sfx-disponiveis.json"
    nomes = set(json.loads(lista.read_text(encoding="utf-8"))) | {f"foley-{cod}-{c['id']}" for c in d["cenas"]}
    lista.write_text(json.dumps(sorted(nomes), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("roteiro e lista de efeitos atualizados")


if __name__ == "__main__":
    main()
