#!/usr/bin/env python3
"""Geminiで攻撃シートを生成するための基準画像を合成する。

攻撃モーションはレイヤー方式（本体シート＋マントシートを同期再生し、
装備Lvに応じてマントレイヤーを出し分ける）。基準画像は3種:

  body/hero_body_dan{段}.png … 本体用。武器のみ装備（マント・ペンダント・
      魔法の輪・盾宝石なし）の待機絵。1のだんは緑魔剣版。
  cape/cape_ref_attr.png / cape_ref_gold.png … マント用。属性マント（赤）と
      金マントの単体絵（デザイン参照）。
  equipped-full/hero_ref_dan{段}.png … 旧・装備込み合成絵。攻撃シート生成には
      使わない（装備込みで生成するとLv不足でもマントが出てしまうため）。
      見た目の参考用に残す。1のだんは緑魔剣版と枝版の2枚。

原寸素材は作業領域 kuku-rpg-assets/assets/ から読む。
段別武器絵はトリミング済みのため、ゲーム内表示（layer-base-dan）と同じ
縮小・位置合わせで 1024px 画布に置く。
出力: ~/workspace/your_files/kuku-rpg-hero-reference/ 以下と同名ZIP。
"""
import importlib.util
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
ORIG = Path.home() / "workspace" / "kuku-rpg-assets" / "assets"
OUT = Path.home() / "workspace" / "your_files" / "kuku-rpg-hero-reference"
CANVAS = 1024

