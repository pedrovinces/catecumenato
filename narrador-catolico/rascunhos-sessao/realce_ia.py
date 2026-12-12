#!/usr/bin/env python3
"""Realce de voz por IA (Resemble Enhance) mantendo a duração exata da entrada.

Uso: python3 -I realce_ia.py <modelo_dir> <entrada.wav> <saida.wav> [--lambd 0.5] [--tau 0.5] [--nfe 64] [--so-limpeza]
- lambd: força do redutor de ruído interno (0 a 1); tau: "temperatura" do realce (0 a 1, maior = mais criativo).
- --so-limpeza: usa só o redutor de ruído do modelo (sem o realce gerativo).
Blocos de 30 s com 1 s de fusão, SEM o realinhamento do pacote (que podia deslocar alguns ms).
"""
import sys
import types
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
import yaml
from scipy.signal import resample_poly

# o pacote importa o DeepSpeed (só usado no treino): módulos vazios no lugar
for nome in ("deepspeed", "deepspeed.accelerator", "deepspeed.runtime", "deepspeed.runtime.engine", "deepspeed.runtime.utils"):
    sys.modules[nome] = types.ModuleType(nome)
sys.modules["deepspeed"].DeepSpeedConfig = object
sys.modules["deepspeed"].init_distributed = lambda *a, **k: None
sys.modules["deepspeed.accelerator"].get_accelerator = lambda: None
sys.modules["deepspeed.runtime.engine"].DeepSpeedEngine = type("DeepSpeedEngine", (), {})
sys.modules["deepspeed.runtime.utils"].clip_grad_norm_ = lambda *a, **k: None

from resemble_enhance.enhancer.enhancer import Enhancer  # noqa: E402
from resemble_enhance.enhancer.hparams import HParams  # noqa: E402
from resemble_enhance.inference import inference_chunk, remove_weight_norm_recursively  # noqa: E402


class Carregador(yaml.SafeLoader):
    pass


Carregador.add_constructor("tag:yaml.org,2002:python/object/apply:pathlib.PosixPath", lambda l, n: Path(*l.construct_sequence(n)))


def opc(args, nome, padrao):
    return float(args[args.index(nome) + 1]) if nome in args else padrao


def main():
    modelo, entrada, saida = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    args = sys.argv[4:]
    run = modelo / "enhancer_stage2"
    hp = HParams(**yaml.load((run / "hparams.yaml").read_text(), Loader=Carregador))
    enh = Enhancer(hp)
    estado = torch.load(run / "ds" / "G" / "default" / "mp_rank_00_model_states.pt", map_location="cpu", weights_only=True)["module"]
    enh.load_state_dict(estado)
    enh.eval()
    torch.set_num_threads(4)
    so_limpeza = "--so-limpeza" in args
    modelo_uso = enh.denoiser if so_limpeza else enh
    if not so_limpeza:
        enh.configurate_(nfe=int(opc(args, "--nfe", 64)), solver="midpoint", lambd=opc(args, "--lambd", 0.5), tau=opc(args, "--tau", 0.5))
    remove_weight_norm_recursively(modelo_uso)

    x, sr = sf.read(entrada, dtype="float32")
    if x.ndim > 1:
        x = x.mean(1)
    n_orig = len(x)
    x44 = resample_poly(x, 441, sr // 100).astype(np.float32)  # 48 kHz → 44,1 kHz
    sr44 = hp.wav_rate
    bloco, fus = 30 * sr44, 1 * sr44
    passo = bloco - fus
    saida44 = np.zeros(len(x44) + bloco, dtype=np.float32)
    peso = np.zeros_like(saida44)
    with torch.inference_mode():
        for ini in range(0, len(x44), passo):
            pedaco = torch.from_numpy(x44[ini: ini + bloco].copy())
            if len(pedaco) < sr44 // 10:
                continue
            y = inference_chunk(modelo_uso, pedaco, sr44, "cpu").numpy()
            w = np.ones(len(y), dtype=np.float32)
            r = min(fus, len(y))
            if ini > 0:
                w[:r] = np.linspace(0, 1, r)
            if ini + bloco < len(x44):
                w[-r:] = np.minimum(w[-r:], np.linspace(1, 0, r))
            saida44[ini: ini + len(y)] += y * w
            peso[ini: ini + len(y)] += w
            print(f"  bloco {ini / sr44:6.1f}s ok", flush=True)
    y44 = saida44[: len(x44)] / np.maximum(peso[: len(x44)], 1e-6)
    y = resample_poly(y44, sr // 100, 441)[:n_orig]
    if len(y) < n_orig:
        y = np.pad(y, (0, n_orig - len(y)))
    sf.write(saida, y / (np.max(np.abs(y)) + 1e-9) * 10 ** (-3 / 20), sr, subtype="PCM_16")
    print(f"salvo: {saida} ({len(y)} amostras, igual à entrada: {len(y) == n_orig})")


if __name__ == "__main__":
    main()
