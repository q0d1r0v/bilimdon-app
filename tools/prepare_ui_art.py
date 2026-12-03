#!/usr/bin/env python3
"""Gemini'dagi UI elementlar varag'ini (magenta fon) alohida shaffof
WebP fayllarga ajratadi: `assets/images/ui/<nom>.webp`.

Fon `prepare_sprites.key_magenta` bilan olinadi; qolgan har bir «orol»
o'qish tartibida (yuqoridan pastga, chapdan o'ngga) nomlar bilan saqlanadi.

Ishlatish:
    python3 tools/prepare_ui_art.py <varaq.png> nom1,nom2,... [maks_tomon]
Nom o'rniga «+» — bu orol oldingisi bilan bitta elementga qo'shiladi
(masalan ikki bo'lak «>>» strelka: `ic_skip,+`).
TALAB: Pillow.
"""

from __future__ import annotations

import os
import sys
from collections import deque

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from prepare_sprites import key_magenta  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "assets", "images", "ui")


def islands(alpha: Image.Image, min_frac: float = 0.004):
    w, h = alpha.size
    a = alpha.load()
    seen = bytearray(w * h)
    out = []
    for y0 in range(h):
        for x0 in range(w):
            if seen[y0 * w + x0] or a[x0, y0] <= 24:
                continue
            q = deque([(x0, y0)])
            seen[y0 * w + x0] = 1
            n, x1, y1, x2, y2 = 0, x0, y0, x0, y0
            while q:
                x, y = q.popleft()
                n += 1
                x1, y1, x2, y2 = min(x1, x), min(y1, y), max(x2, x), max(y2, y)
                for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and a[nx, ny] > 24:
                        seen[ny * w + nx] = 1
                        q.append((nx, ny))
            if n >= w * h * min_frac:
                out.append((x1, y1, x2 + 1, y2 + 1))
    # O'qish tartibi: qatorlarga guruhlash (markaz y), so'ng x.
    out.sort(key=lambda b: (b[1] + b[3]) / 2)
    rows: list[list] = []
    for b in out:
        cy = (b[1] + b[3]) / 2
        if rows and abs(cy - rows[-1][0]) < h * 0.15:
            rows[-1][1].append(b)
        else:
            rows.append([cy, [b]])
    return [b for _, r in rows for b in sorted(r, key=lambda b: b[0])]


def main() -> None:
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    keyed = key_magenta(Image.open(os.path.expanduser(sys.argv[1])).convert("RGB"))
    names = sys.argv[2].split(",")
    max_side = int(sys.argv[3]) if len(sys.argv) == 4 else 384
    boxes = islands(keyed.getchannel("A"))
    if len(boxes) != len(names):
        sys.exit(f"{len(boxes)} ta element topildi, {len(names)} ta nom berildi")
    merged: list[tuple[str, tuple[int, int, int, int]]] = []
    for name, b in zip(names, boxes):
        if name == "+" and merged:
            pn, pb = merged[-1]
            merged[-1] = (pn, (min(pb[0], b[0]), min(pb[1], b[1]),
                               max(pb[2], b[2]), max(pb[3], b[3])))
        else:
            merged.append((name, b))
    os.makedirs(OUT_DIR, exist_ok=True)
    for name, (x1, y1, x2, y2) in merged:
        im = keyed.crop((max(0, x1 - 2), max(0, y1 - 2), x2 + 2, y2 + 2))
        k = min(1.0, max_side / max(im.size))
        if k < 1:
            im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
        dst = os.path.join(OUT_DIR, f"{name}.webp")
        im.save(dst, "WEBP", quality=90, method=6)
        print(f"  ✓ {os.path.relpath(dst, ROOT)}  {im.size}  {os.path.getsize(dst) // 1024} KB")


if __name__ == "__main__":
    main()
