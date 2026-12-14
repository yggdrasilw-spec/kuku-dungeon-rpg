#!/usr/bin/env python3
"""レイヤー方式の攻撃シート（Gemini生成）をスロット用に整形する。

入力（引数で渡す。省略時は incoming/attack1 の透過版試作5枚）:
  body        1段本体攻撃シート（緑魔剣＋丸盾、横6フレーム）
  cape_attr_back / cape_attr_front   属性マント（赤）前後シート
  cape_gold_back / cape_gold_front   金マント前後シート

処理:
  - 透過PNGはそのまま使う（半透明の斬撃等を保持）。白背景RGBの
    場合のみ距離ベースで透過化（白かぶり除去つき）
  - 本体シートから頭部レイヤー（髪・顔・バンダナ）を切り出す。
    描画順「マント後→本体→マント前→頭部」で、襟・留め具が
    顔の後ろ・体の前に来るようにするため
  - 小さな分離破片を除去（マント前シートの破片等）
  - フレームを256px角×6に整形（1536x256 webp。既存anim/fxシートと同仕様で、
    マニフェストの w/h からフレーム数6と判定される）
  - 属性マントは段別9色の色替え派生を生成（布だけ色替え・金装飾維持）

配置の実測メモ（2026-12-15 試作5枚）:
  本体シートは 2048x341（フレーム341px角）、マントシートは 2048x256。
  属性マントは本体キャンバスへ等倍（縦256pxのまま上寄せ）で襟が首元に合うが、
  金マントは縦を341pxへ伸ばさないと毛皮襟が顔にかかる。生成時の想定
  キャンバスがシートごとに違うため、シートごとに配置方式を指定している。
  残り8段の本体シートが届いたら body の入力を差し替えて再実行する想定。
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
ANIM = ROOT / "assets" / "anim"
SRC = Path.home() / "workspace" / "kuku-rpg-assets" / "incoming" / "attack1"

DEFAULTS = {
    "body": SRC / "1797274406897.png",
    "cape_attr_back": SRC / "1797274419434.png",
    "cape_attr_front": SRC / "1797274424373.png",
    "cape_gold_back": SRC / "1797274430283.png",
    "cape_gold_front": SRC / "1797274435533.png",
}
# シートごとの縦配置: "native"=等倍で上寄せ / "stretch"=フレーム高へ伸ばす
VMODE = {
    "body": "stretch",        # 元が341px角なので実質等倍
    "cape_attr_back": "native",
    "cape_attr_front": "native",
    "cape_gold_back": "stretch",
    "cape_gold_front": "stretch",
}
# 分離破片の除去しきい値（px）。本体は斬撃の粒子を残すため小さめ
MIN_COMPONENT = {"body": 12}
TARGET_HUE = {1: 160, 2: 199, 3: 0, 4: 142, 5: 38, 6: 189, 7: 48, 8: 258, 9: 330}
FRAMES = 6
CELL = 256


def load_sheet(path):
    """透過が実在すればそのまま、無ければ白背景を透過化する。"""
    im = Image.open(path)
    if im.mode in ("RGBA", "LA") or "transparency" in im.info:
        rgba = im.convert("RGBA")
        if np.asarray(rgba)[..., 3].min() < 250:
            return rgba
    return alphaize(path)


def alphaize(path):
    """白背景を距離ベースで透過化し、白かぶりを除去する。"""
    a = np.asarray(Image.open(path).convert("RGB")).astype(np.float32)
    dist = np.sqrt(((255 - a) ** 2).sum(axis=2))
    alpha = np.clip((dist - 6) / (60 - 6), 0, 1)
    al = alpha[..., None]
    rgb = np.where(al > 0.001, (a - (1 - al) * 255) / np.maximum(al, 0.001), 0)
    out = np.dstack([np.clip(rgb, 0, 255), alpha * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def clean_fragments(im, min_px):
    """フレームごとに min_px 未満の分離成分を消す。"""
    arr = np.asarray(im).copy()
    mask = arr[..., 3] > 128
    h, w = mask.shape
    removed = []
    for i in range(FRAMES):
        x0, x1 = round(i * w / FRAMES), round((i + 1) * w / FRAMES)
        lab, n = ndimage.label(mask[:, x0:x1])
        for k in range(1, n + 1):
            comp = lab == k
            size = int(comp.sum())
            if size < min_px:
                arr[:, x0:x1][comp] = 0
                if size > 8:
                    removed.append((i, size))
    return Image.fromarray(arr, "RGBA"), removed


def normalize(im, vmode):
    """横6フレームを 256px角セル×6 のシートに整形する。"""
    w, h = im.size
    cell_w = w / FRAMES
    sheet = Image.new("RGBA", (CELL * FRAMES, CELL), (0, 0, 0, 0))
    for i in range(FRAMES):
        x0, x1 = round(i * cell_w), round((i + 1) * cell_w)
        frame = im.crop((x0, 0, x1, h))
        canvas = Image.new("RGBA", (round(cell_w), round(cell_w)), (0, 0, 0, 0))
        if vmode == "stretch":
            frame = frame.resize(canvas.size, Image.LANCZOS)
            canvas.alpha_composite(frame)
        else:  # native: 等倍のまま上寄せ
            canvas.alpha_composite(frame, (0, 0))
        sheet.alpha_composite(canvas.resize((CELL, CELL), Image.LANCZOS), (i * CELL, 0))
    return sheet


def recolor_red_cloth(im, target_deg):
    """赤い布（色相335..18度）だけを属性色相へ移す。金装飾は維持。
    tools/recolor-cape-gem.py と同じ方式のベクトル化版。"""
    rgba = np.asarray(im.convert("RGBA")).astype(np.float32)
    hsv = np.asarray(im.convert("RGB").convert("HSV")).astype(np.float32)
    hue = hsv[..., 0] * 360 / 255
    sat = hsv[..., 1] / 255
    val = hsv[..., 2] / 255
    inside = ((hue >= 335) | (hue <= 18)) & (sat > 0.22) & (val > 0.12) & (rgba[..., 3] > 10)
    center = (335 + 18 + 360) / 2 % 360  # 356.5
    off = ((hue - center + 180) % 360) - 180
    new_hue = np.where(inside, (target_deg + off) % 360, hue)
    hsv[..., 0] = new_hue * 255 / 360
    rgb = np.asarray(Image.fromarray(hsv.astype(np.uint8), "HSV").convert("RGB")).astype(np.float32)
    out = np.dstack([rgb, rgba[..., 3]]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def extract_head(body_sheet):
    """本体シート（256px角×6）から頭部レイヤーを切り出す。

    フレームごとに肌色の最大成分＝顔を検出し、顔の範囲から頭部の
    切り出し範囲を決める。下端はあご下を通る曲線（中央で深く、
    両端で浅く）で、首・スカーフ・留め具は含めない。切り出した
    ピクセルは本体と同一なので、マントなしで重ねても見た目は変わらず、
    マント前レイヤーの上に重ねると襟・留め具だけが顔の後ろに回る。
    残り8段の本体シート（同じ体の動き）にも同じ手順が使える。
    """
    arr = np.asarray(body_sheet).astype(np.int32)
    out = np.zeros_like(arr)
    for i in range(FRAMES):
        fr = arr[:, i * CELL:(i + 1) * CELL]
        r, g, b, a = fr[..., 0], fr[..., 1], fr[..., 2], fr[..., 3]
        skin = (a > 200) & (r > 180) & (g > 110) & (g < 215) & (b > 70) & (b < 190) & (r - g > 25)
        skin[CELL // 2:, :] = False          # 顔は上半分にある
        skin[:, :CELL // 5] = False
        skin[:, CELL * 7 // 10:] = False     # 振り上げた手・剣を除く
        lab, n = ndimage.label(skin)
        if n == 0:
            raise SystemExit(f"frame {i}: 顔（肌色成分）が検出できない")
        k = 1 + int(np.argmax([(lab == j).sum() for j in range(1, n + 1)]))
        ys, xs = np.where(lab == k)
        fx0, fx1, fy1 = xs.min(), xs.max(), ys.max()   # 顔の左右とあご下
        fw = fx1 - fx0
        x0 = max(0, fx0 - int(fw * 0.85))    # バンダナの結び目・髪の左端まで
        x1 = min(CELL, fx1 + int(fw * 0.28)) # 髪の右端まで（剣は含めない）
        cx = (fx0 + fx1) / 2
        for x in range(x0, x1):
            t = abs(x - cx) / max(1.0, (x1 - x0) / 2)
            y_bottom = int(fy1 + 5 - 16 * t * t)  # あご下の曲線
            out[:max(0, y_bottom), i * CELL + x] = fr[:max(0, y_bottom), x]
        print(f"  head frame {i}: face x{fx0}-{fx1} chin y{fy1} -> cut x{x0}-{x1}")
    return Image.fromarray(out.astype(np.uint8), "RGBA")


def main():
    paths = dict(DEFAULTS)
    dan = 1
    for arg in sys.argv[1:]:
        key, _, val = arg.partition("=")
        if key == "dan" and val.isdigit():
            dan = int(val)
        elif key in paths and val:
            paths[key] = Path(val).expanduser()
        else:
            sys.exit(f"unknown arg: {arg} (keys: {', '.join(paths)}, dan)")

    sheets = {}
    for key, path in paths.items():
        im = load_sheet(path)
        im, removed = clean_fragments(im, MIN_COMPONENT.get(key, 200))
        sheets[key] = normalize(im, VMODE[key])
        print(f"{key}: {path.name} -> 1536x256 vmode={VMODE[key]}"
              + (f" removed fragments {removed}" if removed else ""))

    ANIM.mkdir(parents=True, exist_ok=True)
    sheets["body"].save(ANIM / f"anim_hero_attack_dan{dan}.webp", quality=90, method=6)
    extract_head(sheets["body"]).save(
        ANIM / f"anim_hero_attack_dan{dan}_head.webp", quality=90, method=6)
    sheets["cape_gold_back"].save(ANIM / "anim_cape_gold_back.webp", quality=90, method=6)
    sheets["cape_gold_front"].save(ANIM / "anim_cape_gold_front.webp", quality=90, method=6)
    for d, hue in TARGET_HUE.items():
        recolor_red_cloth(sheets["cape_attr_back"], hue).save(
            ANIM / f"anim_cape_dan{d}_back.webp", quality=90, method=6)
        recolor_red_cloth(sheets["cape_attr_front"], hue).save(
            ANIM / f"anim_cape_dan{d}_front.webp", quality=90, method=6)
    print(f"saved: anim_hero_attack_dan{dan} (+_head), anim_cape_gold_{{back,front}}, "
          "anim_cape_dan1..9_{back,front}")


if __name__ == "__main__":
    main()
