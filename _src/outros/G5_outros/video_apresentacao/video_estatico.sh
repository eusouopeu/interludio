#!/bin/zsh
# Vídeo com os slides estáticos e os áudios gravados, acelerados para caber no alvo.
# Uso: video_estatico.sh pasta_de_trabalho saida.mp4 [alvo_em_segundos, padrão 1182] [destaques]
# Com "destaques", o destaques.py troca a imagem a cada trecho, acendendo só a área citada na fala.
# roteiro_audios.txt: "slide: clipes", B<n> = audios-slides.pptx/deck-canva.pptx-<n>.m4a, P<n> = o mesmo, em "Parte 2/", T<n> = em "Parte 3/", N<n> = "Parte 3/notas-do-apresentador_v8-<n>.m4a", Q<n> = o mesmo, em "Parte 4/"; sufixo @s corta o áudio em s segundos (ex.: P42@7.0);
# sufixo ~a-b,c-d tira esses trechos (segundos no áudio já sem o silêncio das pontas; b = 99 vai até o fim; cortar.py).
# Tudo em sequência, um processo por vez (rodar vários whisper/ffmpeg em paralelo já travou o Mac).
set -e
W=$1; SAIDA=$2; ALVO=${3:-1182}; DEST=$4
R=${0:A:h}/../../../..; A=$R/textos-tcc/slides-video/audios-slides.pptx; ROT=${0:A:h}/roteiro_audios.txt
rm -rf $W/clip $W/rap $W/seg $W/png; mkdir -p $W/clip $W/rap $W/seg $W/png; cd $W   # sem sobras de um roteiro anterior
/Applications/LibreOffice.app/Contents/MacOS/soffice --headless --convert-to pdf --outdir $W $R/textos-tcc/slides-video/slides-vfinal.pptx >/dev/null
pdftoppm -scale-to-x 1920 -scale-to-y 1080 -png slides-vfinal.pdf png/s
# Corte suave: guarda até 0,15 s do silêncio natural em cada ponta (respiração, consoante fraca) e abre e fecha com fade de 40 ms,
# para a fala seguinte não "grudar" na anterior; entre frases do mesmo slide, GAP de pausa (não acelerada).
GAP=0.45
TR="silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.15,areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.15,afade=t=in:d=0.04,areverse,afade=t=in:d=0.04"
for c in $(cut -d: -f2 $ROT); do
  id=${c%%[@~]*}; corte=(); [[ $c == *@* ]] && corte=(-t ${${c#*@}%%~*})   # P42@7.0: só os primeiros 7,0 s do áudio
  case $id in
    B*) f="$A/deck-canva.pptx-${id#B}.m4a" ;;
    P*) f="$A/Parte 2/deck-canva.pptx-${id#P}.m4a" ;;
    T*) f="$A/Parte 3/deck-canva.pptx-${id#T}.m4a" ;;
    N*) f="$A/Parte 3/notas-do-apresentador_v8-${id#N}.m4a" ;;   # regravações de 16/12, numeradas pela frase no app Ensaio
    Q*) f="$A/Parte 4/notas-do-apresentador_v8-${id#Q}.m4a" ;;   # regravação quase inteira de 16/12 (voz padronizada)
  esac
  ffmpeg -v error -y $corte -i "$f" -af "$TR" -ar 48000 -ac 1 clip/$c.wav
  [[ $c == *~* ]] && python3 ${0:A:h}/cortar.py clip/$c.wav ${c#*~}   # B10~0.85-3.07: tira esse trecho da fala
done
python3 ${0:A:h}/normalizar_voz.py $W > normalizacao.txt   # volume e timbre iguais entre as sessões de gravação
fala=0; for f in clip/*.wav; do fala=$(( fala + $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f) )); done
nclip=$(cut -d: -f2 $ROT | wc -w); nsl=$(wc -l < $ROT)
fixo=$(( nsl*1.1 + GAP*(nclip-nsl) + 2.0 )); k=$(( fala/(ALVO-fixo) )); echo "fator de aceleração: $k"
for f in clip/*.wav; do ffmpeg -v error -y -i $f -af "atempo=$k" rap/${f:t}; done
for p in "gap $GAP" "ini 0.5" "fim 0.6" "fimfinal 2.6"; do set -- ${=p}; ffmpeg -v error -y -f lavfi -i anullsrc=r=48000:cl=mono -t $2 $1.wav; done
: > lista_video.txt; : > lista_audio.txt
while IFS=: read s cs; do
  n=$(printf %02d $s); L=seg/l$n.txt; echo "file '$W/ini.wav'" > $L; first=1
  for c in ${=cs}; do [[ $first == 1 ]] || echo "file '$W/gap.wav'" >> $L; echo "file '$W/rap/$c.wav'" >> $L; first=0; done
  [[ $s == $nsl ]] && echo "file '$W/fimfinal.wav'" >> $L || echo "file '$W/fim.wav'" >> $L
  ffmpeg -v error -y -f concat -safe 0 -i $L -c pcm_s16le seg/a$n.wav
  echo "file '$W/png/s-$n.png'\nduration $(ffprobe -v error -show_entries format=duration -of csv=p=0 seg/a$n.wav)" >> lista_video.txt
  echo "file '$W/seg/a$n.wav'" >> lista_audio.txt
done < $ROT
echo "file '$W/png/s-$(printf %02d $nsl).png'" >> lista_video.txt
ffmpeg -v error -y -f concat -safe 0 -i lista_audio.txt -c pcm_s16le narracao.wav
[[ $DEST == destaques ]] && python3 ${0:A:h}/destaques.py $W
ffmpeg -v error -y -f concat -safe 0 -i lista_video.txt -i narracao.wav -vf "fps=30,format=yuv420p" -c:v libx264 -crf 20 -threads 4 \
  -af "loudnorm=I=-16:TP=-1.5:LRA=11" -c:a aac -b:a 160k -shortest -movflags +faststart $SAIDA
ffprobe -v error -show_entries format=duration -of csv=p=0 $SAIDA
