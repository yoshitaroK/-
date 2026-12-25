#!/bin/bash
# 全区間と AV1 の断片ができたあと: つなぐ → 1080p・ページ用・検品を並べて → ページを作る。使い方: bash tools/final.sh(記録は $H/final.log)
cd "$(dirname "$0")/.."; export CRF=34; H=${HB:-/tmp/claude-0/s/475846330181/scratchpad/h}; L=$H/final.log; : > $L
n=$(ls $H/seg/[0-9][0-9][0-9][0-9][0-9].mkv 2>/dev/null | wc -l); [ "$n" = 36 ] || { echo "区間が足りない($n/36)"; exit 1; }
step(){ python3 tools/export.py "$1" >> $L 2>&1 && echo "$1 できた $(date +%T)" >> $L || echo "$1 だめ" >> $L; }
step master; step audio
python3 tools/check.py $H/qa > $H/qa.log 2>&1 &
step fhd; python3 tools/suboff.py $H/out/HoldOn_4K.mp4 $H/out/HoldOn_1080p.mp4 >> $L 2>&1; step small
# 自動の圧縮(blender/queue_.py)と同じ断片を同時に作らないように、新しい仕事を止めて、動いている分が終わるのを待つ
touch $H/pause; while pgrep -f "tools/export.py av1:" > /dev/null; do sleep 2; done
step av1; rm -f $H/pause
# ページ全体の上限(256MiB)に収まるように、1080p の画質を決める
export KHD=$(python3 -c "import glob,os; u=sum(os.path.getsize(p) for p in glob.glob('$H/av1/[0-9][0-9]_34.mp4')); m=os.path.getsize('$H/out/page/small.mp4') if os.path.exists('$H/out/page/small.mp4') else 34e6; print('%dk'%min(4600,int((264e6-u-m-12e6)*8/252/1000)))"); echo "KHD=$KHD" >> $L
step hd; step join; step page; wait
grep -c だめ $L; tail -4 $L; tail -3 $H/qa.log
