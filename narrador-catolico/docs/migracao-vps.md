# Migração da produção para a VPS

Inventário feito em 12/12/2026 na sessão do Claude na nuvem (ambiente "catecumenato"), para levar a produção a uma
VPS Ubuntu 24.04 com ffmpeg 6.1.1, Node 22 e Python 3.12 sem pip. Nenhum valor de chave ou senha aparece aqui;
apenas nomes de variáveis e onde cada coisa mora.

## 1. Serviços e credenciais

| Serviço | Na nuvem, hoje | Na VPS |
|---|---|---|
| fal.ai (clipes Kling, trilha ElevenLabs Music, sonoplastia MMAudio, efeitos ElevenLabs SFX, voz Chatterbox HD) | Segredo de rede do ambiente: o proxy da nuvem põe o cabeçalho `Authorization` nas chamadas a `api.fal.ai` e `queue.fal.run`. Não há variável de ambiente nem `.env`; os scripts mandam o texto fixo `Key proxy-injected` e o proxy troca pela chave. | Variável `FAL_KEY`. `fal_clipes.py` já a lê. `foley_ia.py`, `sfx_ia.py`, `trilha_ia.py`, `voz_chatter.py` e os testes `assets/audio/ep05/nomes-sintese/tts.py` e `sts.py` ainda têm o texto fixo e serão recusados pelo fal.ai até lerem `FAL_KEY` (ver seção 5). A chave guardada na nuvem não é legível de dentro da sessão: copiar a que você guardou ou criar outra no painel do fal.ai. |
| Google Drive | Variável `DRIVE_PONTE` (URL do app da Web do Apps Script, com `?chave=`), lida por `drive_sync.py` e `drive_enviar.py`; código da ponte em `scripts/drive_ponte.gs`. Opcionais que o código lê: `DRIVE_HOST` (padrão `www.googleapis.com`) e `DRIVE_TOKEN` (token avulso de 1 hora). `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET` e `GOOGLE_REFRESH_TOKEN` existem no código, mas essa opção foi recusada. Reserva: conector Google Drive do claude.ai (até 10 MB por arquivo). | Copiar o valor de `DRIVE_PONTE` das variáveis do ambiente "catecumenato" (configurações do ambiente no claude.ai) ou da implantação do Apps Script para `~/.config/narrador-catolico/ambiente`. Teste sem enviar nada: `python3 -I scripts/drive_enviar.py listar`. |
| Canva | Conector do claude.ai (ferramentas `mcp__Canva__*`), autorizado na conta; sem chave nem variável. A permissão de uso está em `../.claude/settings.json` (raiz do repositório). Nenhum script fala com o Canva: gerar, editar e exportar passa pelo Claude; o PNG exportado é baixado com `curl` do link temporário. | Os conectores do claude.ai acompanham o Claude Code quando ele entra com a conta do claude.ai (login da assinatura). Com login por chave de API eles não aparecem, e as imagens de cena teriam de ser feitas no Canva pelo navegador. |
| Narração | 1) gravação do autor (m4a do celular) tratada por `voz_estudio.py` (local); 2) Chatterbox HD pelo fal.ai (`voz_chatter.py`, mesma chave do fal.ai), com a referência fixa `assets/voz/referencia-narrador.mp3` (no Git); 3) opcional e local: Resemble Enhance (`voz_ia.py`, modelo baixado sozinho para `~/.cache/narrador-catolico/resemble-enhance`, 681 MB); 4) voz-guia robótica com espeak-ng + MBROLA (`guia_espeak.py`); 5) tempos de palavra opcionais com faster-whisper (`tempos_whisper.py`). O OmniVoice (`/home/user/vs-env`) não existe mais nesta máquina e não serve para episódio publicado (licença não comercial). | Igual, com `FAL_KEY`. |
| GitHub | Proxy git da nuvem. | Credencial própria (chave SSH ou token) para clonar e enviar ao branch. |

Telemetria do HyperFrames: `../.claude/settings.json` define `HYPERFRAMES_NO_TELEMETRY=1` e `DO_NOT_TRACK=1` para as
sessões do Claude. Rodando `npx hyperframes` à mão na VPS, exportar as duas antes.

## 2. Programas e pacotes

