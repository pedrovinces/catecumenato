#!/usr/bin/env python3
"""Efeito sonoro avulso gerado por IA (ElevenLabs Sound Effects v2 no fal.ai), para um som preciso preso a um quadro.

Uso: python3 -I scripts/sfx_ia.py <nome> "<descrição em inglês>" <segundos> [--influencia 0.6]

Quando a sonoplastia da cena (foley_ia.py, MMAudio) não acerta um som pontual, ele é feito à parte aqui e entra no
roteiro como sfx com gatilho e deslocamento (Ep. 04, 07/12: o garfo batendo no prato e o fungado da Priscila; o
autor pediu "pode usar IA para sintetizar"). O silêncio do começo é cortado (o som começa no ataque, para cair no
quadro do gatilho), o arquivo sai em assets/sfx/<nome>.wav (48 kHz, estéreo, pico em -3 dBFS, como os de sfx.py)
e o nome entra em src/sfx-disponiveis.json.
Custo: US$ 0,002 por segundo pedido. Regra do autor: NADA no fal.ai sem autorização prévia (ver CLAUDE.md).
"""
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

RAIZ = pathlib.Path(__file__).resolve().parent.parent
FILA = "https://queue.fal.run"
MODELO = "fal-ai/elevenlabs/sound-effects/v2"
H = {"Authorization": f"Key {os.environ.get('FAL_KEY') or 'proxy-injected'}", "Content-Type": "application/json"}  # FAL_KEY fora da nuvem; na nuvem o proxy injeta a chave
SR = 48000


def main():
    args = sys.argv[1:]
    infl = 0.6
    if "--influencia" in args:
        i = args.index("--influencia")
        infl = float(args[i + 1])
        del args[i:i + 2]
    nome, texto, dur = args[0], args[1], float(args[2])
    print(f"{nome}: {dur:.1f} s, até US$ {dur * 0.002:.3f}")
    r = requests.post(f"{FILA}/{MODELO}", headers=H, json={"text": texto, "duration_seconds": dur, "prompt_influence": infl,
                                                           "output_format": "mp3_44100_192"}, timeout=120)
    r.raise_for_status()
    j = r.json()
    t0 = time.time()
    while requests.get(j["status_url"], headers=H, timeout=60).json().get("status") != "COMPLETED":
        if time.time() - t0 > 600:
            sys.exit("tempo esgotado no fal.ai")
        time.sleep(2)
    url = requests.get(j["response_url"], headers=H, timeout=60).json()["audio"]["url"]
    mp3 = requests.get(url, timeout=120).content
    bruto = RAIZ / "assets" / "sfx" / "ia" / f"{nome}.mp3"
    bruto.parent.mkdir(parents=True, exist_ok=True)
    bruto.write_bytes(mp3)  # o original do modelo, para conferência
    with tempfile.TemporaryDirectory() as tmp:
        wav = pathlib.Path(tmp) / "s.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(bruto), "-ar", str(SR), "-ac", "2", str(wav)], check=True)
        _, a = wavfile.read(wav)
    a = a.astype(np.float64) / 32768
    # corta o silêncio do começo: o som começa 5 ms antes do primeiro trecho acima de -30 dB do pico
    env = np.abs(a).max(1)
    acima = np.where(env > env.max() * 10 ** (-30 / 20))[0]
    ini = max(0, int(acima[0]) - int(0.005 * SR)) if len(acima) else 0
    a = a[ini:]
    a[: int(0.003 * SR)] *= np.linspace(0, 1, int(0.003 * SR))[:, None]
    a *= 10 ** (-3 / 20) / max(1e-9, np.abs(a).max())
    destino = RAIZ / "assets" / "sfx" / f"{nome}.wav"
    wavfile.write(destino, SR, (a * 32767).astype(np.int16))
    lista = RAIZ / "src" / "sfx-disponiveis.json"
    nomes = set(json.loads(lista.read_text(encoding="utf-8"))) | {nome}
    lista.write_text(json.dumps(sorted(nomes), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"ok {destino.relative_to(RAIZ)}: {len(a) / SR:.2f} s (cortados {ini / SR:.3f} s de silêncio no começo)")


if __name__ == "__main__":
    main()
