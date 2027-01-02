# Narrador Católico · instruções do projeto

## fal.ai: NADA sem autorização prévia do autor (regra do autor, 03/12)

Toda chamada ao fal.ai custa dinheiro. Antes de QUALQUER geração (imagem, clipe, trilha, sonoplastia, voz,
teste ou refação), pedir autorização ao autor dizendo o que será gerado, quantas chamadas e o custo estimado, e
esperar o "sim". Autorização vale para o pedido descrito, não para os seguintes. Em 02/12 as 30 imagens do
storyboard do Ep. 05 foram geradas no fal.ai sem ele pedir (o padrão era o Canva) e o saldo acabou. Imagens de
cena: Canva. Scripts que chamam o fal.ai (fal_clipes.py, trilha_ia.py, foley_ia.py, voz_chatter.py etc.) seguem
a mesma regra, inclusive dentro do fluxo de episódio novo descrito abaixo.

## Prompt de clipe: ordens exatas, nunca genérico (regra do autor, 07/12)

O autor cobrou: "prompts meio genéricos ... sem dar as ordens exatas para o modelo ... tendo que refazer o trabalho o
tempo todo". Todo clipe novo do fal.ai leva o bloco `"direcao"` em `roteiro/<cod>-clipes.json` (campos e motivos no
topo de `scripts/prompt_clipe.py`); o `fal_clipes.py` monta o prompt, confere e RECUSA o envio se faltar algo. Sem
`--enviar` ele só mostra o prompt final e o custo (é isso que se mostra ao autor para pedir a autorização).
- Personagens com rótulo fixo em maiúsculas (THE WOMAN, THE MAN) e a posição no quadro (LEFT/RIGHT); o mesmo rótulo
  em todas as frases, sem "he/she" soltos.
- Quadro inicial descrito como está na imagem: qual mão (direita/esquerda) está onde, onde estão os outros braços.
- Batidas com tempo (de/até em segundos, cobrindo o clipe todo), uma ação por frase, SEMPRE com o lado do membro.
  Cada pessoa mexe um membro por vez; quem aponta com a mão que estava no peito usa a MESMA mão (no bordão do casal
  o Leandro trocou de mão e o Kling deformou os rostos na passagem). Duas pessoas coladas trocando a pose do braço ao
  mesmo tempo o Kling não resolve (2 tentativas no bordão: as mãos se juntam no meio); planejar uma por vez. Corte
  seco entre as duas poses o autor RECUSOU ("tá cortando"): ele quer o gesto contínuo do clipe gerado. Para o gesto
  cair na palavra, `scripts/retemporizar.py` refaz o tempo do clipe (mapa quadro de saída:quadro de entrada; acelera
  só o gesto, sem misturar quadros, que duplica o rosto). Bordão do Ep. 4: s17c-casal-bordao-gesto. Gesto acelerado
  1,9x o autor achou "meio corrido": ficar perto de 1,2x. No pedido do clipe do bordão, a pose final (apontando)
  tem de durar até o fim de "também", onde a imagem congela.
- Quadro final (a pose que o Remotion congela), o que fica parado (`fixo`) e câmera concreta (static/locked-off).
- Proibido termo vago (naturally, some, gestures, a bit, cinematic camera...); o conferidor lista e barra.
- Até 2500 caracteres no prompt montado (limite do campo na API oficial da Kling); não repetir o que o estilo já diz.
- Quando a pose final importa, dar a imagem final (`"fim"`) ou gerar no sentido inverso e usar `"inverter": true`:
  mão que COBRE a estampa no clipe gerado vira mão que revela a estampa certa no invertido, e o último quadro é a
  imagem aprovada.
- Imagens de cena (Canva): mesma disciplina no texto (quem, onde no quadro, qual mão segura o quê, contagem de
  pessoas, o que não pode aparecer).

## "O que falta?": quadro de status (pedido do autor, 14/12)

Quando o autor perguntar o que falta, responder POR EPISÓDIO, em texto corrido curto: "Episódio tal: já está pronto
isso e isso; falta isso e isso". Nunca em tabela por elemento (narração, gravação, clipes...): ele recusou esse
formato em 14/12. Episódio publicado ou sem pendência leva uma linha. Conferir antes (listar as pastas do Drive pela
ponte, `docs/`, `roteiro/`, `out/`, `assets/audio/`), nunca de cabeça.
Cada parte de um episódio em partes é um vídeo próprio, com narração, legenda, capas, vídeo e brutos na pasta da
parte (o storyboard comum fica na pasta do episódio). Série do Credo: lançamento depois, com 3 episódios em dias
seguidos; não agendar o Ep. 01 sozinho. Situação em 14/12: Ep. 04 (Natal) pronto, sobe no domingo da semana que vem
(dia e hora a confirmar); Ep. 05 publicado; Ep. 06 (duas partes) e Credo em discussão.

## Entrega no Google Drive (pedido do autor)

### Envio automático, sem o autor pedir (regra do autor, 28/11)

Reforçada pelo autor em 07/12 ("Fez, manda. Se teve uma atualização, você substitui o arquivo"): vale para TUDO,
inclusive prévias (com nome "<rotulo> - Prévia ... .mp4"; ficam na subpasta "Prévias" do episódio, ver abaixo), imagens de prévia, clipes, roteiro/narração (documento
Google), storyboard, legenda e capas. Nunca usar `--sem-drive` nem esperar aprovação para subir: a aprovação do autor
decide o que entra no vídeo, não o que vai para o Drive. Onde abaixo aparece "só então drive_sync", ler como
"subir já a prévia e, aprovada, subir a final". Fim de cada tarefa: `drive_sync.py <cod>` com as opções do que mudou.

Tudo o que for produzido sobe para o Drive na hora, sem esperar pedido, e a versão nova substitui a anterior
(mesmo nome no Drive; na pasta fica só a última). Ferramenta: `python3 -I scripts/drive_sync.py <cod> [opções]`,
que compara o MD5 e só envia o que mudou; destinos em `roteiro/drive-pastas.json`.
- Vídeo final: automático no fim de `scripts/final.sh` (`--video`). Uma cópia antiga com o nome do arquivo de saída
  (`<slug>.mp4`, como as que o autor subiu à mão) vai para a lixeira do Drive quando a nova sobe.
- Versão leve (baixa resolução, 720p, para o celular): o `final.sh` gera `out/<slug>-leve.mp4` a partir da final e o
  `--video` envia junto, como `<rotulo> - <título> - versão leve (celular).mp4`, substituindo a anterior. Toda versão
  leve gerada de outro jeito também sobe (pedido do autor).
- Clipes do fal.ai: automático no fim de `scripts/fal_clipes.py` (`--clipes`).
- Imagens do Canva: logo depois de baixar os PNGs para `assets/img/<cod>/`, rodar `--imagens`.
- Áudio: logo depois de receber uma gravação (`assets/audio/<cod>/*.m4a`), rodar `--audio`. Gravação nova de um
  episódio que já tem uma: dar outro nome no mapa (`audio`) para não apagar a anterior, a não ser que o autor diga
  que a antiga não vale mais.
