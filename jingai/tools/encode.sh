#!/bin/bash
# 小節ごとの可逆ファイルと音を合わせて書き出す。使い方: bash tools/encode.sh ビルドフォルダ 出力先 [master hevc av1 small]
# master: 渡す用の1本(H.264)。hevc / av1: ページ用の高画質版(10bit、10秒ずつに分割)。small: ページの予備(720p、32MiB 以内)
set -e; cd "$(dirname "$0")/.."; B=$(realpath "$1"); O=$(realpath -m "$2"); W=${3:-master hevc av1 small}; R="$B/render"; P="$O/page"; mkdir -p "$P" "$B/seg"
[ -n "$LIST" ] || { LIST="$R/list.txt"; for i in $(seq -w 1 48); do echo "file '$R/b$i.mkv'"; done > "$LIST"; }
D=${DUR:-$(python3 -c "print(3800/24)")}; A="-i $B/music.wav"; I="-f concat -safe 0 -r 24 -i $LIST"
T="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"; Z="scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int"
M=(-metadata title=人外 -metadata "comment=映像と音楽はすべて自作のプログラムで描画・合成。ピアノ音源: Salamander Grand Piano (Alexander Holm, CC-BY 3.0)" -t $D); F="-movflags +frag_keyframe+empty_moov+default_base_moof+negative_cts_offsets"; ff="ffmpeg -y -v error"
for w in $W; do t0=$SECONDS; case $w in
master) $ff $I $A -map 0:v -map 1:a -vf "noise=c0s=${NS:-2}:c0f=t,$Z,format=yuv420p" -c:v libx264 -preset slow -crf ${CRF:-20} -profile:v high -level 4.1 -maxrate 24M -bufsize 36M -aq-mode 3 -g 48 $T -c:a aac -b:a 320k "${M[@]}" -movflags +faststart "$O/jingai_1080p.mp4";;
hevc) X="keyint=80:min-keyint=80:scenecut=0:open-gop=0:aq-mode=3:no-sao=1:log-level=error:stats=$B/seg/x265.log"; V="-c:v libx265 -preset medium -b:v ${KH:-5600}k -maxrate 12M -bufsize 18M"
  $ff $I -map 0:v -vf "$Z,format=yuv420p10le" $V -x265-params "pass=1:$X" $T -t $D -f null /dev/null
  $ff $I $A -map 0:v -map 1:a -vf "$Z,format=yuv420p10le" $V -x265-params "pass=2:$X" -tag:v hvc1 $T -c:a aac -b:a 256k "${M[@]}" $F "$B/seg/hevc.mp4"; python3 tools/pieces.py "$B/seg/hevc.mp4" "$P/hevc";;
av1) $ff $I $A -map 0:v -map 1:a -vf "$Z,format=yuv420p10le" -c:v libsvtav1 -preset ${PA:-5} -b:v ${KA:-5600}k -g 80 -svtav1-params "tune=0:rc=1:irefresh-type=2:scd=0" $T -c:a libopus -b:a 192k "${M[@]}" $F "$B/seg/av1.mp4" 2>&1 | grep -v -i svt || true; python3 tools/pieces.py "$B/seg/av1.mp4" "$P/av1";;
small) for p in 1 2; do $ff $I $A -map 0:v $([ $p = 2 ] && echo "-map 1:a -c:a aac -b:a 128k") -vf "noise=c0s=1:c0f=t,scale=1280:720:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd,format=yuv420p" -c:v libx264 -preset slow -b:v 1450k -maxrate 4M -bufsize 8M -pass $p -passlogfile "$B/seg/x264" -aq-mode 3 -g 120 $T "${M[@]}" -movflags +faststart $([ $p = 1 ] && echo "-f null /dev/null" || echo "$P/small.mp4"); done;;
esac; echo "$w できました $((SECONDS-t0))秒"; done; du -sh "$O"/*.mp4 "$P"/* | cat
