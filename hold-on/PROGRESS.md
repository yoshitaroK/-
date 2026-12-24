# 人類の誕生の短編映画「HOLD ON」(4K・英語)

ユーザーの依頼(2026-12-24): 「こういう感じで『人外』を圧倒的に超える作品を。今回は人類の誕生の歴史を超高画質、画像で。世界中の人を感動させて欲しい。英語ベースでいいよ」「万が一のことがあるから記録しながらやって。もし usage 切れたら 3:51 に再開して」

## 進め方の決まり
- あらすじは一番下(ネタバレ)。ユーザーへの報告では結末を明かさない(「観てのお楽しみ」と伝えてある)
- 質問で止めずに作りきる。usage を節約し、区切りごとにここを更新して commit・push(ブランチ `claude/serene-mccarthy-6nnlxh`)
- 史実は出典を確かめたものだけ使う。MakeHuman のデータは使わない。実在の人物に似せない
- 12/25 3:51 JST に再開の予約ずみ(ユーザーの希望)

## いまの状態(12/25 6:35 JST)
- ユーザーは「20時間かけよう」と了承ずみ。目標は 12/25 19:40 JST(10:40 UTC)までに全編を完成・検品・納品。区間の書き出しは 18:10 JST(09:10 UTC)までに全部終える
- 書き出しずみ(`$H/seg`): 0〜33秒と42〜57秒(区間 0〜3, 5, 6)、57〜65秒(7)。区間 4 は手 B 39.4 秒の静止画のあと
- 静止画のできた場面: 手(B 39.4 以外)、粘土板、手の列5(2枚)、手の列1(2枚)、洞窟(2枚)、毛皮(2枚)。どれも4Kで見て合格
- 洞窟の場面(rest)は、手の形・葉の寝床・枕・光を直して合格。静止画は5枚に減らした(動きが小さいので見た目は同じ)。最後の場面(home)と抱く場面(embrace)も1枚ずつ減らした
- `src/keys.py`: 輪郭の内側に1画素の細い線が出る不具合を直した(なじませる処理を、すけた縁を重ねたあとに移した)。毛並みのような細かいものは `sheet=7` で1枚の布として動かす(毛皮の場面だけ)
- `src/shots.py` の `dim`: 写真と明るい空の上の文字は、うしろをやわらかく暗くして読みやすくした
- 列の1の色を深くした(`src/scenes.py` の `LN`)。列の2〜4は、本物の静止画を見てから決める
- 速く動く場面の静止画(2880×1620)と、手・洞窟・粘土板以外の場面は、ノイズ取りの前処理を `FAST` にした(`run.py` と `run_embrace.py` の `PREF`)。4Kで見くらべて差はほとんど見えない
- 書き出しは x265 10ビット、crf 21、上限 60Mbps(`src/core.py` の `writer`)。ページ用の AV1 は CRF 32 で全体150MBの見込み(`tools/export.py av1`、CRF 33〜34 で約120MB)。描画と同時にやるとメモリが足りなくなるので、描画が終わってから
- 1枚あたりのCPU秒(列の記録 `queue.log`): 洞窟 約1,050、手の列 約400〜450、毛皮 約1,400、写真の書き出し 約2〜3秒/コマ
- 本物の写真は 1940, 1923, 1906, 約1867, 約1862, 約1855, 約1855年の7枚(`src/photos.py`)。人には手を加えない
- 全場面の組み立ては `src/shots.py`(時間割 `SC`)、`src/scenes.py`、`src/forest.py`、`src/plains.py`、`src/fire.py`、`src/earth.py`
- 音楽と効果音ずみ(`music/`)。史実はすべて確認ずみ。見るためのページ `page/index.html` と表紙 `page/poster.jpg`、書き出しの道具 `tools/export.py` `tools/pieces.py` もできている。検品の道具は `tools/check.py`
- **最後に時間が余ったら(40分以上)**: 手の場面のいちばん大事な瞬間(19.9〜20.8秒)に静止画を3枚足す。準備ずみ: `cd blender && python3 run_hand.py extra`(となりの動きの情報も自動で直す)のあと、区間2を書き出し直す

