import json, sys, pathlib
from faster_whisper import WhisperModel
import subprocess, numpy as np
def ler16(f):
    b=subprocess.run(["ffmpeg","-v","error","-i",f,"-ar","16000","-ac","1","-f","f32le","-"],capture_output=True,check=True).stdout
    return np.frombuffer(b,dtype=np.float32)
m = WhisperModel("medium", device="cpu", compute_type="int8")
out = {}
for f in sys.argv[1:]:
    segs, _ = m.transcribe(ler16(f), language="pt", word_timestamps=True, initial_prompt="Priscila, Leandro, madrinha, padrinho, catecumenato, pavê, Menino.")
    ws = [(w.word.strip(), round(w.start, 3), round(w.end, 3), round(w.probability, 2)) for s in segs for w in s.words]
    out[f] = ws
    print(f, " ".join(f"{w}[{a:.2f}-{b:.2f}|{p}]" for w, a, b, p in ws), flush=True)
pathlib.Path("palavras.json").write_text(json.dumps(out, ensure_ascii=False))
