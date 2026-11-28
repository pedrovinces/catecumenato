#!/usr/bin/env python3
"""Realce da narração por IA (Resemble Enhance), escolhido pelo autor em 28/11, com os MESMOS tempos.

Uso: python3 -I scripts/voz_ia.py <cod> [--fonte gravacao|atual] [--lambd 0.5] [--tau 0.5] [--sem-aplicar]

- --fonte gravacao (padrão, a escolha do autor): a gravação original do celular, com os MESMOS cortes de pausa da
  narração atual (plano recalculado e conferido pelo número de amostras, via voz_locutor.planejar_cortes), passa
  pela IA e depois tem o timbre igualado ao da narração aprovada (EQ casada em duas passadas, sem reforçar abaixo de
  90 Hz nem acima de 12 kHz). --fonte atual: a IA em cima da narração 1x já tratada pela voz_estudio.py.
- Referência ("audio.original" do roteiro, ou "original_anterior" se o roteiro já aponta para a versão IA).
  Saída: assets/audio/<cod>/narracao-ia.wav (mesmo número de amostras) e narracao-ia-<fator>x.wav, acelerada
  com o mesmo atempo de sempre.
- O roteiro passa a usar a versão IA; "voz" continua "estudio" (o mixar.py aplica o mesmo de-esser e a mesma
  compressão de antes, que o autor aprovou). A versão anterior fica em "original_anterior"/"narracao_anterior".
- Modelo: ResembleAI/resemble-enhance (Hugging Face), baixado na primeira vez para ~/.cache/narrador-catolico/.
  Precisa de: pip install torch torchaudio --index-url https://download.pytorch.org/whl/cpu
              pip install --no-deps resemble-enhance && pip install omegaconf resampy matplotlib pandas rich tabulate tqdm
  O pacote importa o DeepSpeed (só usado em treino): entra um módulo vazio no lugar. Os pesos são lidos com
  weights_only=True (só tensores, sem executar código do arquivo baixado).
- Blocos de 30 s com 1 s de fusão, SEM o realinhamento do pacote (que podia deslocar alguns ms): a duração sai
  idêntica e legendas, gatilhos e cortes continuam valendo. Na CPU leva ~5x o tempo do áudio.
Teste (Parte 1, trecho de 22 s, DNSMOS P.835 a -22 LUFS): antes voz 3,40 fundo 4,07 geral 3,14; IA sobre a atual
3,44 / 4,11 / 3,20; IA sobre a gravação + timbre 3,41 / 3,96 / 3,10 (a preferida do autor, no ouvido).
"""
import json
import pathlib
import re
import subprocess
import sys
import types
import urllib.request

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

RAIZ = pathlib.Path(__file__).resolve().parent.parent
MODELO = pathlib.Path.home() / ".cache" / "narrador-catolico" / "resemble-enhance"
ARQUIVOS = ("enhancer_stage2/hparams.yaml", "enhancer_stage2/ds/G/latest", "enhancer_stage2/ds/G/default/mp_rank_00_model_states.pt")
HF = "https://huggingface.co/ResembleAI/resemble-enhance/resolve/main/"


def baixar_modelo() -> pathlib.Path:
    for rel in ARQUIVOS:
        destino = MODELO / rel
        if not destino.exists():
            destino.parent.mkdir(parents=True, exist_ok=True)
            print(f"baixando {rel}…", flush=True)
            urllib.request.urlretrieve(HF + rel, destino)
    return MODELO / "enhancer_stage2"


