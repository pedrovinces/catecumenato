#!/usr/bin/env python3
"""Voz de locutor (rádio/TV) a partir da gravação original, com os MESMOS tempos da narração atual.

Uso: python3 -I scripts/voz_locutor.py <cod> [--so-amostra INI DUR] [--sem-aplicar]

Por que existe (pedido do autor, 28/11: "como locutor da Globo, de rádio, estúdio de verdade"):
a gravação do celular tem grave de proximidade enorme (100 a 250 Hz uns 30 dB acima de 1 kHz) e a cadeia
antiga (voz_estudio.py + eq casada com o ep. 1) cortava o corpo e puxava o agudo até a curva ficar quase plana:
voz com estrondo embaixo e chiado em cima, e o atempo do ffmpeg deixava a fala acelerada metalizada.

Etapas:
1. Mesma limpeza da voz_estudio.py (passa-altas 70 Hz, desreverberação WPE, Wiener) e os MESMOS cortes de pausa:
   o plano de cortes é recalculado e conferido contra audio.original (mesmo número de amostras), então
   timestamps, legendas e gatilhos continuam valendo sem mexer em nada.
2. EQ casada com uma curva de locutor (voz masculina de perto, quente e clara), em vez da curva do ep. 1:
   corpo em 125 a 250 Hz, médio sem "lama", presença suave em 2 a 4 kHz e agudo descendo como voz natural.
3. De-esser dinâmico em STFT (5 a 12 kHz) que só age nos "s"/"x"/"ch" que passam do limite.
4. Dinâmica de rádio: nivelador lento (frases no mesmo volume), compressor 3:1 e limitador de pico.
5. Aceleração com o mesmo atempo de antes (testado contra o rubberband em 4 ajustes: o rubberband derrubou a
   nota DNSMOS geral de 3,04 para 2,05 a 2,69 nesta voz; o atempo ficou).
Medição (DNSMOS P.835 e curva de 1/6 de oitava) no ep. 3, trecho de 40 s, os dois a -22 LUFS e 1,3x:
atual voz 3,38 fundo 4,06 geral 3,14; locutor voz 3,43 fundo 3,94 geral 3,13, com 10 dB a menos de chiado
(5 a 10 kHz), +2,5 dB de presença (2 a 5 kHz) e variação de volume entre frases de ~4 para ~2 LU.
Saídas: assets/audio/<cod>/narracao-locutor.wav (1x) e narracao-locutor-<fator>x.wav; o roteiro passa a usar
a versão acelerada, com "voz": "locutor" (o mixar.py então só põe passa-altas e o limitador final).
"""
import importlib.util
import json
import pathlib
import re
import subprocess
import sys
import tempfile

import librosa
import numpy as np
import soundfile as sf
from scipy.signal import butter, fftconvolve, firwin2, sosfiltfilt

RAIZ = pathlib.Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("voz_estudio", RAIZ / "scripts" / "voz_estudio.py")
ve = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ve)
SR = ve.SR

# Curva de locutor (dB relativos a 1 kHz), em pontos; interpolada em log-frequência nas bandas de 1/6 de oitava.
CURVA_LOCUTOR = {
    63: -3.0, 80: 2.0, 100: 4.5, 125: 6.0, 160: 6.5, 200: 6.5, 250: 6.0, 315: 5.0, 400: 4.0, 500: 3.0,
    630: 2.0, 800: 1.0, 1000: 0.0, 1250: -1.2, 1600: -2.2, 2000: -2.8, 2500: -3.3, 3150: -4.3, 4000: -6.0,
    5000: -8.0, 6300: -10.0, 8000: -12.5, 10000: -15.0, 12500: -18.0, 16000: -24.0,
}
BRUTA = {"ep02": "narracao-bruta-v3.m4a"}  # padrão: narracao-bruta.m4a


