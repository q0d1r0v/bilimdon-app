#!/usr/bin/env python3
"""Gemini (gemini.google.com → Tools → «Create music», Instrumental,
Standard) da yaratilgan fon musiqasini ilovaga tayyorlaydi.

Quvur:
  1. Gemini'da trek yaratiladi → yuklab olish → «Audio only (MP3)».
  2. python3 tools/prepare_music.py <trek.mp3> <map|game>
     → GStreamer bilan 44100 Hz stereo PCM → bosh/oxirdagi jimlikni kesish
       → oxirgi XFADE soniya boshiga «crossfade» qilinadi (loop choki
       eshitilmaydi) → eski sintez musiqa RMS balandligiga moslash, pik
       ≤ -1.5 dBFS → 128 kbps MP3: `assets/audio/music/music_<nom>.mp3`.

TALAB: `gst-launch-1.0` (mpg123/decodebin, lamemp3enc, wavparse).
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
XFADE = 2.5  # s — loop choki uchun crossfade
TARGET_RMS_DB = {"map": -16.0, "game": -15.0}
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_DIR = os.path.join(ROOT, "assets", "audio", "music")


def gst(*args: str) -> None:
    subprocess.run(["gst-launch-1.0", "-q", *args], check=True)


def decode(src: str, dst_wav: str) -> None:
    gst("filesrc", f"location={src}", "!", "decodebin", "!", "audioconvert",
        "!", "audioresample", "!",
        f"audio/x-raw,format=S16LE,rate={SR},channels=2", "!", "wavenc", "!",
        "filesink", f"location={dst_wav}")


def encode_mp3(src_wav: str, dst: str) -> None:
    gst("filesrc", f"location={src_wav}", "!", "wavparse", "!", "audioconvert",
        "!", "lamemp3enc", "target=bitrate", "bitrate=128", "cbr=true", "!",
        "filesink", f"location={dst}")


def main() -> None:
    if len(sys.argv) != 3 or sys.argv[2] not in TARGET_RMS_DB:
        sys.exit(__doc__)
    src, name = os.path.expanduser(sys.argv[1]), sys.argv[2]
    with tempfile.TemporaryDirectory() as tmp:
        raw = os.path.join(tmp, "raw.wav")
        decode(src, raw)
        with wave.open(raw) as w:
            pcm = array.array("h", w.readframes(w.getnframes()))
        frames = len(pcm) // 2

        # 1) Bosh/oxirdagi jimlik (|x| < -50 dBFS) kesiladi.
        thr = int(32768 * 10 ** (-50 / 20))

        def loud(i: int) -> bool:
            return abs(pcm[2 * i]) > thr or abs(pcm[2 * i + 1]) > thr

        a = 0
        while a < frames and not loud(a):
            a += 1
        b = frames - 1
        while b > a and not loud(b):
            b -= 1
        x = [v / 32768 for v in pcm[2 * a:2 * (b + 1)]]
        n = len(x) // 2

        # 2) Loop choki: oxirgi XFADE soniya boshiga aralashtiriladi va
        #    kesib tashlanadi → trek oxiri boshiga uzluksiz ulanadi.
        f = int(XFADE * SR)
        out = x[: 2 * (n - f)]
        for i in range(f):
            t = i / f
            gin, gout = math.sin(t * math.pi / 2), math.cos(t * math.pi / 2)
            for c in (0, 1):
                out[2 * i + c] = (x[2 * i + c] * gin
                                  + x[2 * (n - f + i) + c] * gout)

        # 3) Balandlik: RMS → maqsad, pik ≤ -1.5 dBFS.
        rms = math.sqrt(sum(v * v for v in out) / len(out)) or 1e-9
        gain = 10 ** (TARGET_RMS_DB[name] / 20) / rms
        peak = max(abs(v) for v in out) * gain
        limit = 10 ** (-1.5 / 20)
        if peak > limit:
            gain *= limit / peak
        pcm_out = array.array(
            "h", (max(-32767, min(32767, int(v * gain * 32767))) for v in out))

        mid = os.path.join(tmp, "out.wav")
        with wave.open(mid, "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes(pcm_out.tobytes())
        os.makedirs(OUT_DIR, exist_ok=True)
        dst = os.path.join(OUT_DIR, f"music_{name}.mp3")
        encode_mp3(mid, dst)
    secs = len(pcm_out) / 2 / SR
    print(f"  ✓ {os.path.relpath(dst, ROOT)}  {secs:.1f}s  "
          f"gain {20 * math.log10(gain):+.1f} dB  "
          f"{os.path.getsize(dst) // 1024} KB")


if __name__ == "__main__":
    main()
