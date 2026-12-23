#!/bin/bash
# 小節ごとの可逆ファイルと音を合わせて書き出す。使い方: bash tools/encode.sh ビルドフォルダ 出力先 ["master web"]
# master: 渡す用の1本(H.264)。web: ページ用の3種類(下の説明)
set -e; cd "$(dirname "$0")/.."; B=$(realpath "$1"); O=$(realpath -m "$2"); W=${3:-master web}; R="$B/render"; P="$O/page"; mkdir -p "$P" "$B/seg"
[ -n "$LIST" ] || { LIST="$R/list.txt"; for i in $(seq -w 1 48); do echo "file '$R/b$i.mkv'"; done > "$LIST"; }
D=${DUR:-$(python3 -c "print(3800/24)")}; A="-i $B/music.wav"; I="-f concat -safe 0 -r 24 -i $LIST"
T="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv"; Z="scale=out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int"
M=(-metadata title=人外 -metadata "comment=映像と音楽はすべて自作のプログラムで描画・合成。ピアノ音源: Salamander Grand Piano (Alexander Holm, CC-BY 3.0)" -t $D); ff="ffmpeg -y -v error"
for w in $W; do t0=$SECONDS; case $w in
master) $ff $I $A -map 0:v -map 1:a -vf "noise=c0s=${NS:-2}:c0f=t,$Z,format=yuv420p" -c:v libx264 -preset slow -crf ${CRF:-20} -profile:v high -level 4.1 -maxrate 24M -bufsize 36M -aq-mode 3 -g 48 $T -c:a aac -b:a 320k "${M[@]}" -movflags +faststart "$O/jingai_1080p.mp4";;
web) # 1つのページに載せられるのは合計 256MiB まで。hd(1080p)、sd(回線が遅いとき用の720p)、small(分割再生できない環境用の1本)を2回通しで配分よく作る
  K=$(python3 tools/pieces.py cuts); fr="-movflags +frag_keyframe+empty_moov+default_base_moof+negative_cts_offsets"; C="out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int"; x="-profile:v high -aq-mode 3 -g 999 -force_key_frames $K $T -t $D"
  for p in ${PASS:-1 2}; do if [ $p = 2 ]; then for q in sd-1:sd-2 sm-2:sm-4; do for e in log log.mbtree; do cp "$B/seg/p_${q%:*}.$e" "$B/seg/p_${q#*:}.$e"; done; done; fi # 2回目は音が加わり、ffmpeg が付ける番号が変わる
  o() { [ $p = 1 ] && echo "-f null /dev/null" || echo "-map 1:a -c:a $2 $3 $1"; }
  $ff $I -i "$O/jingai_1080p.mp4" -filter_complex "[0:v]split=3[a][b][c];[a]noise=c0s=1:c0f=t,scale=$C,format=yuv420p[h];[b]noise=c0s=1:c0f=t,scale=1280:720:$C,format=yuv420p[l];[c]noise=c0s=1:c0f=t,scale=960:540:$C,format=yuv420p[m]" \
    -map "[h]" -c:v libx264 -preset slow -level 4.1 -b:v ${KHD:-9800}k -maxrate 24M -bufsize 36M -qcomp 0.65 -pass $p -passlogfile "$B/seg/p_hd" $x $(o "$B/seg/hd.mp4" copy "$fr") \
    -map "[l]" -c:v libx264 -preset medium -b:v ${KSD:-1950}k -maxrate 3400k -bufsize 5M -pass $p -passlogfile "$B/seg/p_sd" $x $(o "$B/seg/sd.mp4" copy "$fr") \
    -map "[m]" -c:v libx264 -preset medium -b:v 880k -maxrate 2M -bufsize 4M -pass $p -passlogfile "$B/seg/p_sm" $x $(o "$P/small.mp4" aac "-b:a 112k -movflags +faststart"); done
  python3 tools/pieces.py "$B/seg/hd.mp4" "$B/seg/sd.mp4" "$P";;
esac; echo "$w できました $((SECONDS-t0))秒"; done; du -sh "$O"/*.mp4 "$P"/* | cat
