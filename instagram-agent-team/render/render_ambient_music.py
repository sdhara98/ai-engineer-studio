#!/usr/bin/env python3
"""Generate a clean, warm dark-ambient chord underscore WAV (zero harsh SFX or TTS)."""

import math
import os
import struct
import wave

SR = 48000
DUR = 32.0
N = int(SR * DUR)


def soft_ep_tone(freq, t, dur):
    """Warm filtered electric-piano / felt-pad partial blend."""
    env = min(1.0, t / 0.14) * math.exp(-max(0.0, t - 0.18) / (dur * 0.55))
    # Fundamental + soft 2nd & 3rd harmonics (warm Rhodes character)
    s = (
        math.sin(2 * math.pi * freq * t) * 0.72
        + math.sin(2 * math.pi * freq * 2.0 * t) * 0.18 * math.exp(-t * 1.4)
        + math.sin(2 * math.pi * freq * 3.0 * t) * 0.06 * math.exp(-t * 2.4)
    )
    return s * env


def main():
    out_wav = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ep01-ambient-music.wav")
    L = [0.0] * N
    R = [0.0] * N

    # Minimal moody Dm9 -> Bbmaj7 -> Gm9 -> Asus4 progression aligned to 32s beats
    chords = [
        (0.0,  5.6,  [73.42, 146.83, 220.00, 261.63, 329.63]),  # Dm9
        (5.6,  7.6,  [58.27, 174.61, 220.00, 293.66, 349.23]),  # Bbmaj7
        (13.2, 4.6,  [98.00, 146.83, 233.08, 293.66, 392.00]),  # Gm7 (hits twist cleanly)
        (17.8, 4.9,  [87.31, 174.61, 220.00, 261.63, 329.63]),  # Fmaj7
        (22.7, 4.8,  [65.41, 196.00, 246.94, 293.66, 392.00]),  # C/G lift
        (27.5, 4.5,  [73.42, 146.83, 220.00, 261.63, 329.63]),  # Dm9 resolve -> loop
    ]

    for start_s, dur_s, notes in chords:
        i0 = int(start_s * SR)
        cnt = int(dur_s * SR)
        for k in range(cnt):
            idx = i0 + k
            if idx >= N:
                break
            t = k / SR
            mix_l = mix_r = 0.0
            for j, f in enumerate(notes):
                stagger_t = max(0.0, t - j * 0.035)
                if stagger_t <= 0.0:
                    continue
                val = soft_ep_tone(f, stagger_t, dur_s)
                pan = 0.5 + ((j - 2.0) * 0.12)
                mix_l += val * (1.0 - pan * 0.45)
                mix_r += val * (0.55 + pan * 0.45)
            L[idx] += mix_l * 0.11
            R[idx] += mix_r * 0.11

    # Soft fade in & seamless loop fade out
    fade_in = int(0.08 * SR)
    fade_out = int(0.35 * SR)
    for k in range(fade_in):
        w = k / fade_in
        L[k] *= w
        R[k] *= w
    for k in range(fade_out):
        w = 1.0 - (k / fade_out)
        L[N - fade_out + k] *= w
        R[N - fade_out + k] *= w

    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        buf = bytearray()
        for i in range(N):
            buf.extend(
                struct.pack(
                    "<hh",
                    int(max(-1.0, min(1.0, math.tanh(L[i]))) * 32767),
                    int(max(-1.0, min(1.0, math.tanh(R[i]))) * 32767),
                )
            )
        wf.writeframes(buf)
    print(f"Wrote {out_wav}")


if __name__ == "__main__":
    main()
