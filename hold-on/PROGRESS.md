# 人類の誕生の短編映画「HOLD ON」(4K・英語)

ユーザーの依頼(2026-12-24): 「こういう感じで『人外』を圧倒的に超える作品を。今回は人類の誕生の歴史を超高画質、画像で。世界中の人を感動させて欲しい。英語ベースでいいよ」「万が一のことがあるから記録しながらやって。もし usage 切れたら 3:51 に再開して」

## 進め方の決まり
- あらすじは一番下(ネタバレ)。ユーザーへの報告では結末を明かさない(「観てのお楽しみ」と伝えてある)
- 質問で止めずに作りきる。usage を節約し、区切りごとにここを更新して commit・push(ブランチ `claude/serene-mccarthy-6nnlxh`)
- 史実は出典を確かめたものだけ使う。MakeHuman のデータは使わない。実在の人物に似せない
- 12/25 3:51 JST に再開の予約ずみ(ユーザーの希望)

## いまの状態(12/25 19:52 JST): 完成・納品ずみ
- **ページを作成ずみ**(本人だけに見える): https://claude.ai/artifact/PYPDHaztG4Q1ZiKoyzqdwa (slug `b68acbc1-0e10-46c6-9824-74aa92315dfd`)。103個のファイルは、手元のものと照合して全部一致。4K(AV1)と1080p、日本語字幕の切りかえ、途中への移動、最後までの再生をブラウザで確かめた
- 完成版(`$H/out/`): 4K は 3840×2160・HEVC 10ビット・6,048コマ・252秒・847MB、1080p は 514MB。コマの間隔はぴったり 1/24 秒、音のずれ 0、音量 −15.7 LUFS。4K と1080pは21か所でコマの番号が一致。描き直した所(80.5〜93.8、158〜187、232〜240秒)に急な飛びはなかった
- 送れるファイルは1つ400MiBまでなので、渡す用は `tools/deliver.py hd|uhd` で小さくしたもの(`$H/deliver/`)。1080p(281MiB)と4K(360MiB、HEVC 10ビット、約12Mbps)は、どちらもユーザーに渡しずみ。4K は原寸で原本と見くらべて、違いは粒がわずかになめらかになるくらい(8か所で PSNR 36.7〜47.8 dB)。原本(847MB)は渡していない(1つでは送れない。欲しいと言われたら、場面の切れ目で3つに分ける)
- 映像のもと(`$H`)は作業用の場所にあるだけで、リポジトリには入っていない。消えたあとに同じ映画をもう一度作るには、このフォルダのプログラムで静止画から計算し直す(静止画328枚と書き出しで、およそ半日)
- 最後の直し(18:47の版からの変更): (1) 81〜93秒(洞窟)は、手と首の肌を7万8千年前のケニアの人にふさわしい濃い色に(`tools/skin.py`。もとの画は `$H/old/rest_orig/`)。手が離れる動きは91.4秒からだんだんゆっくりに(`src/scenes.py` の `Rest`)。(2) 161.9〜180.7秒(抱く手)も濃い肌に(`src/skin_tone.py` の `deepskin`)。(3) 234秒の一瞬のちらつき(すき間が1コマで小さくなった)を `Seq` の `bk` で直した
- 一部だけ直すとき: 72コマごとのキーフレームで切れるので、`tools/patch.py`(一部だけ描き直す)→ `tools/regop.py`(もとの区間に差しこむ)→ `bash tools/final2.sh 1944-2232 3816-4392 5592-5664` のように変わった範囲を渡す(4Kはつなぎ直し、1080pとページ用は変わった所だけ `tools/splice.py` で差しかえ)→ ページをブラウザで確かめる → `publish_files` で送り直す
- **夕方に直したところ**(`src/keys.py`): (1) 砂丘の列で、地面に細い光のすじが出ていた(どちらの静止画でも隠れている地面を、日の当たった髪の色で引きのばしていた)→ `ground` で、まわりの同じ奥行きの地面の色でうめる。(2) 列の1つめと2つめの場面で、人の横の地平線が欠けたり段になったりしていた → `nk`(人と遠くの境の奥行き、5.5m)を決めて、`far_state` で画素を見分け、`skyline` で本当の地平線を求め、`rows` で同じ行の色をつなぐ。足もとの隠れた地面は `on_plane` で「平らな地面の上」だけを残して `ground` でうめる。`NOGR=1` をつけると、どちらも使わない前の絵になる(見くらべ用)
- **メモリの本当の上限は 13.35GiB(cgroup)**。`free` の 16GB は当てにならない。抱く手の静止画は 5.7GB、書き出しは 4.4〜5GB、試し描きは 2.6〜3.2GB。静止画と書き出しが両方動いている間は試し描きをしない(15時ごろ、これで数枚やり直しになった)。二つの手が写る静止画(173.5秒〜)は8GB近くまで増えて書き出しと並べられなかったので、`bl.py` の `use_persistent_data` を切った(ノイズ取りの前に場面のデータを捨てる → 6.0GiB)。`queue_.py` の `MEM`・`CM`・`CAP` は GiB で実測に合わせ、空きも cgroup の上限から計る。形の下ごしらえ(3GB)は別の仕事に分けた(`run_embrace.py mk`、`run_home.py mk lo|hi`、`$H/k/`)
- 静止画の順番(`$H/order.txt`): line5 → line1 → line2 → line4(手の場面・抱く手・最後の手は全部できた)
- 渡す用の4Kと1080pには、日本語字幕を入れる(はじめは消えていて、再生アプリで出せる)。文はページの `JA` から `tools/export.py srt` が作る
- `tools/pop.py 区間番号…`: となりのコマとの差が急に大きい所をさがす。これで、冒頭の手の2つのカットが重なる所(28.1秒)で背景の灯りがとんでいたのを見つけて直した(区間3を書き出し直し。前の版は `$H/old/seg3_before_bg.mkv`)
- 立ち上がる場面(区間22): 腰の細い横すじを消すため、156.7秒の静止画を1枚足し(13枚)、`roll=1` で書き出し直し。前の版は `$H/old/seg22_before156.7.mkv`。湖(区間28)の右ふちの小さな緑のしみは `src/lake.py` の `split` で直した(`line3w_*.npz` を消してから書き出し直す)
- **指先の輪郭のくずれを直した(15:00)**: 原因は、前後の静止画のどちらかで隠れている点の速さを「平均の速さ」にしていたこと。指が曲がるとき、指先だけ別の速さで動いて、輪が切れたり、すじが出たりしていた。`src/keys.py` の `roll=1`(`_fetch2` で同じ点が写っているかを動きでも確かめ、`spread` で、隠れた点の速さを、となりの見えている点にそろえる。`_rim2` は、なめらかな動きの変わり目を、面のさかい目と取りちがえない)。抱く手・最後の手・冒頭の手(hand_A)に使う。冒頭のにぎる瞬間(区間2)は、これで書き出し直し。方法を並べて見る道具は `$H/rt/ab.py`(roll なし/あり)
- ページ用の AV1 は、写真の場面(42〜57秒)だけ CRF 40・粒子14(本物の粒子で3倍の大きさになっていた)。ページの1080pは、完成版の `HoldOn_1080p.mp4` から作る
- 静止画の残りは列(`queue.log`)が描いている。できた枚数は `ls $H/kf | sed "s/_[0-9.]*npz//" | sort | uniq -c`、必要な枚数は `blender/queue_.py` の `ALL`
- この朝に作り直した場面(どれも前より大きく良くなった): 森の空撮(霧の山なみ、本物の木の模型 1万2千本、鳥の群れ)、木登り(写真の樹皮・こけ・つる)、草原で立ち上がる(顔と首の重み、背中の子、手、頭に残る毛)、湖の夕暮れ(雲間の光、毛皮で子をくるんで歩く人)、灰の原(立体の火山 `sc_volcano.py`、毛のある二人、足が地面の高低に合う)、抱く手(構図と形)
- `blender/people.py` の `bodyn`: 毛のある人(dress='fur')だけ、首とあごの重みを付け直し、胸の前をならした体。ほかの人(手の列など)は前と同じ形
- 湖の空は `tools/lake_sky.py` で作った8192×4096の画(写っていた現代の煙は消した)。`blender/sc_volcano.py 出力 2880 900 24` は火山の透過画 `$H/kf/volcano.npz`(ずみ)
- 色: 湖・足あと・灰は `src/plains.py` の `GR`、列は `src/scenes.py` の `LN`、草原は `Stand`、抱く手は `Embrace`(手のまわりだけ明るい光だまり)
- **草原(153〜162秒)は層に分けた**: 草は奥行きごとの9枚の透過画 `$H/kf/sav_*.npz`(`blender/sc_savanna.py`、列では `sav`、12枚)、人だけを `stand`(12枚)で描き、`src/plates.py` が風でゆらしながら重ねる。草を間のコマで作ると、カメラが進むぶん、ちぎれて見えたため
- 人の生えぎわ: `blender/people.py` の `ed`(ひたい・こめかみ・耳の上・うなじの線)と `blender/sc_line.py` の `strands(edge=)`(生えぎわは短く、まばら)。毛のある人(fur)は前のまま。列の人の服は、ゆったりした布・肩からたれる布・頭から背中へ落ちるかぶりものに作り直した
- `blender/detail.py`: 面のない点が細分のたびに飛んでいき、抱く手の描画がすべて失敗していたのを直した
- ページ作りは、小さい見本の映像で最後まで通して確かめた(`tools/export.py master,fhd,audio,small,hd,av1,join,page`、ブラウザで再生・場所の移動も動いた)
- 1枚あたりのCPU秒(実測): 木登り 約160、草原 約830、森の空撮 約2,030、洞窟 約1,100、手の列 約370〜530、毛皮 約1,400、手 約1,010、抱く手 約600〜1,400。書き出しは1コマ 約4.5(手・木登り)、写真 約2.5
- ページ用の AV1 は CRF 34・速さ10(全体で約115〜130MB、ページの上限 256MiB のうち)。`comp.txt` に `av` と書いておくと、列が静止画の合間に断片を圧縮する(`$H/av1/`)。root で動かすと最優先になって描画を止めてしまうので、`setpriv` で優先権を外してある(`tools/export.py`)
- `blender/feed.py`: 静止画がそろった区間を `comp.txt` に自動で入れる見張り(裏で動かしておく。`$H/hold.txt` に書いた番号は入れない。`python3 blender/feed.py list` で足りない静止画の一覧)
- **砂丘の列1(line4、198〜204秒)は 14:15 に構図から作り直した**: 前のカメラは速すぎて、2枚の静止画のどちらにも写らない隅が灰色に欠けていた。いまは稜線の上をゆっくり進みながら昇り、列が地平線まで続く(`blender/line.py` の `C4`、太陽の方位は `blender/sc_line.py` の `AZ`、空は kloppenheim_06)。静止画は5枚 `[197.9,199.45,201,202.55,204.1]`。人の頭のうしろから出てくる砂は、`src/keys.py` の `mir`(うしろの面の模様の折り返し)で埋める(前は、すじになっていた)
- **全36区間がそろったら `bash tools/final.sh`**(つなぐ・音・検品・1080p・小さい版・ページまで。記録は `$H/final.log`、検品は `$H/qa.log` と `$H/qa/`)。`tools/auto.sh` を裏で動かしてあり、そろいしだい自動で始まる
- 手の列(line1〜5): 服に織り目としわ(`sc_line.py` の `cloth`)。砂丘の2場面(line4, line5)は、近い列の髪を1本ずつ描き、人だけに朝日の縁取りの光(`only`)を当てる。色は `src/scenes.py` の `LN`
- **この昼に直したところ**: (1) `src/keys.py` の光合わせ `_ratio` が、引きのばされた面まで「両方の静止画に写っている」と数えて、指の形の影が出ていた → 高さのちがう画素を外した。(2) 動きのちがう面のさかい目(`rim`)の色のまざった縁を使わないようにして、速く動く手のまわりの細い線を消した(背景のある画だけ)。(3) 灰の足あとが、くぼみではなく盛り上がっていた(`blender/plain.py`、大きな起伏まで平らにしていた)。地平線の低いもやと、火山のうしろの光も足した(`src/plains.py` の `Ash`)
- **そのあと直したところ**(`src/keys.py`): (4) 手前の面が動いて出てくる背景は、輪郭から少し離れた背景の色でうめる。(5) `soft` と `dof`(洞窟。`soft=3` だけは毛をにぎる手にも。指の輪郭の細かいぎざぎざが消える): ピントの外れた輪郭は、奥行きのばらつきをならし(`settle`)、にじみごと手前の面と動かし、輪郭を静止画と同じくらいぼかす(`feather`)。(6) 静止画の端で切れるところは、もう1枚へ48画素かけて移る(毛の場面の左端の縦すじが消えた)。(7) 動く手のすぐ後ろの帯(手の色がにじんでいる)は、同じ静止画の少し外側の色で塗り直し、手が10〜30画素離れたら、もう1枚を使う(`rim`・`rims`、背景のある画だけ)。抱く手の光合わせは細かい幅 `rl=.7`(手のすぐそばの影まで合わせる)。(8) 縁の画素の手前・うしろは、動きがどちらに近いかで決める(`_side`、速い指先のとげが消えた)。(9) `hair`(手の列だけ): 地面を背にした、ほつれた髪は、奥行きの記録に残ったまばらな点から見つけて、体といっしょに動かす(`_hair`)。霧は、うしろの地面の奥行きのまま計算する(`zb`) (10) 手の列2(`line2`)の地平線のギザギザ: 尾根のはしを1枚の「壁」として動かす(`_crest`、引数 `far=7.`)。(11) 黒い人影に空が透けないように、体の内側と空では必ず体を選ぶ。画の外と小さな裂け目は、ほとんど信じない(`_share`)。(12) 洞窟の、手が離れていくところ(90.6秒から)は `soft=0`(`Rest` の `S2`)。(13) 止まっている手が動き出す前に逆へ振れるのを、速さの上限で防ぐ(`calm`、引数 `lim`。洞窟の後半・抱く手・最後の手)
- 空いたCPUで、灰の原を歩く二人(`wash`)を列とは別に描いている: `cd blender && nice -n 15 python3 run.py wash`(96枚で終わり)
- 抱く手(embrace)は35枚。ふつうの31枚は 2880×1620(メモリ6GB)、大写しの4枚(175.6, 176.5, 178.5, 181)だけ4K(11GB)で、列では `embraceH` という別の名前。最後の手も同じく、指が動く7枚(2880幅)が `home`、4Kの8枚が `homeH`。最後の手(home)は15枚(指が動くところに 229.05, 229.42 を足した)
- 歩く影 `$H/kf/wash_shadow.npz` はずみ(歩く人の形から計算するので、wash の画を待たなくてよい)
- 砂丘の列(line4, line5)は、布と髪の本当の動きも静止画に入れてある(`blender/line.py`)
- 書き出しは x265 10ビット、crf 21、上限 60Mbps(`src/core.py` の `writer`)
- 本物の写真は 1940, 1923, 1906, 約1867, 約1862, 約1855, 約1855年の7枚(`src/photos.py`)。人には手を加えない
- 全場面の組み立ては `src/shots.py`(時間割 `SC`)、`src/scenes.py`、`src/forest.py`、`src/plains.py`、`src/fire.py`、`src/earth.py`
- 音楽と効果音ずみ(`music/`)。史実はすべて確認ずみ。見るためのページ `page/index.html` と表紙 `page/poster.jpg`、書き出しの道具 `tools/export.py` `tools/pieces.py` もできている。検品の道具は `tools/check.py`
- 手の場面のいちばん大事な瞬間(19.9〜20.8秒)には静止画を3枚足してある(20.05、20.35、20.65秒。`run_hand.py extra`、区間2に入っている)

