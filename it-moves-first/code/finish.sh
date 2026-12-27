#!/bin/bash
S=/tmp/claude-0/s/813403048463/scratchpad
until grep -q 全部終了 $S/log/sched.log; do sleep 1; done
for f in p1:106 s0:266 s1:154 n6a:48 n6b:48 n7:96 n8:80 n9:88 r1a:68 r1b:67 eb:38 r2a:84 r2b:84 r3:63 w1:60 w2:60 c0:88 c1:90 c2:90; do n=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $S/w/seg/${f%%:*}.mkv); [ "$n" = "${f##*:}" ] || echo "コマ数が違う $f 実際 $n"; done
$S/w/final.sh $S/out/IT_MOVES_FIRST_ep1.mp4 medium && echo "完成 $(date +%T)" && $S/w/ja.sh $S/out/IT_MOVES_FIRST_ep1.mp4 $S/out/IT_MOVES_FIRST_ep1_日本語字幕_確認用.mp4 && echo "字幕版 完成 $(date +%T)"