## 描画と書き出しの列(止まっていたら、これを裏で動かす。できた分は飛ばす。1回2時間まで)
```
cd $H && nice -n 12 python3 /home/user/-/hold-on/blender/queue_.py
```
- 空きメモリを見ながら、静止画(`$H/order.txt` の順、`場面:3` は3枚まで)と、4Kの書き出し(`$H/comp.txt` に区間の番号。番号は `src/shots.py` の `SEG`)を並べて回す
- 列の親だけを止めても、描いている仕事は続く。もう一度動かすと `$H/running.txt` を見て引きつぐ
- `$H/pause` を作ると新しい仕事を始めない。`$H/yield` を作ると、いまの1枚のあとで順番を読み直す。記録は `$H/queue.log`、くわしくは `$H/log/`
- 静止画がそろった区間の番号を `comp.txt` に足していく。全部できたら `$H/seg/*.mkv` をつないで音をのせる
- 歩く影 `$H/kf/wash_shadow.npz` は、wash の96枚がそろってから `python3 blender/shadow.py $H/kf/wash_shadow.npz`(1回だけ)。ash の書き出しより先に
- **手・抱く場面・最後の手(hand / embrace / home)の4K描画は12GB使う。その間はほかの試しを一切しない**(メモリ不足で2回落とした。最大になるのは最後のノイズ取りのとき)
- 1枚が2回続けて失敗した区間は飛ばされる。もう一度やらせるには、番号の頭に0をつけて `comp.txt` に書く(5 → 05)
- 時間が足りなくなったら: `blender/bl.py` の `denoising_prefilter` を `FAST` に変えると、4K1枚あたりCPU 113秒へる(144枚で約1時間)。細かい質感は少し落ちるので、足りるうちは `ACCURATE` のまま

## 次にやること
1. 本物の4K静止画ができた場面から、動きを確かめる: `python3 src/shots.py 出力.jpg 秒 秒 ...`(小さい試し描きは `KF=$H/kt/` を前につける)。拡大は `$H/zoomat.py 出力.jpg 倍率 列 秒,x,y,w,h ...`
2. 合格した場面の区間の番号を `comp.txt` に足す
3. 全区間ができたら `python3 tools/export.py master,fhd,audio,small,hd,av1,join,page`。`page/` に文字の入っていない `poster.jpg` が要る
4. 検品: `python3 tools/check.py $H/qa`(コマ数、黒いコマ、止まったコマ、急な変化、3秒ごとの一覧)、音とのずれ → 4Kファイルとページで納品

## 作業フォルダの作り直し方($H が消えたとき)
1. `python3.13 -m venv $H/bl && $H/bl/bin/pip install bpy==5.3.1 --extra-index-url https://download.blender.org/pypi/ numpy scipy pillow`
2. 人体モデル: download.blender.org の Human Base Meshes v1.4.1(CC0)を `$H/hbm.blend` に。全身の頂点を書き出し、`blender/arm_extract.py` で腕を切り出す(`arm_female.npz` `arm_male.npz`)
3. 音: `export JB=$H/mus; cd music; python3 score.py & python3 sfx.py & wait; python3 mix.py` → `$H/mus/music.wav`
4. 文字: `$H/fonts/` に EB Garamond 400 と Cormorant Garamond 500(OFL、npm の @fontsource から)

## 素材と権利
- Human Base Meshes(Blender Studio)CC0 / Poly Haven(HDRI・質感・草木)CC0 / NASA の地球と星空(パブリックドメイン)
- 写真: 米国議会図書館(Dorothea Lange 1940年ごろ / Keystone View Co. 1923年 / ノームの母子 1906年ごろ、いずれも No known restrictions)、クリーブランド美術館 CC0(2003.293, 2002.31, 2001.5 Frénet, 1999.23)
- 楔形文字の字形: Noto Sans Cuneiform(OFL)/ 天の川: Poly Haven「rogland_clear_night」CC0 / 地球の画像: NASA Blue Marble ほか(npm three-globe に入っているもの)
- Salamander Grand Piano(CC-BY 3.0、要表示)/ VSCO 2 CE・VCSL CC0 / MuseScore General MIT / EB Garamond・Cormorant OFL

