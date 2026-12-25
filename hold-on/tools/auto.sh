#!/bin/bash
# 36区間がそろうのを待って、そのまま final.sh で仕上げる。使い方: bash tools/auto.sh
H=${HB:-/tmp/claude-0/s/475846330181/scratchpad/h}
until [ "$(ls $H/seg/[0-9][0-9][0-9][0-9][0-9].mkv 2>/dev/null | wc -l)" = 36 ]; do sleep 4; done
echo "36区間そろった $(date +%T)"; bash "$(dirname "$0")/final.sh"; echo "仕上げ終わり $(date +%T)"
