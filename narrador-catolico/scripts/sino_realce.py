#!/usr/bin/env python3
"""Estende a cauda do sino único do realce da auréola (assets/sfx/vinheta-amen-realce.wav) até o último quadro.

Uso: python3 -I scripts/sino_realce.py

O sino aprovado (G7, 3136 Hz, entra 2,62 s depois do Amém) tinha só 1,6 s e era cortado ainda soando, 17 dB abaixo
do pico; o autor ouviu o fim "abrupto". Depois de ~0,5 s os parciais agudos já sumiram e o que soa é o fundamental,
uma senoide que decai: aqui ela é medida por canal (amplitude, fase e decaimento, entre 0,6 e 1,2 s depois do ataque)
e continuada no mesmo ritmo, com troca suave (0,2 s) a partir de 1,0 s. O começo do sino fica idêntico ao aprovado.
O arquivo passa a ter 5,2 s (do Amém ao último quadro nos ep. 2, 3 e 4), o sino soa sozinho depois do coro e chega a
zero no fim, com um cosseno nos últimos 0,8 s.
"""
import pathlib

import numpy as np
import soundfile as sf

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SFX = RAIZ / "assets" / "sfx"
F0, ATAQUE, DURACAO = 3136.0, 2.62, 5.2


def main():
    coro, sr = sf.read(SFX / "vinheta-amen.wav", always_2d=True)
    atual, _ = sf.read(SFX / "vinheta-amen-realce.wav", always_2d=True)
    n_coro = len(coro)
    sino = atual[:n_coro] - coro  # o sino aprovado, isolado
    n = int(round(DURACAO * sr))
    t0 = int(ATAQUE * sr)
    t = (np.arange(n) - t0) / sr
    novo = np.zeros((n, 2))
    a, b = int((ATAQUE + 0.6) * sr), int((ATAQUE + 1.2) * sr)
    for c in range(2):
        seg = sino[a:b, c]
        ts = t[a:b]
        # decaimento: inclinação do log da envelope RMS em janelas de 20 ms
        w = int(0.02 * sr)
        rms = np.array([np.sqrt(np.mean(seg[i:i + w] ** 2)) for i in range(0, len(seg) - w, w)])
        tc = np.array([ts[i + w // 2] for i in range(0, len(seg) - w, w)])
        k = -np.polyfit(tc, np.log(rms), 1)[0]
        # amplitude e fase por mínimos quadrados sobre a senoide já amortecida
        base = np.exp(-k * ts)
        M = np.stack([base * np.sin(2 * np.pi * F0 * ts), base * np.cos(2 * np.pi * F0 * ts)], 1)
        (p, q), *_ = np.linalg.lstsq(M, seg, rcond=None)
        resto = np.sqrt(np.mean((seg - M @ np.array([p, q])) ** 2)) / np.sqrt(np.mean(seg ** 2))
        print(f"canal {c}: decaimento {k:.2f}/s (tau {1 / k:.2f} s), resíduo do ajuste {resto:.1%}")
        tt = np.maximum(t, 0)
        cauda = np.exp(-k * tt) * (p * np.sin(2 * np.pi * F0 * tt) + q * np.cos(2 * np.pi * F0 * tt))
        cauda[: t0] = 0
        x = np.zeros(n)
        x[:n_coro] = sino[:, c]
        i0, i1 = int((ATAQUE + 1.0) * sr), int((ATAQUE + 1.2) * sr)
        mistura = np.ones(n)
        mistura[:i0] = 0
        mistura[i0:i1] = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, i1 - i0))
        novo[:, c] = x * (1 - mistura) + cauda * mistura
    r = int(0.8 * sr)
    novo[-r:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, r)))[:, None]
    saida = np.zeros((n, 2))
    saida[:n_coro] = coro
    saida += novo
    pico = np.abs(saida).max()
    sf.write(SFX / "vinheta-amen-realce.wav", saida, sr, subtype="PCM_16")
    print(f"assets/sfx/vinheta-amen-realce.wav: {n / sr:.2f} s, pico {20 * np.log10(pico):.1f} dBFS")


if __name__ == "__main__":
    main()
