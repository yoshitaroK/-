#!/bin/bash
# 本番の描画から書き出しまで。途中で止まっても、もう一度実行すれば続きから。使い方: bash tools/finish.sh [ビルドフォルダ]
cd "$(dirname "$0")/.."; B=$(realpath "${1:-build}"); R="$B/render"; O="$PWD/out"; mkdir -p "$R" "$O"; n=0
until python3 tools/render.py "$B" "$R" 1-48; do n=$((n+1)); [ $n -ge 5 ] && { echo "描画が5回止まりました"; exit 1; }; sleep 5; done
bash tools/encode.sh "$B" "$O" && echo ALLDONE
