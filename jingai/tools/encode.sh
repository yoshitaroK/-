#!/bin/bash
# 小節ごとの可逆ファイルと音を合わせて書き出す。暗い夜空に縞が出ないよう、ごく弱い粒子を足す。使い方: bash tools/encode.sh ビルドフォルダ 出力先 [master hevc av1 h264]
set -e; cd "$(dirname "$0")/.."; B=$1; O=$2; W=${3:-master hevc av1 h264}; R="$B/render"; mkdir -p "$O"
for i in $(seq -w 1 48); do echo "file '$R/b$i.mkv'"; done > "$R/list.txt"
D=$(python3 -c "print(3800/24)"); A="-i $B/music.wav"; I="-f concat -safe 0 -r 24 -i $R/list.txt"
T="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"; Z="scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int"
M=(-metadata title=人外 -metadata "comment=映像と音楽はすべて自作のプログラムで描画・合成。ピアノ音源: Salamander Grand Piano (Alexander Holm, CC-BY 3.0)" -movflags +faststart -t $D)
for w in $W; do case $w in
master) ffmpeg -y -v error $I $A -map 0:v -map 1:a -vf "noise=c0s=4:c0f=t:c1s=4:c1f=t:c2s=4:c2f=t,$Z,format=yuv420p" -c:v libx264 -preset slow -crf ${CRF:-17} -profile:v high -level 4.2 -maxrate 30M -bufsize 40M -aq-mode 3 -g 48 $T -c:a aac -b:a 320k "${M[@]}" "$O/jingai_1080p.mp4";;
hevc) for p in 1 2; do ffmpeg -y -v error $I $A -map 0:v $([ $p = 2 ] && echo -map 1:a -c:a aac -b:a 160k) -vf "$Z,format=yuv420p10le" -c:v libx265 -preset medium -b:v ${KB:-1440}k -x265-params "pass=$p:stats=$B/x265.log:aq-mode=3:log-level=error:keyint=120" -tag:v hvc1 $T "${M[@]}" $([ $p = 1 ] && echo "-f null /dev/null" || echo "$O/jingai_web_hevc.mp4"); done;;
av1) ffmpeg -y -v error $I $A -map 0:v -map 1:a -vf "$Z,format=yuv420p10le" -c:v libsvtav1 -preset 5 -b:v ${KB:-1440}k -g 120 -svtav1-params "tune=0:rc=1:film-grain=4" $T -c:a aac -b:a 160k "${M[@]}" "$O/jingai_web_av1.mp4";;
h264) ffmpeg -y -v error $I $A -map 0:v -map 1:a -vf "scale=1280:720:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd,noise=c0s=2:c0f=t,format=yuv420p" -c:v libx264 -preset slow -crf 22 -maxrate 1500k -bufsize 6000k -aq-mode 3 -g 96 $T -c:a aac -b:a 160k "${M[@]}" "$O/jingai_web_720p.mp4";;
esac; echo "$w できました"; done; ls -la "$O"