# recolor-cape-gem.py の色替えと split-cape-layers.py の前レイヤーポリゴンを再利用
def load_tool(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "tools" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

recolor_mod = load_tool("recolor-cape-gem")
split_mod = load_tool("split-cape-layers")


def split_cape(cape_rgba, polygon512):
    """512座標のポリゴンを画布サイズに合わせて前後レイヤーに切り分ける。"""
    scale = cape_rgba.width / 512
    polygon = [(x * scale, y * scale) for x, y in polygon512]
    mask = Image.new("L", cape_rgba.size, 0)
    ImageDraw.Draw(mask).polygon(polygon, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(3 * scale))
    alpha = cape_rgba.getchannel("A")
    front = cape_rgba.copy()
    front.putalpha(Image.composite(alpha, Image.new("L", cape_rgba.size, 0), mask))
    back = cape_rgba.copy()
    back.putalpha(Image.composite(
        alpha, Image.new("L", cape_rgba.size, 0), mask.point(lambda v: 255 - v)))
    return back, front


def place_dan_base(canvas, base):
    """トリミング済み段別武器絵をゲーム内表示と同じ位置・大きさで置く。"""
    s = min(CANVAS / base.width, CANVAS / base.height) * 0.93
    nw, nh = round(base.width * s), round(base.height * s)
    resized = base.resize((nw, nh), Image.LANCZOS)
    x = round((CANVAS - nw) / 2 + CANVAS * 0.035)
    y = round((CANVAS - nh) / 2 - CANVAS * 0.01)
    canvas.alpha_composite(resized, (x, y))


def compose(dan, base_path, dan_base=True):
    hue = recolor_mod.TARGET_HUE[dan]
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))

    cape = Image.open(ORIG / "hero" / "hero_overlay_cape_red.png").convert("RGBA")
    cape = recolor_mod.recolor(cape, 335, 18, hue)
    cape_back, cape_front = split_cape(cape, split_mod.FRONT_POLYGONS["red"])
    canvas.alpha_composite(cape_back)

    ring = Image.open(ORIG / "hero" / "hero_overlay_magic_ring.png").convert("RGBA")
    canvas.alpha_composite(ring)

    base = Image.open(base_path).convert("RGBA")
    if dan_base:
        place_dan_base(canvas, base)
    else:
        canvas.alpha_composite(base.resize((CANVAS, CANVAS), Image.LANCZOS))

    canvas.alpha_composite(cape_front)

    # ペンダント（アイテム画像）を胸元に。ゲーム内 .layer-pendant と同じ位置
    pendant = Image.open(ORIG / "item" / f"item_c{dan}.png").convert("RGBA")
    box = round(CANVAS * 0.17)
    pendant.thumbnail((box, box), Image.LANCZOS)
    cx, cy = round(CANVAS * 0.51), round(CANVAS * 0.555)
    canvas.alpha_composite(pendant, (cx - pendant.width // 2, cy - pendant.height // 2))

    # 盾の属性宝石。ゲーム内 .layer-gem-shield と同じ移動・拡大
    gem = Image.open(ORIG / "hero" / "hero_overlay_gem.png").convert("RGBA")
    gem = recolor_mod.recolor(gem, 185, 235, hue)
    gem_big = gem.resize((round(CANVAS * 1.25), round(CANVAS * 1.25)), Image.LANCZOS)
    # 宝石中心 (524,590) を中心に1.25倍し、盾中心へ (-210,+46) 移動
    gx = round(524 - 524 * 1.25 - 210)
    gy = round(590 - 590 * 1.25 + 46)
    canvas.alpha_composite(gem_big, (gx, gy))
    return canvas


def compose_body(dan):
    """本体用基準画像：武器のみ装備、マント等の重ね絵なし。"""
    canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
    if dan == 1:
        base = Image.open(ORIG / "hero" / "hero_weapon_magic.png").convert("RGBA")
        canvas.alpha_composite(base.resize((CANVAS, CANVAS), Image.LANCZOS))
    else:
        base = Image.open(ORIG / "hero" / f"hero_weapon_dan{dan}.png").convert("RGBA")
        place_dan_base(canvas, base)
    return canvas


def main():
    import zipfile
    body_dir = OUT / "body"
    cape_dir = OUT / "cape"
    full_dir = OUT / "equipped-full"
    for d in (body_dir, cape_dir, full_dir):
        d.mkdir(parents=True, exist_ok=True)

    # 本体用（武器のみ）。1のだんは緑魔剣版
    for dan in range(1, 10):
        compose_body(dan).save(body_dir / f"hero_body_dan{dan}.png")
        print(f"body/hero_body_dan{dan}.png")

    # マント用（単体絵。属性は赤のまま＝こちらで段別に色替えする）。
    # デザインが分かるよう内容範囲を切り出して拡大する（位置合わせの基準は
    # 本体シート側なので、こちらはデザイン参照専用）。
    for name, src in (("cape_ref_attr.png", "hero_overlay_cape_red.png"),
                      ("cape_ref_gold.png", "hero_overlay_cape_gold.png")):
        cape = Image.open(ORIG / "hero" / src).convert("RGBA")
        bbox = cape.getchannel("A").getbbox()
        pad = 24
        bbox = (max(0, bbox[0] - pad), max(0, bbox[1] - pad),
                min(cape.width, bbox[2] + pad), min(cape.height, bbox[3] + pad))
        cropped = cape.crop(bbox)
        canvas = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))
        s = min(CANVAS / cropped.width, CANVAS / cropped.height) * 0.92
        nw, nh = round(cropped.width * s), round(cropped.height * s)
        canvas.alpha_composite(cropped.resize((nw, nh), Image.LANCZOS),
                               ((CANVAS - nw) // 2, (CANVAS - nh) // 2))
        canvas.save(cape_dir / name)
        print(f"cape/{name}")

    # 旧・装備込み合成絵（参考用。攻撃シート生成には使わない）
    compose(1, ORIG / "hero" / "hero_weapon_magic.png", dan_base=False).save(
        full_dir / "hero_ref_dan1.png")
    print("equipped-full/hero_ref_dan1.png (緑魔剣)")
    compose(1, ORIG / "hero" / "hero_weapon_dan1.png").save(
        full_dir / "hero_ref_dan1_branch.png")
    print("equipped-full/hero_ref_dan1_branch.png (枝)")
    for dan in range(2, 10):
        compose(dan, ORIG / "hero" / f"hero_weapon_dan{dan}.png").save(
            full_dir / f"hero_ref_dan{dan}.png")
        print(f"equipped-full/hero_ref_dan{dan}.png")

    # 旧配置（直下）の基準画像は混同防止のため取り除く
    for old in OUT.glob("hero_ref_dan*.png"):
        old.unlink()
        print(f"removed old {old.name}")

    zip_path = OUT.parent / "kuku-rpg-hero-reference.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        for p in sorted(OUT.rglob("*.png")):
            z.write(p, p.relative_to(OUT))
    print(f"zip: {zip_path}")


if __name__ == "__main__":
    sys.exit(main())
