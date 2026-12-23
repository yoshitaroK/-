#!/bin/bash
# まっさらな環境で、描画と音楽に必要なものをすべて用意する。使い方: bash tools/setup.sh [ビルドフォルダ(既定 build)]
# できるもの: build/film_final(描画プログラム)、build/music.wav(完成した音)
set -e; cd "$(dirname "$0")/.."; B=$(realpath -m "${1:-build}"); mkdir -p "$B" "$B/npm"
command -v ispc >/dev/null && command -v fluidsynth >/dev/null && command -v ffmpeg >/dev/null || { apt-get update -qq; apt-get install -y -qq ispc fluidsynth musescore-general-soundfont ffmpeg libsndfile1; }
python3 -c "import numpy,scipy,numba,soundfile,PIL,fontTools,brotli,mido" 2>/dev/null || pip install -q numpy scipy numba soundfile pillow fonttools brotli mido
N="$B/npm/node_modules"; [ -d "$N/@webxr-input-profiles" ] || (cd "$B/npm" && npm init -y >/dev/null && npm i --silent @webxr-input-profiles/assets @fontsource/shippori-mincho @audio-samples/piano-release @audio-samples/piano-velocity{2,4,6,8,10,12,14})
export JB="$B" PIANO="$N/@audio-samples" VSCO="${VSCO:-$B/vsco-2-ce}"
[ -d "$VSCO" ] || git clone --depth 1 https://github.com/sgossner/vsco-2-ce "$VSCO" # Claude のクラウド環境では先に add_repo sgossner/vsco-2-ce が要る
[ -f "$B/hand.bin" ] || python3 tools/hand_asset.py "$N/@webxr-input-profiles/assets/dist/profiles/generic-hand/right.glb" "$B/hand.bin"
[ -f "$B/gai.raw" ] || python3 tools/text_asset.py "$N/@fontsource/shippori-mincho/files" "$B"
make -s B="$B" "$B/film"; cp "$B/film" "$B/film_final"
[ -f "$B/music.wav" ] || { python3 music/choir_src.py "$B/choir_aah" 52; python3 music/choir_src.py "$B/choir_ooh" 53; python3 music/score.py; python3 music/sfx.py; python3 music/mix.py; }
echo "用意できました: $B"
