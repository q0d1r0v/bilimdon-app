#!/usr/bin/env python3
"""ElevenLabs Sound Effects (v3) dan yaratilgan tovushlarni ilovaga tayyorlaydi.

Nega: sintez UI tovushlari (`gen_audio.py`) oddiy edi → ElevenLabs bilan
boyroq, "jonli" tovushlar. Hayvon ovozlari (CC0, `prepare_animal_sounds.py`)
o'zgarmaydi.

LITSENZIYA: ElevenLabs Free tarifida tijoriy foydalanish YO'Q. Do'konga
chiqarishdan OLDIN paid (Starter+) tarifda shu PROMPTS bilan QAYTA yaratib,
shu skriptni qayta ishga tushirish shart.

Quvur:
  1. elevenlabs.io/app/sound-effects (v3, Auto, 30%) da har PROMPTS uchun
     4 variant → `bilimdon_<nom>_<1..4>.opus` (yoki wav/mp3) sifatida yuklash.
  2. python3 tools/prepare_elevenlabs_sfx.py <yuklangan_papka>
     → GStreamer bilan 16-bit mono 44100 WAV → bosh jimlikni kesish,
       uzunlikni cheklash + fade, eski tovush balandligiga (RMS) moslash,
       pik ≤ -1.5 dBFS → `assets/audio/sfx/<nom>.wav`.

TALAB: `gst-launch-1.0` (opus/ogg plaginlari).
"""

from __future__ import annotations

import array
import math
import os
import subprocess
import sys
import tempfile
import wave

SR = 44100
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SFX_DIR = os.path.join(ROOT, "assets", "audio", "sfx")

# nom -> (prompt, tanlangan variant, maks. uzunlik s, maqsad RMS dBFS)
PROMPTS: dict[str, tuple[str, int, float, float]] = {
    "correct": ("Cheerful correct-answer chime for a kids learning game: bright soft marimba and glockenspiel rising three-note arpeggio with a tiny sparkle at the end, warm, gentle, happy, not loud, clean, no voice", 1, 1.2, -16.0),
    "wrong": ("Gentle 'try again' sound for a kids learning game: soft playful descending two-note wooden boop, friendly and encouraging, not harsh, not a buzzer, short and quiet, no voice", 1, 0.9, -18.0),
    "tap": ("Tiny soft bubble pop click for a kids game button tap, cute, round, satisfying, very short 0.1 seconds, clean, no reverb, no voice", 1, 0.15, -17.0),
    "card_slide": ("Soft cardboard quiz card sliding in onto a wooden table, short gentle swish, cozy, kids game, 0.3 seconds, no voice", 4, 0.35, -20.0),
    "whoosh": ("Soft airy cartoon whoosh for a kids game screen transition, light and smooth, gentle fade out, 0.5 seconds, no voice", 3, 0.5, -20.0),
    "thunk": ("Soft wooden toy block placed down on a table, warm hollow thunk, cute, short, kids game, no voice", 1, 0.3, -17.0),
    "coin": ("Cute bright gold coin collect sound for a kids game, two-note sparkling ding, cheerful, short, no voice", 1, 0.7, -16.0),
    "star": ("Magical twinkle sparkle for earning a star in a kids game, bright glittery chime, short and delightful, no voice", 4, 1.2, -18.0),
    "win": ("Short joyful level complete fanfare for a kids learning game: playful xylophone and soft brass melody ending with a sparkle, happy and warm, about 2 seconds, no voice", 3, 2.0, -15.0),
    "unlock": ("Magical treasure chest unlock for a kids game: soft click then rising shimmering harp glissando, wonder and delight, about 1 second, no voice", 1, 1.4, -16.0),
    "tick": ("Very soft gentle wooden clock tick for a kids game timer, single tick, quiet, short, no voice", 1, 0.15, -22.0),
    # Yangi tovushlar (interaktivlik uchun)
    "confetti": ("Cheerful party popper confetti burst for a kids game celebration, soft pop followed by fluttering paper and twinkly sparkles, happy, about 1.5 seconds, no voice", 2, 1.5, -17.0),
    "streak": ("Rising magical combo sound for answering three in a row in a kids game, quick ascending sparkly glockenspiel run ending in a bright ding, exciting, about 1 second, no voice", 2, 1.0, -17.0),
    "level_start": ("Short playful 'get ready' jingle for starting a level in a kids farm math game: quick soft snare roll then a bright marimba ta-da, about 1.5 seconds, no voice", 2, 1.3, -17.0),
    "pop": ("Cute soft springy boing pop of a cartoon farm animal appearing, bouncy and round, very short, kids game, no voice", 2, 0.6, -19.0),
}

