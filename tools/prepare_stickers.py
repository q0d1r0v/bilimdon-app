#!/usr/bin/env python3
"""Gemini'da yaratilgan stiker varag'ini (magenta/pushti fon, oq die-cut
chegarali stikerlar) alohida `assets/images/stickers/s_<bob>_<n>.webp`
fayllarga ajratadi.

Varaqdagi tartib (to'r) shart emas: fon bog'langan komponent sifatida
topiladi, qolgan har bir «orol» — bitta stiker. Stikerlar o'qish tartibida
(yuqoridan pastga, chapdan o'ngga) raqamlanadi; `picks` bilan qaysilari
olinishi tanlanadi (Gemini ba'zan takror qator chizadi).

Ishlatish:
    python3 tools/prepare_stickers.py <varaq.png> <bob> [picks]
    masalan: python3 tools/prepare_stickers.py sheet1.png 1 0,1,2,3,4,5
TALAB: Pillow.
"""

from __future__ import annotations

import os
import sys
from collections import deque

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_DIR = os.path.join(ROOT, "assets", "images", "stickers")
SIZE = 256  # chiqish kvadrati (px)
PAD = 0.04  # kvadrat ichidagi bo'sh hoshiya ulushi


def is_bg(p: tuple[int, int, int]) -> bool:
    """Magenta/qizg'ish-pushti fon (Gemini aniq #FF00FF bermasa ham)."""
    r, g, b = p
    return r - g > 80 and b - g > 40 and abs(r - b) < 110


def components(mask: bytearray, w: int, h: int) -> list[list[int]]:
    """4-bog'langan komponentlar (mask[i] == 1 bo'lganlar)."""
    seen = bytearray(w * h)
    out: list[list[int]] = []
    for start in range(w * h):
        if not mask[start] or seen[start]:
            continue
        comp = []
        q = deque([start])
        seen[start] = 1
        while q:
            i = q.popleft()
            comp.append(i)
            x, y = i % w, i // w
            for j in (i - 1 if x else -1, i + 1 if x < w - 1 else -1,
                      i - w if y else -1, i + w if y < h - 1 else -1):
                if j >= 0 and mask[j] and not seen[j]:
                    seen[j] = 1
                    q.append(j)
        out.append(comp)
    return out


def main() -> None:
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    sheet = Image.open(os.path.expanduser(sys.argv[1])).convert("RGB")
    chapter = int(sys.argv[2])
    w, h = sheet.size
    px = sheet.load()
    n = w * h

    # 1) Fon: is_bg piksellarning KATTA komponentlari (stiker ichidagi
    #    pushti mayda bo'laklar fon hisoblanmaydi).
    bgmask = bytearray(n)
    for i in range(n):
        if is_bg(px[i % w, i // w]):
            bgmask[i] = 1
    bg = bytearray(n)
    comps = components(bgmask, w, h)
    big = [c for c in comps if len(c) > n * 0.02]

    def mean(comp: list[int]) -> tuple[float, float, float]:
        step = max(1, len(comp) // 2000)
        sample = [px[i % w, i // w] for i in comp[::step]]
        return tuple(sum(p[k] for p in sample) / len(sample) for k in range(3))

    bg_rgb = mean([i for c in big for i in c])
    for comp in comps:
        # Katta komponent — fon. Kichigi (savat dastasi ichidagi «oyna») ham
        # fon, agar rangi aynan fon rangi bo'lsa; pushti nilufar kabi
        # stiker ranglari fon rangidan uzoq — tegilmaydi.
        if comp in big or (len(comp) > 30 and sum(
                (a - b) ** 2 for a, b in zip(mean(comp), bg_rgb)) ** 0.5 < 35):
            for i in comp:
                bg[i] = 1

    # 2) Stikerlar: fon bo'lmagan orollar; rasm chetiga tegadigan (umumiy oq
    #    ramka) va mayda (shovqin) komponentlar tashlanadi.
    fg = bytearray(1 - v for v in bg)
    stickers = []
    for comp in components(fg, w, h):
        if len(comp) < n * 0.01:
            continue
        xs = [i % w for i in comp]
        ys = [i // w for i in comp]
        if min(xs) == 0 or min(ys) == 0 or max(xs) == w - 1 or max(ys) == h - 1:
            continue
        stickers.append((comp, (min(xs), min(ys), max(xs) + 1, max(ys) + 1)))

    # O'qish tartibi: markaz y bo'yicha qatorlarga guruhlash, so'ng x.
    stickers.sort(key=lambda s: (s[1][1] + s[1][3]) / 2)
    rows: list[list] = []
    for s in stickers:
        cy = (s[1][1] + s[1][3]) / 2
        if rows and abs(cy - rows[-1][0]) < h * 0.12:
            rows[-1][1].append(s)
        else:
            rows.append([cy, [s]])
    ordered = [s for _, r in rows for s in sorted(r, key=lambda s: s[1][0])]
    print(f"  topildi: {len(ordered)} ta stiker ({len(rows)} qator)")

    picks = ([int(v) for v in sys.argv[3].split(",")] if len(sys.argv) == 4
             else list(range(6)))
    if len(picks) != 6 or max(picks) >= len(ordered):
        sys.exit(f"6 ta to'g'ri indeks kerak (0..{len(ordered) - 1})")

    os.makedirs(OUT_DIR, exist_ok=True)
    for k, idx in enumerate(picks, start=1):
        comp, (x0, y0, x1, y1) = ordered[idx]
        member = set(comp)
        cut = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
        cp = cut.load()
        for i in member:
            x, y = i % w, i // w
            r, g, b = px[x, y]
            a = 255
            # Fonga tegib turgan chekka: oq chegara bilan aralashgan —
            # yashil kanal bo'yicha yumshoq alfa, rang oqqa tortiladi.
            if any(bg[j] for j in (i - 1, i + 1, i - w, i + w) if 0 <= j < n):
                a = max(0, min(255, int((g - 40) / (235 - 40) * 255)))
                r, g, b = 255, 255, 255
            cp[x - x0, y - y0] = (r, g, b, a)
        side = round(max(cut.size) / (1 - 2 * PAD))
        sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
        sq.paste(cut, ((side - cut.width) // 2, (side - cut.height) // 2), cut)
        sq = sq.resize((SIZE, SIZE), Image.LANCZOS)
        dst = os.path.join(OUT_DIR, f"s_{chapter}_{k}.webp")
        sq.save(dst, "WEBP", quality=90, method=6)
        print(f"  ✓ {os.path.relpath(dst, ROOT)}  ← #{idx}  {os.path.getsize(dst) // 1024} KB")


if __name__ == "__main__":
    main()
