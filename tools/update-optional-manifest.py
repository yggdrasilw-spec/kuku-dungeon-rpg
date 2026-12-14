#!/usr/bin/env python3
"""index.html の OPTIONAL_ASSETS スロットに実ファイルがあるものを
assets/optional-manifest.json に書き出す。不足素材を追加したら実行する
（GitHub Pages への push 時は Actions が自動実行する）。"""
import json, re
from pathlib import Path

root = Path(__file__).resolve().parent.parent
html = (root / "index.html").read_text(encoding="utf-8")
block = re.search(r"const OPTIONAL_ASSETS = \{(.*?)\};", html, re.S).group(1)
paths = re.findall(r'"(assets/[^"]+\.webp)"', block)
available = [p for p in paths if (root / p).is_file()]
out = root / "assets" / "optional-manifest.json"
out.write_text(json.dumps({"available": available}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"optional slots: {len(available)}/{len(paths)} available -> {out}")
for p in available:
    print("  +", p)