## 仕組み
- 絵: Blender 5.3 の Cycles(`pip install bpy==5.3.1`、Python 3.13)で、本物の光の計算をした高精細の画像を描く。光源ごと・奥行きごとに分けて書き出す
- 動き: 自作の合成プログラム(`src/core.py`)が、静止画のあいだを画素ごとの動きの向きで補間して 4K・24コマで動かす(カメラ、火のゆらぎ、灰・火の粉・ちり、文字、フィルムの粒)
- 音: 前作 `jingai/music` のしくみを使って作曲・合成
- 作業フォルダ(gitには入れない): `/tmp/claude-0/s/475846330181/scratchpad/h`(以下 `$H`)。Blender の Python は `$H/bl/bin/python`

## 史実の確認
| 使う事実 | 出どころ |
|---|---|
| 新生児は手のひらに触れると握る。毛皮につかまっていたころの名残と考えられている(仮説) | PMC3384944「The Grasp Reflex and Moro Reflex in Infants」 |
| 母親の平均の出産年齢 23.2年(過去25万年)、チンパンジーの世代 24.6年 → 1世代を約25年で数える | Wang ほか 2023 Science Advances / Langergraber ほか 2012 PNAS |
| 人とチンパンジーの系統が分かれたのは約700万年前ごろ(幅のある推定) → 約28万世代 | 同上、化石は 600〜700万年前 |
| 7万8千年前、ケニアの洞窟。2歳半〜3歳の子が横向きに寝かされ、頭の下に朽ちた枕のようなもの | Panga ya Saidi、Nature 2021 |
| 1万年以上前、米ホワイトサンズ。小柄な大人か若者が幼児を抱いて泥の上を約1.5km。ときどき下ろした跡 | Bennett ほか 2020 QSR |
| 366万年前、タンザニアのラエトリ。いちばん小さい人(G1)と大きい人(G2)が、火山灰の上を並んで、歩調をそろえて歩いた | Masao ほか 2016 eLife(G地点の記述)、歩調は Cambridge 掲載の研究 |
| 火の確かな証拠は約100万年前まで(もっと古いという説もある) | Berna ほか 2012 PNAS(Wonderwerk 洞窟) |
| いちばん古い人の名前は約5,000年前の粘土板(ウルクの「クシム」)。役職名という説もある | Uruk 期の粘土板、Guinness World Records |
| 残っている最古の写真は 1826〜27年 | ニエプス「ル・グラの窓からの眺め」、Harry Ransom Center |

---

## あらすじと文字(ネタバレ。観る前に読まないこと)

問い: 生まれたばかりの手は、何につかまろうとしているのか。
手をつないだまま時代をさかのぼる。時間は「年」ではなく「母親の人数」で数える。写真が消え、名前が消え、火が消え、約28万人前の森で答えが出る。母親は両手で枝をつかむので、子のほうが毛皮につかまっていた。
やがて人は立ち上がり、毛を失い、子の手は何もつかめなくなった。だから母親のほうが抱いた。それが人の始まり、という読み。
最後は、抱かれてきた全員の列が夜明けの大地を渡って、今の新生児の手に着く。

1. You were born with your hands closed.
2. Touch a newborn's palm, and it holds on.
3. No one teaches it.
4. So who is it holding on to?
5. Your mother. / Her mother. / Hers.
6. 8 mothers ago, the photographs stop.
7. 200 mothers ago, the names stop.
8. 400 mothers ago, someone carried a child across a mile of mud. Their footprints are still there.
9. 3,000 mothers ago, a child was laid to rest with a pillow under its head.
10. 40,000 mothers ago, the fires go out.
11. 146,000 mothers ago, two walked side by side through falling ash.
12. 280,000 mothers ago.
13. She needed both hands to climb. So her child did the holding.
14. This is what your hand remembers.
15. Then we came down. We stood up. We lost our fur.
16. And a child reached for its mother, and there was nothing to hold.
17. (静けさ) So she held the child.
18. That was the beginning of us.
19. Not always by the one who bore them. But always, by someone.
20. 280,000 times, someone held on. No one let go.
21. Hold on.
22. for whoever held you
