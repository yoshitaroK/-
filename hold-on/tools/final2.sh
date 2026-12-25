#!/bin/bash
# 一部の区間だけを直したあとの仕上げ: 4K はつなぎ直し、1080p とページ用は変わった所だけを差しかえる。使い方: bash tools/final2.sh 始め-終わり [...](コマの番号)。記録は $H/final2.log
cd "$(dirname "$0")/.."; export CRF=34; H=${HB:-/tmp/claude-0/s/475846330181/scratchpad/h}; L=$H/final2.log; : > $L
run(){ n=$1; shift; "$@" >> $L 2>&1 && echo "$n できた $(date +%T)" >> $L || echo "$n だめ $(date +%T)" >> $L; }
[ -f $H/old/1080p.mp4 ] || cp $H/out/HoldOn_1080p.mp4 $H/old/1080p.mp4; [ -f $H/old/hd.mp4 ] || cp $H/av1/hd.mp4 $H/old/hd.mp4
P=$(python3 - "$@" <<'PY'
import sys; sys.path.insert(0,'tools'); R=[tuple(map(int,a.split('-'))) for a in sys.argv[1:]]; from pieces import CUTS,END; E=CUTS+[END]
print(' '.join(str(n) for n in range(len(CUTS)) if any(a<E[n+1] and b>E[n] for a,b in R)))
PY
); echo "変わった断片: $P" >> $L
run master python3 tools/export.py master; for n in $P; do rm -f $H/av1/$(printf %02d $n)_34.mp4; done
run 1080p python3 tools/splice.py fhd "$@"; run 字幕 python3 tools/suboff.py $H/out/HoldOn_4K.mp4 $H/out/HoldOn_1080p.mp4
run av1 python3 tools/export.py av1; run hd python3 tools/splice.py hd "$@"; run small python3 tools/export.py small; run join python3 tools/export.py join; run page python3 tools/export.py page
echo "だめの数 $(grep -c ' だめ ' $L)"; tail -4 $L