- Legenda do Instagram (regra do autor): todo vídeo tem legenda, escrita em `docs/<cod>-legenda-instagram.md` (o texto
  do post dentro de um bloco ```), terminando com exatamente 5 hashtags na última linha, sempre com
  #narradorcatolico entre elas. Referências citadas na legenda seguem a regra de sempre: só as conferidas.
  `--legenda` gera o .txt e envia para a pasta do vídeo como `<rotulo> - Legenda do Instagram.txt`; recusa o envio se
  a última linha não tiver 5 hashtags. O `final.sh` já chama `--video --legenda`; se a legenda mudar sem render, rodar
  `--legenda`.
- Capa do vídeo (pedido do autor, 28/11): todo vídeo tem capa no Drive. O `final.sh` roda `npx tsx scripts/capa.ts <cod>`
  depois do vídeo e envia com `--capa`: `<rotulo> - Capa (Reels 1080x1920).png`, `<rotulo> - Capa (grade 4x5).jpg` e
  `<rotulo> - Capa (grade 3x4).jpg`, na pasta do vídeo, substituindo as anteriores. Os dados vêm de `"capa"` no roteiro
  (titulo, episodio, imagem, enquadre, cores); mudou a capa sem render, rodar `capa.ts` e depois `--capa`.
- Storyboard: depois de gerar os PDFs, rodar `--storyboard`. Narração com rubricas (documento Google): atualizar
  pelo conector sempre que o texto mudar.
- Episódio novo: criar a pasta (`drive_enviar.py pasta "Episódio NN - Tema"`) e acrescentar a entrada no mapa.
- Sem DRIVE_PONTE na sessão, o script só avisa. Gravações até ~2,9 MB vão pelo conector; o resto, dizer ao autor no
  fim da tarefa o que ficou pendente e por quê.

### Publicação nas redes (YouTube Shorts, Instagram, TikTok), pedido do autor em 02/12

Feita por uma sessão do Claude no app do Mac do autor, com o navegador do próprio app (ele entra nas contas; nunca
senha no chat), usando o AGENDADOR de cada rede, com confirmação do autor antes de cada "Agendar". Instruções, decisões
e agenda em `docs/publicacao-redes.md`, com cópia no Drive como documento Google "Publicação nas redes · instruções e
agenda" (id `1PvAddYLV1TZVm0TFOL-88cHtsouiqXEY-1PcH8gPWa8`, na raiz do projeto). Mudou a agenda ou saiu episódio
novo: atualizar o .md e reenviar com `drive_enviar.py enviar docs/publicacao-redes.md --pasta 1u5STBEjiF2uLkfnZ0VXFGFgx6UD3QDEE
--nome "Publicação nas redes · instruções e agenda" --doc`. Shorts: no máximo 3 minutos.

### Canal do YouTube

Pasta `Canal do YouTube` na raiz do projeto (id `1cRrX-EaSDwGxi8pxYVhgrn7rU7f60ThO`): capa 2560 × 1440, imagem de perfil
800 × 800, marca-d'água 150 × 150 e a descrição com as palavras-chave. Fontes em `src/marca/CanalYoutube.tsx` e
`docs/youtube-canal.md`; cópias em `marca/youtube/`. Sem personagens nem elenco nessas peças (pedido do autor).
Mudou alguma? Renderizar de novo e reenviar com o mesmo nome (substitui).

### Organização

Sempre que um vídeo e o seu storyboard ficarem prontos, enviar para a pasta do projeto no Drive:
"Projeto Narrador Católico", id `1u5STBEjiF2uLkfnZ0VXFGFgx6UD3QDEE`
(https://drive.google.com/drive/folders/1u5STBEjiF2uLkfnZ0VXFGFgx6UD3QDEE).

Organização (seguir o padrão que o autor criou):
- Uma subpasta por episódio, no formato `Episódio NN - Tema` (ex.: `Episódio 01 - Cores Litúrgicas`,
  id `1AM161fpBEZontD4dF3qVtcwPmgxC7Uu1`; `Episódio 02 - Infalibilidade Papal`, id `1zpf3JhUHx5k33wHYi1EZ0HT4bmHZvqN7`).
  Episódio novo: criar a subpasta no mesmo formato.
- Episódio em duas partes: uma pasta única do episódio na raiz e, dentro dela, uma subpasta por parte
  (pedido do autor em 28/11; não recriar pastas de parte soltas na raiz). O ep. 3 é assim:
  `Episódio 03 - Pecado Original e Confissão` (id `1GmNP0x5fKe8Yy_EQuYrASRtFcRNtQv_3`), com
  `Parte 1 - Pecado Original` (id `1nC4NESr1Th9CJgZ5igguMu2R-fV4vQxj`) e `Parte 2 - Confissão`
  (id `12TAiDKuAMIslaPBBLJXgXfybhYGGpF9y`). O storyboard, que cobre as duas partes, fica na pasta do episódio
  (`Ep. 03 - Storyboard (celular).pdf` e `(A4).pdf`); vídeo final, narração e brutos ficam na pasta de cada parte.
  No repositório a parte 2 tem o código `ep04` (arquivos ep04-*), mas tudo que o autor vê diz "Ep. 03 · Parte 2";
  nos nomes de arquivo, `Ep. 03 (Parte 2) - ...`.
- Dentro de cada pasta (do episódio, ou de cada parte):
  - `Ep. NN - <Título> - vídeo final.mp4`: o arquivo final na mais alta qualidade (a renderização original de `out/`).
  - `Ep. NN - <Título> - versão leve (celular).mp4`, `Ep. NN - Legenda do Instagram.txt` e as três capas
    (`Ep. NN - Capa (Reels 1080x1920).png`, `(grade 4x5).jpg`, `(grade 3x4).jpg`).
  - `Ep. NN - Storyboard (celular).pdf` e `Ep. NN - Storyboard (A4).pdf`: o storyboard com tudo.
  - `Ep. NN - Narração com rubricas`: documento Google com o texto da narração, rubricas e pausas.
  - Subpasta `Prévias` (pedido do autor, 07/12: "as prévias devem ficar numa pasta específica delas em cada
    episódio"): toda prévia de aprovação (vídeo, imagem ou trecho de som de antes e depois). O `drive_enviar.py`
    manda para lá sozinho todo arquivo com "Prévia" ou "antes e depois" no nome (cria a subpasta na primeira vez);
    basta passar a pasta do episódio (ou da parte) em `--pasta`. Prévias soltas: `drive_enviar.py organizar-previas`.
    Nunca deixar prévia solta ao lado do vídeo final. Ep. 4: `Prévias` id `1UDpXG1s0LOxmF0K9pOVnLGEvW4dOflq7`.
  - Subpastas com os arquivos brutos (pedido do autor): `Imagens (Canva)` (PNGs de cena em resolução cheia e
    recortes do elenco), `Clipes (fal.ai)` (MP4 originais do Kling) e `Áudio bruto` (gravação original do autor).
    Ep. 3 parte 1: `Imagens (Canva)` `1tRBhzN3KfyO5dxiU9WDwdwLiCPYWbtmZ`, `Clipes (fal.ai)` `1zZ_f-6vAB7a0COe38v02_idAGT5QKLAX`,
    `Áudio bruto` `1IB9dsbyDDfo0eZcnXRKPLH0DSJ2BkS4g`. Ep. 2: `Áudio bruto` `1Kdhc2zJsRW905mEcGic4tRTBmQ1X2cPm`
    (as três gravações; a v3 é a usada no vídeo).
    Ep. 3 parte 2: `Imagens (Canva)` `1mCW_4LiD0VjZ8kkK-RatISOUYk_aVqsa`, `Clipes (fal.ai)` `1niPwHoNNdEtq-U1jv2MboKX8-lHpcvFP`,
    `Áudio bruto` `1EitY1yaWs2bmPLyOka_Bgnl3EbL4APcl`.
    Ep. 1: `Imagens (Canva)` `1sldqYmFlRsE_2d4GELrFJVJDO6MWEajO`, `Clipes (fal.ai)` `1ft13T9rHWcupod8COpMrPcduI8M1gNt3`.
    Ep. 2: `Imagens (Canva)` `1cHn1cUuiSkVwpfS-LFVseUM9QhaxImKG`, `Clipes (fal.ai)` `1tUecUdEYTLgLbuA2TmVxxPQ9tq5wcDKR`.
  - O áudio do episódio fica fora do git (assets/audio/<ep>/), então só a sessão que recebeu a gravação consegue
    enviá-lo; gravações de até ~2,9 MB passam pelo conector do Drive. O vídeo final (out/) também fica fora do git:
    envie da própria sessão que renderizou, pela ponte (o `final.sh` já faz isso sozinho quando há DRIVE_PONTE).

Como enviar: `python3 -I scripts/drive_enviar.py` (upload retomável, sem limite de tamanho; substitui arquivo de mesmo nome).
- `pasta "Episódio NN - Tema"` acha ou cria a subpasta e imprime o id.
- `enviar <arquivo> --pasta <id> --nome "..."`, com `--doc` para a narração virar documento Google.
- Credencial, cadastrada pelo autor nas variáveis de ambiente do ambiente "catecumenato" (nunca pedir no chat):
  DRIVE_PONTE, com a URL do app da Web do Apps Script do autor (código em `scripts/drive_ponte.gs`) e `?chave=...`.
  É gratuito e não expira enquanto a implantação existir. A alternativa com app OAuth no Google Cloud
  (GOOGLE_CLIENT_ID, GOOGLE_CLIENT_SECRET, GOOGLE_REFRESH_TOKEN) foi recusada pelo autor.
- Sem as variáveis, o conector do Drive serve de reserva: no máximo 10 MB por arquivo e cerca de 3,1 MB por chamada.
  Vídeos não passam por ele.

## Preferências de texto do autor

Narração é CONVERSA (autor, 28/12, sobre o Ep. 07): "é um diálogo que só o narrador fala, mas tem que ser uma linguagem
natural". Falar com quem assiste (perguntar, responder, "repara", "me diz uma coisa"), ligar as frases com conectores, explicar
o porquê e como se faz; nada de frases curtas de efeito em série, "com cara de inteligência artificial". O tempo não corta a
conversa: se passar de 3 minutos (limite do Shorts e da recomendação do Reels a quem não segue), propor dividir em partes.

Português SEMPRE, inclusive nas respostas no chat (o autor cobrou em 29/11 respostas em inglês); sem travessões; sem as palavras proibidas listadas nas preferências do autor. O bordão
"E foi assim que eu aprendi. E agora você também." é sempre a última frase; qualquer chamada para o próximo
episódio vem antes dele.
Fecho (regra do autor em 07/12, para todos os episódios): mão no peito em "E foi assim que eu aprendi. E agora",
apontam em "você" e a imagem congela no FIM de "também" (ver "Fecho padrão"). A regra antiga (congelar em "E agora")
ficou nos ep. 2 e 3 (publicados ou agendados).

## Trilha por cena e sonoplastia por IA (aprovadas no ep. 3 parte 1, 30/11)

O autor achou o tapete (-18/-24 dB) baixo demais, "inaudível em algumas cenas", e aprovou o teste C2:
- Trilha: UMA peça contínua (mesmo tema e mesma orquestra do começo ao fim), feita no ElevenLabs Music v2.5 pelo
  fal.ai com `composition_plan`: blocos de no mínimo 3 s presos às viradas da narração (piada, reflexão, suspense).
  Sem nome de estúdio ou artista no pedido (o filtro recusa "Pixar-style"). Cada cena ganha um nível pelo clima, com
  rampas de ~2 s; o arquivo pronto fica em `assets/trilha/<cod>-cenas.wav` (no git) e o roteiro aponta
  `audio.trilha` para ele, com `audio.trilhaNivel` (ep. 3: -6 dB da voz nos respiros, -12 sob a fala). O
  `final.sh` não regenera trilhas em `trilha/`.
- Sonoplastia: MMAudio v2 (fal.ai; licença comercial explícita na página) gera o som de cada cena a partir do vídeo
  mudo (até 30 s por pedido); fica em `assets/sfx/foley-<cod>-<cena>.wav`, com os congelamentos já em silêncio, e
  entra como efeito da cena (`inicio: 0`, `volume: -4`). O autor gostou do nível: não subir.
- Som pontual que o MMAudio não acerta (Ep. 4, 07/12: o garfo batendo no prato e o fungado de choro; o autor pediu
  "pode usar IA para sintetizar"): `python3 -I scripts/sfx_ia.py <nome> "<descrição em inglês>" <segundos>`
  (ElevenLabs Sound Effects v2 no fal.ai, US$ 0,002/s; mesma regra de autorização) gera assets/sfx/<nome>.wav,
  que entra no roteiro como sfx com gatilho e deslocamento, preso ao quadro do impacto medido no vídeo mudo.
  Nível: com volume -4 os dois sumiram (sob a fala o mixar.py abaixa o efeito mais 6 dB; na pausa a trilha sobe).
  Ficaram garfo +8 e fungado +10; conferir com `python3 -I scripts/mixar.py <cod> --stems` (out/stems/) e mandar
  trecho de antes e depois ao autor.
- Direitos: a página do ElevenLabs Music no fal só mostra o selo "Commercial use"; os termos do fal dizem que o
  resultado é por conta e risco do cliente. Antes de publicar, conferir os termos da ElevenLabs.
- Efeitos visuais novos nos planos: `tremor` (tranco de câmera numa pancada) e `revelar` (a imagem surge sobre um
  papel vazio como umidade subindo em manchas, `src/filme/RevelaAgua.tsx`; usado na árvore genealógica).
- Scripts (aplicados aos ep. 2 e 3, partes 1 e 2): `scripts/trilha_ia.py <cod>` gera a trilha a partir de
  `roteiro/<cod>-trilha.json` (climas presos a frases da narração, níveis por cena, descrições da sonoplastia) e
  `scripts/foley_ia.py <cod>` gera a sonoplastia a partir de `out/<cod>-video-mudo.mp4`. Conferir a trilha bruta:
  o modelo às vezes para antes do fim ou abre buracos de silêncio (no ep. 3 parte 2 foram precisas 3 versões).
  trilhaNivel em uso: ep02 -8, ep03 -6, ep04 -8 (todos ficam entre -11 e -17 dB da voz por cena).

## De quem é a voz do narrador (informado pelo autor em 28/12)

A voz do Narrador Católico é de um AMIGO do autor, não do autor (onde este arquivo diz "voz do autor" ou "gravação do autor",
ler "voz do narrador"). Não clonar, sintetizar nem converter a voz de ninguém para a dele sem o consentimento dele para esse
uso. Sem isso: gravação do próprio narrador, ou a voz de quem gravar, tratada. A amostra clonada do Ep. 07 foi recusada e apagada.
O narrador é o GUSTAVO. Ep. 07, partes 1 e 2: AUTORIZADO por ele, segundo o autor (28/12: "ele tá aqui comigo... Ele já
autorizou", está rouco). O autor grava com a entonação e a gravação é convertida para o timbre do Gustavo (Chatterbox HD
speech-to-speech). Vale para esses dois vídeos; outro episódio, perguntar de novo. O Gustavo ouve antes de publicar.

## Narração: Chatterbox HD com a voz do autor (escolha do autor em 30/11, "ficou perfeito")

RECUSADO no Ep. 06 (autor, 16/12: "Não quero regravação da voz!! Usa a que enviei e faz um tratamento"). Padrão a
partir de 16/12: a gravação do próprio autor, tratada (voz_estudio.py + cadeia "estudio" do mixar.py, acelerada 1,3x),
SEM Chatterbox nem outra regravação. Chatterbox só se o autor pedir. Ep. 06 partes 1 e 2: narracao.wav e -1.3x.wav.

Depois de ouvir seis opções lado a lado (atual, ambiência de sala, VEED Clean Audio, Chatterbox HD, ElevenLabs Voice
Changer e OmniVoice do VoiceStudio), o autor escolheu o Chatterbox HD e pediu para todos os episódios desde o ep. 2.
  Exceção: no ep. 2 ele ouviu e NÃO gostou ("deixa como estava"): o ep. 2 continua com a narração de realce por IA
  (narracao-ia), com a trilha por cena e a sonoplastia novas. Ep. 3 (partes 1 e 2) e os novos: Chatterbox.
- `python3 -I scripts/voz_chatter.py <cod>` e depois `bash scripts/final.sh <cod> --so-audio`. O modelo regrava a
  narração aprovada (audio.original) em 48 kHz seguindo a interpretação e o tempo do autor, com o timbre da referência
  fixa `assets/voz/referencia-narrador.mp3` (14 s do ep. 3; a mesma para todos os episódios). Trechos de 12 a 25 s
  cortados nas pausas, recolocados na posição original: a duração sai idêntica e legendas e cortes continuam valendo.
- Episódio novo (desde 16/12): gravação → voz_estudio.py → sincronizar/refinar/acelerar como sempre → final.sh (sem voz_chatter.py).
- A Resemble AI põe uma marca d'água inaudível no áudio gerado. Custo: US$ 0,02 por minuto.
- O OmniVoice (VoiceStudio, instalado em /home/user/vs-env) lê o texto com a voz clonada, mas perde a interpretação
  do autor, leva ~15 min na CPU para 20 s e tem pesos com licença não comercial: não usar em episódio publicado.

## Voz: tratamento da gravação (voz_estudio.py + cadeia "estudio" do mixar.py), antes do Chatterbox

Teste de 28/11, a pedido do autor ("como locutor da Globo, de rádio"): `scripts/voz_locutor.py` (EQ de locutor com
+7 a +11 dB em 1,6 a 2,5 kHz, compressão de rádio, expansor). Mesmos tempos, notas DNSMOS iguais ou melhores, mas o
autor ouviu o antes e depois e REPROVOU: "o antes está melhor; o depois tá parecendo estourado" (voz espremida:
crista de 20 para 17 dB e médio agudo empurrado). Não aplicar a voz de locutor nem compressão pesada ou reforço
forte de 1,5 a 3 kHz na narração. O script fica no repositório só como registro do teste.
- Mudança de som: sempre mandar um trecho de antes e depois para o autor ouvir ANTES de renderizar ou enviar ao
  Drive (pedido do autor, 28/11).
- Realce por IA (escolha do autor em 28/11, depois de ouvir 3 versões): `python3 -I scripts/voz_ia.py <cod>`.
  Pega a gravação original do celular com os MESMOS cortes de pausa da narração aprovada, passa pelo Resemble
  Enhance (modelo aberto do Hugging Face, cache em ~/.cache/narrador-catolico/) e iguala o timbre ao da narração
  aprovada; o mixar.py continua com a cadeia "estudio". Roda na CPU (~5x o tempo do áudio); a duração sai idêntica.
  Fluxo: voz_ia.py → `bash scripts/final.sh <cod> --so-audio --sem-drive` → mandar a versão leve para o autor
  aprovar → só então `python3 -I scripts/drive_sync.py <cod> --video`. Instalação das dependências no topo do script.
  Em uso no ep. 2 (aprovado e entregue em 29/11). No ep. 3 (partes 1 e 2) o autor reviu e pediu a narração
  anterior: voltou para narracao-1.3x.wav no mesmo dia. Não presumir que a IA serve para todo episódio: ouvir antes.
- Para refazer só o som de um vídeo pronto, sem renderizar a imagem: `bash scripts/final.sh <cod> --so-audio`.

## Skills de vídeo e design instaladas (29/11): HyperFrames, Remotion, Impeccable, Taste Skill

Em `../.claude/skills/`: HyperFrames da HeyGen (entrada `/hyperframes`), Remotion (`/remotion-best-practices`),
Impeccable (`/impeccable`) e Taste Skill (`design-taste-frontend`); origem, versões e cuidados em 
`../.claude/skills/ORIGEM-DAS-SKILLS.md`. Renderizar sempre localmente. `cloud render`, `share`, `publish`,
`auth login` e relatos de feedback só com pedido explícito do autor (enviam o projeto ou dados para a HeyGen).
Telemetria desligada em `../.claude/settings.json`. Os episódios continuam montados no Remotion; o HyperFrames entra
para peças de motion (vinhetas, cartelas, sobreposições) que depois são encaixadas no vídeo.

## Testes de acabamento, design e vinheta (29/11)

- A, acabamento (Remotion): opção `acabamento` do Filme, desligada por padrão. Cor igualada por cenário + graduação
  leve (`python3 -I scripts/igualar_cor.py <cod>` gera roteiro/<cod>-cor.json e as cópias em assets/cor/<cod>/; o
  episódio precisa do import `cor` em src/episodios.ts), clarão de luz dourado nas trocas de cena e desfoque de
  movimento nos gráficos. Render: `--gl=angle --props='{"acabamento":true}'`. O colorCorrection do @remotion/effects
  e o HtmlInCanvasMotionBlur NÃO servem aqui (sem placa de vídeo: planos pretos / gráficos sumindo). APROVADO e
  aplicado nos ep. 2 e 3 (partes 1 e 2); liga sozinho quando o episódio tem `cor` em src/episodios.ts. O ep. 1,
  publicado, fica como está. Sem graduação global: o autor achou o padre "muito saturado" com contraste 1,06 e
  vibrance 0,12. Cada plano recebe só a correção que o leva ao seu cenário, e a saturação final é medida (resolução
  cheia, yuv420p, bisseção) para nunca passar de +4% do original; plano já na média sai idêntico ao original.
- B, revisão de design (Impeccable): correções já no código (commit "Teste B"): legenda não repete texto escrito na
  tela, contorno nos títulos em serifa, rótulo do bloco acima da legenda, cartões/Ato/placar dentro da área segura e
  legíveis. APROVADO ("gostei de todos") e aplicado nos ep. 2 e 3. Pendências apontadas e não feitas: carimbos e HUD que caem
  em rostos (precisa marcar rostos por plano), tokens de cor/raio/sombra unificados num arquivo só, legenda ainda com
  cara de "CapCut", episódios de Confissão sem o roxo litúrgico.
- C, vinheta de encerramento (HyperFrames): motion/vinheta-encerramento/ (ver o CLAUDE.md de lá). NÃO usada: o
  autor preferiu o cartão antigo do Remotion, com a logo desenhada em linha (ver "Fecho padrão" abaixo). O projeto
  fica guardado; a opção `encerramento: "vinheta"` no roteiro ainda a liga.
- Scripts úteis: scripts/quadros-graficos.ts (muitos quadros com um empacotamento), final.sh --so-audio --sem-drive.
- Disco: cada render ou still do Remotion deixa em /tmp/remotion-webpack-bundle-* uma cópia dos assets (~1 GB).
  Em 29/11 foram 67 e o disco encheu (a capa do ep. 3 parte 2 falhou com ENOSPC). O final.sh agora apaga as de mais
  de 1 h no começo; depois de muitos quadros-graficos.ts ou renders avulsos, apagar à mão.

## Fecho padrão de TODOS os episódios (aprovado pelo autor em 29/11: "quero essa vinheta a todos")

Vale para todo episódio novo; nos já feitos, aplicado nos ep. 2 e 3 (partes 1 e 2). O ep. 1 já foi publicado.
- Bordão, regra NOVA do autor em 07/12 (vista no Ep. 4: "Está perfeito assim"; e sobre os outros: "Vale para
  todos"): mão no peito em "E foi assim que eu aprendi. E agora"; os personagens apontam para a frente em "você",
  com "também" dito já apontando e parado; a imagem congela no FIM de "também". Gatilho na cena "fecho":
  `{"palavra": "também", "evento": "congela", "ancora": "fim", "duracao": 7.5, "semLimite": true}` (os gatilhos
  aceitam `ancora` desde 07/12). O gesto do clipe cai em "você" ajustando o `trecho` do último plano ou, se a mão
  ficar pouco tempo no peito, com `scripts/retemporizar.py` (mapa quadro de saída:quadro de entrada), sem acelerar o
  gesto além de ~1,2x (1,9x o autor achou "meio corrido"). O record scratch e a descida da trilha vão junto com o
  congelamento; o raspão fica encostado no Amém do cartão (0,1 s antes) e o autor aprovou assim.
- Antes (29/11 a 07/12), o congelamento entrava em "E agora", com a imagem já parada em "você". Assim ficam os
  ep. 2 e 3 parte 1 (já publicados) e o ep. 3 parte 2 (publica em 08/12): não mexer (autor, 07/12: "A partir dos
  próximos segue essa normativa"). O Ep. 5 (código ep06) foi publicado com o congela em
  "E agora" (autor, 14/12: "já foi publicado", sem pendências): não mexer.
- E nunca no meio do gesto (autor, 29/11: "está congelando antes dele apontar"; a mão do Lucas congelou borrada). O
  gesto do bordão tem de estar assentado no quadro congelado. Conferir SEMPRE com
  `python3 -I scripts/conferir_congela.py <cod>` depois da linha do tempo: ele lê o gatilho do roteiro, mede o
  movimento do clipe no quadro do congelamento e diz se o gesto está parado ali; com o congela em "também" (regra
  nova) o limite é o fim dessa palavra, com o congela antigo em "E agora", 6 quadros antes de "você". Também sugere o
  `trecho` do último plano (segundos pulados do clipe, para o gesto assentar a tempo).
- Ep. 4 (Natal, ep05), onde a regra nasceu: congela no quadro 3881, mão no peito até o fim de "E agora", gesto do
  clipe gerado de "você" (3855) até 3877, 1,2x, apontando parado durante "também" (mapa do retemporizar.py na nota do
  plano s17c-casal-bordao-gesto).
- Cartão: o antigo do Remotion (src/marca/Revelacao.tsx), com a logo desenhada em linha, entrando com a assinatura
  `{"palavra": "E agora você também", "ancora": "fim", "posicao": "assinatura"}`.
- Som: sfx `vinheta-amen-realce` (Amém + UM sino, G7, no realce da auréola, 2,62 s depois do Amém), gatilho
  "E agora você também", ancora fim, deslocamento 3; ganho em SFX_MUSICAIS do mixar.py. O sino soa até o último
  quadro e some sozinho (scripts/sino_realce.py; o arquivo tem 5,2 s, do Amém ao fim do vídeo). Por isso a cena
  "fecho" fica com `cauda: 5.3`: mudar a cauda muda o fim do vídeo e o sino volta a ser cortado ou a sobrar.
- Antes de qualquer mudança de som ou de cartão: mostrar a prévia ao autor (com som) antes de renderizar e subir.

## Conferência de imagens e clipes (lição do ep. 3, parte 1)

O abraço do Lucas com a mãe saiu com três braços e passou despercebido até o autor ver. Por isso:
- Em toda imagem do Canva, antes de gerar o clipe, contar braços e mãos de cada personagem (ampliar a imagem
  em resolução cheia; a miniatura não basta). O mesmo vale para os quadros dos clipes do fal.ai: tirar de 4 a 8
  quadros por clipe e contar de novo, sobretudo onde há abraço, mãos se tocando ou objeto na mão.
- Pedido com contato físico e objeto na mão (abraço segurando um pano, por exemplo): dizer onde fica cada braço
  ("o braço esquerdo dele sobre os ombros dela; o direito caído, segurando o pano"). Sem isso o modelo tende a
  inventar um braço para dar conta de tudo.
- O negativo dos clipes do ep. 3 já inclui "extra arms, extra limbs, third arm, duplicated hands"; usar o mesmo
  nos próximos episódios.

## Fonte oficial do Catecismo

O autor enviou o Catecismo oficial em PDF (29/11). Fica fora do git; para conferir, extrair o texto com
`pdftotext -layout <pdf> cic.txt` e procurar o parágrafo por `^NNN.` (ex.: `457.O Verbo se fez carne...`).
O vatican.va está bloqueado pela rede deste ambiente. Nunca citar número do Catecismo sem ler o texto.

## Storyboards

- Ep. 3 e 4 (em produção): `docs/ep03-04-storyboard.html`. Os quadros são montados com os recortes do elenco.
- Ep. 4 (Natal, código ep05): `docs/ep05-storyboard.html`, gerado por `scripts/storyboard_ep05.py` com as imagens de cena
  reais (ids em roteiro/elenco-casal.json). Pasta no Drive: `Episódio 04 - Natal` (id `1kj8sp6kT_-o0glhNFa8yZlvl80lyYyYQ`).
- Logo do Catecumenato (pedido do autor, 30/11): está em `../img/logo-catecumenato.jpg` (raiz do repositório). Vai
  estampada, CENTRADA, na camisa vermelha da Priscila e do Leandro (`scripts/estampa_logo.py`, posições em
  `roteiro/ep05-estampa.json`; a IA não desenha logo com letra certa, então ela entra depois). Os slides das formações
  ficam dentro do telão, nunca na frente de quem está no palco, com rodapé da Paróquia São Judas Tadeu e a logo
  (`scripts/slides_telao.py`).
- Cenas de formação no teatro (Ep. 4): na hora dos clipes, a Priscila e o Leandro DANDO PALESTRA (pedido do autor,
  30/11). Câmera parada no clipe (o slide é colado no telão quadro a quadro; movimento de câmera só no Remotion,
  depois da colagem), ninguém na frente do telão. O Kling aproxima um pouco mesmo com "static camera"; o slide é
  colado acompanhando o telão quadro a quadro (`scripts/slide_no_clipe.py`). Logo da camisa: vai na imagem de
  partida e o vídeo a carrega. No teste de 30/11 ela se deformou um pouco na camisa do Leandro; foram oferecidas a
  colagem quadro a quadro e gestos mais contidos, e o autor decidiu deixar como está ("repensei, deixa como está").
  Pedidos em `roteiro/ep05-clipes.json`.
- Logo trocada pelo Kling (07/12): quando a mão sai de cima do peito, o Kling inventa o pedaço escondido da estampa e as
  letras saem erradas ("CAIA CUUL NAJO"). `python3 -I scripts/logo_no_clipe.py <cod> <id>` acompanha o tronco quadro a
  quadro, apaga a estampa deformada e cola a logo real; config em `roteiro/<cod>-estampa.json` ("_clipes"), saída em
  `assets/video/<cod>/logo/<id>.mp4` (o plano usa "logo/<id>"; o bruto do Kling fica intocado). Conferir os quadros
  de movimento e o quadro congelado. Usado no bordão do casal do Ep. 4 (s17b), que substitui o Lucas só neste episódio,
  e no garfo caindo (s05b, com `"oclusao": true`: o garfo e os dedos que passam na frente da estampa ficam intactos;
  `"apagar"` aceita caixa, polígono ou formas com círculo, para não comer o cabelo em volta da logo).
- Nomes do casal (autor, 09/12): PRISCILA (a madrinha) e LEANDRO (o padrinho), em todo o material: narração,
  legenda, roteiro, storyboard, ids e nomes de arquivo (aqui e no Drive). O nome antigo não volta a aparecer em
  nada novo. Em vez de regravar, o autor escolheu as frases sintetizadas na voz dele (opção 1, abaixo); se um dia
  regravar, seguir o fluxo de "Quando a gravação chegar" abaixo, com outro nome de arquivo (a gravação antiga só
  sai do Drive se o autor disser). Decisões do autor (09/12) sobre o que tinha os nomes antigos: as 7 prévias
  antigas foram para a lixeira do Drive (`drive_enviar.py lixeira <id>`); a gravação original em "Áudio bruto"
  fica; os dois designs do Canva ficam como estão.
  Alternativa sem regravar (teste A, autorizado em 09/12: 12 chamadas, ~US$ 0,02): `scripts/trocar_nomes_voz.py`
  sintetiza as 3 frases com a voz do próprio autor (Chatterbox multilíngue com 12 s da narração do Ep. 4 como
  referência, depois Chatterbox HD speech-to-speech) e cola na gravação: versão A (frase inteira) e B (só o nome;
  a 2ª frase vai inteira). Saída: assets/audio/ep05/narracao-nomes-{A,B}.wav e -1.3x.wav, tempos em
  roteiro/ep05-timestamps-nomes-{A,B}.json e -1x.json. Tomadas e conversões fora do git (cópia em
  assets/audio/ep05/nomes-sintese/). Medido: mudar o tom da voz sintetizada afasta a voz da do autor e estraga a
  dicção de "Leandro"; não fazer. ESCOLHA DO AUTOR (09/12): opção 1, a versão A (frase inteira). Aplicada: o
  roteiro aponta `audio.narracao`/`audio.original` para narracao-nomes-A(-1.3x).wav (a gravação com os nomes
  antigos ficou em `narracao_anterior`/`original_anterior`) e os tempos da versão A foram copiados para
  ep05-timestamps.json e -1x.json. Não rodar `final.sh ep05 --ressincronizar` nem o tempos_whisper.py: refazem
  os tempos a partir do DTW e desfazem as bordas das frases trocadas (AJUSTES no script).
- Casal ajustado (autor, 30/11): Priscila mais cheinha COM O MESMO ROSTO (o rosto do retrato D foi aprovado; a IA
  insiste em engordar o rosto, então o corpo novo é gerado e a cabeça aprovada volta por `scripts/troca_cabeca.py`);
  Leandro um pouco mais moreno e um pouco mais forte, "mas não muito" (a IA exagerou; o corpo é alargado 9% por
  `scripts/alargar_corpo.py` e a pele por `scripts/pele_morena.py`, rosto intacto); ele meia cabeça mais alto que ela.
  Retratos atuais e ids das cenas refeitas em `roteiro/elenco-casal.json` ("ajuste_30_11"). Clipes do Ep. 4 (30/11): os 21 gerados com
  cerca de 50% de folga sobre o tempo estimado (o autor grava a narração depois); trechos a evitar e observações em
  `roteiro/ep05-clipes.json` ("conferencia"); versões com o slide no telão em `assets/video/ep05/telao/`. Ao refazer cenas com eles,
  conferir se a IA mudou outros personagens ou o rosto deles; corrigir com `scripts/rosto_original.py` ou colando a
  região da versão anterior (mesmo enquadramento).
- Ep. 4 MONTADO sobre a voz-guia (30/11, pedido do autor: "ir montando tudo e depois só encaixar a narração"): roteiro
  `roteiro/ep05-o-motivo-de-tudo-isso.json`, planos `roteiro/ep05-planos.json`, grafismos `src/filme/GraficosEp05.tsx`;
  prévia "Ep. 04 - Prévia montada (voz-guia, sem a narração real).mp4" no Drive. Quando a gravação chegar:
  `assets/audio/ep05/narracao-bruta.m4a` → `--audio` no Drive → voz_estudio.py → sincronizar/refinar/acelerar (1,3x,
  como no ep. 3) → `voz_chatter.py ep05` (Chatterbox HD, padrão desde 30/11) → `bash scripts/final.sh ep05
  --ressincronizar --sem-drive` → `conferir_congela.py ep05` (ajustar deslocamento e trecho do bordão) →
  `roteiro/ep05-trilha.json` + `trilha_ia.py ep05` + `foley_ia.py ep05` (presos aos tempos REAIS) → prévia com som
  para o autor → só então `drive_sync.py ep05 --video --legenda --capa`. Na prévia da guia a trilha é o tapete antigo
  (fundo.py), provisório.
- Ep. 1: `docs/ep01-storyboard.html`. Os quadros são frames reais do vídeo final.
- PDF de celular: páginas de 412 × 915, um plano por página e nenhum cartão partido.
- Todo HTML de storyboard começa com `<meta charset="utf-8">`. Sem isso, o PDF sai com os acentos trocados.

## Migração para a VPS do autor (12/12)

Inventário de credenciais (apenas nomes de variáveis), programas, fluxo e arquivos fora do Git em `docs/migracao-vps.md`.
Instalação numa máquina Ubuntu 24.04 sem pip: `bash scripts/instalar-vps.sh [--ia]` (apt, ambiente virtual com
`requirements.txt`, `npm ci`, Playwright, navegador do Remotion, fontes). Fora da nuvem não há proxy que injete a
chave do fal.ai: todos os scripts do fal.ai leem `FAL_KEY` e, sem ela, mandam o texto fixo que o proxy da nuvem troca.
O Playwright está em `devDependencies`. Scripts de uso único da sessão na nuvem guardados em `rascunhos-sessao/`.
- Narrações tratadas (wav fora do Git) ficam também no Drive, na subpasta `Áudio tratado` de cada episódio, com o nome
  do repositório (ids na seção 4 de `docs/migracao-vps.md`). Narração tratada nova: enviar para lá na hora, como o resto.
  Áudio com o nome antigo do casal não sobe (por isso a base, o Chatterbox e a guia do Ep. 04, de 07/12, ficaram fora).
- `scripts/storyboard_ep05.py` lê as imagens de `assets/img/ep05/` e, as que aparecem apenas no storyboard (retratos e
  teatro com slide), de `assets/img/ep05/storyboard/`.

## Série "O Credo, frase por frase" (código credo01 em diante, a partir de 12/12)

- Roteiro e planos de partida: PDF do Gustavo (colaborador do autor). Ep. 01 "Creio em Deus Pai Todo-Poderoso":
  `docs/credo01-roteiro.md` (texto dele, sem mudança de palavra), `docs/credo01-storyboard.html` gerado por
  `scripts/storyboard_credo01.py`, PDFs por `node scripts/storyboard_pdf.cjs <html> <celular.pdf> <A4.pdf>`
  (celular 412 × 915, um plano por página). Decisões do autor em 12/12: a série conta frases, não
  artigos (13 episódios; contador 1/13, 2/13...; o "?" do plano 13 leva "EP. 3"), o Davi estuda medicina e o plano 15
  termina em "Foi a cruz. E o túmulo vazio." (Catecismo 272).
- Humor (autor, 12/12: "Quero as 4" e "Pode aplicar"): cronômetro da missa para em 0:19 com o selo RECORDE DA
  PARÓQUIA (plano 1); ícone de carregando e bipe de erro no "O Davi travou" (plano 5); plano 13c sem narração (1,5 s):
  a Priscila chora e o Leandro estende o lenço sem parar de falar, gag fixa da série; plano 16 dividido em 16a e 16b,
  com "Mas pediu o link do catecumenato. Pra um amigo. E soltou outra:" (o link era ideia do Gustavo). No plano 10, o
  rodapé ganhou HB 1,1-2 (Catecismo 65). Duração estimada: 1:46.
- Davi de jaleco (autor, 12/12: "se o Davi é estudante de medicina, tem que caracterizar ele também"; opção A e versão
  v2): nas cenas da faculdade (planos 3, 5, 16a, 16b, 17 e 19) ele usa jaleco branco ABERTO com as mangas puxadas até o
  meio do antebraço, crachá azul-claro sem texto e NADA de estetoscópio (o estetoscópio é marca do colega), com a camisa
  xadrez e a camiseta creme à vista. Na missa, no teatro e nas metáforas, a roupa de sempre. Referência no Canva:
  `davi_jaleco` em roteiro/elenco-credo.json. As cenas foram refeitas como edição das anteriores (cena antiga + referência
  nova + colega), o que manteve enquadramento, poses e o colega; repetir assim nos próximos episódios.
- Cruz (plano 15b, retomada no 18), autor em 13/12: "Jesus na cruz deve ser mais cruento, tá muito tranquilo". Escolheu a
  versão MODERADA (coroa de espinhos com fios de sangue na testa, cravos nas mãos e nos pés com um fio de sangue cada,
  marcas de açoite no peito, cabeça caída, sem sorriso) e aceitou que o Jesus da cruz fique mais realista que o resto do
  episódio. A versão forte (sangue escorrendo pela madeira, céu de tempestade) foi recusada. Nada de Jesus sereno e
  sorridente na cruz nos próximos episódios.
- Elenco novo (ids do Canva em `roteiro/elenco-credo.json`; imagens em `assets/img/credo01/`): Davi (protagonista e
  bordão), o colega do laboratório (caricatura do Gustavo, pedida pelo autor; versão v4b) e um padre novo. Priscila e
  Leandro voltam do Ep. 04. Fotos e recortes do Gustavo (pessoa real) ficam fora do git: só no scratchpad e no Canva.
- Prompt do colega: "olhos grandes e expressivos" apaga a semelhança com o Gustavo (os olhos dele viram meia-lua no
  sorriso). Escrever "olhos de tamanho normal (NÃO arregalados, NÃO olhos redondos grandes)". Sem óculos (o Leandro
  usa). Jaleco, estetoscópio, camisa preta, calça cáqui, mochila preta num ombro.
- Catecismo: conferido no vatican.va (texto oficial em português) pelo agente de busca em 12/12; números e trechos
  literais na seção de fontes do storyboard.
- Drive: pasta da série `Série O Credo, frase por frase` (id `1kguKsGwSGEJBGCYULHjFdv_o24tMMEoS`) na raiz do projeto,
  com uma subpasta por episódio: `Episódio 01 - Creio em Deus Pai Todo-Poderoso` (id `1jJyw8xvQBOef1zZmgNsWJlofyxqyFUZJ`).
  Nos nomes de arquivo, `Credo Ep. 01 - ...` (rótulo em `roteiro/drive-pastas.json`, chave `credo01`).

## Ep. 06 em duas partes: "Sinais da Eucaristia no Antigo Testamento" (códigos ep07 e ep08, a partir de 14/12)

- Roteiro de Rodrigo San Sebastian: crédito "✍️ Roteiro: Rodrigo San Sebastian" na legenda do Instagram das duas partes
  (pedido do autor, 17/12).
- Texto do autor (14/12), preservado palavra por palavra. Decisões dele no mesmo dia: duas partes; sem personagem fixo
  (narração direta com cenas bíblicas); apenas o maná e Elias como sinais. Parte 1 = `ep07` ("O esboço a lápis":
  tipologia); parte 2 = `ep08` ("O pão que veio antes": maná, Ex 16, e o pão de Elias, 1Rs 19). Para o autor e no Drive:
  "Ep. 06 (Parte 1)" e "Ep. 06 (Parte 2)".
- Arquivos: `docs/ep07-roteiro.md`, `docs/ep08-roteiro.md`, `scripts/storyboard_ep07.py` (gera
  `docs/ep07-08-storyboard.html` com as duas partes; os nomes das imagens levam a pasta, ex.: "ep07/e03-cavalete",
  "ep06/p22-consagracao"), PDFs com `node scripts/storyboard_pdf.cjs`. Imagens em `assets/img/ep07/` e `assets/img/ep08/`;
  ids do Canva em `roteiro/ep07-imagens-canva.json` (páginas 44 a 68 do design de trabalho DAHdiSYiliw).
- Acréscimos de 14/12 (áudio de um colaborador, enviado pelo autor: "acrescenta as sugestões dele. Não esqueça do
  humor leve"), com texto meu, a aprovar (nota 12 do storyboard): parte 1, planos 09b (Sermão da Montanha, Mt 5,17
  na Ave-Maria: "Não vim para os abolir, mas sim para levá-los à perfeição"; Catecismo 577) e 09c ("Jesus não passou
  a borracha no esboço. Ele pintou o quadro."); parte 2, bloco "Levado à perfeição" antes do bordão: 18b (sacrifícios
  do Templo, Hb 10,11, com humor), 18c (a cruz, "uma vez para sempre", Hb 10,10-12 e Catecismo 614), 18d (a missa: o
  mesmo sacrifício, tornado presente, sem derramamento de sangue; Catecismo 1366 e 1367) e 18e (presença real, 1374).
  Sem piada na cruz, na missa e no sacrário. Não escrever "a Eucaristia não representa" nem "não é espiritual": o
  Catecismo diz "representa (torna presente)" e chama a Eucaristia de memorial; ficou "não é um símbolo, nem uma
  simples lembrança". Imagens novas: ep07/e09b-sermao e ep08/t20-templo (páginas 69 e 70 do design de trabalho).
  Estimativa atual: parte 1 com 1:48, parte 2 com 2:34.
- À espera do autor (notas em amarelo no storyboard): as frases de ligação entre as partes; quem diz o bordão (proposta:
  o Lucas, que abre a parte 1 entediado com a Bíblia e fecha as duas); os títulos; a redação de Ex 16,4 e Jo 6,51 (a dele
  não é a da Ave-Maria nem a do lecionário); "maná quer dizer 'que é isto?'" (a origem do nome não está no texto bíblico
  lido); "pão assado sobre pedras" (Ave-Maria e lecionário: "debaixo da cinza"); os toques de humor.
- O Catecismo NÃO apresenta o pão de Elias como figura da Eucaristia: a ligação vem da liturgia (19º Domingo do Tempo
  Comum, ano B: 1Rs 19,4-8 com Jo 6,41-51) e de São João Paulo II, Ecclesia de Eucharistia 61. Maná e Eucaristia:
  Catecismo 1094. Mar Vermelho e Batismo: 1221. Tipologia: 128 a 130 (a frase de Santo Agostinho está na nota 110 do
  129, com "oculto" e "patente").
- Elenco novo: Elias (referência no Canva MAHdtWegTZM; uns 50 anos, cabelo preto grisalho, barba escura, túnica de pelo,
  cinto de couro) e o anjo (jovem, cabelo castanho curto, túnica branca, asas, sem auréola em anel).
- Produção (16 e 17/12): partes 1 e 2 finalizadas e no Drive, com a gravação do autor tratada (sem Chatterbox), trilha e
  sonoplastia por IA e clipes (parte 1: 9; parte 2: 16). Pedidos do autor aplicados: congela em "não é assim" com o disco
  arranhando; sombra invertida (vem chegando); "MATEUS 5,17" logo acima da legenda; títulos e etiquetas nunca sobre rosto
  ou corpo (acima da cabeça, ou sobre o altar/fundo). Na missa, na comunhão, no sacrário e na cruz (autor, 17/12: "O foco é Jesus
  eucarístico"): nada sobre o padre, a hóstia, o sacrário ou o crucificado; letreiros na faixa logo acima da legenda ou,
  na cruz, no céu dos dois lados das pernas. Parte 2 sem congelamento nem disco arranhando na abertura (autor, 17/12). Ajustes do autor em 28/12 na parte 2: sem
  etiquetas "FIGURA · ..." nem "REALIDADE · ..." (a imagem e a narração bastam); título "Sinais da Eucaristia" entra em
  "os sinais"; palavras longe das cabeças (maná e Elias); "O MESMO SACRIFÍCIO" entra como carimbo grande por cima das
  palavras riscadas, com batida (thud-livro). Mar Vermelho: o Kling derruba as muralhas depois de ~2,3 s (duas
  tentativas); usado o trecho bom em ida e volta. Comunhão: clipe descartado (hóstia de lado parecendo lâmina).
- Render: `final.sh` limita o cache de vídeo do Remotion a 1 GB; sem isso, episódio com muitos clipes estoura o teto de
  memória do serviço (6 GB) perto do quadro 2800 e dá TimeoutError. `CONCORRENCIA=1` força um processo só.
- Drive: `Episódio 06 - Sinais da Eucaristia` (id `18a20rK0UZccySoy18akdXS4afMGXidsB`), com
  `Parte 1 - O esboço a lápis` (id `1cd0JAvxW9VB8QyhWtbSJd3YxZHw6qRvL`) e `Parte 2 - O pão que veio antes`
  (id `1qI3w5FFYbt5jHjajS5csxzd4C3P4AyBd`). O storyboard fica na pasta do episódio; narração e brutos, na de cada parte.
  Se o autor trocar os títulos, renomear as pastas com `drive_enviar.py renomear`.

## Ep. 07: "7 momentos da missa (e o porquê de cada um)" (código ep09, a partir de 28/12)

- Continuação do Ep. 05 ("Os 7 erros na missa"), pedida pelo autor em 28/12. Formato escolhido por ele: o "porquê" de
  cada gesto, com perguntas de certo ou errado e contagem em alguns itens; os 5 primeiros segundos têm de segurar no
  Instagram (gancho: "Qual joelho vai ao chão: o direito ou o esquerdo?"). Thiago e Clara de volta.
- Roteiro, fontes lidas e pendências em `docs/ep09-roteiro.md` e `docs/ep10-roteiro.md` (aprovados em 28/12). Ordem: joelho, inclinação,
  sinal da cruz, palavras certas, "Receba o Senhor", mãos no Pai-nosso, Pai-nosso sem Amém (promessa do gancho).
- Mãos no Pai-nosso: não há norma para o povo (a IGMR 152 trata do padre); não chamar de erro; a narração manda
  seguir o padre da paróquia. Textos do Missal de 2023 vêm de transcrições: conferir no impresso antes de gravar.
- Drive: `Episódio 07 - 7 momentos da missa` (id `11zGFDhRGRtwoa5T0ButTeLr4WmultVYz`); "momentos" e não "gestos" (autor, 28/12): engloba o gesto e o que se fala.
- DUAS PARTES (28/12): parte 1 = `ep09` (joelho, inclinação, sinal da cruz), parte 2 = `ep10` (palavras, "Receba o Senhor",
  mãos, Amém). Drive: `Parte 1` (id `10tgzUsMNphBDXLZ8mIpoy2f_YSKvC-nG`) e `Parte 2` (id `1KSnDcqOCWwUHcnWACbXkOIQgp3mndfI-`) dentro da pasta do episódio;
  as imagens das duas ficam em `assets/img/ep09/` e na pasta da parte 1.
- Storyboard: `scripts/storyboard_ep09.py` gera `docs/ep09-10-storyboard.html` (66 planos; confere que o texto dos planos é igual
  ao dos roteiros); conferir as miniaturas com `node scripts/storyboard_quadros_png.cjs <html> <pasta>`. O autor quer QUASE TUDO
  ANIMADO, com closes, e em cada plano: miniatura, o que acontece, trecho da narração e se é animado ou não.
- Close de gesto: a mão é a do PRÓPRIO personagem (autor, 28/12: "a gente faz o sinal da cruz em nós mesmos"). Na imagem e no
  clipe, mostrar o braço ligado ao corpo; nunca mão entrando de fora do quadro. Sinal da cruz com um close por ponto.
- Clipes GERADOS em 28/12 (autorização "pode fazer os vídeos então"): 49 no Kling 3, ordens em `scripts/clipes_ep09.py` (gera os
  dois `-clipes.json`). Usar o INVERTIDO (`-inv`) em v16, v24, v25, w24 e, para levantar, v09. O sacrário (v08) teve a porta fixada
  com a imagem original (o Kling a abria) e a cruzinha do peito (v31) sai de `scripts/cruzinha_peito.py`: NÃO rodar --refazer nesses dois.
- Truque que funcionou: gesto pequeno que "foge" → imagem final igual à inicial ("fim" = "imagem") e cfg 0,7. Não escrever
  "camera" nas batidas (no w22 o Kling cortou para um close).
- H3 Max (teste de 2 clipes autorizado em 28/12, `scripts/teste_h3max.py`): aceita imagem inicial e final, sem prompt negativo; US$ 0,16/s
  em 1080p; promoção do fal devolve até 50% em créditos até 31/01. Ficou no nível do Kling nos 2 clipes; decisão do autor pendente.
- Design de trabalho do Canva: o antigo (DAHdiSYiliw) passou de 100 páginas e não abre mais para edição; o novo é DAHfCrMpU34.
- Bordão: o PADRE na parte 1 (g35/g35b) e a DONA FÁTIMA na parte 2 (g18/g18b) (autor, 28/12); ela aparece ao longo das duas. O humor vem de QUEM
  ELA É: "uma personagem cômica por ser quem ela é, a tia carola da igreja". Nada de pô-la em papéis de fora (treinadora de
  academia e inseticida foram trocados). Visual: fita vermelha com medalha, terço enrolado no punho esquerdo, bolsa com
  santinhos, casaquinho azul-marinho. Jeito: sabe tudo de cor, responde mais alto, reza pelos outros, corrige com bronca e
  carinho. Rir dela com afeto, nunca da oração. Referência no Canva: MAHfBNu_ZdM.
- Montagem, pedidos do autor (28/12): a contagem 3, 2, 1 é um relógio, com a linha em volta do número se esgotando; nas três
  cruzinhas a cruz é desenhada pelo dedo (primeiro o risco vertical, depois o horizontal, sempre atrás do polegar), feita no
  Remotion sobre imagem sem brilho; Dona Fátima na academia RI dele com a mão na cabeça; close que explica o sacrário.
- Postura na igreja (vale para todos os episódios): bancos, pessoas e inclinação sempre voltados para o ALTAR; o Pai-nosso da missa
  se reza de PÉ. Conferir isso em toda imagem de assembleia.
- MONTAGEM (29/12, sobre a voz-guia): `python3 -I scripts/montagem_ep09.py` gera `roteiro/ep09-sete-momentos-parte-1.json`,
  `roteiro/ep10-sete-momentos-parte-2.json` e os dois `-planos.json` a partir do storyboard (não editar os JSON à mão: mudar o
  script e rodar de novo). Grafismos em `src/filme/GraficosEp09.tsx`, lidos da lista "quadro" de cada cena (relógio, cruzinhas,
  balões, carimbos, frases, pontos do sinal da cruz, contador MOMENTOS n/7). Cruzinhas da testa e da boca: o polegar quase não
  anda nos clipes, a cruz nasce na ponta dele; a do peito segue o punho (`scripts/cruzinha_peito.py`, gesto encurtado para 2 s).
  Quando a narração regravada chegar: apontar `audio.narracao`/`original` no script, sincronizar e conferir os planos curtos.
- Narração do Ep. 07: 1ª gravação do PEDRO (28/12) convertida para o timbre do Gustavo (`scripts/voz_para_narrador.py`, referência
  `assets/voz/referencia-gustavo-ep06.mp3`; o fal cobra ~US$ 0,02 por TRECHO enviado, mesmo curto). Ele decidiu REGRAVAR TUDO: as
  gravações atuais não valem para a montagem. Texto novo nos roteiros e no storyboard (66 cenas): saiu a Ave-Maria, entrou
  "santíssimo e DIVINÍSSIMO Sacramento" (parte 2, cenas 7 e 8, com clipes já prontos: ep08/p12-adoracao e v08-sacrario).
- REGRAVAÇÃO de 01/01: o próprio GUSTAVO gravou as duas partes (confirmado pelo autor em 02/01: "A voz é o Gustavo! Ele que
  gravou"). Entra tratada (voz_estudio), SEM conversão de voz; parte 1 acelerada 1,15x e parte 2 1,3x (ritmos diferentes de leitura).
