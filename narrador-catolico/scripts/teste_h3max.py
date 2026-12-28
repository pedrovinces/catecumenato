#!/usr/bin/env python3
"""Uso: python3 -I scripts/teste_h3max.py   (teste autorizado pelo autor em 28/12: 2 clipes, H3 Max 1080p, até US$ 1,60)

Gera no MiniMax H3 Max (fal.ai) os mesmos clipes já feitos no Kling, com a mesma direção e as mesmas imagens inicial e final.
Saída: assets/video/ep09/teste-h3max/<id>.mp4. Não envia de novo o que já existe."""
import json
import pathlib
import sys

import requests

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
import fal_clipes as fc  # noqa: E402
from prompt_clipe import montar  # noqa: E402

plano = json.loads((RAIZ / "roteiro/ep09-clipes.json").read_text(encoding="utf-8"))
C = {c["id"]: c for c in plano["clipes"]}
saida = RAIZ / "assets/video/ep09/teste-h3max"
saida.mkdir(parents=True, exist_ok=True)
img = lambda n: fc.data_uri(RAIZ / f"assets/img/ep09/{n}.png")
ped = []
for i in ("v09-genuflexao", "v35-bordao-padre"):
    c = C[i]
    reg = saida / f"{i}.json"
    if (saida / f"{i}.mp4").exists():
        continue
    if reg.exists():
        ped.append((i, json.loads(reg.read_text()))); continue
    p = fc.enviar("minimax/h3-max/image-to-video", {"prompt": montar(c, plano), "prompt_expansion_mode": "disabled", "image_url": img(c["imagem"]),
                  "end_image_url": img(c["fim"]), "duration": 5, "resolution": "1080P", "generate_audio": False})
    reg.write_text(json.dumps(p)); ped.append((i, p)); print("enviado", i, p.get("request_id"), flush=True)
for i, p in ped:
    r = fc.acompanhar(p, i)
    (saida / f"{i}.mp4").write_bytes(requests.get(r["video"]["url"], timeout=300).content)
    print("ok", i, flush=True)
