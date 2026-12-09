#!/usr/bin/env python3
"""Ep. 4 (ep05): troca Patrícia/Leonardo por Priscila/Leandro na narração gravada, sem regravar (teste A, 09/12).

Uso: python3 -I scripts/trocar_nomes_voz.py <pasta das tomadas> [--versao A|B|ambas] [--so-tempos]

Origem: o autor mudou o nome do casal em 09/12 e perguntou se dava para "sintetizar a mesma voz da narração só
trocando o nome deles". Teste autorizado (12 chamadas ao fal.ai, cerca de US$ 0,02):
- 9 tomadas no Chatterbox multilíngue (fal-ai/chatterbox/text-to-speech/multilingual), 3 por frase, com 12 s da
  própria narração do Ep. 4 (29,6 a 42 s da gravação 1x) como referência de voz;
- 3 conversões no Chatterbox HD speech-to-speech (mesma referência) sobre as tomadas escolhidas: devolve 48 kHz
  com os agudos que a síntese (24 kHz) não tem.
As tomadas e conversões ficam fora do git (pasta passada na linha de comando: sts-f1.wav, sts-f2.wav, sts-f3.wav).

Duas versões, para o autor escolher de ouvido:
- A, frase inteira: "Aí a madrinha dele, a Priscila, largou o garfo." / "ela e o Leandro, o padrinho," /
  "Aí o Leandro pegou o Menino," sintetizadas e colocadas no lugar das gravadas (bordas no silêncio).
- B, só o nome: na 1ª frase só "Priscila," (do fechamento do P até a pausa antes de "largou"); na 3ª só
  "Aí o Leandro" (até o fechamento do P de "pegou"); a 2ª vai inteira, porque o nome está colado em vogais
  ("e o Leonardo, o") e não há onde cortar.
Cada trecho: equalização igualada à gravação (espectro médio, no máximo 6 dB) e volume igualado ao da fala
original; na 1ª frase o ritmo muda 6% para "largou" cair onde o autor disse. Tom: a frase inteira fica no tom da
síntese (mudar o tom afastou a voz da do autor, ver preparar); o nome da versão B segue FRACAO_TOM_NOME.
Bordas com fades curtos no silêncio ou no fechamento de consoante.
Saída: assets/audio/ep05/narracao-nomes-<v>.wav (1x) e narracao-nomes-<v>-1.3x.wav (atempo 1.3, como o acelerar.py).
Os arquivos antigos ficam intactos; o roteiro só muda depois da escolha do autor.
"""
import json
import pathlib
import subprocess
import sys
import tempfile

import librosa
import numpy as np
from scipy.io import wavfile
from scipy.signal import fftconvolve, firwin2, welch

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SR = 48000
NARR = RAIZ / "assets" / "audio" / "ep05" / "narracao.wav"
FATOR = 1.3
# Quanto da diferença de tom o nome da versão B acompanha (grade de 09/12, whisper + Resemblyzer): "Priscila," desce
# os 3,6 semitons e fica certo (semelhança 0,913, dicção certa); "Aí o Leandro" subindo 1,8 vira "Lenda" e subindo 3,6
# vira "eu lembro": fica sem mudança de tom (sobe para o tom da gravação em "pegou o Menino").
FRACAO_TOM_NOME = {"f1": 1.0, "f3": 0.0}

