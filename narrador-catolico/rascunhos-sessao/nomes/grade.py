import sys, pathlib, numpy as np, librosa, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/catecumenato/narrador-catolico/scripts")
import trocar_nomes_voz as t
from scipy.signal import fftconvolve, firwin2
from faster_whisper import WhisperModel
from resemblyzer import VoiceEncoder, preprocess_wav
enc = VoiceEncoder("cpu"); m = WhisperModel("medium", device="cpu", compute_type="int8")
P = pathlib.Path(sys.argv[1])
orig = t.ler(t.NARR)
o16 = librosa.resample(orig, orig_sr=48000, target_sr=16000)
emb = lambda y: enc.embed_utterance(preprocess_wav(librosa.resample(y, orig_sr=48000, target_sr=16000), source_sr=16000))
cos = lambda a, b: float(np.dot(a, b) / np.linalg.norm(a) / np.linalg.norm(b))
autor = enc.embed_utterance(preprocess_wav(np.concatenate([o16[50*16000:100*16000], o16[115*16000:150*16000]]), source_sr=16000))
for k in ["f1", "f2", "f3"]:
    fa, fb = t.FRASES[k]["frase"]; ref = orig[int(fa*48000):int(fb*48000)]
    pa, pb = t.PECAS[k]["fala"]
    sts = t.ler(P / f"sts-{k}.wav")
    fala = sts[int(pa*48000):int(pb*48000)]
    _, curva, f = t.eq_igualar(fala, ref)
    fir = firwin2(1025, f / 24000, 10 ** (curva / 20))
    f0o, f0p = t.f0_mediana(ref), t.f0_mediana(fala)
    st_full = float(np.clip(12*np.log2(f0o/f0p), -4, 4))
    est = (t.FRASES[k]["ancora"]-fa)/(t.PECAS[k]["ancora"]-pa) if t.FRASES[k]["ancora"] else (fb-fa)/(pb-pa)
    est = float(np.clip(est, 0.92, 1.08))
    print(f"{k}: tom total {st_full:+.1f} st, ritmo {est:.3f}; gravação {cos(autor, emb(ref)):.3f}")
    for nome, eq, st, e in [("bruta", 0, 0, 1), ("só EQ", 1, 0, 1), ("só ritmo", 0, 0, est), ("tom metade", 0, st_full/2, 1),
                            ("tom total", 0, st_full, 1), ("ritmo+tom metade", 0, st_full/2, est), ("tudo", 1, st_full, est)]:
        y = fftconvolve(sts, fir, mode="same") if eq else sts
        y = t.rubberband(y, e, st)
        seg = y[int(pa*e*48000):int(pb*e*48000)]
        segs, _ = m.transcribe(librosa.resample(seg, orig_sr=48000, target_sr=16000).astype(np.float32), language="pt")
        print(f"   {nome:17s} semelhança {cos(autor, emb(seg)):.3f} | {' '.join(s.text.strip() for s in segs)}")
