#!/usr/bin/env python3
"""Mede a qualidade de arquivos de voz: ruído de fundo, nível, faixa de frequência, chiado e nota DNSMOS (P.835).

Uso: python3 -I medir_voz.py <modelo sig_bak_ovr.onnx> <rótulo=arquivo> [...]
"""
import subprocess
import sys
import tempfile
import pathlib

import numpy as np
import onnxruntime as ort
import soundfile as sf


def carregar(caminho: str, sr: int) -> np.ndarray:
    with tempfile.TemporaryDirectory() as tmp:
        w = pathlib.Path(tmp) / "x.wav"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", caminho, "-ac", "1", "-ar", str(sr), "-c:a", "pcm_f32le", str(w)], check=True)
        x, _ = sf.read(w, dtype="float32")
    return x


def dnsmos(sess, x16: np.ndarray) -> tuple[float, float, float]:
    fs, L = 16000, 9.01
    n = int(L * fs)
    a = x16.copy()
    while len(a) < n:
        a = np.append(a, a)
    hops = int(np.floor(len(a) / fs) - L) + 1
    p_ovr = np.poly1d([-0.06766283, 1.11546468, 0.04602535])
    p_sig = np.poly1d([-0.08397278, 1.22083953, 0.0052439])
    p_bak = np.poly1d([-0.13166888, 1.60915514, -0.39604546])
    s, b, o = [], [], []
    for i in range(hops):
        seg = a[i * fs: i * fs + n]
        if len(seg) < n:
            continue
        sig, bak, ovr = sess.run(None, {"input_1": seg.astype("float32")[None, :]})[0][0]
        s.append(p_sig(sig)); b.append(p_bak(bak)); o.append(p_ovr(ovr))
    return float(np.mean(s)), float(np.mean(b)), float(np.mean(o))


def medidas(x: np.ndarray, sr: int) -> dict:
    q = int(0.02 * sr)
    fr = x[: len(x) // q * q].reshape(-1, q)
    rms = np.sqrt((fr ** 2).mean(axis=1) + 1e-12)
    db = 20 * np.log10(rms)
    voz = db > np.percentile(db, 60)
    pausa = db < np.percentile(db, 8)
    spec = np.abs(np.fft.rfft(fr * np.hanning(q), axis=1)) ** 2
    f = np.fft.rfftfreq(q, 1 / sr)
    sv = spec[voz].mean(axis=0)
    cum = np.cumsum(sv) / sv.sum()
    banda = lambda a, b: 10 * np.log10(sv[(f >= a) & (f < b)].sum() / sv.sum() + 1e-12)
    return {
        "ruido_dBFS": float(np.percentile(db, 5)),
        "voz_dBFS": float(np.percentile(db, 95)),
        "snr_dB": float(np.percentile(db, 95) - np.percentile(db, 5)),
        "rolloff99_Hz": float(f[np.searchsorted(cum, 0.99)]),
        "grave_80_250_dB": banda(80, 250),
        "lama_250_500_dB": banda(250, 500),
        "presenca_2k_5k_dB": banda(2000, 5000),
        "chiado_5k_10k_dB": banda(5000, 10000),
        "ar_10k_16k_dB": banda(10000, 16000),
        "ruido_pausa_10k_dB": float(10 * np.log10(spec[pausa][:, f > 8000].mean() + 1e-20)),
    }


def main():
    sess = ort.InferenceSession(sys.argv[1], providers=["CPUExecutionProvider"])
    for arg in sys.argv[2:]:
        rot, cam = arg.split("=", 1)
        x48 = carregar(cam, 48000)
        x16 = carregar(cam, 16000)
        m = medidas(x48, 48000)
        s, b, o = dnsmos(sess, x16)
        print(f"{rot:28s} dur {len(x48)/48000:6.1f}s | DNSMOS voz {s:.2f} fundo {b:.2f} geral {o:.2f} | "
              f"ruído {m['ruido_dBFS']:6.1f} voz {m['voz_dBFS']:6.1f} SNR {m['snr_dB']:5.1f} | "
              f"grave {m['grave_80_250_dB']:5.1f} lama {m['lama_250_500_dB']:5.1f} presença {m['presenca_2k_5k_dB']:5.1f} "
              f"chiado {m['chiado_5k_10k_dB']:5.1f} ar {m['ar_10k_16k_dB']:5.1f} | rolloff {m['rolloff99_Hz']:6.0f}", flush=True)


if __name__ == "__main__":
    main()