# Janelas na gravação 1x (segundos), medidas no envelope de energia (10 ms):
# frase = fala inteira, entre silêncios; nome = trecho trocado na versão B.
FRASES = {
    "f1": {"frase": (18.29, 21.36), "ancora": 20.40,      # "largou" começa em 20,40 (depois da pausa de "Patrícia,")
           "nome": (19.695, 20.37),                        # do fechamento do P de "Patrícia" à pausa antes de "largou"
           "tom_ref": (19.60, 20.40)},                     # janela para medir o tom em volta do nome (o pyin falha na exata)
    "f2": {"frase": (22.58, 24.33), "ancora": None, "nome": None},
    "f3": {"frase": (104.28, 105.81), "ancora": None,
           "nome": (104.25, 105.02),                       # "Aí o Leonardo" até o meio do fechamento do P de "pegou"
           "tom_ref": (104.25, 105.02)},
}
# Trechos nas conversões (sts-fN.wav), medidos do mesmo jeito. fala = começo e fim da frase; corte = até onde a
# peça vai (no silêncio: a conversão da 2ª frase começa com o fim de "Detalhe" e a da 3ª termina no começo de "que").
PECAS = {
    "f1": {"fala": (0.19, 2.94), "corte": (0.15, 2.95), "ancora": 2.175,  # "largou" começa em 2,175
           "nome": (1.52, 2.13)},                                          # "Priscila," do fechamento do P à pausa
    "f2": {"fala": (0.24, 2.08), "corte": (0.20, 2.12), "ancora": None, "nome": None},
    "f3": {"fala": (0.11, 1.55), "corte": (0.07, 1.575), "ancora": None,
           "nome": (0.08, 0.755)},                                         # "Aí o Leandro" até o fechamento do P de "pegou"
}


def ler(caminho) -> np.ndarray:
    y, sr = librosa.load(caminho, sr=SR, mono=True)
    return y.astype(np.float64)


def env_db(y, hop=480):
    n = len(y) // hop
    return 20 * np.log10(np.sqrt((y[: n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-9)


def bordas_fala(y, limiar=-40.0):
    e = env_db(y)
    i = np.where(e > limiar)[0]
    return i[0] * 0.01, (i[-1] + 1) * 0.01


def f0_mediana(y):
    f, v, _ = librosa.pyin(librosa.resample(y, orig_sr=SR, target_sr=24000), fmin=70, fmax=350, sr=24000, frame_length=2048)
    f = f[v]
    return float(np.median(f)) if len(f) else 0.0


def nivel_fala(y):
    e = env_db(y)
    return float(np.median(e[e > e.max() - 30]))


def espectro(y):
    e = env_db(y)
    quadros = [y[i * 480 : (i + 1) * 480] for i in np.where(e > e.max() - 35)[0]]
    f, p = welch(np.concatenate(quadros), fs=SR, nperseg=2048)
    return f, 10 * np.log10(p + 1e-14)


def eq_igualar(peca, referencia, limite=6.0):
    """FIR de fase linear que leva o espectro médio da peça ao da gravação (suavizado em 1/3 de oitava)."""
    f, a = espectro(peca)
    _, b = espectro(referencia)
    dif = b - a
    dif -= np.average(dif[(f > 300) & (f < 3000)])  # só a forma; o volume é igualado depois
    suave = np.empty_like(dif)
    for k, fk in enumerate(f):
        m = (f >= fk / 2 ** (1 / 6)) & (f <= fk * 2 ** (1 / 6)) if fk > 0 else f < 50
        suave[k] = dif[m].mean()
    suave = np.clip(suave, -limite, limite)
    suave[f < 80] = 0
    ganho = 10 ** (suave / 20)
    fir = firwin2(1025, f / (SR / 2), ganho)
    return fftconvolve(peca, fir, mode="same"), suave, f


def rubberband(y, esticar=1.0, semitons=0.0):
    if abs(esticar - 1) < 1e-3 and abs(semitons) < 0.05:
        return y
    with tempfile.TemporaryDirectory() as tmp:
        a, b = pathlib.Path(tmp) / "a.wav", pathlib.Path(tmp) / "b.wav"
        wavfile.write(a, SR, y.astype(np.float32))
        filtro = f"rubberband=tempo={1 / esticar:.5f}:pitch={2 ** (semitons / 12):.5f}:formant=preserved:pitchq=quality"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(a), "-af", filtro, "-c:a", "pcm_f32le", str(b)], check=True)
        return ler(b)


def rampa(n):
    return 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n))


