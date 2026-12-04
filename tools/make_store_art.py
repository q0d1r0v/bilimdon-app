#!/usr/bin/env python3
"""Google Play do'kon rasmlarini yasaydi (yangi Gemini dizayni bilan).

Kirish: ilovaning haqiqiy ekran rasmlari (1236×2676) — ularni vaqtinchalik
widget test render qiladi (SHOT_LANG=en), papka 1-argument.
Chiqish `store/`:
  screenshot_1..6_*.png   1080×1920 — telefon (sarlavha + telefon ramkasi)
  tablet_1..6_*.png       1920×1080 → 16:9 planshet (sarlavha + ikki telefon)
  ios/iphone63_*.png      1206×2622 — App Store iPhone 6.3" (majburiy slot)
  ios/iphone65_*.png      1284×2778 — App Store iPhone 6.5"
  ios/ipad_*.png          2064×2752 — App Store iPad 13" (SHOT_TAG=ipad,
                          SHOT_W=1032 SHOT_H=1376 SHOT_DPR=2 bilan render)
  feature_graphic.png     1024×500
  play_icon_512.png       512×512

Ishlatish: python3 tools/make_store_art.py <shots_dir>
TALAB: Pillow.
"""

from __future__ import annotations

import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STORE = os.path.join(ROOT, "store")
FONT = os.path.join(ROOT, "assets", "fonts", "Fredoka-Bold.ttf")
FONT_MED = os.path.join(ROOT, "assets", "fonts", "Fredoka-Medium.ttf")
MASCOT = os.path.join(ROOT, "assets", "brand", "mascot_src.png")
BG = os.path.join(ROOT, "assets", "images", "ui", "game_bg.webp")

# (fayl, ekran, sarlavha, izoh, fon gradienti yuqori→past)
SLIDES = [
    ("1_map", "2_map", "Learn math\non a happy farm!",
     "Counting, adding and more for ages 4–8",
     ((86, 182, 247), (166, 222, 255))),
    ("2_game", "3_game", "Tap the right\nanswer!",
     "Fun questions with cute farm friends",
     ((255, 176, 59), (255, 216, 120))),
    ("3_contents", "5_contents", "36 levels\nin 6 chapters",
     "Count, add, subtract and multiply",
     ((94, 190, 86), (170, 226, 120))),
    ("4_stickers", "7_stickers", "Collect 36\ncute stickers",
     "A reward for every level you finish",
     ((242, 112, 150), (255, 182, 196))),
    ("5_shop", "4_shop", "Earn coins,\nget boosters",
     "Hints, extra hearts and farm decorations",
     ((150, 112, 230), (198, 176, 255))),
    ("6_splash", "1_splash", "No ads.\nWorks offline.",
     "Safe for kids — no data collected",
     ((44, 150, 214), (120, 200, 245))),
]


def gradient(size, top, bottom):
    w, h = size
    g = Image.new("RGB", (1, h))
    for y in range(h):
        t = y / max(1, h - 1)
        g.putpixel((0, y), tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)))
    return g.resize((w, h)).convert("RGBA")


def sparkles(img, seed):
    """Yumshoq oq doirachalar — fon jonliroq."""
    import random
    rnd = random.Random(seed)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    w, h = img.size
    for _ in range(14):
        r = rnd.randint(int(w * .02), int(w * .09))
        x, y = rnd.randint(-r, w), rnd.randint(-r, h)
        d.ellipse((x, y, x + r, y + r), fill=(255, 255, 255, rnd.randint(18, 40)))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(4)))


