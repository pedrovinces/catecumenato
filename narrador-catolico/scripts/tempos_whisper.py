#!/usr/bin/env python3
"""Corrige os tempos das palavras com a transcrição do faster-whisper onde o alinhamento por DTW escorregou.

Uso: python3 -I scripts/tempos_whisper.py <codigo> [--limite 0.2]
(depois de sincronizar.py e refinar_tempos.py, ANTES de acelerar.py; depois rodar acelerar.py de novo)

Lição do Ep. 04 (Natal, 07/12): o DTW contra a faixa-guia adiantou em até 1,5 s as palavras da virada da
abertura para "Primeiro: Jesus não veio a passeio"; a energia do áudio confirmou o tempo da transcrição.
1. Transcreve a narração 1x tratada ("audio.original") com o faster-whisper (modelo medium, CPU) e guarda as
   palavras em roteiro/<codigo>-palavras-whisper.json (reaproveitado se já existir).
2. Casa as palavras do roteiro com as transcritas (texto normalizado, sem acento nem pontuação; difflib).
3. Palavra casada cujo início difere mais que --limite: passa a começar no início transcrito, encostado na
   borda de voz mais próxima (até 0,15 s); termina no fim transcrito, sem invadir a palavra seguinte.
4. Palavras não casadas entre duas âncoras são redistribuídas no intervalo, na proporção das durações antigas.
5. Início e fim de cada cena acompanham a primeira e a última palavra.
Grava roteiro/<codigo>-timestamps-1x.json (o acelerar.py parte dele) e roteiro/<codigo>-timestamps.json.
"""
import difflib
import json
import pathlib
import re
import sys
import unicodedata

import librosa
import numpy as np

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFD", s.lower()).encode("ascii", "ignore").decode())


def roteiro_de(codigo: str):
    for p in sorted((RAIZ / "roteiro").glob(f"{codigo}-*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if isinstance(d, dict) and "cenas" in d and "slug" in d:
            return d
    sys.exit(f"roteiro de {codigo} não encontrado")


def main():
    codigo = sys.argv[1]
    limite = float(sys.argv[sys.argv.index("--limite") + 1]) if "--limite" in sys.argv else 0.2
    rot = roteiro_de(codigo)
    audio = RAIZ / "assets" / (rot["audio"].get("original") or rot["audio"]["narracao"])
    y, _ = librosa.load(audio, sr=16000, mono=True)
    cache = RAIZ / "roteiro" / f"{codigo}-palavras-whisper.json"
    if cache.exists():
        W = json.loads(cache.read_text(encoding="utf-8"))
    else:
        from faster_whisper import WhisperModel

        m = WhisperModel("medium", device="cpu", compute_type="int8")
        segs, _ = m.transcribe(y.astype(np.float32), language="pt", word_timestamps=True, beam_size=5)
        W = [{"palavra": w.word.strip(), "inicio": round(w.start, 3), "fim": round(w.end, 3)} for s in segs for w in s.words]
        cache.write_text(json.dumps(W, ensure_ascii=False, indent=1), encoding="utf-8")
    # bordas de voz (início de cada trecho falado), janelas de 10 ms
    r = librosa.feature.rms(y=y, frame_length=512, hop_length=160)[0]
    db = 20 * np.log10(r + 1e-6)
    voz = db > db.max() - 38
    onsets = np.array([k * 0.01 for k in range(1, len(voz)) if voz[k] and not voz[k - 1]])

    arq1x = RAIZ / "roteiro" / f"{codigo}-timestamps-1x.json"
    ts = json.loads(arq1x.read_text(encoding="utf-8"))
    P = ts["palavras"]
    a = [norm(p["texto"]) for p in P]
    b = [norm(w["palavra"]) for w in W]
    pares = {}
    for blk in difflib.SequenceMatcher(a=a, b=b, autojunk=False).get_matching_blocks():
        for k in range(blk.size):
            if a[blk.a + k]:
                pares[blk.a + k] = blk.b + k
    antigos = [(p["inicio"], p["fim"]) for p in P]
    ancora = [False] * len(P)
    corrigidas = 0
    for i, j in pares.items():
        ini_w = W[j]["inicio"]
        if abs(P[i]["inicio"] - ini_w) <= limite:
            ancora[i] = True
            continue
        if len(onsets):
            k = int(np.argmin(np.abs(onsets - ini_w)))
            if abs(onsets[k] - ini_w) <= 0.15:
                ini_w = float(onsets[k])
        dur = max(0.08, W[j]["fim"] - W[j]["inicio"])
        P[i]["inicio"], P[i]["fim"] = round(ini_w, 3), round(ini_w + dur, 3)
        ancora[i] = True
        corrigidas += 1
    # não casadas entre âncoras: redistribui na proporção das durações antigas
    i = 0
    while i < len(P):
        if ancora[i]:
            i += 1
            continue
        j = i
        while j < len(P) and not ancora[j]:
            j += 1
        de = P[i - 1]["fim"] if i > 0 else antigos[i][0]
        ate = P[j]["inicio"] if j < len(P) else antigos[j - 1][1]
        pesos = [max(0.05, antigos[k][1] - antigos[k][0]) for k in range(i, j)]
        tot = sum(pesos)
        t = de
        for k, w in zip(range(i, j), pesos):
            d = (ate - de) * w / tot if ate > de else w
            P[k]["inicio"], P[k]["fim"] = round(t, 3), round(t + d, 3)
            t += d
        i = j
    # nenhuma palavra invade a seguinte
    for k in range(len(P) - 1):
        if P[k]["fim"] > P[k + 1]["inicio"]:
            P[k]["fim"] = round(max(P[k]["inicio"] + 0.04, P[k + 1]["inicio"] - 0.01), 3)
    for c in ts["cenas"]:
        ws = [p for p in P if p["cena"] == c["id"]]
        if ws:
            c["inicio"], c["fim"] = round(ws[0]["inicio"], 3), round(ws[-1]["fim"], 3)
    ts["fonte"] = "narracao-alinhada+pausas+whisper"
    ts["metodo"] = ts.get("metodo", "") + " + correção pelos inícios do faster-whisper onde o DTW escorregou (scripts/tempos_whisper.py)"
    arq1x.write_text(json.dumps(ts, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{codigo}: {len(pares)} de {len(P)} palavras casadas com a transcrição; {corrigidas} corrigidas (limite {limite} s)")
    for c in ts["cenas"]:
        print(f"  {c['id']:10s} {c['inicio']:7.2f} a {c['fim']:7.2f}")
    print("agora rode: python3 -I scripts/acelerar.py", codigo, "<fator>")


if __name__ == "__main__":
    main()
