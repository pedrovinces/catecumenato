apt-get update -qq
DEBIAN_FRONTEND=noninteractive apt-get install -y -qq espeak-ng mbrola mbrola-br1 mbrola-br3 mbrola-br4
pip install -q numpy==2.3.4 scipy==1.16.3 librosa==0.11.0 pyloudnorm==0.1.1 matplotlib==3.10.7
if [ -d catecumenato/narrador-catolico ]; then (cd catecumenato/narrador-catolico && npm ci --no-audit --no-fund && bash scripts/baixar-fontes.sh); fi