def colar(saida, original, peca, ini_dest, janela, fade_jan=0.012, fade_peca=0.008):
    """Abre a janela na gravação (com rampas) e soma a peça a partir de ini_dest."""
    a, b = int(janela[0] * SR), int(janela[1] * SR)
    r = int(fade_jan * SR)
    m = np.ones(len(saida))
    m[a:b] = 0
    m[a - r : a] = rampa(r)[::-1]
    m[b : b + r] = rampa(r)
    saida *= m
    p = peca.copy()
    rp = int(fade_peca * SR)
    p[:rp] *= rampa(rp)
    p[-rp:] *= rampa(rp)[::-1]
    i = int(ini_dest * SR)
    saida[i : i + len(p)] += p
    return saida


def preparar(k, sts, original, relatorio, tom=False):
    """Processa a conversão inteira da frase k (EQ, ritmo, volume; tom só se pedido) e devolve o áudio e os tempos.

    Medido em 09/12 (Resemblyzer, semelhança com a voz do autor; whisper para a dicção): mudar o tom da frase
    sintetizada para a altura da gravação afasta a voz da do autor (f1 0,886 → 0,758 com -2,3 semitons; f3
    0,850 → 0,730 com +4); a EQ igualada não piora (f3 sobe para 0,882) e o ritmo mexe pouco. Por isso a frase
    inteira (versão A) vai SEM mudança de tom e só a 1ª frase muda de ritmo (para "largou" cair no lugar)."""
    fa, fb = FRASES[k]["frase"]
    ref = original[int(fa * SR) : int(fb * SR)]
    pa, pb = PECAS[k]["fala"]
    fala = sts[int(pa * SR) : int(pb * SR)]
    eq, curva, f = eq_igualar(fala, ref)
    sts_eq = fftconvolve(sts, firwin2(1025, f / (SR / 2), 10 ** (curva / 20)), mode="same")
    # ritmo: só na 1ª frase, para "largou" cair onde o autor disse (até 8%); nas outras, o ritmo da síntese
    esticar = 1.0
    if FRASES[k]["ancora"]:
        esticar = float(np.clip((FRASES[k]["ancora"] - fa) / (PECAS[k]["ancora"] - pa), 0.92, 1.08))
    f0_o, f0_p = f0_mediana(ref), f0_mediana(eq)
    semitons = float(np.clip(12 * np.log2(f0_o / f0_p), -4, 4)) if (tom and f0_o and f0_p) else 0.0
    proc = rubberband(sts_eq, esticar, semitons)
    qa, qb = pa * esticar, pb * esticar  # o rubberband do ffmpeg mantém o alinhamento (conferido: começo da fala x esticar)
    ganho = nivel_fala(ref) - nivel_fala(proc[int(qa * SR) : int(qb * SR)])
    proc *= 10 ** (ganho / 20)
    relatorio[k] = {"fala_conversao": [round(pa, 3), round(pb, 3)], "fala_final": [round(qa, 3), round(qb, 3)],
                    "duracao_gravacao": round(fb - fa, 3), "esticar": round(esticar, 3), "semitons": round(semitons, 2),
                    "f0_gravacao": round(f0_o, 1), "f0_conversao": round(f0_p, 1), "f0_final": round(f0_mediana(proc[int(qa * SR): int(qb * SR)]), 1),
                    "ganho_db": round(ganho, 2), "eq_max_db": round(float(np.abs(curva).max()), 1)}
    return proc, pa, qa, qb, esticar


