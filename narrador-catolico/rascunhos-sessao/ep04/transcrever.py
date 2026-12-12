import sys, json
from faster_whisper import WhisperModel
m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
import soundfile as sf
audio, _ = sf.read(sys.argv[1], dtype="float32")
segs, info = m.transcribe(audio, language="pt", beam_size=5, word_timestamps=True, vad_filter=False)
out = []
for s in segs:
    out.append({"ini": round(s.start, 2), "fim": round(s.end, 2), "texto": s.text.strip(), "palavras": [[w.word, round(w.start, 2), round(w.end, 2)] for w in (s.words or [])]})
    print(f"{s.start:6.1f} {s.end:6.1f}  {s.text.strip()}", flush=True)
json.dump(out, open(sys.argv[2], "w"), ensure_ascii=False, indent=1)
