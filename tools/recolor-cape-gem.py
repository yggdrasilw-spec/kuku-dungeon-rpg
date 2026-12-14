#!/usr/bin/env python3
"""属性色の派生重ね絵を生成する。

- マント: hero_overlay_cape_red_{back,front}.webp の赤い布部分だけを
  各段の属性色相へ移し、金の縁飾り・ボタンは元の色のまま残す。
  -> assets/hero/hero_overlay_cape_dan{段}_{back,front}.webp
- 盾の宝石: hero_overlay_gem.webp の青い宝石部分だけを属性色相へ移し、
  金の台座は元の色のまま残す。
  -> assets/hero/hero_overlay_gem_dan{段}.webp

色相の移し方は、対象色相帯の中心からの相対オフセットを保つ方式。
陰影（彩度・明度）はそのままなので、布や宝石の立体感が崩れない。
素材を差し替えたら再実行すること。
"""
import colorsys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
HERO = ROOT / "assets" / "hero"

# 段 -> 属性色相（度）。index.html の DUNGEONS color に対応
TARGET_HUE = {1: 160, 2: 199, 3: 0, 4: 142, 5: 38, 6: 189, 7: 48, 8: 258, 9: 330}


def recolor(im, src_lo, src_hi, target_deg):
    """src_lo..src_hi（度、跨ぎ可）の色相帯だけを target_deg 中心へ移す。"""
    im = im.convert("RGBA")
    px = im.load()
    w, h = im.size
    if src_lo <= src_hi:
        center = (src_lo + src_hi) / 2
    else:
        center = ((src_lo + src_hi + 360) / 2) % 360
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a < 10:
                continue
            hh, ss, vv = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
            deg = hh * 360
            inside = (src_lo <= deg <= src_hi) if src_lo <= src_hi else (deg >= src_lo or deg <= src_hi)
            if inside and ss > 0.22 and vv > 0.12:
                off = ((deg - center + 180) % 360) - 180
                nr, ng, nb = colorsys.hsv_to_rgb(((target_deg + off) % 360) / 360, ss, vv)
                px[x, y] = (int(nr * 255), int(ng * 255), int(nb * 255), a)
    return im


def main():
    cape_back = Image.open(HERO / "hero_overlay_cape_red_back.webp")
    cape_front = Image.open(HERO / "hero_overlay_cape_red_front.webp")
    gem = Image.open(HERO / "hero_overlay_gem.webp")
    for dan, hue in TARGET_HUE.items():
        # 赤い布（335..18度）だけ属性色へ。金の縁（40度前後）は対象外
        recolor(cape_back, 335, 18, hue).save(
            HERO / f"hero_overlay_cape_dan{dan}_back.webp", quality=90, method=6)
        recolor(cape_front, 335, 18, hue).save(
            HERO / f"hero_overlay_cape_dan{dan}_front.webp", quality=90, method=6)
        # 青い宝石（185..235度）だけ属性色へ。金の台座は対象外
        recolor(gem, 185, 235, hue).save(
            HERO / f"hero_overlay_gem_dan{dan}.webp", quality=90, method=6)
        print(f"dan{dan} hue{hue}: cape back/front + gem")


if __name__ == "__main__":
    main()