| Item | Versão em uso | Para quê | Na VPS |
|---|---|---|---|
| ffmpeg e ffprobe | 6.1.1 (a mesma da VPS) | corte, mixagem final, versão leve, medições | já instalado |
| Node e npm | 22.23 e 10.9 | Remotion, tsx, Playwright | `npm ci` |
| Pacotes npm (`package.json`) | remotion e @remotion/* 4.0.546, react 19.2.0, zod 3.25.76, delaunator 5; tsx 4.20.6, typescript 5.9.3 | montagem, render, capa, linha do tempo | `npm ci` |
| Playwright | 1.63.0, **fora do package.json** (na nuvem vem instalado) | PDFs do storyboard (`storyboard_pdf.cjs`), conferência de quadros (`storyboard_quadros.cjs`), slides do telão (`slides_telao.py`) | `instalar-vps.sh` instala sem gravar no package.json |
| Navegador do Remotion | chrome-headless-shell em `/opt/pw-browsers` (caminho fixo em `remotion.config.ts` e `scripts/config-render.ts`, depois de `CHROMIUM`) | render | `npx remotion browser ensure` (o caminho fixo é ignorado quando não existe) ou `CHROMIUM` |
| Python | 3.13 aqui, 3.12 na VPS | scripts de som, imagem, Drive e fal.ai | ambiente virtual com `requirements.txt` (resolvido para 3.12 em 12/12) |
| Grupo pesado opcional | torch 2.15 (CPU), resemble-enhance 0.0.1, faster-whisper 1.2.1 | `voz_ia.py`, `tempos_whisper.py` | `instalar-vps.sh --ia` |
| espeak-ng e MBROLA | 1.51, vozes br1, br3, br4 | voz-guia | apt |
| poppler-utils | 24.02 | `pdftotext` e `pdfinfo` (conferir PDFs, extrair o Catecismo) | apt |
| Fontes | Anton, Montserrat 800/900, Cinzel 600/700 (Google Fonts, OFL) | títulos e legendas | `scripts/baixar-fontes.sh` |
| HyperFrames | 0.9.106 via `npx` | vinheta guardada em `motion/` (não usada nos episódios) | baixa na hora |
| Blender | 4.0.2 | teste antigo em `3d/` | dispensável |

Quem usa cada pacote Python está no topo de `requirements.txt`. Os nomes dos pacotes apt foram conferidos no apt do
Ubuntu 24.04 desta máquina (ela também é 24.04).

## 3. Fluxo de um episódio, do roteiro ao vídeo

1. **Roteiro e storyboard**: texto em `docs/<cod>-roteiro.md`; storyboard gerado por `scripts/storyboard_<cod>.py`
   (Pillow) em `docs/<cod>-storyboard.html`; PDFs com `node scripts/storyboard_pdf.cjs <html> <celular.pdf> <A4.pdf>`;
   conferência de sobreposições com `node scripts/storyboard_quadros.cjs <html> <pasta> [--cartao] <índices>`;
   Drive com `python3 -I scripts/drive_sync.py <cod> --storyboard`.
2. **Imagens de cena**: Canva (conector) → PNG em `assets/img/<cod>/` → `drive_sync.py <cod> --imagens`. Ids em
   `roteiro/elenco-*.json`; páginas do design de exportação do Credo em `roteiro/credo01-canva-paginas.json`.
3. **Clipes**: `roteiro/<cod>-clipes.json` com o bloco `direcao` → `python3 -I scripts/fal_clipes.py <cod> --so <id>`
   mostra prompt e custo sem enviar; `--enviar` gera, depois do "sim" do autor; os MP4 vão para `assets/video/<cod>/`
   e para o Drive sozinhos. Ajustes: `retemporizar.py`, `logo_no_clipe.py`, `slide_no_clipe.py`.
4. **Narração**: `assets/audio/<cod>/narracao-bruta.m4a` → `drive_sync.py <cod> --audio` → `voz_estudio.py` →
   `sincronizar.py`, `refinar_tempos.py`, `acelerar.py` (1,3x) → `voz_chatter.py <cod>`.
5. **Montagem**: roteiro e planos em `roteiro/`, componentes em `src/`; `npx tsx scripts/linha-do-tempo.ts`;
   `npm run studio` para ver; `python3 -I scripts/conferir_congela.py <cod>` para o bordão.
6. **Som**: `roteiro/<cod>-trilha.json` → `trilha_ia.py <cod>`; `foley_ia.py <cod>` (lê `out/<cod>-video-mudo.mp4`);
   `sfx_ia.py` para efeitos pontuais; conferência com `mixar.py <cod> --stems`.
7. **Final**: `bash scripts/final.sh <cod>` faz render mudo, linha do tempo, `sincronizar.py`, `mixar.py`,
   `listar_clipes.py`, junção no ffmpeg, versão leve 720p, `npx tsx scripts/capa.ts` e
   `drive_sync.py --video --legenda --capa`. Variações: `--so-audio`, `--sem-drive`, `--ressincronizar`.
8. **Legenda**: `docs/<cod>-legenda-instagram.md`, enviada com `--legenda`.

Todo passo que chama o fal.ai (3, 4 e 6) continua exigindo a autorização prévia do autor com quantidade e custo.

## 4. O que fica fora do Git e onde está hoje

| Item | Onde, na nuvem | Tamanho | Cópia no Drive | Como chega à VPS |
|---|---|---|---|---|
| Gravações originais do autor (m4a) | `assets/audio/<ep>/narracao-bruta*.m4a` e envios do chat da sessão | 2 a 3 MB cada | sim, `Áudio bruto` de cada episódio | baixar do Drive |
| Narrações tratadas que os roteiros usam (wav) | `assets/audio/` e `assets/audio/ep02` a `ep05` | 168 MB (as existentes) | não | ver seção 5, item 4 |
| Versões anteriores da narração, trilhas e guias antigas (`fundo.wav`, `narracao-guia*.wav`) | `assets/audio/` | cerca de 550 MB | não | regeneráveis (`fundo.py`, `guia_espeak.py`) ou dispensáveis |
| Tomadas sintetizadas dos nomes do casal (Ep. 04) | `assets/audio/ep05/nomes-sintese/` | 3,7 MB | não | os dois `.py` entram no Git; os áudios ficam |
| Cópias com cor igualada | `assets/cor/` | 336 MB | não | `python3 -I scripts/igualar_cor.py <cod>` |
| Renders (`out/`) | `out/` | 1,5 GB | finais, leves, capas e legendas: sim | mix e vídeo mudo saem de novo no `final.sh` |
| Fontes | `assets/fonts/*.ttf` | 0,6 MB | não | `scripts/baixar-fontes.sh` |
| Música licenciada do ep. 1 | `assets/sfx/licenciado-turn-down-for-what.wav` | 0,9 MB | não | levar à mão se o ep. 1 for renderizado de novo (veio de um envio do autor) |
| Pacotes do Node | `node_modules/` | 850 MB | não | `npm ci` |
| Renders da vinheta HyperFrames | `motion/vinheta-encerramento/renders/` e `.hyperframes/` | 197 MB | não | regeneráveis; vinheta fora de uso |
| Modelo do Resemble Enhance | `~/.cache/narrador-catolico/resemble-enhance` | 681 MB | não | baixa sozinho no primeiro `voz_ia.py` |
| Catecismo oficial em PDF (375 p.) e texto extraído | envios do chat da sessão; `cic.txt` na área de rascunho | 2,4 MB e 1,4 MB | não | levar o PDF que você enviou em 29/11 e rodar `pdftotext -layout`; fica fora do Git por ser texto com direitos de editora |
| PDF do Gustavo com o roteiro do Credo Ep. 01 | envios do chat da sessão | 1,7 MB | não | o texto já está em `docs/credo01-roteiro.md` |
| Fotos enviadas de pessoas reais (Gustavo, casal, padre) | envios do chat e área de rascunho | poucos MB | não | ficam fora do Git por regra; cópias nos designs do Canva |
| Área de rascunho da sessão | `/tmp/claude-0/.../scratchpad` | 3,5 GB | não | o código foi copiado para `rascunhos-sessao/`; o resto são conferências e testes |
| Configuração do ambiente da nuvem | configurações do ambiente "catecumenato" no claude.ai | | | `DRIVE_PONTE` e o segredo do fal.ai vão à mão para `~/.config/narrador-catolico/ambiente`; o script de preparação tem cópia em `rascunhos-sessao/setup-ambiente-nuvem.sh` |

Imagens de cena (`assets/img/`, 682 MB), clipes (`assets/video/`, 555 MB), trilhas por cena (`assets/trilha/`) e
efeitos (`assets/sfx/`, exceto a música licenciada) já estão no Git. `.claude/settings.local.json` não existe.

## 5. O que muda na VPS (pendências em 12/12)

1. **Chave do fal.ai**: trocar o texto fixo `Key proxy-injected` por `FAL_KEY` (com o texto fixo como reserva, para
   a nuvem continuar igual) em `foley_ia.py`, `sfx_ia.py`, `trilha_ia.py`, `voz_chatter.py`, `tts.py` e `sts.py`.
2. **Caminho fixo**: `scripts/storyboard_ep05.py` aponta para `/home/user/catecumenato/narrador-catolico`; em outra
   pasta, ele não acha os arquivos.
3. **Playwright fora do package.json**: todo `npm ci` o apaga; reinstalar com a linha indicada no `instalar-vps.sh`
   ou declará-lo em `devDependencies`.
4. **Narrações ausentes nesta máquina**: os roteiros do ep. 3 (partes 1 e 2, códigos ep03 e ep04) apontam para
   `narracao-chatter.wav` e `narracao-chatter-1.3x.wav`, que não estão aqui nem no Drive (busca por nome em 12/12);
   o `assets/audio/ep06/` do Ep. 5 (montado em outra sessão) também não. As narrações tratadas do ep. 2 e do Ep. 04
   de Natal existem aqui e não achei cópia delas no Drive.
5. **Disco**: cada render deixa `/tmp/remotion-webpack-bundle-*` (cerca de 1 GB); o `final.sh` apaga as de mais de
   1 hora, os renders avulsos não.

## 6. Primeiros passos na VPS

```bash
git clone -b claude/new-session-6fexoq https://github.com/pedrovinces/catecumenato.git narrador-vps
cd narrador-vps/narrador-catolico
bash scripts/instalar-vps.sh            # acrescentar --ia para o grupo pesado
nano ~/.config/narrador-catolico/ambiente   # preencher FAL_KEY e DRIVE_PONTE
source ~/.venvs/narrador/bin/activate && source ~/.config/narrador-catolico/ambiente
npm run tipos                           # confere o TypeScript
python3 -I scripts/drive_enviar.py listar   # confere a ponte do Drive sem enviar nada
python3 -I scripts/fal_clipes.py credo01 --saldo   # confere a chave do fal.ai (mostra o saldo, não gera nada)
```