def carregar_modelo(lambd: float, tau: float):
    for nome in ("deepspeed", "deepspeed.accelerator", "deepspeed.runtime", "deepspeed.runtime.engine", "deepspeed.runtime.utils"):
        sys.modules.setdefault(nome, types.ModuleType(nome))
    sys.modules["deepspeed"].DeepSpeedConfig = object
    sys.modules["deepspeed"].init_distributed = lambda *a, **k: None
    sys.modules["deepspeed.accelerator"].get_accelerator = lambda: None
    sys.modules["deepspeed.runtime.engine"].DeepSpeedEngine = type("DeepSpeedEngine", (), {})
    sys.modules["deepspeed.runtime.utils"].clip_grad_norm_ = lambda *a, **k: None
    import torch
    import yaml
    from resemble_enhance.enhancer.enhancer import Enhancer
    from resemble_enhance.enhancer.hparams import HParams
    from resemble_enhance.inference import remove_weight_norm_recursively

    class Carregador(yaml.SafeLoader):
        pass

    Carregador.add_constructor("tag:yaml.org,2002:python/object/apply:pathlib.PosixPath",
                               lambda l, n: pathlib.Path(*l.construct_sequence(n)))
    run = baixar_modelo()
    hp = HParams(**yaml.load((run / "hparams.yaml").read_text(), Loader=Carregador))
    enh = Enhancer(hp)
    estado = torch.load(run / "ds" / "G" / "default" / "mp_rank_00_model_states.pt", map_location="cpu", weights_only=True)["module"]
    enh.load_state_dict(estado)
    enh.eval()
    enh.configurate_(nfe=64, solver="midpoint", lambd=lambd, tau=tau)
    remove_weight_norm_recursively(enh)
    torch.set_num_threads(4)
    return enh


