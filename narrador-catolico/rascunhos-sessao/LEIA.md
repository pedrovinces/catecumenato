# Rascunhos da sessão na nuvem (registro, não é ferramenta)

Scripts de uso único que ficaram na área temporária da sessão do Claude na nuvem entre 24/11 e 12/12/2026
(conferências de quadro, testes de voz, montagem dos storyboards antigos, medições). Vieram para o Git em 12/12, a
pedido do autor, antes da migração para a VPS, para que nenhum código da produção ficasse apenas naquela máquina.

- Não rodam como estão: vários apontam para caminhos da máquina da nuvem ou para arquivos que não estão no Git.
- O que virou ferramenta já está em `scripts/` (por exemplo: `scripts/cabeca.py` e `scripts/pele.py` daqui deram
  origem a `scripts/troca_cabeca.py` e `scripts/pele_morena.py`; `realce_ia.py` deu origem a `scripts/voz_ia.py`;
  os conferidores de quadro do storyboard viraram `scripts/storyboard_quadros.cjs`).
- `setup-ambiente-nuvem.sh` é a cópia do script de preparação do ambiente "catecumenato" da nuvem; na VPS o
  equivalente é `scripts/instalar-vps.sh`.
- Ficaram de fora: o gerador antigo do storyboard do Ep. 04 (tinha o nome antigo do casal; o atual é
  `scripts/storyboard_ep05.py`), cópias idênticas de arquivos já versionados e todo arquivo de dados (transcrições,
  respostas do fal.ai, cópias de segurança de roteiro), imagem, áudio ou vídeo.
