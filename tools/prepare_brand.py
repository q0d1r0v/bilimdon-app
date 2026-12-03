#!/usr/bin/env python3
"""Ilova ikonkasi va splash rasmlarini ilovaning O'Z Gemini rasmlaridan
yig'adi (ferma uslubi bilan bir xil):

  * fon — `assets/images/ui/game_bg.webp` (osmon, bulut, tepaliklar, o'tloq);
  * maskot — Gemini'da chizilgan quvnoq sigir boshi va 1 (qizil) · 2 (ko'k)
    · 3 (yashil) yaltiroq sharlar (`assets/brand/mascot_src.png`, magenta
    fon `prepare_sprites.key_magenta` bilan olingan). Fayl bo'lmasa —
    sigir sprite'i va daraja tugmalaridan yig'iladi.

Chiqish (`pubspec.yaml` dagi flutter_launcher_icons / flutter_native_splash
shu fayllarni ishlatadi):
  assets/brand/icon_ios.png         1024² — fon + katta maskot (iOS, eski Android)
  assets/brand/icon_full.png        1024² — fon + maskot (Android adaptiv fon)
  assets/brand/icon_foreground.png  1024² — shaffof maskot, Android 12 splash
                                    doirasiga sig'adigan o'lchamda
  assets/brand/splash_mark.png      1440×800 — shaffof maskot (OS splash)
  assets/images/ui/mascot.webp      ilova ichidagi splash sahnasi uchun

Ishlatish:  python3 tools/prepare_brand.py
So'ng:      dart run flutter_launcher_icons && dart run flutter_native_splash:create
TALAB: Pillow.
"""

from __future__ import annotations

import colorsys
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UI = os.path.join(ROOT, "assets", "images", "ui")
BRAND = os.path.join(ROOT, "assets", "brand")
FONT = os.path.join(ROOT, "assets", "fonts", "Fredoka-Bold.ttf")
S = 1024


def hue_shift(im: Image.Image, deg: float) -> Image.Image:
    """Faqat to'yingan (yashil) piksellarning rangini aylantiradi — oq yalt
    va jigarrang kontur o'zgarmaydi."""
    im = im.convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if not a:
                continue
            h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if s > .25 and .15 < h < .5:  # yashil oralig'i
                h = (h + deg / 360) % 1
                r2, g2, b2 = colorsys.hls_to_rgb(h, l, s)
                px[x, y] = (int(r2 * 255), int(g2 * 255), int(b2 * 255), a)
    return im


def ball(src: Image.Image, n: int, size: int) -> Image.Image:
    """Yaltiroq shar + oq raqam (yumshoq to'q soya bilan)."""
    b = src.resize((size, size), Image.LANCZOS)
    font = ImageFont.truetype(FONT, int(size * .58))
    text = str(n)
    d = ImageDraw.Draw(b)
    box = d.textbbox((0, 0), text, font=font)
    tx = (size - (box[2] - box[0])) / 2 - box[0]
    ty = (size - (box[3] - box[1])) / 2 - box[1] - size * .05
    shadow = Image.new("RGBA", b.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).text((tx, ty + size * .035), text, font=font,
                                fill=(60, 25, 10, 150))
    b.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(size * .012)))
    ImageDraw.Draw(b).text((tx, ty), text, font=font, fill=(255, 255, 255, 255))
    return b


def mascot() -> Image.Image:
    """Gemini maskoti (sigir boshi + 1·2·3 sharlar), magenta fon olingan:
    `assets/brand/mascot_src.png`. Bo'lmasa — sprite + tugmalardan yig'iladi."""
    src = os.path.join(BRAND, "mascot_src.png")
    if os.path.exists(src):
        im = Image.open(src).convert("RGBA")
        return im.crop(im.getbbox())
    return assembled_mascot()


def assembled_mascot() -> Image.Image:
    """Zaxira: shaffof maskot klasteri sprite va tugma rasmlaridan."""
    cow = Image.open(os.path.join(ROOT, "assets", "images", "animals",
                                  "cow_happy.webp")).convert("RGBA")
    cw = 470
    cow = cow.resize((cw, round(cow.height * cw / cow.width)), Image.LANCZOS)
    done = Image.open(os.path.join(UI, "node_done.webp")).convert("RGBA")
    red = Image.open(os.path.join(UI, "node_active.webp")).convert("RGBA")
    blue = hue_shift(done, 95)
    bs = 200
    balls = [ball(red, 1, bs), ball(blue, 2, bs), ball(done, 3, bs)]
    gap = -14
    row_w = bs * 3 + gap * 2
    W = max(cw, row_w) + 20
    H = cow.height + int(bs * .62)
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out.alpha_composite(cow, ((W - cw) // 2, 0))
    x0 = (W - row_w) // 2
    y0 = H - bs
    for i, b in enumerate(balls):
        # O'rtadagi shar biroz yuqoriroq — quvnoq «to'lqin».
        dy = -18 if i == 1 else 0
        out.alpha_composite(b, (x0 + i * (bs + gap), y0 + dy))
    return out.crop(out.getbbox())


def fit(im: Image.Image, box: int) -> Image.Image:
    k = box / max(im.size)
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)


def centered(canvas: tuple[int, int], im: Image.Image, dy: int = 0) -> Image.Image:
    out = Image.new("RGBA", canvas, (0, 0, 0, 0))
    out.alpha_composite(im, ((canvas[0] - im.width) // 2,
                             (canvas[1] - im.height) // 2 + dy))
    return out


def main() -> None:
    m = mascot()

    # 1) To'liq ikonka: fon kvadrati (osmon + ufq + o'tloq) + maskot.
    bg = Image.open(os.path.join(UI, "game_bg.webp")).convert("RGBA")
    side = bg.width
    top = int(bg.height * .14)
    bg = bg.crop((0, top, side, top + side)).resize((S, S), Image.LANCZOS)
    # Adaptiv ikonka doirasi ~61% — maskot markaziy 640px ichida.
    # Android adaptiv FON: launcher doira/squircle bilan markaziy ~2/3 ni
    # ko'rsatadi → maskot kichikroq, to'liq ko'rinadi.
    full = bg.copy()
    full.alpha_composite(centered((S, S), fit(m, 560), dy=6))
    full.convert("RGB").save(os.path.join(BRAND, "icon_full.png"))
    # iOS (+ eski Android) — kvadrat ikonka, maskot katta.
    ios = bg.copy()
    ios.alpha_composite(centered((S, S), fit(m, 800), dy=30))
    ios.convert("RGB").save(os.path.join(BRAND, "icon_ios.png"))

    # 2) Android 12 splash: ikonka 2/3 doira bilan kesiladi → kichikroq.
    centered((S, S), fit(m, 540)).save(
        os.path.join(BRAND, "icon_foreground.png"))

    # 3) Klassik OS splash belgisi.
    centered((1440, 800), fit(m, 720)).save(
        os.path.join(BRAND, "splash_mark.png"))

    # 4) Ilova ichidagi splash sahnasi uchun.
    fit(m, 640).save(os.path.join(UI, "mascot.webp"), "WEBP", quality=90,
                     method=6)
    print("  ✓ icon_full, icon_foreground, splash_mark, ui/mascot.webp")


if __name__ == "__main__":
    main()
