#!/usr/bin/env python3
"""index.html の OPTIONAL_ASSETS スロットに実ファイルがあるものを
assets/optional-manifest.json に書き出す（寸法つき。ブラウザ側は
マニフェストだけでフレーム数を判定でき、素材を先読みしない）。
不足素材を追加したら実行する。"""
import json, re, struct
from pathlib import Path

def webp_size(path):
    data = path.read_bytes()[:64]
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        return None
    kind = data[12:16]
    if kind == b"VP8X":
        w = int.from_bytes(data[24:27], "little") + 1
        h = int.from_bytes(data[27:30], "little") + 1
        return w, h
    if kind == b"VP8L":
        bits = int.from_bytes(data[21:25], "little")
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    if kind == b"VP8 ":
        w = struct.unpack("<H", data[26:28])[0] & 0x3FFF
        h = struct.unpack("<H", data[28:30])[0] & 0x3FFF
        return w, h
    return None

root = Path(__file__).resolve().parent.parent
html = (root / "index.html").read_text(encoding="utf-8")
block = re.search(r"const OPTIONAL_ASSETS = \{(.*?)\};", html, re.S).group(1)
paths = re.findall(r'"(assets/[^"]+\.webp)"', block)
available = []
for p in paths:
    f = root / p
    if f.is_file():
        size = webp_size(f)
        entry = {"path": p}
        if size:
            entry["w"], entry["h"] = size
        available.append(entry)
out = root / "assets" / "optional-manifest.json"
out.write_text(json.dumps({"available": available}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(f"optional slots: {len(available)}/{len(paths)} available -> {out}")
for e in available:
    print("  +", e["path"], e.get("w"), "x", e.get("h"))