def montar(versao, pasta, relatorio, fracao_tom_nome=FRACAO_TOM_NOME, gravar=True):
    original = ler(NARR)
    saida = original.copy()
    for k in FRASES:
        sts = ler(pasta / f"sts-{k}.wav")
        proc, pa, qa, qb, esticar = preparar(k, sts, original, relatorio)
        fa, fb = FRASES[k]["frase"]
        if versao == "A" or not FRASES[k]["nome"]:
            ca, cb = (x * esticar for x in PECAS[k]["corte"])
            peca = proc[int(ca * SR) : int(cb * SR)]
            ini = fa - (qa - ca)  # o começo da fala convertida cai no começo da fala gravada
            colar(saida, original, peca, ini, (fa - 0.04, fb + 0.02), fade_jan=0.02, fade_peca=0.02)
            relatorio[k]["coloca_em"] = round(ini, 3)
            relatorio[k]["fim_fala_nova"] = round(fa + (qb - qa), 3)
        else:
            na, nb = PECAS[k]["nome"]
            ja, jb = FRASES[k]["nome"]
            # posição do nome na conversão processada: a partir do começo da fala, escalada pelo ritmo
            peca = proc[int(na * esticar * SR) : int(nb * esticar * SR)]
            # f1: começa no fechamento do P (mesmo ponto da gravação); f3: termina no fechamento do P de "pegou"
            ini = ja if k == "f1" else jb - len(peca) / SR
            # tom local: o nome no meio da fala do autor tem de chegar perto da altura dela
            ra, rb = FRASES[k]["tom_ref"]
            f0_o = f0_mediana(original[int(ra * SR) : int(rb * SR)])
            f0_p = f0_mediana(peca)
            fr = fracao_tom_nome[k] if isinstance(fracao_tom_nome, dict) else fracao_tom_nome
            st = fr * float(np.clip(12 * np.log2(f0_o / f0_p), -4, 4)) if f0_o and f0_p else 0.0
            if abs(st) > 0.3:
                peca = rubberband(peca, 1.0, st)
            peca *= 10 ** ((nivel_fala(original[int(ja * SR) : int(jb * SR)]) - nivel_fala(peca)) / 20)
            relatorio[k + "_nome"] = {"janela": [ja, jb], "inicio": round(ini, 3), "duracao": round(len(peca) / SR, 3),
                                      "semitons_extra": round(st, 2), "f0_gravacao": round(f0_o, 1), "f0_peca": round(f0_p, 1)}
            colar(saida, original, peca, ini, (ja, jb), fade_jan=0.006, fade_peca=0.006)
    pico = np.abs(saida).max()
    if pico > 0.99:
        saida *= 0.99 / pico
    if not gravar:
        return saida
    destino = RAIZ / "assets" / "audio" / "ep05" / f"narracao-nomes-{versao}.wav"
    wavfile.write(destino, SR, (saida * 32767).astype(np.int16))
    rapido = destino.with_name(f"narracao-nomes-{versao}-{FATOR}x.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(destino), "-af", f"atempo={FATOR}", "-c:a", "pcm_s16le", str(rapido)], check=True)
    return destino, rapido


# ---------------------------------------------------------------------------------------------------------------
# Tempos das palavras: os limites de palavra da gravação (roteiro/ep05-timestamps-1x.json, já refinados) são
# levados para a narração nova por DTW de MFCC em cada janela trocada (mesmo método do sincronizar.py). Fora das
# janelas nada muda. Grava roteiro/ep05-timestamps-nomes-<v>-1x.json e roteiro/ep05-timestamps-nomes-<v>.json (1,3x).
JANELAS_DTW = [(18.0, 21.62), (22.40, 24.62), (104.0, 106.10)]
# O DTW herda os desvios da marcação antiga (na 2ª frase "Leonardo" começava 0,2 s tarde) e erra até 0,2 s em volta
# do nome sintetizado. Onde o envelope de energia da narração nova mostra a borda (pausa ou fechamento de consoante),
# ela vale: (versão, índice da palavra no arquivo) -> (início, fim) em segundos da narração 1x.
AJUSTES = {
    "A": {48: (None, 19.43), 49: (19.55, 19.65), 50: (19.65, 20.41)},          # dele, | a | Priscila,
    "B": {276: (104.333, 104.55), 277: (104.55, 104.64), 278: (104.64, 105.05)},  # Aí | o | Leandro
    "AB": {55: (22.57, 22.69), 56: (22.69, 22.73), 57: (22.73, 22.79), 58: (22.79, 23.50),  # ela e o Leandro,
           59: (23.52, 23.68), 60: (23.70, 24.38)},                                         # o padrinho,
}


def mfcc(y):
    m = librosa.feature.mfcc(y=y, sr=16000, n_mfcc=13, hop_length=80, n_fft=512)
    return np.vstack([m, librosa.feature.delta(m)])


def tempos(versao):
    rot = RAIZ / "roteiro"
    base = json.loads((rot / "ep05-timestamps-1x.json").read_text(encoding="utf-8"))
    o16, _ = librosa.load(NARR, sr=16000)
    n16, _ = librosa.load(RAIZ / "assets" / "audio" / "ep05" / f"narracao-nomes-{versao}.wav", sr=16000)
    novo = json.loads(json.dumps(base))
    mudou = []
    for a, b in JANELAS_DTW:
        ia, ib = int(a * 16000), int(b * 16000)
        _, caminho = librosa.sequence.dtw(X=mfcc(o16[ia:ib]), Y=mfcc(n16[ia:ib]), metric="cosine")
        caminho = caminho[::-1]
        def levar(t):
            q = (t - a) / 0.005
            k = np.searchsorted(caminho[:, 0], q)
            k = min(max(k, 0), len(caminho) - 1)
            return round(a + caminho[k, 1] * 0.005, 4)
        for w0, w in zip(base["palavras"], novo["palavras"]):
            if a + 0.05 < w0["inicio"] < b - 0.05:
                w["inicio"], w["fim"] = levar(w0["inicio"]), levar(w0["fim"])
                mudou.append((w["texto"], w0["inicio"], w["inicio"], w0["fim"], w["fim"]))
    for chave in (versao, "AB"):
        for idx, (ini, fim) in AJUSTES[chave].items():
            w = novo["palavras"][idx]
            if ini is not None:
                w["inicio"] = ini
            if fim is not None:
                w["fim"] = fim
    # as cenas ficam como estavam: os cortes e os trechos dos clipes já foram aprovados nesses tempos
    novo["metodo"] = base.get("metodo", "") + f" + nomes trocados por síntese (versão {versao}, scripts/trocar_nomes_voz.py)"
    (rot / f"ep05-timestamps-nomes-{versao}-1x.json").write_text(json.dumps(novo, ensure_ascii=False, indent=1), encoding="utf-8")
    rapido = json.loads(json.dumps(novo))
    for w in rapido["palavras"]:
        w["inicio"], w["fim"] = round(w["inicio"] / FATOR, 4), round(w["fim"] / FATOR, 4)
    for c in rapido.get("cenas", []):
        for chave in ("inicio", "fim"):
            if chave in c:
                c[chave] = round(c[chave] / FATOR, 4)
    if "duracao" in rapido:
        rapido["duracao"] = round(base["duracao"] / FATOR, 4) if base.get("duracao") else rapido["duracao"]
    (rot / f"ep05-timestamps-nomes-{versao}.json").write_text(json.dumps(rapido, ensure_ascii=False, indent=1), encoding="utf-8")
    return mudou


if __name__ == "__main__":
    pasta = pathlib.Path(sys.argv[1])
    versoes = ["A", "B"]
    if "--versao" in sys.argv:
        v = sys.argv[sys.argv.index("--versao") + 1]
        versoes = versoes if v == "ambas" else [v]
    for v in versoes:
        if "--so-tempos" not in sys.argv:
            rel = {}
            d, r = montar(v, pasta, rel)
            print(v, d.name, r.name)
            print(json.dumps(rel, ensure_ascii=False))
        for texto, i0, i1, f0, f1 in tempos(v):
            print(f"  {v} {texto:12s} início {i0:8.3f} → {i1:8.3f}   fim {f0:8.3f} → {f1:8.3f}")
