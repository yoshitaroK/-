#!/bin/bash
# 本番の描画から書き出しまで。途中で止まっても、もう一度実行すれば続きから。使い方: bash tools/finish.sh [ビルドフォルダ] [小節の順番]
cd "$(dirname "$0")/.."; B=$(realpath "${1:-build}"); R="$B/render"; O="$PWD/out"; mkdir -p "$R" "$O"
python3 tools/render.py "$B" "$R" "${2:-1-48}" || exit 1
for i in $(seq -w 1 48); do echo "file '$R/b$i.mkv'"; done > "$R/list.txt"
bash tools/encode.sh "$B" "$O"