def realcar(x: np.ndarray, sr: int, enh) -> np.ndarray:
    import torch
    from resemble_enhance.inference import inference_chunk

    n = len(x)
    sr44 = enh.hp.wav_rate
    x44 = resample_poly(x, sr44 // 100, sr // 100).astype(np.float32)
    bloco, fus = 30 * sr44, sr44
    passo = bloco - fus
    acum = np.zeros(len(x44) + bloco, dtype=np.float32)
    peso = np.zeros_like(acum)
    with torch.inference_mode():
        for ini in range(0, len(x44), passo):
            pedaco = x44[ini: ini + bloco]
            if len(pedaco) < sr44 // 10:
                continue
            y = inference_chunk(enh, torch.from_numpy(pedaco.copy()), sr44, "cpu").numpy()
            w = np.ones(len(y), dtype=np.float32)
            r = min(fus, len(y))
            if ini > 0:
                w[:r] = np.linspace(0, 1, r)
            if ini + bloco < len(x44):
                w[-r:] = np.minimum(w[-r:], np.linspace(1, 0, r))
            acum[ini: ini + len(y)] += y * w
            peso[ini: ini + len(y)] += w
            print(f"  bloco a partir de {ini / sr44:5.1f} s pronto", flush=True)
    y44 = acum[: len(x44)] / np.maximum(peso[: len(x44)], 1e-6)
    y = resample_poly(y44, sr // 100, sr44 // 100)[:n]
    return np.pad(y, (0, max(0, n - len(y))))


def _modulo(nome: str):
    import importlib.util
    spec = importlib.util.spec_from_file_location(nome, RAIZ / "scripts" / f"{nome}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def gravacao_cortada(cod: str, n_alvo: int) -> np.ndarray:
    """Gravação do celular (mono, passa-altas 70 Hz) com os mesmos cortes de pausa da narração aprovada."""
    from scipy.signal import butter, sosfiltfilt
    vl = _modulo("voz_locutor")
    ve = vl.ve
    x = ve.carregar(RAIZ / "assets" / "audio" / cod / vl.BRUTA.get(cod, "narracao-bruta.m4a"))
    x = sosfiltfilt(butter(4, 70, "highpass", fs=ve.SR, output="sos"), x)
    limpa = ve.wiener(ve.wpe(x))  # só para achar as pausas exatamente como a voz_estudio achou
    for pm in (0.5, 0.45, 0.75, 0.6, 0.4, 0.55, 0.65, 0.7, 0.8, 1.0):
        plano = vl.planejar_cortes(limpa, pm)
        if plano["n_final"] == n_alvo:
            print(f"cortes reproduzidos: pausa máx. {pm} s, {len(plano['cortes'])} cortes, {n_alvo} amostras", flush=True)
            return vl.aplicar_cortes(x, plano)
    sys.exit(f"nenhum limite de pausa reproduz as {n_alvo} amostras da narração aprovada; nada foi alterado")


def igualar_timbre(y: np.ndarray, referencia: np.ndarray) -> np.ndarray:
    vl = _modulo("voz_locutor")
    ve = vl.ve
    b = ve.bandas_padrao()
    alvo = vl._rel(vl._suave(ve.ltas(referencia, b), 3), b)
    for k, lim in ((5, (-30, 9)), (3, (-6, 6))):
        atual = vl._rel(vl._suave(ve.ltas(y, b), k), b)
        dif = np.clip(alvo - atual, *lim)
        dif[b < 90] = np.minimum(dif[b < 90], 0)
        dif[b > 12000] = np.minimum(dif[b > 12000], 0)
        y = vl._filtrar(y, b, dif)
    return y


def roteiro_de(cod: str) -> tuple[pathlib.Path, dict]:
    for p in sorted((RAIZ / "roteiro").glob(f"{cod}-*.json")):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(d, dict) and "cenas" in d and "slug" in d:
            return p, d
    sys.exit(f"roteiro de {cod} não encontrado")


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    cod = args[0]
    opc = lambda k, v: float(args[args.index(k) + 1]) if k in args else v
    rot_arq, rot = roteiro_de(cod)
    audio = rot["audio"]
    original = audio.get("original_anterior", audio["original"]) if "narracao-ia" in audio["original"] else audio["original"]
    acelerada = audio.get("narracao_anterior", audio["narracao"]) if "narracao-ia" in audio["narracao"] else audio["narracao"]
    x, sr = sf.read(RAIZ / "assets" / original, dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    n_acel = sf.info(RAIZ / "assets" / acelerada).frames
    fator = round(len(x) / n_acel, 2)
    print(f"{cod}: {original} ({len(x) / sr:.1f} s), fator {fator}", flush=True)

    fonte = args[args.index("--fonte") + 1] if "--fonte" in args else "gravacao"
    enh = carregar_modelo(opc("--lambd", 0.5), opc("--tau", 0.5))
    if fonte == "gravacao":
        bruta = gravacao_cortada(cod, len(x)).astype(np.float32)
        y = igualar_timbre(realcar(bruta, sr, enh).astype(np.float64), x.astype(np.float64))
        print("IA sobre a gravação original + timbre igualado ao da narração aprovada", flush=True)
    else:
        y = realcar(x, sr, enh)
        print("IA sobre a narração atual", flush=True)
    assert len(y) == len(x)
    pasta = RAIZ / "assets" / "audio" / cod
    um = pasta / "narracao-ia.wav"
    sf.write(um, y / (np.max(np.abs(y)) + 1e-9) * 10 ** (-3 / 20), sr, subtype="PCM_16")
    rapido = pasta / f"narracao-ia-{fator}x.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(um), "-af", f"atempo={fator}", "-ar", str(sr), "-c:a", "pcm_s16le", str(rapido)], check=True)
    n_novo = sf.info(rapido).frames
    print(f"salvo: {um.name} ({len(y)} amostras, igual à entrada) e {rapido.name} (diferença para a anterior: {abs(n_novo - n_acel) / sr * 1000:.1f} ms)")
    if "--sem-aplicar" in args:
        return
    novo = dict(audio)
    novo.update({"narracao": f"audio/{cod}/{rapido.name}", "original": f"audio/{cod}/{um.name}",
                 "narracao_anterior": acelerada, "original_anterior": original})
    txt = rot_arq.read_text(encoding="utf-8")
    bloco = re.search(r'\n( *)"audio": \{.*?\n\1\}', txt, re.S)
    ind = bloco.group(1)
    trecho = "\n" + ind + '"audio": ' + json.dumps(novo, ensure_ascii=False, indent=len(ind)).replace("\n", "\n" + ind)
    rot_arq.write_text(txt[: bloco.start()] + trecho + txt[bloco.end():], encoding="utf-8")
    print(f"roteiro: {rot_arq.name} usa {rapido.name}; a anterior fica em narracao_anterior")


if __name__ == "__main__":
    main()
