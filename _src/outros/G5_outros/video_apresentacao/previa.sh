#!/bin/bash
cd "$(dirname "$0")"
for r in "14 694 716" "15 734 738" "15b 786 797" "17 857 890" "19 1051 1058"; do set -- $r; venv/bin/python video_anim.py p$1.mp4 --de $2 --ate $3 >/dev/null || echo ERRO $1; done
mkdir -p qa; i=0
for spec in "p14.mp4 4.5" "p14.mp4 6" "p14.mp4 12" "p14.mp4 17" "p15.mp4 1.5" "p15b.mp4 7" "p15b.mp4 10" "p17.mp4 1.6" "p17.mp4 6" "p17.mp4 13" "p17.mp4 32" "p19.mp4 5.5"; do
  set -- $spec; i=$((i+1)); ffmpeg -loglevel error -y -ss $2 -i $1 -frames:v 1 -vf scale=640:-1 qa/$(printf %02d $i).png; done
cd qa && ffmpeg -loglevel error -y -i 01.png -i 02.png -i 03.png -i 04.png -i 05.png -i 06.png -i 07.png -i 08.png -i 09.png -i 10.png -i 11.png -i 12.png -filter_complex "[0][1][2][3]hstack=4[a];[4][5][6][7]hstack=4[b];[8][9][10][11]hstack=4[c];[a][b][c]vstack=3" g.png
