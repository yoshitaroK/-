# 人類の誕生の短編映画「HOLD ON」(4K・英語)

ユーザーの依頼(2026-12-24): 「こういう感じで『人外』を圧倒的に超える作品を。今回は人類の誕生の歴史を超高画質、画像で。世界中の人を感動させて欲しい。英語ベースでいいよ」「万が一のことがあるから記録しながらやって。もし usage 切れたら 3:51 に再開して」

## 進め方の決まり
- あらすじは一番下(ネタバレ)。ユーザーへの報告では結末を明かさない(「観てのお楽しみ」と伝えてある)
- 質問で止めずに作りきる。usage を節約し、区切りごとにここを更新して commit・push(ブランチ `claude/serene-mccarthy-6nnlxh`)
- 史実は出典を確かめたものだけ使う。MakeHuman のデータは使わない。実在の人物に似せない
- 12/25 3:51 JST に再開の予約ずみ(ユーザーの希望)

## いまの状態(12/25 0:20)
- ユーザーは「20時間かけよう」と了承ずみ。朝までに急がず、最高画質で全編を仕上げる
- 音楽 v1 と効果音ができている(`music/`)。仕上げプログラム `src/core.py` も動く(4K 1コマ約1.7秒)
- 手: Blender Studio の人体モデルから左手を取り出し、関節・新生児への変形・指をにぎる計算・肌と産毛まで動いた(`blender/hand.py, grip.py, skin.py`)。爪とシワを直している最中
- 使うサイトの許可はすべてもらった(Poly Haven, Blender, NASA, Wikimedia Commons, The Met, Cleveland Museum, 米議会図書館 など)。追加の申請はしない約束

## 次にやること
1. 手の仕上げ(爪・シワ)→ `closed` `grip` `home` の静止画を本番画質で描く(裏で長く回す)
2. 森と毛皮 → 3. 風景(白い湖・洞窟・火・灰・草原・列・地球)→ 4. 写真(1825〜2000年の本物の写真、パブリックドメイン)と粘土板 → 5. `src/shots.py` で全編をつなぐ → 6. 本番・検品・納品(4Kファイル+ページ)

## 作業フォルダの作り直し方($H が消えたとき)
1. `python3.13 -m venv $H/bl && $H/bl/bin/pip install bpy==5.3.1 --extra-index-url https://download.blender.org/pypi/ numpy scipy pillow`
2. 人体モデル: download.blender.org の Human Base Meshes v1.4.1(CC0)を `$H/hbm.blend` に。全身の頂点を書き出し、`blender/arm_extract.py` で腕を切り出す(`arm_female.npz` `arm_male.npz`)
3. 音: `export JB=$H/mus; cd music; python3 score.py & python3 sfx.py & wait; python3 mix.py` → `$H/mus/music.wav`
4. 文字: `$H/fonts/` に EB Garamond 400 と Cormorant Garamond 500(OFL、npm の @fontsource から)

## 素材と権利
- Human Base Meshes(Blender Studio)CC0 / Poly Haven(HDRI・質感・草木)CC0 / NASA の地球と星空(パブリックドメイン)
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
