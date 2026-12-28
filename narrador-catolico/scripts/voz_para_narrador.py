#!/usr/bin/env python3
"""Uso: python3 -I scripts/voz_para_narrador.py <cod> <gravação limpa.wav> [--ref arquivo.mp3] [--saida nome.wav] [--ate segundos] [--trecho ini:fim arquivo.wav]

Passa a gravação de quem leu (entonação, ritmo e pausas dela) para o timbre do narrador (Gustavo), no Chatterbox HD
speech-to-speech (US$ 0,02/min). SÓ com autorização do Gustavo para o episódio: Ep. 07, partes 1 e 2 (ep09 e ep10), dada em
28/12. Trechos de 12 a 25 s cortados nas pausas e recolocados no lugar: a duração sai idêntica."""
import pathlib
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy.io import wavfile

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import voz_chatter as vc  # noqa: E402

AUTORIZADOS = {"ep09", "ep10"}
cod, fonte = sys.argv[1], pathlib.Path(sys.argv[2])
if cod not in AUTORIZADOS:
    sys.exit(f"{cod}: sem autorização registrada do Gustavo para usar a voz dele; perguntar ao autor antes")
op = lambda n, p: sys.argv[sys.argv.index(n) + 1] if n in sys.argv else p
ref = vc.data_uri(pathlib.Path(op("--ref", str(vc.REF))))
x = vc.ler(fonte)[: int(float(op("--ate", "1e5")) * vc.SR)]
if "--trecho" in sys.argv:  # nova tentativa de um trecho (cortar em pausas); grava o pedaço convertido em arquivo.wav
    k = sys.argv.index("--trecho"); a, b = (float(v) for v in sys.argv[k + 1].split(":")); t = x[int(a * vc.SR): int(b * vc.SR)]
    c = vc.converter(t, ref); c = np.pad(c, (0, max(0, len(t) - len(c))))[: len(t)]
    c *= np.sqrt(np.mean(t ** 2)) / np.sqrt(np.mean(c ** 2))
    wavfile.write(sys.argv[k + 2], vc.SR, c.astype(np.float32)); print("trecho", a, b); sys.exit()
dur, meios, cortes = len(x) / vc.SR, vc.pausas(fonte), [0.0]
while dur - cortes[-1] > 25:
    c = [t for t in meios if cortes[-1] + 12 < t < cortes[-1] + 25]
    cortes.append(c[-1] if c else cortes[-1] + 25)
cortes.append(dur)
tr = [x[int(p * vc.SR): int(q * vc.SR)] for p, q in zip(cortes, cortes[1:])]
with ThreadPoolExecutor(4) as ex:
    conv = list(ex.map(lambda t: vc.converter(t, ref), tr))
y, rms = np.zeros_like(x), lambda v: np.sqrt(np.mean(v ** 2)) + 1e-9
for p, a, b in zip(cortes, tr, conv):
    i = int(p * vc.SR); n = min(len(a), len(b), len(y) - i)
    y[i: i + n] = b[:n] * rms(a) / rms(b[:n])
y /= max(1.0, np.abs(y).max() / 0.98)
saida = RAIZ / "assets/audio" / cod / op("--saida", "narracao-gustavo.wav")
wavfile.write(saida, vc.SR, (y * 32767).astype(np.int16))
print(saida, f"{dur:.1f} s, {len(tr)} trechos")
