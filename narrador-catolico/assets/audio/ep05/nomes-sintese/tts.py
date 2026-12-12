#!/usr/bin/env python3
"""Teste A (autorizado pelo autor em 09/12): 3 frases x 3 tomadas no Chatterbox multilíngue do fal.ai,
com a voz do próprio autor (12 s da narração do Ep. 4) como referência. 9 chamadas."""
import base64
import json
import os
import pathlib
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests

AQUI = pathlib.Path(__file__).resolve().parent
FILA = "https://queue.fal.run"
MODELO = "fal-ai/chatterbox/text-to-speech/multilingual"
H = {"Authorization": f"Key {os.environ.get('FAL_KEY') or 'proxy-injected'}", "Content-Type": "application/json"}  # FAL_KEY fora da nuvem; na nuvem o proxy injeta a chave

FRASES = {
    "f1": "Até o tio largou o pavê. Aí a madrinha dele, a Priscila, largou o garfo.",
    "f2": "Detalhe: ela e o Leandro, o padrinho, coordenam o catecumenato da paróquia.",
    "f3": "Aí o Leandro pegou o Menino, que esperava a meia-noite guardado na gaveta.",
}
TOMADAS = {
    "a": {"exaggeration": 0.5, "cfg_scale": 0.5, "temperature": 0.8, "seed": 11},
    "b": {"exaggeration": 0.7, "cfg_scale": 0.4, "temperature": 0.8, "seed": 22},
    "c": {"exaggeration": 0.5, "cfg_scale": 0.3, "temperature": 0.7, "seed": 33},
}
REF = "data:audio/mpeg;base64," + base64.b64encode((AQUI / "ref-autor.mp3").read_bytes()).decode()


def gerar(chave):
    f, t = chave
    saida = AQUI / f"tts-{f}-{t}.wav"
    if saida.exists():
        return chave, "já existe"
    corpo = {"text": FRASES[f], "voice": REF, "custom_audio_language": "portuguese", **TOMADAS[t]}
    r = requests.post(f"{FILA}/{MODELO}", headers=H, json=corpo, timeout=180)
    if r.status_code >= 400:
        return chave, f"recusado {r.status_code} {r.text[:400]}"
    j = r.json()
    t0 = time.time()
    while True:
        s = requests.get(j["status_url"], headers=H, timeout=60).json().get("status")
        if s == "COMPLETED" or time.time() - t0 > 600:
            break
        time.sleep(3)
    rr = requests.get(j["response_url"], headers=H, timeout=120)
    if rr.status_code >= 400:
        return chave, f"falhou {rr.status_code} {rr.text[:400]}"
    res = rr.json()
    url = res["audio"]["url"]
    bruto = AQUI / f"tts-{f}-{t}{pathlib.Path(url.split('?')[0]).suffix or '.wav'}"
    bruto.write_bytes(requests.get(url, timeout=300).content)
    (AQUI / f"tts-{f}-{t}.json").write_text(json.dumps({"pedido": j.get("request_id"), "resposta": res}, ensure_ascii=False))
    return chave, f"ok {bruto.name}"


if __name__ == "__main__":
    so = sys.argv[1:]  # ex.: f1:a para testar uma só
    chaves = [(f, t) for f in FRASES for t in TOMADAS if not so or f"{f}:{t}" in so]
    with ThreadPoolExecutor(3) as ex:
        for chave, msg in ex.map(gerar, chaves):
            print(chave, msg, flush=True)
