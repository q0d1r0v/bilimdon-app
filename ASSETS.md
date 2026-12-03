# Asset manbalari (provenance)

## Shriftlar

| Fayl | Manba | Litsenziya |
|---|---|---|
| assets/fonts/Fredoka-*.ttf (4 vazn) | Google Fonts (fonts.gstatic.com, v17) | SIL OFL 1.1 — tijoriy foydalanish OK |
| assets/fonts/Nunito-*.ttf (4 vazn) | Google Fonts (fonts.gstatic.com, v32) | SIL OFL 1.1 |

Eslatma: Fredoka'da kirill va U+02BB glifi YO'Q (tekshirilgan) — ruscha Nunito
bilan, o'zbekcha apostrof U+2019 bilan yoziladi.

## Audio (22 fayl) — 3 manba

### UI + o'yin tovushlari (15 fayl) — ElevenLabs Sound Effects v3, `tools/prepare_elevenlabs_sfx.py`
elevenlabs.io/app/sound-effects da yaratilgan (promptlar va tanlangan variant
skriptdagi `PROMPTS` da). Quvur: 4 variant yuklash → GStreamer bilan 16-bit mono
44100 WAV → bosh jimlik kesiladi, uzunlik cheklanadi + fade, balandlik moslanadi.

⚠️ **LITSENZIYA:** hozirgi fayllar ElevenLabs **Free** tarifida yaratilgan —
Free tarifda tijoriy foydalanish YO'Q. Do'konga chiqarishdan OLDIN paid (Starter+)
tarifda shu promptlar bilan qayta yaratib, skriptni qayta ishga tushirish SHART.

| Fayl | Qayerda |
|---|---|
| sfx/tap, card_slide, whoosh, thunk, tick | UI tovushlari |
| sfx/correct, wrong | javob feedbacki |
| sfx/coin, star, win, unlock | mukofot tovushlari |
| sfx/streak | ketma-ket 3/6/9… to'g'ri javob (correct o'rniga) + qo'shimcha konfetti |
| sfx/confetti | streak va daraja yakuni |
| sfx/level_start | daraja boshlanishi |
| sfx/pop | yangi savol chiqishi |

### Musiqa (2 fayl) — sintez, `tools/gen_audio.py`
Sof Python stdlib bilan **protsedura orqali sintez**, manba YO'Q → **CC0**.
(ElevenLabs Music Free tarifda yuklab bo'lmaydi — paid tarifga o'tgach almashtiriladi.)

| Fayl | Tavsif |
|---|---|
| music/music_map.mp3 | **TINCH** menyu treki — Gemini «Create music» (Instrumental): ukulele, glokenshpil, marimba, ~95 BPM, ~2:48, 128 kbps. Loop choki crossfade bilan (`tools/prepare_music.py`) |
| music/music_game.mp3 | **QUVNOQ** o'yin treki — Gemini «Create music» (Instrumental): ukulele, pizzikato, ksilofon, bongo, ~112 BPM, ~2:56, 128 kbps |

### Hayvon ovozlari (5 fayl) — REAL yozuvlar, `tools/prepare_animal_sounds.py`
Real CC0 yozuvlar, **BigSoundBank** (bigsoundbank.com/licenses.html — CC0,
"Nothing is mandatory", attribution shart emas). Quvur: OGG (to'g'ridan-to'g'ri) →
`gst-launch-1.0` bilan 16-bit mono 44100 WAV → sof Python bilan birinchi toza
chaqiruvni ajratish + yumshoq normalizatsiya + chekka fade. Regeneratsiya:
`python3 tools/prepare_animal_sounds.py` (internet + gstreamer kerak).

| Fayl | Manba (BigSoundBank) | Litsenziya |
|---|---|---|
| sfx/cow_moo | #2382 "Cow moos 2" | CC0 |
| sfx/pig_oink | #1658 "Grumpy pig 1" | CC0 |
| sfx/sheep_baa | #2343 "Sheep 1" | CC0 |
| sfx/chicken_cluck | #0453 "Annoyed hen" | CC0 |
| sfx/chick_cheep | #0431 "Chick chirp" | CC0 |

## Grafika

UI (tugmalar, kartalar, xarita, sahna) kodda chizilgan (Container/BoxDecoration/
CustomPainter), manba: tasdiqlangan Claude Design prototipi (DESIGN_SPEC.md).

Rasmlar — Google Gemini ilovasi (gemini.google.com/app), 2026-12-03:

| Papka | Soni | Tayyorlash |
|---|---|---|
| `assets/images/chapters/` | 6 bob muqovasi (960x540) | qo'lda kesilgan |
| `assets/images/onboarding/` | 1 fon (1080x1920) | qo'lda kesilgan |
| `assets/images/animals/` | 11 to'plam × 4 ifoda (idle/blink/happy/sad) | `tools/prepare_sprites.py` (2x2 varaq, magenta fon) |
| `assets/images/stickers/` | 36 stiker (256x256) | `tools/prepare_stickers.py` (6 talik varaq, magenta fon) |
| `assets/images/map/` | 6 bob o'tloq foni (780x1000) | `tools/prepare_map_ground.py` (3:4 plita, o't rangi palitraga moslanadi) |
| `assets/images/ui/` | daraja tugmalari (yashil/qizil/yog'och+qulf), yog'och taxtalar, xarita osmoni (`sky_header` — ko'zgu nusxa), o'yin ekrani foni, 16 ta `ic_*` ikonka (nav, power-up, bezak, tanga/yulduz/yurak, sandiq, albom; kodda `ArtImage`) | `tools/prepare_ui_art.py` (magenta varaq) + Pillow (osmon/fon) |

Hayvon spraytlari `AnimalArt.available` (lib/characters/sprite_animal.dart)
ro'yxatida bo'lsa ishlatiladi; rasm yuklanmasa — kodda chizilgan personaj
(fallback). Testlar `AnimalArt.useSprites = false` bilan chizilgan
personajlarni tekshiradi.