def phone(screen: Image.Image, width: int, tablet: bool = False) -> Image.Image:
    """Ekran → yumaloq burchakli telefon/planshet ramkasi + soya."""
    bez = round(width * (.025 if tablet else .035))
    sw = width - 2 * bez
    sh = round(screen.height * sw / screen.width)
    scr = screen.convert("RGBA").resize((sw, sh), Image.LANCZOS)
    H = sh + 2 * bez
    rad = round(width * (.055 if tablet else .12))
    pad = round(width * .08)
    out = Image.new("RGBA", (width + 2 * pad, H + 2 * pad), (0, 0, 0, 0))
    sh_layer = Image.new("RGBA", out.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh_layer).rounded_rectangle(
        (pad, pad + round(width * .03), pad + width, pad + H + round(width * .03)),
        rad, fill=(20, 30, 60, 110))
    out.alpha_composite(sh_layer.filter(ImageFilter.GaussianBlur(width * .035)))
    body = Image.new("RGBA", (width, H), (0, 0, 0, 0))
    ImageDraw.Draw(body).rounded_rectangle((0, 0, width - 1, H - 1), rad,
                                           fill=(28, 32, 44, 255))
    ImageDraw.Draw(body).rounded_rectangle((3, 3, width - 4, H - 4), rad - 3,
                                           outline=(70, 78, 96, 255), width=3)
    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, sw - 1, sh - 1),
                                           rad - bez, fill=255)
    body.paste(scr, (bez, bez), mask)
    out.alpha_composite(body, (pad, pad))
    return out


