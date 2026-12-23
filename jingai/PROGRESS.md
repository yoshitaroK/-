# 人外(じんがい)— 短編映像 制作メモ

依頼: 「人間を超えた人外の映像を作って」「クロード君の力を最大限に発揮して 人を感動させて」

- 約2分33秒 / 1920×1080 / 24fps / 音楽つき。映像も音楽もゼロから自作のプログラムで描く(素材動画・生成AI動画は使わない)
- 作業ブランチ: `claude/serene-mccarthy-6nnlxh`
- ネタバレ防止のため、あらすじはこのファイルの一番下にまとめる

## 作り方(再開手順)
1. 道具: `apt install ispc musescore-general-soundfont ffmpeg`、`pip install numpy scipy numba soundfile pillow fonttools brotli`
2. 素材(すべて再配布可のもの): npm `@webxr-input-profiles/assets`(手の骨格)、`@audio-samples/piano-velocity*`(ピアノ)、`@fontsource/shippori-mincho`(文字)、GitHub `sgossner/VSCO-2-CE`(オーケストラ)
3. `python3 tools/hand_asset.py <right.glb> build/hand.bin`
4. `make B=build build/<名前>` でビルド(レンダラーは CPU 用の C++ / ISPC)

## 進み具合
- [x] 光の粒のレンダラー(被写界深度・残像・光芒・フィルム調の仕上げ)
- [x] 「それ」の造形(顔・手・千の腕・冠・衣)
- [x] 人物(年齢・姿勢・髪・服を連続的に変えられる)
- [x] 島・草・育つ木・四季・水鏡・空
- [ ] 音楽と効果音
- [ ] 全ショットの演出
- [ ] 本番レンダリングと検品
