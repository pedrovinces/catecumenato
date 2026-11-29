# Skills do HyperFrames (HeyGen)

Instaladas a pedido do autor em 29/11/2026 para pôr motion graphics nos vídeos.

- Origem: repositório oficial https://github.com/heygen-com/hyperframes, pasta `skills/`, commit
  `556d44929e964f04f7e38a96f3d09832e6a4f5e2` (CLI `hyperframes` 0.9.106 no npm). Licença Apache 2.0
  (`HYPERFRAMES-LICENSE.txt`).
- Pacote publicado completo: hyperframes (entrada principal), hyperframes-cli, hyperframes-registry, media-use,
  reverse-any-video, style-sampling, remotion-to-hyperframes, slideshow, figma.
- Revisadas antes de instalar. Pontos de atenção (todos opcionais): `cloud render` envia o projeto aos servidores da
  HeyGen e exige login ou chave; `share`/`publish` sobem o vídeo para páginas da HeyGen; o relato de erros vai para
  um canal público; a CLI manda estatísticas de uso.
- Regra do projeto: renderizar sempre localmente; `cloud render`, `share`, `publish`, `auth login` e relatos de
  feedback só com pedido explícito do autor. A telemetria fica desligada em `.claude/settings.json`
  (`HYPERFRAMES_NO_TELEMETRY=1` e `DO_NOT_TRACK=1`), o que também suspende o relato automático depois de cada render.
- Atualizar: copiar de novo a pasta `skills/` de uma versão nova do repositório oficial, revisar e trocar o commit acima.