def text_block(img, xy, title, sub, size, anchor_center=True, max_w=None):
    d = ImageDraw.Draw(img)
    ft = ImageFont.truetype(FONT, size)
    fs = ImageFont.truetype(FONT_MED, round(size * .42))
    x, y = xy
    lines = title.split("\n")
    lh = round(size * 1.08)
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    for i, line in enumerate(lines):
        anchor = "ma" if anchor_center else "la"
        sd.text((x, y + i * lh + round(size * .06)), line, font=ft,
                fill=(20, 40, 80, 120), anchor=anchor)
    img.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(size * .06)))
    for i, line in enumerate(lines):
        anchor = "ma" if anchor_center else "la"
        d.text((x, y + i * lh), line, font=ft, fill="white", anchor=anchor)
    yy = y + len(lines) * lh + round(size * .22)
    anchor = "ma" if anchor_center else "la"
    # Izoh — oq «tabletka» ichida.
    bbox = d.textbbox((x, yy), sub, font=fs, anchor=anchor)
    px, py = round(size * .32), round(size * .16)
    d.rounded_rectangle((bbox[0] - px, bbox[1] - py, bbox[2] + px, bbox[3] + py),
                        (bbox[3] - bbox[1]) // 2 + py, fill=(255, 255, 255, 235))
    d.text((x, yy), sub, font=fs, fill=(60, 70, 95), anchor=anchor)
    return bbox[3] + py


def main(shots: str) -> None:
    mascot = Image.open(MASCOT).convert("RGBA")
    mascot = mascot.crop(mascot.getbbox())
    os.makedirs(STORE, exist_ok=True)
    for f in os.listdir(STORE):
        if f.startswith(("screenshot_", "tablet_")) and f.endswith(".png"):
            os.remove(os.path.join(STORE, f))
    ios_dir = os.path.join(STORE, "ios")
    if os.path.isdir(ios_dir):
        for f in os.listdir(ios_dir):
            if f.endswith(".png"):
                os.remove(os.path.join(ios_dir, f))

    for i, (name, shot, title, sub, (top, bot)) in enumerate(SLIDES):
        screen = Image.open(os.path.join(shots, f"en_{shot}.png"))

        # --- Telefon 1080×1920 ---
        W, H = 1080, 1920
        img = gradient((W, H), top, bot)
        sparkles(img, i)
        bottom = text_block(img, (W // 2, 120), title, sub, 104)
        ph = phone(screen, 800)
        img.alpha_composite(ph, ((W - ph.width) // 2, bottom + 10))
        if i == 0:
            m = mascot.resize((330, round(mascot.height * 330 / mascot.width)),
                              Image.LANCZOS)
            img.alpha_composite(m, (W - m.width + 30, H - m.height + 10))
        img.convert("RGB").save(os.path.join(STORE, f"screenshot_{name}.png"))

        # --- Planshet 1920×1080 (16:9) ---
        TW, TH = 1920, 1080
        t = gradient((TW, TH), top, bot)
        sparkles(t, 100 + i)
        text_block(t, (110, 330), title, sub, 112, anchor_center=False)
        ph2 = phone(screen, 600)
        t.alpha_composite(ph2, (TW - ph2.width - 150, 70))
        if i == 0:
            m = mascot.resize((300, round(mascot.height * 300 / mascot.width)),
                              Image.LANCZOS)
            t.alpha_composite(m, (TW - ph2.width - 150 - m.width + 90,
                                  TH - m.height + 20))
        t.convert("RGB").save(os.path.join(STORE, f"tablet_{name}.png"))

        # --- App Store: iPhone 6.9" 1320×2868 va iPad 13" 2064×2752 ---
        for kind, (W, H), tsize, pw, tablet in (
                ("iphone", (1320, 2868), 128, 1080, False),
                ("ipad", (2064, 2752), 150, 1640, True)):
            src = os.path.join(shots, f"{'en' if kind == 'iphone' else 'ipad'}_{shot}.png")
            img = gradient((W, H), top, bot)
            sparkles(img, 200 + i)
            bottom = text_block(img, (W // 2, round(H * .06)), title, sub, tsize)
            dev = phone(Image.open(src), pw, tablet=tablet)
            img.alpha_composite(dev, ((W - dev.width) // 2, bottom + 20))
            if i == 0:
                mw = round(W * .3)
                m = mascot.resize((mw, round(mascot.height * mw / mascot.width)),
                                  Image.LANCZOS)
                img.alpha_composite(m, (W - m.width + 20, H - m.height + 10))
            os.makedirs(os.path.join(STORE, "ios"), exist_ok=True)
            img = img.convert("RGB")
            if kind == "ipad":
                img.save(os.path.join(STORE, "ios", f"ipad_{name}.png"))
                continue
            # App Store Connect iPhone slotlari 1320×2868 ni qabul qilmaydi →
            # balandlik bo'yicha moslab, yon tomonlardan teng kesamiz.
            for tag, (w, h) in (("63", (1206, 2622)), ("65", (1284, 2778))):
                k = max(w / W, h / H)
                r = img.resize((round(W * k), round(H * k)), Image.LANCZOS)
                x = (r.width - w) // 2
                r.crop((x, 0, x + w, h)).save(
                    os.path.join(STORE, "ios", f"iphone{tag}_{name}.png"))

    # --- Feature graphic 1024×500 ---
    bg = Image.open(BG).convert("RGBA")
    k = 1024 / bg.width
    bg = bg.resize((1024, round(bg.height * k)), Image.LANCZOS)
    top = round(bg.height * .08)
    fg = bg.crop((0, top, 1024, top + 500))
    m = mascot.resize((round(mascot.width * 430 / mascot.height), 430), Image.LANCZOS)
    fg.alpha_composite(m, (60, 50))
    d = ImageDraw.Draw(fg)
    ft = ImageFont.truetype(FONT, 104)
    fs = ImageFont.truetype(FONT_MED, 40)
    cx = 60 + m.width + (1024 - 60 - m.width) // 2
    sh = Image.new("RGBA", fg.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((cx, 150 + 6), "Bilimdon", font=ft,
                            fill=(20, 60, 110, 140), anchor="ma")
    fg.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d.text((cx, 150), "Bilimdon", font=ft, fill="white", anchor="ma")
    sub = "Fun math for kids 4–8"
    bb = d.textbbox((cx, 290), sub, font=fs, anchor="ma")
    d.rounded_rectangle((bb[0] - 26, bb[1] - 14, bb[2] + 26, bb[3] + 14), 34,
                        fill=(255, 255, 255, 240))
    d.text((cx, 290), sub, font=fs, fill=(60, 70, 95), anchor="ma")
    fg.convert("RGB").save(os.path.join(STORE, "feature_graphic.png"))

    # --- Ikonka 512 ---
    Image.open(os.path.join(ROOT, "assets", "brand", "icon_ios.png")).convert(
        "RGB").resize((512, 512), Image.LANCZOS).save(
        os.path.join(STORE, "play_icon_512.png"), optimize=True)
    print("  ✓ store/: Play (6 telefon + 6 planshet), App Store (iPhone 6.3\"/6.5\", iPad 13\"), feature graphic, ikonka")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
