# Origem das skills instaladas no projeto

Todas revisadas antes de instalar (licença, scripts, chamadas de rede, telemetria). Copiadas dos repositórios
oficiais; para atualizar, copiar de novo de uma versão nova, revisar e trocar o commit registrado aqui.

## HyperFrames (HeyGen)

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

## Remotion (equipe do Remotion)

Instaladas a pedido do autor em 29/11/2026. Os episódios são montados no Remotion (4.0.546), então estas são as
mais úteis no dia a dia; a de entrada é `/remotion-best-practices`.
- Origem: https://github.com/remotion-dev/skills, pasta `skills/`, commit `a3f40988` (24/11/2026). As 14 skills:
  best-practices, captions, create, docs, elements, interactivity, license, maps, markup, multimedia, render,
  saas, studio, upgrade.
- Licença: o repositório não traz arquivo de licença; o próprio Remotion orienta copiar as skills para dentro do
  projeto (é o que o instalador deles faz). Uso restrito a este projeto.
- Pontos de atenção: as técnicas de mapa pedem chave da MapTiler ou do Google Map Tiles (só se o vídeo usar mapa);
  `/remotion-upgrade` atualiza o Remotion e pacotes: rodar só com pedido do autor.

## Impeccable (Paul Bakaus)

Instalada a pedido do autor em 29/11/2026. Vocabulário e comandos de design para planejar, criticar e polir telas
(cartelas, títulos, sobreposições em HTML/CSS ou React). Entrada: `/impeccable`.
- Origem: https://github.com/pbakaus/impeccable, pasta `.claude/skills/impeccable` (variante para Claude Code),
  commit `89dd7ea` (28/11/2026). Licença Apache 2.0 (`IMPECCABLE-LICENSE.txt`, `IMPECCABLE-NOTICE.md`).
- Pontos de atenção: alguns comandos chamam `scripts/impeccable`, que baixa um programa auxiliar (engine 0.1.32) das
  releases oficiais do GitHub e só o executa se a assinatura SHA-256 bater com `engine-checksums.txt`; o modo de
  edição ao vivo conversa só com um servidor local. Sem telemetria encontrada. O "hook" automático de design que o
  instalador oficial oferece NÃO foi instalado.

## Taste Skill (Leonxlnx)

Instalada a pedido do autor em 29/11/2026. Diretrizes contra o visual genérico de IA em páginas; nome interno da
skill: `design-taste-frontend`.
- Origem: https://github.com/Leonxlnx/taste-skill, pasta `skills/taste-skill`, commit `952435f` (27/11/2026).
  Licença MIT (`TASTE-SKILL-LICENSE.txt`).
- Pontos de atenção: é um kit para sites (40 MB de fotos de acervo, cenas, ícones e componentes); as fotos vêm do
  Unsplash e do Wikimedia Commons com autor e licença em `assets/photos/photos.json`; `scripts/photos.mjs` busca
  fotos na internet (picsum.photos, Wikimedia) quando monta uma página com foto. Sem telemetria.

## Não instaladas

- "Whisper com FFmpeg": não existe uma skill oficial, só dezenas de versões de terceiros. O projeto já transcreve e
  confere legendas com faster-whisper + ffmpeg (scripts de sincronia e verificação), e a skill `media-use` do
  HyperFrames também transcreve. Se o autor indicar uma específica, revisar e instalar como as outras.
