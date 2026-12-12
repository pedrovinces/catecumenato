"""3 chamadas ao Chatterbox HD speech-to-speech (parte do teste A autorizado): timbre da voz do autor sobre as tomadas escolhidas."""
import base64, json, os, pathlib, subprocess, time
from concurrent.futures import ThreadPoolExecutor
import requests
AQUI = pathlib.Path(__file__).resolve().parent
FILA = "https://queue.fal.run"; MODELO = "resemble-ai/chatterboxhd/speech-to-speech"
H = {"Authorization": f"Key {os.environ.get('FAL_KEY') or 'proxy-injected'}", "Content-Type": "application/json"}  # FAL_KEY fora da nuvem; na nuvem o proxy injeta a chave
ESCOLHA = {"f1": ("tts-f1-c.wav", 2.07, 4.68), "f2": ("tts-f2-a.wav", 0.89, 2.74), "f3": ("tts-f3-c.wav", 0.12, 1.53)}
uri = lambda p: "data:audio/mpeg;base64," + base64.b64encode(p.read_bytes()).decode()
REF = uri(AQUI / "ref-autor.mp3")
def conv(k):
    f, a, b = ESCOLHA[k]
    fonte = AQUI / f"fonte-{k}.mp3"
    # 0,2 s de folga de cada lado (silêncio), 48 kHz
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a - 0.2), "-to", str(b + 0.2), "-i", str(AQUI / f), "-ar", "48000",
                    "-c:a", "libmp3lame", "-b:a", "192k", str(fonte)], check=True)
    corpo = {"source_audio_url": uri(fonte), "target_voice_audio_url": REF, "high_quality_audio": True}
    r = requests.post(f"{FILA}/{MODELO}", headers=H, json=corpo, timeout=180)
    if r.status_code >= 400: return k, f"recusado {r.status_code} {r.text[:300]}"
    j = r.json(); t0 = time.time()
    while requests.get(j["status_url"], headers=H, timeout=60).json().get("status") != "COMPLETED" and time.time() - t0 < 600:
        time.sleep(3)
    rr = requests.get(j["response_url"], headers=H, timeout=120)
    if rr.status_code >= 400: return k, f"falhou {rr.status_code} {rr.text[:300]}"
    url = rr.json()["audio"]["url"]
    saida = AQUI / f"sts-{k}{pathlib.Path(url.split('?')[0]).suffix}"
    saida.write_bytes(requests.get(url, timeout=300).content)
    return k, f"ok {saida.name} (pedido {j.get('request_id')})"
with ThreadPoolExecutor(3) as ex:
    for k, m in ex.map(conv, ESCOLHA): print(k, m, flush=True)