PEAK_LIMIT_DB = -1.5


def decode(src: str, dst: str) -> None:
    subprocess.run(
        [
            "gst-launch-1.0", "-q", "filesrc", f"location={src}", "!", "decodebin", "!",
            "audioconvert", "!", "audioresample", "!",
            f"audio/x-raw,rate={SR},channels=1,format=S16LE", "!", "wavenc", "!",
            "filesink", f"location={dst}",
        ],
        check=True,
    )


def db(x: float) -> float:
    return 20 * math.log10(max(x, 1e-9) / 32768)


def process(samples: array.array, max_len: float, target_rms: float) -> array.array:
    win = int(SR * 0.005)
    # Bosh jimlik (-45 dBFS dan past) kesiladi, 3 ms zaxira qoldiriladi.
    start = 0
    for i in range(0, len(samples), win):
        if db(max(abs(s) for s in samples[i:i + win])) > -45:
            start = max(0, i - int(SR * 0.003))
            break
    # Oxirgi eshitiladigan joy (-50 dBFS).
    end = len(samples)
    for i in range(len(samples) - win, 0, -win):
        if db(max(abs(s) for s in samples[i:i + win])) > -50:
            end = min(len(samples), i + win)
            break
    seg = [float(s) for s in samples[start:end]]
    limit = int(SR * max_len)
    capped = len(seg) > limit
    seg = seg[:limit]
    # Fade-out: kesilgan bo'lsa oxirgi 25%, aks holda 20 ms.
    fade = int(len(seg) * 0.25) if capped else min(len(seg), int(SR * 0.02))
    for k in range(fade):
        seg[len(seg) - fade + k] *= 1 - (k + 1) / fade
    peak = max(abs(s) for s in seg) or 1.0
    rms = math.sqrt(sum(s * s for s in seg) / len(seg)) or 1.0
    gain_db = min(target_rms - db(rms), PEAK_LIMIT_DB - db(peak))
    g = 10 ** (gain_db / 20)
    return array.array("h", (max(-32767, min(32767, int(round(s * g)))) for s in seg))


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("Ishlatish: python3 tools/prepare_elevenlabs_sfx.py <yuklangan_papka>")
    src_dir = sys.argv[1]
    with tempfile.TemporaryDirectory() as tmp:
        for name, (_, pick, max_len, target) in PROMPTS.items():
            src = next(
                (os.path.join(src_dir, f"bilimdon_{name}_{pick}.{ext}") for ext in ("opus", "wav", "mp3")
                 if os.path.exists(os.path.join(src_dir, f"bilimdon_{name}_{pick}.{ext}"))),
                None,
            )
            if src is None:
                print(f"  ! {name}: variant {pick} topilmadi — o'tkazib yuborildi")
                continue
            tmp_wav = os.path.join(tmp, f"{name}.wav")
            decode(src, tmp_wav)
            with wave.open(tmp_wav) as w:
                raw = array.array("h", w.readframes(w.getnframes()))
            out = process(raw, max_len, target)
            dst = os.path.join(SFX_DIR, f"{name}.wav")
            with wave.open(dst, "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(SR)
                w.writeframes(out.tobytes())
            print(f"  ✓ {name}.wav  ({len(out) / SR:.2f}s, variant #{pick})")


if __name__ == "__main__":
    main()
