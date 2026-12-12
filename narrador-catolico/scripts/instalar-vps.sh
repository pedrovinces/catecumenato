#!/usr/bin/env bash
# Prepara uma máquina Ubuntu 24.04 (sem pip no sistema) para produzir os episódios.
# Uso, a partir de narrador-catolico/:  bash scripts/instalar-vps.sh [--ia]
#   --ia  instala também o grupo pesado de requirements-ia.txt (torch, Resemble Enhance, faster-whisper).
# Precisa de sudo (apt). Não grava chave nenhuma: o modelo de ~/.config/narrador-catolico/ambiente vem vazio
# e as chaves são preenchidas à mão (docs/migracao-vps.md, seção 1).
# Conferido em 12/12/2026: nomes dos pacotes apt no Ubuntu 24.04; requirements*.txt resolvidos para Python 3.12.
set -euo pipefail
cd "$(dirname "$0")/.."

IA=0
[ "${1:-}" = "--ia" ] && IA=1
VENV="${NARRADOR_VENV:-$HOME/.venvs/narrador}"
PLAYWRIGHT_VERSAO=1.63.0   # a mesma da sessão na nuvem (storyboard_pdf.cjs e slides_telao.py usam)

echo "== 1/5 pacotes do sistema"
sudo apt-get update -qq
sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
  python3-venv poppler-utils espeak-ng mbrola mbrola-br1 mbrola-br3 mbrola-br4 git curl
command -v ffmpeg >/dev/null || sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq ffmpeg

echo "== 2/5 ambiente Python em $VENV"
[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
"$VENV/bin/pip" install -q --upgrade pip
"$VENV/bin/pip" install -q -r requirements.txt
if [ "$IA" = 1 ]; then
  "$VENV/bin/pip" install -q -r requirements-ia.txt
  "$VENV/bin/pip" install -q --no-deps resemble-enhance==0.0.1
fi

echo "== 3/5 pacotes do Node (Remotion etc.)"
npm ci --no-audit --no-fund
# O Playwright não está no package.json (na nuvem ele vem instalado). Todo "npm ci" apaga esta instalação:
# depois de um npm ci, rode de novo a linha abaixo.
npm install --no-save --no-audit --no-fund "playwright@$PLAYWRIGHT_VERSAO"

echo "== 4/5 navegadores"
# Chromium do Playwright com as bibliotecas do sistema (pede sudo); o Remotion baixa o navegador dele.
npx playwright install --with-deps chromium
npx remotion browser ensure

echo "== 5/5 fontes do Google Fonts"
bash scripts/baixar-fontes.sh

AMB="$HOME/.config/narrador-catolico/ambiente"
if [ ! -f "$AMB" ]; then
  mkdir -p "$(dirname "$AMB")"
  ( umask 077; cat > "$AMB" <<'MODELO'
# Chaves do Narrador Católico. Preencha entre as aspas; este arquivo nunca vai para o Git.
export FAL_KEY=""
export DRIVE_PONTE=""
# Opcional: caminho de um Chrome para o Remotion (vazio = o que "npx remotion browser ensure" baixou).
# export CHROMIUM=""
MODELO
  )
  echo "Modelo de chaves criado em $AMB (permissão 600). Preencha antes de usar o fal.ai ou o Drive."
fi

cat <<FIM

Pronto. Em cada sessão de trabalho:
  source "$VENV/bin/activate"
  source "$AMB"
  cd $(pwd)
FIM
