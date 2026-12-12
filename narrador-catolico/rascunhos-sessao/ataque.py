import json, sys
import numpy as np
from scipy.io import wavfile
l = json.load(open("out/ep01-linha-do-tempo.json")); fps = l["fps"]
fala = [(w["inicio"]/fps, w["fim"]/fps) for w in l["fala"]]
sr, v = wavfile.read("out/stems/ep01-voz.wav"); v = v.astype(np.float64).mean(axis=1)
sr2, cru = wavfile.read("assets/audio/narracao-1.25x.wav"); cru = cru.astype(np.float64)
bruto = np.zeros(len(v))
for s in l["narracao"]["segmentos"]:
    a, b = int(s["origemIni"]*sr2), int(s["origemFim"]*sr2); i = int(s["destino"]*sr2)
    m = min(b - a, len(bruto) - i); bruto[i:i+m] += cru[a:a+m]
def ataques(x):
    out = []
    for a, b in zip(fala, fala[1:]):
        if b[0] - a[1] > 0.4:
            t = b[0]; x1 = x[int(t*sr):int((t+0.06)*sr)]; x2 = x[int((t+0.06)*sr):int((t+0.12)*sr)]
            out.append(20*np.log10((np.sqrt(np.mean(x1**2))+1e-9)/(np.sqrt(np.mean(x2**2))+1e-9)))
    return np.array(out)
d = ataques(v) - ataques(bruto)
print(f"{sys.argv[1]:28s} perda no ataque: mediana {np.median(d):+.1f} dB, pior {np.min(d):+.1f} dB")
