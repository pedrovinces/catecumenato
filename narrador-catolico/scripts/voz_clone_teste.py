#!/usr/bin/env python3
"""Uso: python3 -I scripts/voz_clone_teste.py <pasta> [--so-conversao tomada1,tomada2,...]

Ep. 07, amostra de ~20 s da abertura com a voz clonada do autor (autorizada por ele em 28/12, até US$ 0,10). Pasta com ref.mp3.
1) 3 tomadas por frase no Chatterbox multilíngue; 2) a tomada escolhida de cada frase passa no Chatterbox HD (48 kHz)."""
import pathlib
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import requests
from scipy.io import wavfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import voz_chatter as vc  # noqa: E402

P = pathlib.Path(sys.argv[1])
M = "fal-ai/chatterbox/text-to-speech/multilingual"
FRASES = {
    "f1": "Pense rápido: qual joelho vai ao chão na igreja, o direito ou o esquerdo?",
    "f2": "Três... dois... um... O direito! Até tocar o chão.",
    "f3": "E aí, acertou? Então fica comigo, que a gente vai falar de sete momentos da missa, e no último tem uma palavra que você não deve dizer, e muita gente fala.",
}
TOMADAS = [(0.5, 0.7, 11), (0.7, 0.8, 22), (0.9, 0.8, 33)]  # expressividade, temperatura, semente
ref = vc.data_uri(P / "ref.mp3")


def tts(a):
    f, k = a
    e, t, s = TOMADAS[k]
    j = requests.post(f"{vc.FILA}/{M}", headers=vc.H, timeout=120, json={"text": FRASES[f], "voice": ref, "custom_audio_language": "portuguese", "exaggeration": e, "temperature": t, "cfg_scale": 0.5, "seed": s})
    if j.status_code >= 400:
        return f"{f}{k}: {j.status_code} {j.text[:300]}"
    j = j.json()
    for _ in range(150):
        if requests.get(j["status_url"], headers=vc.H, timeout=60).json().get("status") == "COMPLETED":
            break
        time.sleep(3)
    r = requests.get(j["response_url"], headers=vc.H, timeout=120)
    if r.status_code >= 400:
        return f"{f}{k}: {r.status_code} {r.text[:300]}"
    b = P / f"{f}-{k}.bruto"
    b.write_bytes(requests.get(r.json()["audio"]["url"], timeout=300).content)
    wavfile.write(P / f"{f}-{k}.wav", vc.SR, vc.ler(b).astype(np.float32))
    return f"{f}-{k} ok"


if "--so-conversao" in sys.argv:
    for n in sys.argv[sys.argv.index("--so-conversao") + 1].split(","):
        wavfile.write(P / f"hd-{n}.wav", vc.SR, vc.converter(vc.ler(P / f"{n}.wav"), ref).astype(np.float32))
        print("hd", n)
else:
    with ThreadPoolExecutor(5) as ex:
        print("\n".join(ex.map(tts, [(f, k) for f in FRASES for k in range(3)])))
