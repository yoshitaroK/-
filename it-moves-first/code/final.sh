#!/bin/bash
# つないで音を入れる。final.sh 出力.mp4
S=/tmp/claude-0/s/813403048463/scratchpad; G=$S/w/seg; O=$1
F="$G/p1.mkv $G/s0.mkv $G/s1.mkv $G/n6a.mkv $G/n6b.mkv $G/n7.mkv $G/n8.mkv $G/n9.mkv $G/r1a.mkv $G/r1b.mkv $G/eb.mkv $G/r2a.mkv $G/r2b.mkv $G/r3.mkv $G/w1.mkv $G/w2.mkv $G/c0.mkv $G/c1.mkv $G/c2.mkv"
A=(); C=""; i=0
for f in $F; do A+=(-i $f); if [ $i = 1 ]; then C="$C[$i:v]trim=start_frame=106,setpts=PTS-STARTPTS[v$i];"; else C="$C[$i:v]setpts=PTS-STARTPTS[v$i];"; fi; i=$((i+1)); done
L=""; for ((k=0;k<i;k++)); do L="$L[v$k]"; done
ffmpeg -v error -stats -y "${A[@]}" -i $S/w/au_final.wav -filter_complex "$C${L}concat=n=$i:v=1:a=0,scale=in_color_matrix=bt601:in_range=tv:out_color_matrix=bt709:out_range=tv,format=yuv420p[v]" -map "[v]" -map $i:a -c:v libx264 -preset ${2:-medium} -crf ${3:-18} -maxrate 13M -bufsize 26M -tune film -x264-params "aq-mode=3" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -r 24 -c:a aac -b:a 320k -ar 48000 -movflags +faststart -t 65.5 $O
