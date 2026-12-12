import sys, soundfile as sf
from faster_whisper import WhisperModel
m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
for arq, ini, fim in [(sys.argv[1], 134.5, 139.0), (sys.argv[2], 141.0, 147.5)]:
    a, sr = sf.read(arq, dtype="float32")
    ss, _ = m.transcribe(a[int(ini*sr):int(fim*sr)], language="pt", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    for s in ss: print(arq.split('/')[-1], " ".join(f"{w.word.strip()}@{ini+w.start:.2f}" for w in s.words))
