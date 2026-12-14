# くくダンジョンRPG

小学2年・算数（九九）の学習RPG。段ごとにダンジョンを選び、九九の問題に答えてモンスター／ボスと戦う。
あがりみち・さがりみち・めいろ・ボスのへや・ぜんりょくチャレンジの5コース、宝箱から装備を集める育成、
紋章コレクション、九九表ドロワー、誤選択が続いたときの「たしかめストップ」を備える。

- 公開URL: https://yggdrasilw-spec.github.io/kuku-dungeon-rpg/
- 本体は `index.html` 1ファイル＋ `assets/` の画像・音声素材。外部通信なし、進捗は localStorage に保存。
- Chromebook（16:9・横長）・タッチ操作を想定。スクロールなしの1画面構成。

## 素材の出典

画像素材はすべて **Gemini で生成**したものを、分割・リネーム・WebP最適化（背景1280px／キャラ512px／
アイテム384px目安、透過保持、合計約5.3MiB）して `assets/` にカテゴリ別に収録している。
原寸素材と対応表は制作者の作業領域（`kuku-rpg-assets/mapping.md`）に保管。

未使用の extra 素材: `extra/button_*.webp`（12点）はシート分割がずれていて1枚に複数ボタンが
混入しているため使っていない（ボタンはCSS）。`extra/speech_bubble_1/2/4`、`extra/ui_frame_mondai`、
`emblem/emblem_empty`（1のだん派生のため未クリア表示は段別紋章のグレースケールで代替）、
1のだんアイテムのシート版（単体版 `item_*1_alt` を使用）も未使用だが、素材として同梱している。

## 不足分スロット（2026-12-15 全スロット充足）

追加素材35ファイル（重複3点を含む）で必須9点を含むスロット28/29点が埋まり、
最後の `assets/fx/fx_damage_star.webp`（ダメージ時に敵の頭上で星が回る6フレームシート。
白背景で届いたため距離ベースのアルファ化＋色かぶり除去で透過化）も組み込んで
**スロット29/29点が全て充足、アセットリスト全127点コンプリート**になった。
あわせて主人公よろこびアニメ（`assets/anim/anim_hero_joy.webp`、リザルトで使用）も届いた。
未使用のまま保管しているもの: 左向きモンスター／ボスの3×3シート（既存デザインと別物のため。
原寸を分割して作業領域に保管。差し替えるかは要判断）、`fx_puff_wrong`（赤×は責める表現のため
使わず、誤答はやさしい煙 `fx_poofs` を使用）、`anim_hero_hurt`（同理由で誤答時は考えるポーズ）。

### スロットの仕組み（後から差し込む方法）

以下の素材はコード側にスロットを用意してある（大半は配置済み）。差し込み手順は
**ファイルを所定のパスに置く → `python3 tools/update-optional-manifest.py` を実行 →
`assets/optional-manifest.json` ごと commit / push** の3手で、次回読み込みから自動で有効になる。
ファイルが無い間は代替表示（静止画・SVG・絵文字）のまま壊れず、画像404のコンソールエラーも出ない。
（存在確認を画像リクエストで行うと404がコンソールエラーになるため、マニフェスト方式にしている。
将来 GitHub トークンに workflow スコープを付与できれば、push 時に Actions でマニフェストを
自動再生成して「置いて push するだけ」にできる。）

