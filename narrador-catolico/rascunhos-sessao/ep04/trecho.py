import sys, soundfile as sf
from faster_whisper import WhisperModel
m = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
a, sr = sf.read(sys.argv[1], dtype="float32")
for ini, fim in [(24.0, 31.5), (84.5, 90.5)]:
    seg = a[int(ini*sr):int(fim*sr)]
    ss, _ = m.transcribe(seg, language="pt", beam_size=5, word_timestamps=True, condition_on_previous_text=False)
    for s in ss:
        print(f"[{ini}] ", " ".join(f"{w.word.strip()}@{ini+w.start:.2f}" for w in s.words))
