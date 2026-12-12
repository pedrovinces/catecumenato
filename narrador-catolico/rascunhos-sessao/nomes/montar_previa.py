"""Monta a prévia: opção 1 (frase inteira sintetizada) e opção 2 (só o nome), cada uma nos dois trechos do vídeo."""
import json, pathlib, subprocess
S = pathlib.Path(__file__).resolve().parent
FONTE = "/usr/share/fonts/opentype/inter/Inter-Bold.otf"
linha = json.loads((S / "linha-A.json").read_text(encoding="utf-8"))
seg = linha["narracao"]["segmentos"]
def video(t1x):
    t = t1x / 1.3
    for s in seg:
        if s["origemIni"] <= t <= s["origemFim"]:
            return s["destino"] + t - s["origemIni"]
TRECHOS = [("seg-360-610.mp4", 360 / 30, 250 / 30), ("seg-2440-2640.mp4", 2440 / 30, 200 / 30)]
OPCOES = {
    "A": ("OPÇÃO 1 · FRASE INTEIRA SINTETIZADA", [(18.25, 21.21), (22.54, 24.40), (104.24, 105.73)]),
    "B": ("OPÇÃO 2 · APENAS O NOME SINTETIZADO", [(19.695, 20.37), (22.54, 24.40), (104.30, 105.02)]),
}
partes = []
for v, (rotulo, faixas) in OPCOES.items():
    (S / f"rotulo-{v}.txt").write_text(rotulo, encoding="utf-8")
    (S / "marca.txt").write_text("● VOZ SINTETIZADA", encoding="utf-8")
    for k, (arq, ini, dur) in enumerate(TRECHOS):
        filtros = [f"drawtext=fontfile={FONTE}:textfile={S}/rotulo-{v}.txt:fontsize=50:fontcolor=white:box=1:boxcolor=black@0.72:boxborderw=22:x=(w-text_w)/2:y=110"]
        for a, b in faixas:
            va, vb = video(a) - ini, video(b) - ini
            if vb > 0 and va < dur:
                filtros.append(f"drawtext=fontfile={FONTE}:textfile={S}/marca.txt:fontsize=44:fontcolor=white:box=1:boxcolor=0xC0392B@0.9:boxborderw=16:x=(w-text_w)/2:y=215:enable='between(t,{max(va,0):.3f},{min(vb,dur):.3f})'")
        saida = S / f"parte-{v}-{k}.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(S / arq), "-ss", f"{ini:.4f}", "-t", f"{dur:.4f}", "-i", str(S / f"mix-{v}.wav"),
                        "-filter_complex", f"[0:v]{','.join(filtros)}[v];[1:a]afade=t=in:d=0.05,afade=t=out:st={dur - 0.08:.3f}:d=0.08[a]",
                        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-t", f"{dur:.4f}", str(saida)], check=True)
        partes.append(saida)
lista = S / "lista.txt"
lista.write_text("".join(f"file '{p}'\n" for p in partes))
final = S / "Ep. 04 - Prévia (nomes novos na voz, opções 1 e 2).mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", "-movflags", "+faststart", str(final)], check=True)
print(final)
for v, (_, faixas) in OPCOES.items():
    print(v, [(round(video(a), 2), round(video(b), 2)) for a, b in faixas])
