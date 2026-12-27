#!/bin/bash
# 日本語字幕つきの確認用。ja.sh 入力.mp4 出力.mp4
S=/tmp/claude-0/s/813403048463/scratchpad; python3 $S/w/subs.py >/dev/null
ffmpeg -v error -y -i $1 -vf "scale=1280:720:flags=lanczos,ass=$S/w/ja_burn.ass:fontsdir=$S/w/jf" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart $2
