# Vídeo da apresentação animado

Os mesmos slides do `slides-vfinal.pptx` e a mesma narração do vídeo estático (19:41), com os elementos de cada slide entrando no momento em que a fala os cita e troca de slide com chicote lateral. Capa (1) e referências (28) ficam inteiras.

Roda numa pasta de trabalho fora do repositório, a mesma do `video_estatico.sh` (precisa de `seg/`, `rap/` e `narracao.wav`):

1. Palavras com tempo: para cada `rap/<clipe>.wav`, `whisper-cli -m ~/.whisper-models/ggml-small.bin -l pt -ml 1 -sow -np -f <clipe em 16 kHz> > palavras/<clipe>.txt`.
2. `python3 camadas.py pasta`: grupos de cada slide (áreas e gatilhos do `destaques.py`; nos outros slides, `grupos.py` com gatilho na primeira palavra falada que está no texto do grupo), oito variantes do deck com os grupos ocultos (`hidden="1"`) renderizadas pelo LibreOffice, e uma camada PNG por grupo, tirada da diferença entre variantes. Grava `camadas/` e `linha.js`. Para conferir, compor fundo + camadas e comparar com o slide original (só QR e ícones bitmap diferem, por suavização).
3. `python render.py conferir pasta [slides]`: capturas de cada slide no início, no meio e no fim (`conferir/`).
4. `python render.py video pasta saida.mp4 [de ate]`: captura o `player.html` a 30 fps com o Playwright (Chromium) e exporta com o ffmpeg; quadro igual ao anterior não é capturado de novo (cerca de 10 min para o vídeo inteiro).

Efeitos por grupo em `EFEITO` (`camadas.py`): `sobe` (padrão), `fade`, `dir` (barras e gráficos), `baixo`, `cresce` (barras a partir do eixo) e `passos` (waffle, coluna a coluna); números de 40 pt ou mais viram um grupo `conta` (sobem de zero, com as fontes de `fontes/`). `TABELAS` lista as tabelas que entram linha a linha, com foco na linha citada; `FRONTEIRA`, a escada do VPL = 0 sobre a matriz; `TRANSICAO`, os slides que entram por fusão. O `render.py` roda com o Python que tem o Playwright (na pasta de trabalho de 16/12, `scratchpad/venv`). Ao mudar o deck: rodar de novo os passos 2 a 4; conferir os ids das áreas no `destaques.py`.

## Vídeo a partir dos slides do Figma (17/12/2026)

O deck em vigor está no Figma (arquivo `tcc-luderia`, página "slides", grade "Frame 25", 34 quadros). Mesmas animações, transições e narração do vídeo de 16/12:

1. Copiar a grade para a página "_video (temporária)" e rodar `figma_plano.js` (use_figma): grava os grupos de cada quadro (cartões, linhas de tabela, linhas da matriz, barras e valores do tornado, números que contam) e devolve o `plano.json`.
2. Para v = 0 até o maior número de grupos (10), rodar `figma_variante.js` com esse v e exportar a grade em PNG na escala 1920/1428 (`var/vNN.png`).
3. `python3 camadas_figma.py pasta_de_trabalho pasta_do_audio`: recorta cada quadro das variantes, tira as camadas pela diferença entre variantes e monta `linha.js`, com a narração da pasta do `video_estatico.sh` (o slide 8 da fala vira os quadros 8 e 9, a partir do Q37; o 11, os quadros 12 e 12-b, a partir do Q55, com fusão).
4. `render.py video` como antes e `../video_apresentacao/legenda/legenda.py pasta entrada.mp4 saida.mp4 quadros.json`: a legenda entra na faixa de legenda do próprio slide, sem reduzir o slide.

## Apresentação ao vivo: um clipe por clique (17/12/2026)

Sem narração, a animação segue os cliques do apresentador. Cada slide é dividido em passos: o 1º entra sozinho com o slide (chicote ou fusão) e cada clique toca o passo seguinte e para no último quadro. Os números grandes sobem de zero (1,4 s), inclusive os de corpo misto, como "R$ 818 mil"; tabelas entram inteiras, linha a linha; o waffle de 79 em 100 entra coluna a coluna. Regras dos passos em `JUNTOS` e `ANEXA` (`ao_vivo.py`).

1. Grupos e variantes como nos passos 1 e 2 acima (`figma_plano.js` e `figma_variante.js`, com `PAGINA` e `GRADE` da cópia).
2. `python3 ao_vivo.py pasta`: camadas, `linha.js`, `passos.json` e o roteiro de cliques `cliques.md`.
3. `python clipes.py render pasta` (Python do Playwright): `clipes/sNN_pKK.mp4` e o 1º e o último quadro de cada clipe; o último quadro de um clipe é igual ao 1º do seguinte (conferir antes de montar).
4. `python3 clipes.py pptx pasta slides-vfinal.pptx slides-ao-vivo.pptx`: um slide do pptx por clipe, com o vídeo em tela cheia que toca sozinho e para no fim, e as notas do apresentador do deck em vigor.

Plano B sem PowerPoint: `player.html?vivo`, servido por HTTP (`python3 -m http.server` na pasta com `linha.js`, `camadas/` e `fontes/`); seta para a direita, espaço ou o passador avançam, seta para a esquerda volta, F põe em tela cheia.

## Vídeo narrado a partir dos clipes ao vivo (17/12/2026)

Desde 17/12, o vídeo narrado é montado com os mesmos clipes da apresentação ao vivo, para que os dois tenham as mesmas animações:

1. `python3 camadas_figma.py pasta_narr pasta_do_audio` (com `plano.json` e `var/` da rodada): só para o `quadros.json`, com o início e a duração de cada slide na fala e o gatilho de cada grupo.
2. `python3 narrado.py pasta_ao_vivo quadros.json narracao.wav saida.mp4`: o 1º clipe de cada slide entra com a fala do slide; cada clipe seguinte, quando a fala chega ao 1º grupo do passo (ou logo que o anterior termina); entre eles, o último quadro parado.
3. `../video_apresentacao/legenda/legenda.py pasta_do_audio saida.mp4 saida-legendado.mp4 quadros.json`.
