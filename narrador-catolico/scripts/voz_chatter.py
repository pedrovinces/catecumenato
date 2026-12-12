#!/usr/bin/env python3
"""Narração recriada pelo Chatterbox HD (Resemble AI, no fal.ai), escolhida pelo autor em 30/11 ("ficou perfeito").

Uso: python3 -I scripts/voz_chatter.py <cod>

O modelo "regrava" a narração em 48 kHz com a voz do autor: segue a interpretação, as pausas e o tempo da
gravação e usa como timbre a referência fixa assets/voz/referencia-narrador.mp3 (14 s do ep. 3; a mesma em todos
os episódios, para a voz não mudar de um para outro). A Resemble põe uma marca d'água inaudível no áudio.
- Fonte: "audio.original" do roteiro (a narração 1x aprovada; no ep. 2, a versão com realce por IA).
- A fonte é cortada em trechos de 12 a 25 s nas pausas (o modelo recusa o áudio inteiro); cada trecho convertido
  volta exatamente para a posição do original, com o mesmo nível, então tempos, legendas e cortes continuam valendo.
- Saída: assets/audio/<cod>/narracao-chatter.wav e narracao-chatter-<fator>x.wav (atempo, o mesmo de sempre).
  O roteiro passa a apontar para elas; as anteriores ficam em "original_anterior"/"narracao_anterior".
- Custo: US$ 0,02 por minuto de áudio. Depois: bash scripts/final.sh <cod> --so-audio
"""
import base64
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests
from scipy.io import wavfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FILA = "https://queue.fal.run"
MODELO = "resemble-ai/chatterboxhd/speech-to-speech"
H = {"Authorization": f"Key {os.environ.get('FAL_KEY') or 'proxy-injected'}", "Content-Type": "application/json"}  # FAL_KEY fora da nuvem; na nuvem o proxy injeta a chave
SR = 48000
REF = RAIZ / "assets" / "voz" / "referencia-narrador.mp3"


def ler(caminho: pathlib.Path) -> np.ndarray:
    with tempfile.TemporaryDirectory() as tmp:
        w = pathlib.Path(tmp) / "x.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(caminho), "-ar", str(SR), "-ac", "1", "-c:a", "pcm_f32le", str(w)], check=True)
        return wavfile.read(w)[1].astype(np.float64)


def data_uri(caminho: pathlib.Path) -> str:
    return "data:audio/mpeg;base64," + base64.b64encode(caminho.read_bytes()).decode()


def converter(trecho: np.ndarray, ref_uri: str) -> np.ndarray:
    with tempfile.TemporaryDirectory() as tmp:
        w = pathlib.Path(tmp) / "t.wav"
        mp3 = pathlib.Path(tmp) / "t.mp3"
        wavfile.write(w, SR, (trecho * 32767).astype(np.int16))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(w), "-c:a", "libmp3lame", "-b:a", "192k", str(mp3)], check=True)
        corpo = {"source_audio_url": data_uri(mp3), "target_voice_audio_url": ref_uri, "high_quality_audio": True}
        for tentativa in range(4):
            r = requests.post(f"{FILA}/{MODELO}", headers=H, json=corpo, timeout=180)
            r.raise_for_status()
            j = r.json()
            t0 = time.time()
            while requests.get(j["status_url"], headers=H, timeout=60).json().get("status") != "COMPLETED":
                if time.time() - t0 > 900:
                    break
                time.sleep(4)
            rr = requests.get(j["response_url"], headers=H, timeout=120)
            if rr.status_code < 400:
                url = rr.json()["audio"]["url"]
                saida = pathlib.Path(tmp) / ("s" + pathlib.Path(url.split("?")[0]).suffix)
                saida.write_bytes(requests.get(url, timeout=300).content)
                return ler(saida)
            time.sleep(5 * (tentativa + 1))
        sys.exit(f"fal.ai recusou o trecho: {rr.status_code} {rr.text[:300]}")


def pausas(caminho: pathlib.Path) -> list[float]:
    o = subprocess.run(["ffmpeg", "-i", str(caminho), "-af", "silencedetect=n=-40dB:d=0.25", "-f", "null", "-"], capture_output=True, text=True).stderr
    ini = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", o)]
    fim = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", o)]
    return [(a + b) / 2 for a, b in zip(ini, fim)]


def main():
    cod = sys.argv[1]
    rot = next(p for p in sorted((RAIZ / "roteiro").glob(f"{cod}-*.json")) if "cenas" in (d := json.loads(p.read_text(encoding="utf-8"))) and "slug" in d)
    d = json.loads(rot.read_text(encoding="utf-8"))
    a = d["audio"]
    fonte_rel = a["original_anterior"] if "chatter" in a["original"] else a["original"]
    narr_rel = a["narracao_anterior"] if "chatter" in a["narracao"] else a["narracao"]
    m = re.search(r"-(\d+(?:\.\d+)?)x\.wav$", narr_rel)
    fator = float(m.group(1)) if m else 1.0
    fonte = RAIZ / "assets" / fonte_rel
    x = ler(fonte)
    dur = len(x) / SR
    meios = pausas(fonte)
    cortes = [0.0]
    while dur - cortes[-1] > 25:
        cand = [t for t in meios if cortes[-1] + 12 < t < cortes[-1] + 25]
        cortes.append(cand[-1] if cand else cortes[-1] + 25)
    cortes.append(dur)
    trechos = [x[int(p * SR) : int(q * SR)] for p, q in zip(cortes, cortes[1:])]
    print(f"{cod}: {fonte_rel}, {dur:.1f} s em {len(trechos)} trechos; fator {fator:g}x")
    ref_uri = data_uri(REF)
    with ThreadPoolExecutor(max_workers=4) as ex:
        convertidos = list(ex.map(lambda t: converter(t, ref_uri), trechos))
    y = np.zeros_like(x)
    for p, orig, novo in zip(cortes, trechos, convertidos):
        i = int(p * SR)
        n = min(len(orig), len(novo), len(y) - i)
        ganho = np.sqrt(np.mean(orig ** 2)) / (np.sqrt(np.mean(novo[:n] ** 2)) + 1e-9)
        y[i : i + n] = novo[:n] * ganho
        print(f"  {p:6.1f} s: {len(orig) / SR:5.2f} s → {len(novo) / SR:5.2f} s")
    y /= max(1.0, np.abs(y).max() / 0.98)
    pasta = fonte.parent
    saida = pasta / "narracao-chatter.wav"
    wavfile.write(saida, SR, (y * 32767).astype(np.int16))
    rel = str(saida.relative_to(RAIZ / "assets"))
    if fator != 1:
        acel = pasta / f"narracao-chatter-{fator:g}x.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(saida), "-af", f"atempo={fator}", "-c:a", "pcm_s16le", str(acel)], check=True)
        rel_n = str(acel.relative_to(RAIZ / "assets"))
    else:
        rel_n = rel
    a["original_anterior"], a["narracao_anterior"] = fonte_rel, narr_rel
    a["original"], a["narracao"] = rel, rel_n
    rot.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"pronto: {rel} e {rel_n}; roteiro atualizado")


if __name__ == "__main__":
    main()
