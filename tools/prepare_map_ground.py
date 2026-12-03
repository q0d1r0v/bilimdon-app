#!/usr/bin/env python3
"""Gemini'dagi xarita o'tloq plitasini (3:4, markazi ochiq) ilova foniga
aylantiradi: rangni ilova palitrasiga (FarmColors.grassLight/grass)
yaqinlashtiradi va 390x500 seksiya nisbatiga (x2) kesadi.

Ishlatish:
    python3 tools/prepare_map_ground.py <plita.png> <bob>
Chiqish: assets/images/map/ground_<bob>.webp (780x1000).
TALAB: Pillow.
"""

from __future__ import annotations

import os
import sys

from PIL import Image, ImageEnhance

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_DIR = os.path.join(ROOT, "assets", "images", "map")
OUT_W, OUT_H = 780, 1000  # 390x500 dizayn seksiyasi, x2
# Markaziy o'tning maqsad rangi — grassLight (#8ED95E) va grass (#6FC93F)
# oralig'i: kodda chizilgan tepaliklar bilan bir xil «yashil».
TARGET = (128, 208, 80)
SATURATION = 1.35


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    im = Image.open(os.path.expanduser(sys.argv[1])).convert("RGB")
    chapter = int(sys.argv[2])

    # 1) Dekorlar uchun yengil to'yinganlik (Gemini plitasi xira).
    im = ImageEnhance.Color(im).enhance(SATURATION)
    w, h = im.size
    center = im.crop((w // 3, h // 3, 2 * w // 3, 2 * h // 3)).resize(
        (1, 1), Image.BOX).getpixel((0, 0))
    # 2) FAQAT o't rangini TARGETga siljitish: piksel markaz o'tiga qanchalik
    #    yaqin bo'lsa, shuncha to'liq siljiydi; ombor, suv, gullar o'z rangida.
    px = im.load()
    delta = [t - c for t, c in zip(TARGET, center)]
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            d = ((r - center[0]) ** 2 + (g - center[1]) ** 2 + (b - center[2]) ** 2) ** 0.5
            k = 1.0 if d < 40 else max(0.0, 1 - (d - 40) / 60)
            if k:
                px[x, y] = (
                    max(0, min(255, int(r + delta[0] * k))),
                    max(0, min(255, int(g + delta[1] * k))),
                    max(0, min(255, int(b + delta[2] * k))),
                )
    # 3) 390:500 nisbatiga markazdan kesish (cover) va o'lcham.
    target_ratio = OUT_W / OUT_H
    if w / h < target_ratio:
        nh = round(w / target_ratio)
        im = im.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    else:
        nw = round(h * target_ratio)
        im = im.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    im = im.resize((OUT_W, OUT_H), Image.LANCZOS)

    os.makedirs(OUT_DIR, exist_ok=True)
    dst = os.path.join(OUT_DIR, f"ground_{chapter}.webp")
    im.save(dst, "WEBP", quality=82, method=6)
    print(f"  ✓ {os.path.relpath(dst, ROOT)}  {im.size}  {os.path.getsize(dst) // 1024} KB")


if __name__ == "__main__":
    main()