## 描画と書き出しの列(止まっていたら、これを裏で動かす。できた分は飛ばす。1回2時間まで)
```
cd $H && nice -n 12 python3 /home/user/-/hold-on/blender/queue_.py
```
- 空きメモリを見ながら、静止画(`$H/order.txt` の順、`場面:3` は3枚まで)と、4Kの書き出し(`$H/comp.txt` に区間の番号。番号は `src/shots.py` の `SEG`)を並べて回す
- 列の親だけを止めても、描いている仕事は続く。もう一度動かすと `$H/running.txt` を見て引きつぐ
- `$H/pause` を作ると新しい仕事を始めない。`$H/yield` を作ると、いまの1枚のあとで順番を読み直す。記録は `$H/queue.log`、くわしくは `$H/log/`
- 静止画がそろった区間の番号を `comp.txt` に足していく。全部できたら `$H/seg/*.mkv` をつないで音をのせる
- **書き出しは、静止画がそろっているかを確かめない(足りないと、まちがった絵のまま進む)**。場面のつなぎ目は前後の場面の静止画も使うので、次がそろってから足す: 8=mud 全部+wmud / 9=print 全部+rest 80.8 / 10,11=rest / 12,13=fire / 14,15=ash+wash+`shadow.py` / 17,18=canopy / 20,21=fur / 22=stand+sav+fur 150・153.4+embrace 161.9・162.6 / 23〜25=embrace / 26=line1+embrace 178.5・181 / 27〜31=line2〜5 / 32〜34=home
- 手の列3の水面は `src/lake.py` が毎コマ計算する(さざ波、空と太陽の映り。静止画からは人と、映った影だけを `line3w_*.npz` に取り出して使う)
- **4Kの手・抱く手の大写し・最後の手(hand / embraceH / home)は12GB使う。その間はほかの試しを一切しない**。4Kの line4・line5 も7GB使うので、横で4Kの Blender を動かさない(メモリ不足で3回落とした。最大になるのは最後のノイズ取りのとき)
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
