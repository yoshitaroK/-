#!/bin/bash
# 全区間と AV1 の断片ができたあと: つなぐ → 1080p・ページ用・検品を並べて → ページを作る。使い方: bash tools/final.sh(記録は $H/final.log)
cd "$(dirname "$0")/.."; export CRF=34; H=${HB:-/tmp/claude-0/s/475846330181/scratchpad/h}; L=$H/final.log; : > $L
n=$(ls $H/seg/*.mkv 2>/dev/null | wc -l); [ "$n" = 36 ] || { echo "区間が足りない($n/36)"; exit 1; }
step(){ python3 tools/export.py "$1" >> $L 2>&1 && echo "$1 できた $(date +%T)" >> $L || echo "$1 だめ" >> $L; }
step master; step audio
python3 tools/check.py $H/qa > $H/qa.log 2>&1 &
step fhd & P1=$!; step hd & P2=$!; wait $P1; step small; wait $P2
step av1; step join; step page; wait
grep -c だめ $L; tail -4 $L; tail -3 $H/qa.log
