#!/bin/bash
# 全部の部品がそろうのを待って、縦長版と、英語字幕入りの縦長版を作り、検査まで行う
S=/tmp/claude-0/s/813403048463/scratchpad; G=$S/w/segv
until grep -q そろった $S/log/restv.log 2>/dev/null; do sleep 2; done
declare -A R=([p1]=106 [p2a]=62 [p2b]=63 [ea]=36 [p4]=77 [ti]=76 [n6a]=48 [n6b]=48 [n7]=96 [n8]=80 [n9]=88 [r1a]=68 [r1b]=67 [eb]=38 [r2a1]=42 [r2a2]=42 [r2b]=84 [r3]=63 [w1]=60 [w2]=60 [c0]=88 [c1]=90 [c2]=90); T=0; NG=0
for k in "${!R[@]}"; do n=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $G/$k.mkv 2>/dev/null); [ "$n" = "${R[$k]}" ] || { echo "コマ数が違う $k: $n / ${R[$k]}"; NG=1; }; T=$((T+${n:-0})); done; echo "合計 $T コマ"; [ $NG = 0 ] || exit 1
$S/w/finalv.sh $S/out/IT_MOVES_FIRST_ep1_vertical.mp4 medium 18 2> $S/log/fv1.log & $S/w/finalv.sh $S/out/IT_MOVES_FIRST_ep1_vertical_captions.mp4 medium 18 $S/w/en_v.ass 2> $S/log/fv2.log & wait
date; ls -la $S/out/*vertical*
