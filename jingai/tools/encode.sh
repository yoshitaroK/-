#!/bin/bash
# 小節ごとの可逆ファイルと音を合わせ、完成版を書き出す。暗い夜空に縞が出ないよう、ごく弱い粒子を足す
B=$1; O=$2; R="$B/render"; IN="-f concat -safe 0 -r 24 -i $R/list.txt -i $B/music.wav"; T="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"
M="-metadata title=人外 -metadata comment=映像と音楽はすべてプログラムで描画・合成。ピアノ音源:SalamanderGrandPiano(AlexanderHolm,CC-BY3.0)"
V="noise=c0s=5:c0f=t,scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int"
set -e
ffmpeg -y -v error $IN -map 0:v -map 1:a -vf "$V,format=yuv420p" -c:v libx264 -preset slow -crf ${CRF:-17} -profile:v high -level 4.1 -maxrate 16M -bufsize 32M -aq-mode 3 -g 48 $T -c:a aac -b:a 320k -movflags +faststart $M "$O/jingai_1080p.mp4"
ffmpeg -y -v error $IN -map 0:v -map 1:a -vf "$V,format=yuv420p10le" -c:v libx265 -preset medium -crf ${CRFH:-22} -x265-params "aq-mode=3:log-level=error:keyint=96" -tag:v hvc1 $T -c:a aac -b:a 192k -movflags +faststart $M "$O/jingai_web_hevc.mp4"
ls -la "$O"
