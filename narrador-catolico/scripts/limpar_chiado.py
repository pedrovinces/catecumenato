#!/usr/bin/env python3
"""Tira o chiado constante da sonoplastia gerada (MMAudio às vezes faz o "ar de igreja vazia" soar como chiado).

Uso: python3 -I scripts/limpar_chiado.py assets/sfx/foley-ep09-joelho.wav [...]
Porta de ruído espectral: o piso de cada faixa de frequência é a mediana do arquivo; o que fica perto dele
(ruído constante) é abaixado até 26 dB, e o que passa bem acima (passos, pancadas, tecido) fica intacto.
Regrava o arquivo no lugar (o original fica no histórico do Git). Pedido do autor em 02/01 (Ep. 07, parte 1).
"""
import sys

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import uniform_filter
from scipy.signal import istft, stft

for arq in sys.argv[1:]:
    sr, x = wavfile.read(arq)
    x = x.astype(np.float64) / 32768.0
    y = np.zeros_like(x)
    for ch in range(x.shape[1]):
        f, t, Z = stft(x[:, ch], sr, nperseg=2048, noverlap=1536)
        mag = np.abs(Z)
        piso = np.percentile(mag, 50, axis=1, keepdims=True)
        snr = mag / (piso + 1e-12)
        ganho = np.clip((snr - 1.8) / 3.0, 0, 1)  # até 1,8x o piso: some; a partir de 4,8x: intacto
        ganho = np.maximum(ganho, 10 ** (-26 / 20))
        ganho = uniform_filter(ganho, size=(3, 5))  # sem "água" nem chiado musical
        _, s = istft(Z * ganho, sr, nperseg=2048, noverlap=1536)
        y[:, ch] = s[: len(x)]
    wavfile.write(arq, sr, (np.clip(y, -1, 1) * 32767).astype(np.int16))
    print("limpo:", arq)
