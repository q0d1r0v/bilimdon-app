#!/usr/bin/env python3
"""Gemini'da yaratilgan 2x2 personaj varaqlarini (magenta fon) ilova
spraytlariga aylantiradi.

Varaq tartibi (har bir yacheykada BIR XIL personaj, bir xil pozitsiya):
    chap-tepa = idle, o'ng-tepa = blink, chap-past = happy, o'ng-past = sad

Quvur:
  1. 2x2 ga bo'lish.
  2. Magenta (#FF00FF) chroma-key: magentaga yaqinlik bo'yicha yumshoq alfa
     + chekkalardagi pushti «spill» ni tozalash.
  3. Har spraytni tight-bbox bo'yicha kesish, so'ng to'rttasini UMUMIY
     kanvasga past-markaz bo'yicha joylash — ifoda almashganda personaj
     «sakramaydi» (oyoqlar bir joyda qoladi).
  4. `assets/images/animals/<nom>_<ifoda>.webp` (alfa bilan, balandlik ≤ 512).

Ishlatish:
    python3 tools/prepare_sprites.py <varaq.png> <nom>
    masalan: python3 tools/prepare_sprites.py ~/Downloads/sheet_cow.png cow
             python3 tools/prepare_sprites.py sheet_cow_hat.png cow_cowHat
TALAB: Pillow.
"""

from __future__ import annotations

import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_DIR = os.path.join(ROOT, "assets", "images", "animals")
EXPRESSIONS = ("idle", "blink", "happy", "sad")
MAX_H = 512

# Magentadan masofa (RGB evklid) bo'yicha: < T0 — to'liq fon, > T1 — to'liq personaj.
T0, T1 = 90.0, 190.0

# Gemini ba'zan kataklar orasiga ingichka chiziq chizadi — har katak
# chetidan shuncha foiz kesib tashlanadi (personaj atrofida keng hoshiya bor).
INSET = 0.02


def key_magenta(im: Image.Image) -> Image.Image:
    """Magenta fonni flood-fill bilan olib tashlaydi.

    Urug'lar — chetlar va sof magenta piksellar (oyoqlar orasida ham).
    To'ldirish magenta tusli yumshoq chekka bo'ylab tarqaladi, lekin to'q
    konturda to'xtaydi — personaj ichidagi pushti ranglar (bant, tumshuq)
    tegilmaydi.
    """
    from collections import deque

    im = im.convert("RGBA")
    px = im.load()
    w, h = im.size

    def dist(x: int, y: int) -> float:
        r, g, b, _ = px[x, y]
        return ((255 - r) ** 2 + g ** 2 + (255 - b) ** 2) ** 0.5

    seen = bytearray(w * h)
    q: deque[tuple[int, int]] = deque()
    for x in range(w):
        q.append((x, 0))
        q.append((x, h - 1))
    for y in range(h):
        q.append((0, y))
        q.append((w - 1, y))
    # Oyoqlar orasidagi yopiq «oroldagi» SOF magenta ham fon (pushti bant
    # esa T0 dan uzoq — urug' bo'lmaydi).
    for y in range(h):
        for x in range(w):
            if dist(x, y) <= T0:
                q.append((x, y))
    while q:
        x, y = q.popleft()
        i = y * w + x
        if seen[i]:
            continue
        d = dist(x, y)
        if d >= T1 or (d > T0 and min(px[x, y][0], px[x, y][2]) - px[x, y][1] <= 0):
            continue  # kontur/personaj (magenta tusi yo'q) — to'xtaymiz
        seen[i] = 1
        r, g, b, _ = px[x, y]
        if d <= T0:
            px[x, y] = (0, 0, 0, 0)
        else:
            a = (d - T0) / (T1 - T0)
            spill = min(r, b) - g
            if spill > 0:
                r, b = r - spill, b - spill
            px[x, y] = (max(0, r), g, max(0, b), int(round(a * 255)))
        # Yumshoq chekka orqali ham tarqaladi (2-3 px li pushti hoshiya);
        # to'q kontur (d >= T1) ichkariga o'tkazmaydi.
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx]:
                q.append((nx, ny))
    # Kontur tashqi chetidagi (fondan ≤ 2 px) binafsha tusni ham tozalash.
    ring = bytearray(seen)
    for _ in range(2):
        nxt = bytearray(ring)
        for y in range(h):
            row = y * w
            for x in range(w):
                if ring[row + x]:
                    continue
                if (x > 0 and ring[row + x - 1]) or (x < w - 1 and ring[row + x + 1]) \
                        or (y > 0 and ring[row - w + x]) or (y < h - 1 and ring[row + w + x]):
                    nxt[row + x] = 1
                    r, g, b, a = px[x, y]
                    spill = min(r, b) - g
                    if spill > 0:
                        px[x, y] = (r - spill, g, b - spill, a)
        ring = nxt
    return im


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sheet = Image.open(os.path.expanduser(sys.argv[1])).convert("RGB")
    name = sys.argv[2]
    w, h = sheet.size
    dx, dy = round(w / 2 * INSET), round(h / 2 * INSET)
    cells = [
        sheet.crop((x0 + dx, y0 + dy, x0 + w // 2 - dx, y0 + h // 2 - dy))
        for (x0, y0) in ((0, 0), (w // 2, 0), (0, h // 2), (w // 2, h // 2))
    ]
    sprites = []
    for cell in cells:
        keyed = key_magenta(cell)
        bbox = keyed.getchannel("A").point(lambda v: 255 if v > 24 else 0).getbbox()
        if bbox is None:
            sys.exit(f"{name}: bo'sh yacheyka")
        sprites.append(keyed.crop(bbox))
    cw = max(s.width for s in sprites)
    ch = max(s.height for s in sprites)
    scale = min(1.0, MAX_H / ch)
    os.makedirs(OUT_DIR, exist_ok=True)
    for expr, s in zip(EXPRESSIONS, sprites):
        canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
        canvas.paste(s, ((cw - s.width) // 2, ch - s.height), s)
        if scale < 1.0:
            canvas = canvas.resize((round(cw * scale), round(ch * scale)), Image.LANCZOS)
        dst = os.path.join(OUT_DIR, f"{name}_{expr}.webp")
        canvas.save(dst, "WEBP", quality=88, method=6)
        print(f"  ✓ {os.path.relpath(dst, ROOT)}  {canvas.size}  {os.path.getsize(dst) // 1024} KB")


if __name__ == "__main__":
    main()
