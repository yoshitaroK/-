#!/bin/bash
# full render, resumable: 15 chunks of 60 frames (2 at a time) -> build/raw, then encode with the music.
# ./render.sh [samples per pixel]      delete build/raw after changing the picture
cd "$(dirname "$0")"; export W=1920 H=1080 SPP=${1:-12}; mkdir -p build/raw; cp film build/film_render
one(){ f=build/raw/$(printf %04d $1).rgb; [ "$(stat -c%s $f 2>/dev/null)" = $((W*H*3*60)) ] && return; ./build/film_render frames $W $H $SPP $1 $(($1+60)) > $f.tmp 2>/dev/null && mv $f.tmp $f && echo "chunk $1 done $(date +%T)"; }
export -f one; date +%T; seq 0 60 840 | xargs -P2 -I{} bash -c 'one {}'
[ $(ls build/raw/*.rgb | wc -l) = 15 ] || { echo "incomplete"; exit 1; }
cat build/raw/*.rgb | ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s ${W}x$H -r 60 -i - -i build/music.wav -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p" \
 -c:v libx264 -preset slow -crf 17 -maxrate 20M -bufsize 30M -profile:v high -level 4.2 -g 60 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a aac -b:a 320k -t 15 -movflags +faststart build/opus-5-6-v2.mp4 && ls -la build/opus-5-6-v2.mp4 && date +%T
