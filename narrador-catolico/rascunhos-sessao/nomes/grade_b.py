import sys, pathlib, numpy as np, librosa, warnings
warnings.filterwarnings("ignore")
sys.path.insert(0, "/home/user/catecumenato/narrador-catolico/scripts")
import trocar_nomes_voz as t
from faster_whisper import WhisperModel
from resemblyzer import VoiceEncoder, preprocess_wav
enc = VoiceEncoder("cpu"); m = WhisperModel("medium", device="cpu", compute_type="int8")
P = pathlib.Path(sys.argv[1])
o = t.ler(t.NARR); o16 = librosa.resample(o, orig_sr=48000, target_sr=16000)
autor = enc.embed_utterance(preprocess_wav(np.concatenate([o16[50*16000:100*16000], o16[115*16000:150*16000]]), source_sr=16000))
cos = lambda a, b: float(np.dot(a, b) / np.linalg.norm(a) / np.linalg.norm(b))
jan = {"f1": (18.25, 21.36), "f2": (22.55, 24.45), "f3": (104.24, 105.81)}
def avaliar(nome, y):
    y16 = librosa.resample(y, orig_sr=48000, target_sr=16000)
    out = []
    for k, (a, b) in jan.items():
        seg = y16[int(a*16000):int(b*16000)]
        segs, _ = m.transcribe(seg.astype(np.float32), language="pt")
        out.append(f"{k} {cos(autor, enc.embed_utterance(preprocess_wav(seg, source_sr=16000))):.3f} «{' '.join(s.text.strip() for s in segs)}»")
    print(nome, "\n   " + "\n   ".join(out), flush=True)
rel = {}
avaliar("A (sem tom)", t.montar("A", P, rel, gravar=False))
print("   ", {k: (v["esticar"], v["semitons"], v["f0_final"]) for k, v in rel.items()})
for fr in [0.0, 0.5, 1.0]:
    rel = {}
    avaliar(f"B tom do nome x{fr}", t.montar("B", P, rel, fracao_tom_nome=fr, gravar=False))
    print("   ", {k: (v.get("semitons_extra"), v.get("f0_gravacao"), v.get("f0_peca")) for k, v in rel.items() if "nome" in k})
