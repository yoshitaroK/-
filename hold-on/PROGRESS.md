# 人類の誕生の短編映画「HOLD ON」(4K・英語)

ユーザーの依頼(2026-12-24): 「こういう感じで『人外』を圧倒的に超える作品を。今回は人類の誕生の歴史を超高画質、画像で。世界中の人を感動させて欲しい。英語ベースでいいよ」「万が一のことがあるから記録しながらやって。もし usage 切れたら 3:51 に再開して」

## 進め方の決まり
- あらすじは一番下(ネタバレ)。ユーザーへの報告では結末を明かさない(「観てのお楽しみ」と伝えてある)
- 質問で止めずに作りきる。usage を節約し、区切りごとにここを更新して commit・push(ブランチ `claude/serene-mccarthy-6nnlxh`)
- 史実は出典を確かめたものだけ使う。MakeHuman のデータは使わない。実在の人物に似せない
- 12/25 3:51 JST に再開の予約ずみ(ユーザーの希望)

## いまの状態(12/25 3:20 JST)
- ユーザーは「20時間かけよう」と了承ずみ。目標は 12/25 19:40 JST(10:40 UTC)までに全編を完成・検品・納品
- 手(閉じた手〜にぎる)の4K静止画は 24.6秒の分までできた。続き(28秒〜)は裏の列で描いている。間のコマづくり・写真・文字まで通しで確かめ、見た目は合格
- 本物の写真は 1940, 1923, 1906, 約1867, 約1862, 約1855, 約1855年の7枚(`src/photos.py`)。人には手を加えない
- 全場面の組み立ては `src/shots.py`(時間割 `SC`)、`src/scenes.py`、`src/forest.py`、`src/plains.py`、`src/fire.py`、`src/earth.py` に書いた。実物の静止画で確かめながら調整中
- 試し描きで合格: 5つの列、歩く人、泥と灰の地面、森の尾根、毛皮、登る母、立ち上がる姿、洞窟、粘土板、たき火(炎は `src/flame.py` で作り直した)。最後の手(`blender/home.py`)は形ができ、カメラを直しているところ
- 音楽 v1 と効果音ずみ(`music/`)。史実でまだ確かめていないもの: 最初の写真(1826〜27年)、いちばん古い名前(クシム、約5000年前)、火(約100万年前、Wonderwerk)、ラエトリ(366万年前)

## 描画の列(止まっていたら、これを裏で動かす。できた分は飛ばす。1回2時間まで)
```
cd $H && nice -n 12 python3 /home/user/-/hold-on/blender/queue_.py
```
- 順番は `$H/order.txt`(空白区切り)。全部入りの例: `hand names rest embrace line5 line1 line2 line3 line4 fur canopy mud ash print wmud wash fire climb stand home`
- `$H/pause` を作ると止まって待つ。`$H/yield` を作ると、いまの1枚のあとで順番を読み直す。記録は `$H/queue.log`
- 歩く影 `$H/kf/wash_shadow.npz` は `python3 blender/shadow.py $H/kf/wash_shadow.npz`(1回だけ)
- 同時に重い試し描きをするとメモリ不足で落ちる

## 次にやること
1. 小さな試し描き(`$H/pv2.sh` → `$H/kt/`)で全場面の組み立てを確かめる: `KF=$H/kt/ python3 src/shots.py 出力.jpg 秒 秒 ...`
2. 合格した場面を `order.txt` に足す
3. 本番の書き出し(12/25 15:00 JST = 06:00 UTC ごろまでに始める。できた場面からでよい): `python3 src/shots.py render [始めの区間 終わりの区間]` → `$H/seg/*.mkv` → つないで音をのせる。区間の区切りは `src/shots.py` の `CUT`
4. 検品 → 4Kファイルとページで納品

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