| 置き場所 | 用途 | 無い間の代替 |
|---|---|---|
| `assets/hero/hero_overlay_cape_red.webp` | 属性マントの元絵（布だけ段の属性色に色替えして使用） | なし（全身絵のみ） |
| `assets/hero/hero_overlay_cape_gold.webp` | お守りLv5以上の金マント重ね絵 | 属性マントのまま |
| `assets/hero/hero_overlay_magic_ring.webp` | まほう石Lv3以上の背後魔法陣 | なし |
| `assets/hero/hero_overlay_gem.webp` | まほう石Lv1以上の盾宝石の元絵（宝石だけ属性色に色替え） | なし |
| `assets/hero/hero_weapon_magic.webp` | 1のだん武器Lv3以上の緑魔剣（待機ポーズ） | 枝のまま |
| `assets/fairy/fairy_think.webp` | 妖精の考えるポーズ（誤答・たしかめ） | `fairy_idle` |
| `assets/ui/ui_icon_flame.webp` | 炎アイコン（ぜんりょく） | 絵文字 🔥 |
| `assets/ui/ui_icon_chart.webp` | グラフアイコン（実力よそく） | 絵文字 📊 |
| `assets/ui/ui_icon_map.webp` | 地図アイコン（コース選択） | 絵文字 🗺️ |
| `assets/fx/fx_slash_cross.webp` | ひらめき十字斬撃シート | `fx_slash_single` 静止画を回転・拡大 |
| `assets/fx/fx_sparkle.webp` | キラキラ（報酬・ひらめき） | `fx_heal_single` |
| `assets/fx/fx_confetti.webp` | 紙吹雪（クリア） | バナー＋背景の紙吹雪 |
| `assets/fx/fx_chest_glow.webp` | 宝箱の光（開封） | `fx_heal_single` の発光 |
| `assets/fx/fx_slash.webp` ほかエフェクトシート11点 | 斬撃・魔法弾・命中・爆発・煙・回復・レベルアップ・オーラ・正解リング・不正解煙・ボス登場・ダメージ星 | 各静止画（`*_single`）を拡大・回転・発光 |
| `assets/anim/anim_hero_idle.webp` | 主人公待機アニメシート | 静止画＋CSSの膨らみ |
| `assets/anim/anim_hero_walk.webp` | 主人公歩行シート | `hero_walk` 静止画 |
| `assets/anim/anim_hero_attack.webp` | 主人公攻撃シート | `hero_attack` 静止画 |
| `assets/anim/anim_fairy_float.webp` | 妖精浮遊シート | 静止画＋CSSの膨らみ |
| `assets/anim/anim_hero_attack_dan{段}.webp` | 段別攻撃シート9枚＝本体レイヤー（その段の武器のみ。マント・小物は描かない） | 装備絵＋踏み込み＋属性色斬撃 |
| `assets/anim/anim_cape_dan{段}_{back,front}.webp` | 属性マント攻撃シート前後2枚（赤で生成された1組を段別に色替えした派生） | 暫定方式のまま（攻撃中だけマントが消える不一致を避ける） |
| `assets/anim/anim_cape_gold_{back,front}.webp` | 金マント攻撃シート前後2枚 | 同上 |
| `assets/hero/hero_overlay_circlet.webp` | お守りLv5以上の金のサークレット | 表示なし |
| `assets/hero/hero_overlay_shoulder.webp` | お守りLv1以上の肩当て | 表示なし |
| `assets/hero/hero_overlay_magic_circle.webp` | まほう石Lv5以上の足元魔法陣（白〜灰色で色替え前提） | 背後の輪を強く発光 |

スプライトシートは横1列（縦長シートは縦1列）を想定し、フレーム数は画像の縦横比から自動判定する。
重ね絵（overlay）は `hero_idle` と同じ位置合わせの透過画像を想定し、そのまま重ねて表示する。

マント（cape_red / cape_gold）は一枚絵のままでは前後どちらに置いても破綻する
（前面だと背中の布が体を覆い、背面だと襟・留め具が胴に隠れる）ため、
`tools/split-cape-layers.py` で「後レイヤー（背中の大きな布）」と
「前レイヤー（襟・留め具・肩口）」に切り分け
（`hero_overlay_cape_{red,gold}_{back,front}.webp`）、
描画順を「マント後 → 主人公本体 → マント前」にしている。
魔法の輪は背後、盾の宝石・ペンダントは前面。マント素材を差し替えたら
切り分けスクリプトと `tools/update-optional-manifest.py` を再実行すること。

## 装備の見た目と進化（2026-12-15）

入手したアイテム・装備中のアイテム・主人公の見た目を一致させるため、
汎用のはがね剣・聖剣への差し替えを廃止し、入手した瞬間からその段の
属性デザインになる。進化ランクは Lv1〜2=★1覚醒 / Lv3〜4=★2強化 /
Lv5+=★3真の力で、武器は発光・粒子・オーラの強さで段階を表す
（刀身の形状変化は全身絵では作れないため）。

- 武器: 1のだんは最初は「そよかぜの枝」、Lv3（★2）で緑魔剣に進化。
  他段は Lv1 から段別武器絵。攻撃モーションはレイヤー方式
  （本体シート＝段別武器のみ＋マントシート前後2枚を同期再生し、
  装備Lvに応じてマントレイヤーを出し分ける。装備込みの1枚絵だと
  Lv不足でも攻撃中だけマントが出てしまうため）。シートが揃うまでは
  装備絵＋踏み込み＋属性色斬撃で表し、初期装備に戻らない。
  現在の装備段階で必要なマントシートが無い間も暫定方式のままにする。
  ペンダント・盾宝石・サークレット・肩当ては攻撃中省略し、
  魔法の輪・足元魔法陣・粒子はプログラム演出で足す。
  歩行・よろこびも装備絵＋動き、考える・被弾は表情ポーズ絵＋重ね絵。
- まほう石: Lv1で既存の丸盾に属性宝石、Lv3で背後に魔法の輪、
  Lv5で足元魔法陣（スロット待ちの間は輪を強く発光）。
