# Vídeo da apresentação

Scripts que geram o deck `slides-vfinal.pptx` e o vídeo narrado animado. Rodam numa pasta de trabalho fora do repositório (os PNGs e o áudio intermediários são grandes); copiar os scripts para ela antes.

1. `estetica.py` e `visuais.py`: melhorias de estética e visuais do deck (as formas animáveis levam nome `anim:*`).
2. `icones.py`: rasteriza os Heroicons usados nos slides.
3. `transc.py`: transcreve os áudios de `vozes/` com tempo por palavra (`words.json`).
4. `alinhar.py deck.pptx words.json tempos2.json 0.8`: início de cada slide, casando a nota do apresentador com a transcrição.
5. `estados.py deck.pptx est`: renderiza os estados intermediários dos slides 12, 15, 17 e 19.
6. `video_anim.py saida.mp4 [--de s --ate s] [--eventos]`: monta o vídeo (câmera no mapa, avaliações do B2 com marca-texto, gráficos que se montam e contadores). Precisa de `base/` (slides em PNG 1920 px), `fontes/` (Rubik e Poppins extraídas do pptx) e `narracao.wav`.
7. `previa.sh`: renderiza só os trechos animados para conferência.

Ao regravar as vozes: rodar de novo os passos 3, 4 e 6. Com um áudio só: `transc.py words_eu.json vozes/eu.wav`, `alinhar.py deck.pptx words_eu.json tempos_eu.json 0.8`, áudio com 3 s de silêncio no fim (`narracao_eu.wav`) e `video_anim.py saida.mp4 --tempos tempos_eu.json --palavras words_eu.json --audio narracao_eu.wav`.
8. `thumb.py pasta_de_trabalho saida.png`: thumbnail do YouTube (1280 × 720) com o mapa do slide 12.

Versão para o YouTube: `ffmpeg -i video.mp4 -c:v libx264 -preset slow -crf 27 -c:a aac -b:a 64k -ac 1 -movflags +faststart video_youtube.mp4`.

## Vídeo estático (16/12/2026)

`video_estatico.sh pasta_de_trabalho saida.mp4 [alvo_s]`: slides do `slides-vfinal.pptx` em PNG, sem animação, com os áudios gravados na ordem de `roteiro_audios.txt` (pasta principal, `Parte 2/` e `Parte 3/`), silêncio das pontas cortado e fala acelerada por igual para o vídeo terminar no alvo (1182 s, 19:42). Ao regravar um trecho, substituir o arquivo e rodar de novo. Fora do roteiro: o 114 da pasta principal (frase retirada), o 76 da Parte 2 (trecho cortado) e os antigos que a Parte 2 substitui.

Com `destaques` como 4º argumento (`video_estatico.sh pasta saida.mp4 1182 destaques`): o `destaques.py` mostra, em cada slide, a área citada em cada trecho (cumulativo, até o fim do slide; o que ainda não foi citado fica oculto, não esmaecido: cada estado é o slide renderizado com essas formas marcadas `hidden` no pptx, em `png_estados/`), troca o destaque com dissolve e troca de slide com chicote lateral (o zoom da câmera e o mergulho existem no código, desligados: `ZMAX = 1.0`). Áreas e trechos ficam nas tabelas `AREAS` e `FOCO`, por `shape_id` do pptx; ao mudar o deck, conferir os ids. O `normalizar_voz.py` roda sempre: iguala volume e timbre dos trechos (as gravações da `Parte 3/` saíram cerca de 4 dB mais baixas e com mais graves e agudos).

## Vídeo animado (16/12/2026)

Mesmos slides e narração, com os elementos entrando no ritmo da fala: ver `../video_animado/README.md`. Usa as áreas e gatilhos (`AREAS`, `FOCO`) deste `destaques.py`.

## Revisão de 16/12/2026 (32 slides)

`revisar_deck.py entrada.pptx saida.pptx`: aplica ao deck de 29 slides (arquivado em `arquivos-tcc-luderia/textos-tcc/slides-video/slides-vfinal_2026-12-16_29slides.pptx`) as mudanças pedidas pelo autor: ticket médio das 16 casas da cesta (R$ 84,02), notas com elogio e com crítica por tema, slide do ponto com a renda dos dez bairros (Tabela 2), números do salão acima da ocupação, matriz de casas abertas por dia e hora, equipe em cards, tributação em destaque, barras do investimento empilhadas, TMA sem o rótulo repetido, matriz fluxo × ticket (Tabela 16), slide das quatro validações, etapas 2 (acervo) e 3 (equipe) em cards próprios, Monte Carlo redesenhado e contribuições em linhas. As formas novas levam nome `anim:<área>:`, que `AREAS` do `destaques.py` aceita como prefixo.

`cortar.py clipe.wav "a-b,c-d"`: tira trechos de uma fala, com transição de 15 ms; no roteiro, o sufixo `~a-b` aplica o corte (segundos no áudio já sem o silêncio das pontas, conferidos pela transcrição do trecho cortado). Os cortes de 16/12 tiram onze trechos pedidos pelo autor; o 66 da pasta principal deu lugar ao 68 da `Parte 3/` ("cenário", e não "salário").

## Regravação e melhorias de 16/12/2026 (aplicadas)

- **Áudios regravados:** 26 frases em `Parte 3/notas-do-apresentador_v8-<n>.m4a` (n = número da frase no app Ensaio, contando as frases das notas v8), lidas pelo prefixo `N<n>` do `roteiro_audios.txt`; a 136 ("Lalalala") é teste e ficou de fora. O P110 entra só com a frase final (`P110~0-9.45`), depois do N125. As notas do pptx e o `notas-do-apresentador_v9.docx` seguem a redação gravada (`notas_v9.py`).
- **Estética** (`esteticas.py`, roda sobre o deck): vermelho único para risco (rupturas do 23, negativas da matriz do 24, sorteios negativos e P10 do 28); contorno do horário do plano (17) em roxo escuro; rodapé "Fonte:" com 19 pt e cinza escuro; tornado (23) em formas nativas com rótulo direto; mapa do B1 (8) redesenhado da malha do IBGE.
- **Animação** (`video_animado/`): números de 40 pt ou mais contam de zero; barras do tornado crescem do eixo; tabelas dos slides 5, 10 e 24 entram linha a linha, com a linha citada em destaque; escada do VPL = 0 desenhada na matriz (24) e negativas piscando; waffle do Monte Carlo acende coluna a coluna; fusão no lugar do chicote de 15→16 e 23→24.

## Regravação da Parte 4 e legenda (16/12/2026)

- **Parte 4:** o autor regravou quase toda a fala (slides 3 a 30) para padronizar a voz; os áudios entram pelo prefixo `Q<n>` (`Parte 4/notas-do-apresentador_v8-<n>.m4a`). Os 14 e 125 são silêncio e ficaram de fora. Slides 1, 2, 31 e 32 seguem com as gravações anteriores. As frases que o autor deixou de falar saíram também do `FOCO` do `destaques.py` (a área delas acende com a fala vizinha).
- **Corte suave:** o `video_estatico.sh` guarda até 0,15 s do silêncio natural em cada ponta, com fade de 40 ms, e põe 0,45 s entre frases do mesmo slide.
- **Legenda:** `legenda/falas.txt` tem o texto falado em cada áudio (transcrição do whisper corrigida); `legenda/legenda.py pasta entrada.mp4 saida.mp4` grava `legenda.srt` e o vídeo legendado, com o slide reduzido a 87% numa moldura escura e a legenda na faixa de baixo. As notas v10 (`notas_v10.py`) saem do mesmo `falas.txt`.
