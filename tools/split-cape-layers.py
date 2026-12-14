#!/usr/bin/env python3
"""マント重ね絵を「後レイヤー（背中の布）」と「前レイヤー（襟・留め具・肩口）」に切り分ける。

マントは一枚絵のままでは前後どちらに置いても破綻する:
- 前面に置くと背中の大きな布が体を覆い、ポンチョのようになる
- 背面に置くと襟・留め具・肩口が胴に隠れ、装備したように見えない
そこで主人公の輪郭（あご・首・肩のライン）に沿ったポリゴンで前部分を切り出し、
描画順を「マント後 → 主人公本体 → マント前」にする。

マスクは境界をぼかし、後レイヤーは (1-マスク)、前レイヤーはマスクを
アルファに掛ける。主人公に覆われない場所では元の絵に正確に戻るため継ぎ目が出ない。

入力: assets/hero/hero_overlay_cape_{red,gold}.webp（512x512、主人公と位置合わせ済み）
出力: assets/hero/hero_overlay_cape_{red,gold}_{back,front}.webp
実行後に tools/update-optional-manifest.py も実行すること。
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent

# 前レイヤーのポリゴン（512x512座標）。主人公のあご（y約245）・首・肩の輪郭に沿わせる。
# 赤: 肩の寄せ布＋首元のストラップ＋金ボタン2つが前、大きな布は後。
# 金: 毛皮の襟＋チェーン＋星の留め具が前、大きな布は後。
FRONT_POLYGONS = {
    "red": [
        (188, 282), (192, 252), (210, 238), (232, 242), (240, 256),
        (278, 256), (288, 244), (302, 248), (306, 270), (292, 276),
        (240, 276), (215, 280), (188, 278),
    ],
    "gold": [
        (165, 285), (168, 255), (190, 235), (220, 226), (245, 234),
        (252, 250), (292, 250), (305, 238), (322, 252), (325, 282),
        (300, 288), (292, 296), (258, 296), (250, 286), (190, 290),
    ],
}
FEATHER_PX = 3  # マスク境界のぼかし幅


def split(name: str, polygon: list) -> None:
    src = ROOT / f"assets/hero/hero_overlay_cape_{name}.webp"
    cape = Image.open(src).convert("RGBA")
    mask = Image.new("L", cape.size, 0)
    ImageDraw.Draw(mask).polygon(polygon, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(FEATHER_PX))

    cape_alpha = cape.getchannel("A")
    front_alpha = Image.composite(cape_alpha, Image.new("L", cape.size, 0), mask)
    # 後レイヤー: アルファ * (1 - マスク)
    inv_mask = mask.point(lambda v: 255 - v)
    back_alpha = Image.composite(cape_alpha, Image.new("L", cape.size, 0), inv_mask)

    for suffix, alpha in (("front", front_alpha), ("back", back_alpha)):
        out = cape.copy()
        out.putalpha(alpha)
        dst = ROOT / f"assets/hero/hero_overlay_cape_{name}_{suffix}.webp"
        out.save(dst, "WEBP", quality=92, method=6)
        print(f"{dst.relative_to(ROOT)}  alpha bbox={alpha.getbbox()}")


if __name__ == "__main__":
    for cape_name, poly in FRONT_POLYGONS.items():
        split(cape_name, poly)
