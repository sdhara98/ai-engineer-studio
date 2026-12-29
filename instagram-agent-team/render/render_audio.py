#!/usr/bin/env python3
"""Generate 48kHz 16-bit stereo cinema SFX WAV for EP01 v3 (32.00s)."""

import math
import os
import random
import struct
import wave

SR = 48000
DUR = 32.0
N_SAMPLES = int(SR * DUR)


def pink_noise_series(n, seed=42):
    rng = random.Random(seed)
    out = [0.0] * n
    b0 = b1 = b2 = b3 = b4 = b5 = b6 = 0.0
    for i in range(n):
        w = rng.uniform(-1.0, 1.0)
        b0 = 0.99886 * b0 + w * 0.0555179
        b1 = 0.99332 * b1 + w * 0.0750759
        b2 = 0.96900 * b2 + w * 0.1538520
        b3 = 0.86650 * b3 + w * 0.3104856
        b4 = 0.55000 * b4 + w * 0.5329522
        b5 = -0.7616 * b5 - w * 0.0168980
        out[i] = (b0 + b1 + b2 + b3 + b4 + b5 + b6 + w * 0.5362) * 0.09
        b6 = w * 0.115926
    return out


def add_impact(L, R, t0, f_start, f_end, dur, amp, heavy=False):
    i0 = int(t0 * SR)
    n = int((dur + 0.1) * SR)
    phase = p_phase = 0.0
    rng = random.Random(int(t0 * 1000) + 7)
    for k in range(n):
        idx = i0 + k
        if idx >= N_SAMPLES:
            break
        u = k / SR
        frac = min(1.0, u / dur)
        freq = f_start * ((f_end / f_start) ** frac)
        phase += 2.0 * math.pi * freq / SR
        env = min(1.0, u / 0.005) * math.exp(-u / (dur * 0.42))
        s = math.tanh(math.sin(phase) * 2.2) * amp * env
        if heavy and u < 0.07:
            pf = 160.0 * ((48.0 / 160.0) ** min(1.0, u / 0.055))
            p_phase += 2.0 * math.pi * pf / SR
            s += math.sin(p_phase) * amp * 0.55 * math.exp(-u / 0.018)
            if u < 0.024:
                s += rng.uniform(-1.0, 1.0) * 0.12 * math.exp(-u / 0.006)
        L[idx] += s
        R[idx] += s


def add_whoosh(L, R, pink, t0, dur=0.18, pan_dir=1.0, amp=0.34, latch_freq=1500.0):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    y1 = y2 = l_phase = 0.0
    for k in range(n):
        idx = i0 + k
        if idx >= N_SAMPLES:
            break
        u = k / n
        fc = 220.0 + 1850.0 * math.sin(u * math.pi) ** 1.4
        w0 = 2.0 * math.pi * fc / SR
        x = pink[(idx + k * 3) % len(pink)]
        y1 += w0 * (x - y1)
        y2 += (w0 * 0.7) * (y1 - y2)
        sig = (y1 - y2) * (math.sin(u * math.pi) ** 1.15) * amp * 3.8
        pan = 0.5 + 0.42 * pan_dir * (u * 2.0 - 1.0)
        L[idx] += sig * (1.0 - pan * 0.5)
        R[idx] += sig * (0.5 + pan * 0.5)
        if u >= 0.88:
            lu = (k / SR) - (dur * 0.88)
            lf = latch_freq * (0.42 ** min(1.0, lu / 0.018))
            l_phase += 2.0 * math.pi * lf / SR
            ks = math.sin(l_phase) * 0.14 * math.exp(-lu / 0.007)
            L[idx] += ks
            R[idx] += ks


def add_dm9_pad(L, R, t0, dur=3.2, amp=0.08):
    i0 = int(t0 * SR)
    n = int(dur * SR)
    freqs = [146.83, 220.00, 261.63, 329.63]
    lpL = lpR = 0.0
    for k in range(n):
        idx = i0 + k
        if idx >= N_SAMPLES:
            break
        u = k / n
        t = k / SR
        env = min(1.0, t / 0.4) * math.exp(-max(0.0, t - 0.7) / 1.25)
        sL = sR = 0.0
        for j, f in enumerate(freqs):
            det = (j - 1.5) * 0.35
            sL += math.sin(2 * math.pi * (f + det) * t) + 0.3 * math.sin(4 * math.pi * (f + det) * t)
            sR += math.sin(2 * math.pi * (f - det) * t) + 0.3 * math.sin(4 * math.pi * (f - det) * t)
        fc = 340.0 + 1150.0 * math.sin(u * math.pi)
        a = min(0.95, 2 * math.pi * fc / SR)
        lpL += a * (sL * 0.25 - lpL)
        lpR += a * (sR * 0.25 - lpR)
        L[idx] += lpL * env * amp
        R[idx] += lpR * env * amp


def apply_dark_reverb(L, R):
    taps = [(int(0.023 * SR), 0.14), (int(0.041 * SR), 0.10), (int(0.067 * SR), 0.07), (int(0.103 * SR), 0.045)]
    outL, outR = L[:], R[:]
    for d, g in taps:
        for i in range(d, N_SAMPLES):
            outL[i] += R[i - d] * g
            outR[i] += L[i - d] * g
    return outL, outR


def main():
    out_dir = os.path.dirname(os.path.abspath(__file__))
    out_wav = os.path.join(out_dir, "ep01-sfx-master.wav")
    L, R = [0.0] * N_SAMPLES, [0.0] * N_SAMPLES
    pink = pink_noise_series(SR * 4)

    step = 0
    while True:
        t = step * 0.51724
        if t >= DUR - 0.1:
            break
        if not (13.45 <= t <= 13.92):
            is_down = step == 0
            add_impact(L, R, t, 68.0 if is_down else 58.0, 41.0, 0.34 if is_down else 0.16, 0.36 if is_down else (0.17 if t > 27.5 else 0.12), heavy=is_down)
        step += 1

    add_whoosh(L, R, pink, 2.10, 0.24, 1.0, 0.38, 1450.0)
    add_impact(L, R, 2.10, 105.0, 34.0, 0.38, 0.34, heavy=True)
    add_whoosh(L, R, pink, 12.95, 0.55, -1.0, 0.34, 1900.0)
    add_impact(L, R, 14.50, 135.0, 33.0, 0.48, 0.44, heavy=True)
    add_dm9_pad(L, R, 27.50, 3.20, 0.085)

    for i, wt in enumerate([5.05, 7.65, 10.25, 12.95, 17.65, 20.15, 22.55, 24.95, 27.35, 31.30]):
        add_whoosh(L, R, pink, wt, 0.17, 1.0 if i % 2 == 0 else -1.0, 0.34, 1300.0 + i * 110.0)

    L, R = apply_dark_reverb(L, R)

    s0, s1, fade = int(13.50 * SR), int(13.90 * SR), int(0.004 * SR)
    for k in range(fade):
        w = 1.0 - (k / fade)
        L[s0 - fade + k] *= w
        R[s0 - fade + k] *= w
    for i in range(s0, s1):
        L[i] = R[i] = 0.0

    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        buf = bytearray()
        for i in range(N_SAMPLES):
            buf.extend(struct.pack("<hh", int(max(-1.0, min(1.0, math.tanh(L[i] * 1.15))) * 32767), int(max(-1.0, min(1.0, math.tanh(R[i] * 1.15))) * 32767)))
        wf.writeframes(buf)
    print(f"Wrote {out_wav} ({DUR}s @ {SR}Hz stereo)")


if __name__ == "__main__":
    main()
