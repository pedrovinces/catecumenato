#!/usr/bin/env bash
# Prévia das versões A e B: mixagem completa de cada uma e render só dos trechos com as frases trocadas.
# Troca o roteiro e os tempos de lugar só durante a geração e devolve tudo no fim (mesmo se falhar).
set -euo pipefail
S=/tmp/claude-0/-home-user-catecumenato/5c8f118b-9178-5d37-bb7c-542fcd743cb7/scratchpad/nomes
cd /home/user/catecumenato/narrador-catolico
ROT=roteiro/ep05-o-motivo-de-tudo-isso.json
mkdir -p "$S/bak"
cp out/ep05-linha-do-tempo.json out/ep05-mix.wav roteiro/ep05-timestamps.json "$ROT" "$S/bak/"
devolver() {
  cp "$S/bak/ep05-linha-do-tempo.json" "$S/bak/ep05-mix.wav" out/
  cp "$S/bak/ep05-timestamps.json" roteiro/
  cp "$S/bak/ep05-o-motivo-de-tudo-isso.json" "$ROT"
}
trap devolver EXIT
for V in B A; do
  cp "roteiro/ep05-timestamps-nomes-$V.json" roteiro/ep05-timestamps.json
  python3 -I -c "
import json,sys
p=sys.argv[1]; d=json.load(open(p,encoding='utf-8'))
d['audio']['narracao']='audio/ep05/narracao-nomes-'+sys.argv[2]+'-1.3x.wav'
open(p,'w',encoding='utf-8').write(json.dumps(d,ensure_ascii=False,indent=2))" "$ROT" "$V"
  npx tsx scripts/linha-do-tempo.ts ep05 > "$S/linha-$V.log" 2>&1
  python3 -I scripts/mixar.py ep05 > "$S/mix-$V.log" 2>&1
  cp out/ep05-mix.wav "$S/mix-$V.wav"
  cp out/ep05-linha-do-tempo.json "$S/linha-$V.json"
done
# com a versão A no lugar: render dos dois trechos (quadros passados em $1 e $2, ex.: 480-780 2470-2660)
for F in "$@"; do
  npx remotion render src/index.ts ep05 "$S/seg-$F.mp4" --frames="$F" --muted --crf=18 --concurrency=3 --log=error
done
echo pronto