- お守り: Lv1でペンダント（アイテム画像を胸元に重ねる）＋肩当て（スロット待ち）、
  Lv3で属性マント、Lv5で金マント＋金のサークレット（スロット待ち）。
- 属性マントと盾宝石は、元絵の布／宝石だけを段の属性色相へ移した派生素材
  （`hero_overlay_cape_dan{段}_{back,front}.webp` / `hero_overlay_gem_dan{段}.webp`、
  金の装飾は元の色のまま）。生成は `tools/recolor-cape-gem.py`。
- テキストは実アイテム名＋Lv＋進化ランクで統一。おたすけ補正は
  未所持なら「おたすけ：〇〇 Lv.X の力」、所持済みで補正が強い場合は
  実アイテム名を主表示にして「（おたすけで +N）」を併記する。
- Gemini追加生成の基準画像は `tools/make-hero-reference.py` で生成し、
  制作者の作業領域 `your_files/kuku-rpg-hero-reference/` に置いている:
  `body/`（武器のみの段別待機絵9枚）、`cape/`（属性・金マント単体絵）、
  `equipped-full/`（旧・装備込み合成絵。攻撃シート生成には使わない参考用）。
  生成順序は「1のだん本体シート試作 → それを基準にマントシート →
  同期確認 → 残りの段の本体シート（体の動きは全段共通）」。

## 開発メモ

- 検証: `NODE_PATH=<playwrightのあるnode_modules> node verify/verify.cjs`
  （headless Chromium 1280×720、全画面遷移・バトル・たしかめストップ・宝箱・ボスクリア、
  コンソールエラー／画像404／スクロールなしを確認。スクリーンショットは `verify/*.png`）
- セーブキー `kuku_dungeon_rpg_v1`（SVGモック版と共通。同じオリジンでは進捗を引き継ぐ）

## 音声素材の出典

BGM・効果音はすべて **CC0（パブリックドメイン、商用・改変・再配布可、クレジット不要）**
のフリー素材を公式配布元から取得し、`assets/audio/` に同梱している（外部通信なし）。
BGMは音量を約-20LUFSに下げて Ogg Vorbis（約70kbps）に再エンコード、効果音は原寸のまま使用。
画面左上寄りの 🎵（BGM）／🔔（効果音）ボタンで個別にON/OFFでき、設定は localStorage
（`kuku_dungeon_rpg_audio_v1`）に保存される。自動再生制限のため最初のタップで有効化される。

### BGM（4曲）

「15 Melodic RPG Chiptunes」by Aureolus_Omicron（OpenGameArt、CC0）
https://opengameart.org/node/144972

| ファイル | 元曲 | 用途 |
|---|---|---|
| `assets/audio/bgm_home.ogg` | rpgchip03_town | タイトル／ホーム／準備 |
| `assets/audio/bgm_battle.ogg` | rpgchip13_battle_1 | バトル通常 |
| `assets/audio/bgm_boss.ogg` | rpgchip14_battle_2 | ボス戦・ぜんりょく |
| `assets/audio/bgm_result.ogg` | rpgchip11_airship | リザルト |

### 効果音（12点）

Kenney のオーディオパック（CC0）https://kenney.nl/assets/category:Audio

| ファイル | 出典パック／元ファイル | 用途 |
|---|---|---|
| `sfx_decide.ogg` | UI Audio / click1 | ボタン決定 |
| `sfx_correct.ogg` | Music Jingles / jingles_PIZZI10 | 正解 |
| `sfx_wrong.ogg` | Music Jingles / jingles_PIZZI05 | 不正解（柔らかい下降音） |
| `sfx_slash.ogg` | RPG Audio / knifeSlice2 | 攻撃・斬撃 |
| `sfx_magic.ogg` | Music Jingles / jingles_NES12 | ひらめき魔法 |
| `sfx_damage.ogg` | Impact Sounds / impactPunch_medium_000 | ダメージ |
| `sfx_defeat.ogg` | Impact Sounds / impactPunch_heavy_000 | 敵撃破 |
| `sfx_chest.ogg` | RPG Audio / creak2 | 宝箱開封 |
| `sfx_levelup.ogg` | Music Jingles / jingles_STEEL02 | レベルアップ・クリア |
| `sfx_item.ogg` | RPG Audio / handleCoins2 | アイテム入手 |
| `sfx_stop.ogg` | Music Jingles / jingles_PIZZI13 | たしかめストップ表示 |
| `sfx_boss.ogg` | RPG Audio / drawKnife1 | ボス登場 |

パック配布ページ: https://kenney.nl/assets/rpg-audio ／ https://kenney.nl/assets/ui-audio ／
https://kenney.nl/assets/impact-sounds ／ https://kenney.nl/assets/music-jingles
（各パック同梱の License.txt で CC0 を確認済み）
