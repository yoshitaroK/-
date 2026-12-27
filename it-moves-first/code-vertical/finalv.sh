#!/bin/bash
# 縦長版をつないで音を入れる。finalv.sh 出力.mp4 [速さ] [画質] [焼きこむ字幕.ass]
S=/tmp/claude-0/s/813403048463/scratchpad; G=$S/w/segv; O=$1
F="p1 p2a p2b ea p4 ti n6a n6b n7 n8 n9 r1a r1b eb r2a1 r2a2 r2b r3 w1 w2 c0 c1 c2"
A=(); L=""; i=0; for f in $F; do A+=(-i $G/$f.mkv); L="$L[$i:v]"; i=$((i+1)); done
ffmpeg -v error -stats -y "${A[@]}" -i $S/w/au_final.wav -filter_complex "${L}concat=n=$i:v=1:a=0,scale=in_color_matrix=bt601:in_range=tv:out_color_matrix=bt709:out_range=tv,format=yuv420p${4:+,ass=$4:fontsdir=$S/w/fonts}[v]" -map "[v]" -map $i:a -c:v libx264 -preset ${2:-medium} -crf ${3:-18} -maxrate 13M -bufsize 26M -tune film -x264-params "aq-mode=3" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -r 24 -c:a aac -b:a 320k -ar 48000 -movflags +faststart -t 65.5 $O
