#!/bin/bash
# 使い方: tile.sh 列数 出力.png 入力...
c=$1; o=$2; shift 2; n=$#; r=$(( (n+c-1)/c )); a=(); for f in "$@"; do a+=(-i "$f"); done
l=""; f=""; for((i=0;i<n;i++)); do x=$((i%c)); y=$((i/c)); px="0"; for((k=0;k<x;k++)); do px="$px+w0"; done; py="0"; for((k=0;k<y;k++)); do py="$py+h0"; done; l="$l${l:+|}$px\_$py"; f="$f[$i]"; done; l=${l//\\/}
if [ $n -eq 1 ]; then ffmpeg -y -loglevel error -i "$1" "$o"; else ffmpeg -y -loglevel error "${a[@]}" -filter_complex "${f}xstack=inputs=$n:layout=$l:fill=black" "$o"; fi