def roteiro_de(cod: str) -> tuple[pathlib.Path, dict]:
    for p in sorted((RAIZ / "roteiro").glob(f"{cod}-*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(d, dict) and "cenas" in d and "slug" in d:
            return p, d
    sys.exit(f"roteiro de {cod} não encontrado")


# ---------------------------------------------------------------- 1. cortes de pausa idênticos aos da voz_estudio
def planejar_cortes(x: np.ndarray, maximo: float, limiar_db=-42.0, minimo=0.35) -> dict:
    """Mesma lógica de ve.encurtar_pausas, mas devolve o plano (para aplicar em outro sinal de mesma origem)."""
    rms = librosa.feature.rms(y=x, frame_length=1024, hop_length=240)[0]
    db = 20 * np.log10(rms + 1e-9) - 20 * np.log10(np.max(rms) + 1e-9)
    silencio = db < limiar_db
    passo = 240 / SR
    trechos, i = [], 0
    while i < len(silencio):
        if silencio[i]:
            j = i
            while j < len(silencio) and silencio[j]:
                j += 1
            if (j - i) * passo >= minimo:
                trechos.append((i * passo, j * passo))
            i = j
        else:
            i += 1
    cortes = []
    for a, b in trechos:
        if a < 0.05 or b > len(x) / SR - 0.05 or b - a <= maximo:
            continue
        cortes.append((int((a + maximo / 2) * SR), int((b - maximo / 2) * SR)))
    inicio = trechos[0][1] - 0.25 if trechos and trechos[0][0] < 0.05 else 0.0
    y = _juntar(x, cortes)
    y = y[max(0, int(inicio * SR)):]
    fim_ativo = np.nonzero(np.abs(y) > 10 ** (limiar_db / 20) * np.max(np.abs(y)))[0]
    n_final = min(len(y), fim_ativo[-1] + int(0.35 * SR)) if len(fim_ativo) else len(y)
    return {"cortes": cortes, "inicio": inicio, "n_final": int(n_final)}


def _juntar(x: np.ndarray, cortes: list) -> np.ndarray:
    partes, cursor = [], 0
    for ca, cb in cortes:
        partes.append(x[cursor:ca])
        cursor = cb
    partes.append(x[cursor:])
    y = partes[0]
    fus = int(0.02 * SR)
    for p in partes[1:]:
        r = min(fus, len(y), len(p))
        rampa = np.linspace(0, 1, r)
        y = np.concatenate([y[:-r], y[-r:] * (1 - rampa) + p[:r] * rampa, p[r:]])
    return y


def aplicar_cortes(x: np.ndarray, plano: dict) -> np.ndarray:
    y = _juntar(x, plano["cortes"])
    return y[max(0, int(plano["inicio"] * SR)):][: plano["n_final"]]


# ---------------------------------------------------------------- 2. EQ de locutor
def curva_alvo(bandas: np.ndarray) -> np.ndarray:
    f = np.array(sorted(CURVA_LOCUTOR))
    v = np.array([CURVA_LOCUTOR[k] for k in f])
    return np.interp(np.log2(bandas), np.log2(f), v)


def _rel(c: np.ndarray, bandas: np.ndarray) -> np.ndarray:
    ref = (bandas >= 700) & (bandas <= 1400)
    return c - c[ref].mean()


def _suave(c: np.ndarray, k: int) -> np.ndarray:
    return np.convolve(np.pad(c, k // 2, mode="edge"), np.ones(k) / k, mode="valid")


def _filtrar(x: np.ndarray, bandas: np.ndarray, dif: np.ndarray) -> np.ndarray:
    freqs = np.concatenate([[0], bandas, [SR / 2]])
    ganhos = np.concatenate([[dif[0] - 6], dif, [dif[-1]]])
    h = firwin2(8193, freqs / (SR / 2), 10 ** (ganhos / 20))
    return fftconvolve(x, h, mode="full")[4096: 4096 + len(x)]


def eq_locutor(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Duas passadas: a 1ª acerta o equilíbrio geral (~2/3 de oitava), a 2ª corrige o resíduo (~1/2 oitava, ±6 dB)."""
    bandas = ve.bandas_padrao()
    alvo = _rel(curva_alvo(bandas), bandas)
    total = np.zeros_like(bandas)
    for k, lim in ((5, (-30, 9)), (3, (-6, 6))):
        atual = _rel(_suave(ve.ltas(x, bandas), k), bandas)
        dif = np.clip(alvo - atual, *lim)
        dif[bandas > 12000] = np.minimum(dif[bandas > 12000], 0)  # sem inventar agudo que o AAC não gravou
        dif[bandas < 90] = np.minimum(dif[bandas < 90], 0)  # nem reforçar subgrave (estrondo e estalo de p/b)
        x = _filtrar(x, bandas, dif)
        total += dif
    return x, total


# ---------------------------------------------------------------- 3. de-esser dinâmico
def deesser(x: np.ndarray, faixa=(5000, 12000), limiar_db=-6.0, max_reducao_db=10.0) -> np.ndarray:
    n_fft, hop = 1024, 128
    X = librosa.stft(x, n_fft=n_fft, hop_length=hop)
    f = librosa.fft_frequencies(sr=SR, n_fft=n_fft)
    sib = (f >= faixa[0]) & (f <= faixa[1])
    ref = (f >= 300) & (f < faixa[0])
    P = np.abs(X) ** 2
    razao = 10 * np.log10(P[sib].sum(0) + 1e-12) - 10 * np.log10(P[ref].sum(0) + 1e-12)
    red = np.clip(razao - limiar_db, 0, max_reducao_db)
    # ataque rápido (1 quadro), soltura ~40 ms
    sol = np.exp(-hop / (0.04 * SR))
    g = np.empty_like(red)
    e = 0.0
    for t, r in enumerate(red):
        e = r if r > e else r + (e - r) * sol
        g[t] = e
    ganho = np.ones_like(P)
    ganho[sib] = 10 ** (-g[None, :] / 20)
    return librosa.istft(X * ganho, hop_length=hop, length=len(x))


# ---------------------------------------------------------------- 4. dinâmica de rádio
def envelope_db(x: np.ndarray, ataque: float, soltura: float, bloco=48) -> np.ndarray:
    n = len(x) // bloco * bloco
    p = np.sqrt((x[:n].reshape(-1, bloco) ** 2).mean(1) + 1e-12)
    db = 20 * np.log10(p)
    a, r = np.exp(-bloco / (ataque * SR)), np.exp(-bloco / (soltura * SR))
    e = np.empty_like(db)
    s = db[0]
    for i, v in enumerate(db):
        s = v + (s - v) * (a if v > s else r)
        e[i] = s
    e = np.repeat(e, bloco)
    return np.concatenate([e, np.full(len(x) - len(e), e[-1])])


def dinamica(x: np.ndarray, exp_abaixo=24.0, exp_razao=3.0, exp_max=20.0) -> np.ndarray:
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.5
    # nivelador: leva cada frase para perto do mesmo nível (±6 dB no máximo), só onde há voz
    lento = envelope_db(x, 0.2, 0.8)
    voz = lento > np.percentile(lento, 35)
    alvo = np.median(lento[voz])
    g_niv = np.where(voz, np.clip(alvo - lento, -6, 6), 0.0)
    g_niv = np.convolve(g_niv, np.ones(4800) / 4800, mode="same")
    x = x * 10 ** (g_niv / 20)
    # expansor: abaixo de exp_abaixo dB sob a voz, desce exp_razao dB por dB (até exp_max); limpa o ar entre palavras
    rapido = envelope_db(x, 0.003, 0.15)
    piso = np.median(rapido[voz]) - exp_abaixo
    red_exp = np.clip((piso - rapido) * exp_razao, 0, exp_max)
    red_exp = np.convolve(red_exp, np.ones(960) / 960, mode="same")
    x = x * 10 ** (-red_exp / 20)
    # compressor 3:1, joelho de 6 dB, ataque 5 ms, soltura 120 ms
    env = envelope_db(x, 0.005, 0.12)
    limiar = np.percentile(env[env > np.percentile(env, 35)], 50) - 4
    sobra = env - limiar
    joelho = 6.0
    red = np.where(sobra <= -joelho / 2, 0,
                   np.where(sobra >= joelho / 2, sobra * (1 - 1 / 3),
                            (1 - 1 / 3) * (sobra + joelho / 2) ** 2 / (2 * joelho)))
    x = x * 10 ** (-red / 20)
    # limitador de pico: antecipação de 2 ms, ataque imediato, soltura de 50 ms (teto 0,89 da escala)
    look = int(0.002 * SR)
    x = x / (np.percentile(np.abs(x), 99.95) + 1e-9) * 0.7
    janela = np.lib.stride_tricks.sliding_window_view(np.pad(np.abs(x), (0, look)), look + 1).max(1)[: len(x)]
    g = np.minimum(1.0, 0.89 / (janela + 1e-9))
    sol = np.exp(-1 / (0.05 * SR))
    gs = np.empty_like(g)
    e = 1.0
    for i in range(0, len(g), 48):
        v = g[i: i + 48].min()
        e = v if v < e else v + (e - v) * sol ** 48
        gs[i: i + 48] = e
    return x * gs


# ---------------------------------------------------------------- 5. aceleração
def acelerar(entrada: pathlib.Path, saida: pathlib.Path, fator: float) -> None:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(entrada), "-af", f"atempo={fator}", "-ar", str(SR), "-c:a", "pcm_s16le", str(saida)], check=True)


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    cod = args[0]
    rot_arq, rot = roteiro_de(cod)
    audio = rot["audio"]
    pasta = RAIZ / "assets" / "audio" / cod
    original_atual = RAIZ / "assets" / audio["original"]
    if "locutor" in original_atual.name:
        original_atual = RAIZ / "assets" / audio.get("original_estudio", audio["original"])
    alvo_n = sf.info(original_atual).frames
    bruta = pasta / BRUTA.get(cod, "narracao-bruta.m4a")

    x = ve.carregar(bruta)
    x = sosfiltfilt(butter(4, 70, "highpass", fs=SR, output="sos"), x)
    x_wpe = ve.wpe(x)
    x_lim = ve.wiener(x_wpe)
    plano = None
    for pm in (0.5, 0.75, 0.6, 0.4, 0.45, 0.55, 0.65, 0.7, 0.8, 1.0):
        p = planejar_cortes(x_lim, pm)
        if p["n_final"] == alvo_n:
            plano, pausa_max = p, pm
            break
    if plano is None:
        sys.exit(f"nenhum limite de pausa reproduz as {alvo_n} amostras de {original_atual.name}; nada foi alterado")
    y = aplicar_cortes(x_lim, plano)
    ref = sf.read(original_atual, dtype="float64")[0]
    c = np.corrcoef(y[: 30 * SR], ref[: 30 * SR])[0, 1]
    print(f"cortes reproduzidos: pausa máx. {pausa_max} s, {len(plano['cortes'])} cortes, {len(y)} amostras (igual), correlação com a versão atual {c:.3f}")

    if "--so-amostra" in args:
        k = args.index("--so-amostra")
        ini, dur = float(args[k + 1]), float(args[k + 2])
        trecho = slice(int(ini * SR), int((ini + dur) * SR))
    else:
        trecho = slice(0, len(y))

    y, dif = eq_locutor(y)
    print("EQ de locutor (dB): " + ", ".join(f"{b:.0f} Hz {d:+.1f}" for b, d in zip(ve.bandas_padrao()[::4], dif[::4])))
    y = deesser(y)
    y = dinamica(y)
    y = y / (np.max(np.abs(y)) + 1e-9) * 10 ** (-1 / 20)

    fator = round(len(ref) / sf.info(RAIZ / "assets" / audio["narracao"]).frames, 2) if "locutor" not in audio["narracao"] else audio.get("fator", 1.3)
    if "--so-amostra" in args:
        saida = pathlib.Path(args[args.index("--saida") + 1]) if "--saida" in args else pasta / "amostra-locutor.wav"
        sf.write(saida, y[trecho], SR, subtype="PCM_16")
        acelerar(saida, saida.with_name(saida.stem + f"-{fator}x.wav"), fator)
        print(f"amostra: {saida} e {saida.stem}-{fator}x.wav")
        return
    um = pasta / "narracao-locutor.wav"
    sf.write(um, y, SR, subtype="PCM_16")
    rapido = pasta / f"narracao-locutor-{fator}x.wav"
    acelerar(um, rapido, fator)
    n_antes = sf.info(RAIZ / "assets" / audio["narracao"]).frames if "locutor" not in audio["narracao"] else None
    n_novo = sf.info(rapido).frames
    print(f"salvo: {um.name} e {rapido.name} ({n_novo} amostras" + (f"; versão anterior {n_antes}, diferença {abs(n_novo - n_antes) / SR * 1000:.1f} ms)" if n_antes else ")"))
    if "--sem-aplicar" in args:
        return
    if "locutor" not in audio["original"]:
        audio["original_estudio"] = audio["original"]
        audio["narracao_estudio"] = audio["narracao"]
    audio.update({"original": f"audio/{cod}/{um.name}", "narracao": f"audio/{cod}/{rapido.name}", "voz": "locutor", "fator": fator})
    txt = rot_arq.read_text(encoding="utf-8")
    bloco = re.search(r'\n( *)"audio": \{.*?\n\1\}', txt, re.S)
    ind = bloco.group(1)
    novo = "\n" + ind + '"audio": ' + json.dumps(audio, ensure_ascii=False, indent=len(ind)).replace("\n", "\n" + ind)
    rot_arq.write_text(txt[: bloco.start()] + novo + txt[bloco.end():], encoding="utf-8")
    print(f"roteiro: {rot_arq.name} usa {rapido.name} (voz: locutor); a anterior fica em narracao_estudio")


if __name__ == "__main__":
    main()
