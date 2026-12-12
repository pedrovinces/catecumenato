"""Prévia da narração para ouvir no celular: cadeia de voz do mixar.py + loudnorm em duas passadas, AAC."""
import json
import subprocess
import sys

entrada, saida = sys.argv[1], sys.argv[2]
CADEIA = (
    "highpass=f=75:poles=2,"
    "deesser=i=0.3:m=0.5:f=0.5,"
    "acompressor=threshold=-24dB:ratio=2.5:attack=8:release=160:makeup=1.5,"
    "acompressor=threshold=-14dB:ratio=6:attack=1:release=60:knee=3"
)
r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", entrada, "-af", CADEIA + ",loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                   capture_output=True, text=True)
t = r.stderr
j = json.loads(t[t.rindex("{"):t.rindex("}") + 1])
ln = (f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}"
      f":measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", entrada, "-af", CADEIA + "," + ln, "-ar", "48000", "-ac", "1", "-c:a", "aac", "-b:a", "160k", saida], check=True)
m = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", saida, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
resumo = [l.strip() for l in m.splitlines() if l.strip().startswith(("I:", "Peak:"))]
print("medido antes:", j["input_i"], "LUFS; depois:", " | ".join(resumo[-2:]))
