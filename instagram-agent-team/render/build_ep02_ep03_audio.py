#!/usr/bin/env python3
"""Generate Gemini TTS narration + exact word/phrase sync JSON + 48kHz music beds for EP02 & EP03."""

import argparse
import json
import math
import os
import shutil
import struct
import subprocess
import time
import wave

ROOT = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(ROOT, "gemini_audio_v2")
SR_OUT = 48000

CHORD_SHAPES = {
    "Dm9": [73.42, 146.83, 220.00, 261.63, 329.63],
    "Bbmaj7": [58.27, 174.61, 220.00, 293.66, 349.23],
    "Gm9": [98.00, 146.83, 233.08, 293.66, 440.00],
    "Fmaj7": [87.31, 174.61, 220.00, 261.63, 329.63],
    "C9sus": [65.41, 196.00, 261.63, 293.66, 392.00],
    "Am7": [55.00, 164.81, 220.00, 261.63, 392.00],
}

REELS = {
    "EP02": {
        "duration": 24.0,
        "voice": "sadachbia",
        "pulse_hz": 2.2,
        "twist_at": 15.0,
        "cues_json": os.path.join(ROOT, "ep02_cues.json"),
        "master_wav": os.path.join(AUDIO_DIR, "ep02_master.wav"),
        "music_cues": [
            (0.0, 2.4, "Dm9"),
            (2.4, 3.2, "Am7"),
            (5.6, 4.4, "Fmaj7"),
            (10.0, 5.0, "C9sus"),
            (15.0, 4.2, "Gm9"),
            (19.2, 4.8, "Dm9"),
        ],
        "acts": [
            {
                "id": "ep02_01_hook",
                "style": "urgent, sharp tech creator hook",
                "text": "Your AI endpoint fails at fifty users.",
                "slots": [(0.08, 2.30)],
                "chunks": ["Your AI endpoint", "fails at", "FIFTY USERS."],
            },
            {
                "id": "ep02_02_fail",
                "style": "clear, diagnostic engineering pace",
                "text": "Wait thirty seconds on blocking calls, and workers freeze.",
                "slots": [(2.42, 5.75)],
                "chunks": ["30s blocking calls", "freeze every", "worker pool."],
            },
            {
                "id": "ep02_03_sse",
                "style": "confident, energetic reveal",
                "text": "Fix one: stream Server-Sent Events so tokens start in milliseconds.",
                "slots": [(5.85, 9.95)],
                "chunks": ["Fix 1:", "Stream SSE tokens", "in milliseconds."],
            },
            {
                "id": "ep02_04_fixes23",
                "style": "snappy, disciplined walkthrough",
                "text": "Fix two: cap bursts with Redis limits. <long pause> Fix three: add idempotency keys.",
                "slots": [(10.05, 12.50), (12.60, 15.00)],
                "split_pick": "longest",
                "chunks_per_slot": [
                    ["Fix 2:", "Redis token bucket", "caps bursts."],
                    ["Fix 3:", "Idempotency keys", "stop 3x retries."],
                ],
            },
            {
                "id": "ep02_05_catch",
                "style": "knowing senior engineer emphasis",
                "text": "The catch: open streams hold sockets longer — use async workers.",
                "slots": [(15.10, 19.15)],
                "chunks": ["THE CATCH:", "Open SSE sockets", "need async workers."],
            },
            {
                "id": "ep02_06_cta",
                "style": "warm, punchy closer leading seamlessly forward",
                "text": "Send this to your backend lead before traffic hits prod.",
                "slots": [(19.28, 23.75)],
                "chunks": ["Send to your", "backend lead", "before prod spikes."],
            },
        ],
    },
    "EP03": {
        "duration": 23.0,
        "voice": "alnilam",
        "pulse_hz": 2.0,
        "twist_at": 15.0,
        "cues_json": os.path.join(ROOT, "ep03_cues.json"),
        "master_wav": os.path.join(AUDIO_DIR, "ep03_master.wav"),
        "music_cues": [
            (0.0, 2.4, "Dm9"),
            (2.4, 3.6, "Bbmaj7"),
            (6.0, 4.6, "Fmaj7"),
            (10.6, 4.4, "C9sus"),
            (15.0, 3.8, "Gm9"),
            (18.8, 4.2, "Dm9"),
        ],
        "acts": [
            {
                "id": "ep03_01_hook",
                "style": "firm, direct senior developer warning",
                "text": "Stop parsing JSON from raw LLM text.",
                "slots": [(0.06, 2.75)],
                "chunks": ["Stop parsing", "JSON from", "RAW LLM TEXT."],
            },
            {
                "id": "ep03_02_fail",
                "style": "crisp diagnostic cadence",
                "text": "Polite prompts still leak markdown backticks and crash prod parsers.",
                "slots": [(2.82, 6.12)],
                "chunks": ["Polite prompts leak", "markdown backticks", "and CRASH parsers."],
            },
            {
                "id": "ep03_03_schema",
                "style": "confident, clear technical solution",
                "text": "Fix one: pass a strict schema in response format to guarantee JSON.",
                "slots": [(6.18, 10.52)],
                "chunks": ["Fix 1:", "Enforce response_format", "strict schema."],
            },
            {
                "id": "ep03_04_fixes23",
                "style": "brisk, punchy engineering steps",
                "text": "Fix two: enforce strict tool schemas. <long pause> Fix three: freeze prefixes for prompt caching.",
                "slots": [(10.65, 12.75), (12.88, 14.95)],
                "split_pick": "longest",
                "chunks_per_slot": [
                    ["Fix 2:", "Strict tool", "schema validation."],
                    ["Fix 3:", "Freeze prefix for", "prompt caching."],
                ],
            },
            {
                "id": "ep03_05_catch",
                "style": "emphatic trade-off insight",
                "text": "The catch: giant nested schemas spike latency — keep objects flat.",
                "slots": [(15.05, 18.88)],
                "chunks": ["THE CATCH:", "Nested schemas", "spike latency — stay flat."],
            },
            {
                "id": "ep03_06_cta",
                "style": "sharp, relatable closing line",
                "text": "Send this to the teammate still writing JSON regex.",
                "slots": [(18.88, 22.75)],
                "chunks": ["Send to whoever", "still writes", "JSON REGEX."],
            },
        ],
    },
}


def run_tts_with_retry(text, voice, style, out_wav):
    if os.path.exists(out_wav) and os.path.getsize(out_wav) > 2000:
        return

    models = [
        ("gemini-3.8-flash-tts", True),
        ("gemini-3.8-flash-lite-tts", True),
        ("gemini-3.1-flash-tts-preview", False),
    ]
    for model_name, is_38 in models:
        spoken = text if is_38 else text.replace("<long pause>", "...").replace("<short pause>", ",")
        for attempt in range(3):
            cmd = [
                "gemini-api", "tts", spoken,
                "-m", model_name,
                "-v", voice,
                "--language", "en-US",
                "--out", out_wav,
            ]
            if is_38 and style:
                cmd.extend(["--style", style])
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode == 0 and os.path.exists(out_wav):
                return
            err = (res.stderr or "") + (res.stdout or "")
            if "429" in err or "rate_limit" in err or "too_many_requests" in err:
                if "per day" in err or "limit: 0" in err:
                    print(f"  [{model_name}] daily cap reached; trying fallback...", flush=True)
                    break
                if attempt < 2:
                    print(f"  [{model_name}] RPM limit on {os.path.basename(out_wav)}, sleeping 22s...", flush=True)
                    time.sleep(22)
                    continue
                break
            raise RuntimeError(f"TTS failed ({model_name}) for {out_wav}: {err}")
    raise RuntimeError(f"TTS exhausted all fallback models for {out_wav}")


def read_wav_mono(path):
    with wave.open(path, "rb") as wf:
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    return sr, list(struct.unpack(f"<{len(raw)//2}h", raw))


def write_wav_mono(path, sr, samples):
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        clamped = [max(-32767, min(32767, int(s))) for s in samples]
        wf.writeframes(struct.pack(f"<{len(clamped)}h", *clamped))


def split_and_trim(sr, samples, expected_n, split_pick="first"):
    win = max(1, int(0.01 * sr))
    n_wins = len(samples) // win
    rms = [math.sqrt(sum(x * x for x in samples[i * win:(i + 1) * win]) / win) / 32768.0 for i in range(n_wins)]
    ns = [i for i, r in enumerate(rms) if r >= 0.008]
    if not ns:
        return [samples]
    first_w, last_w = max(0, ns[0] - 2), min(n_wins - 1, ns[-1] + 4)

    def apply_fade(seg):
        fade = min(len(seg) // 4, int(0.012 * sr))
        out = list(seg)
        for k in range(fade):
            w = k / max(1, fade)
            out[k] = int(out[k] * w)
            out[-1 - k] = int(out[-1 - k] * w)
        return out

    if expected_n == 1:
        return [apply_fade(samples[first_w * win:(last_w + 1) * win])]

    gaps = []
    ing, gs = False, 0
    for i in range(first_w, last_w + 1):
        if rms[i] < 0.012:
            if not ing:
                ing, gs = True, i
        else:
            if ing:
                ing = False
                if i - gs >= 14:
                    gaps.append((g_start := gs, i, i - gs))

    if len(gaps) >= expected_n - 1:
        if split_pick == "first":
            major = [g for g in gaps if g[2] >= 22]
            pool = major if len(major) >= expected_n - 1 else gaps
            chosen = pool[: expected_n - 1]
        else:
            chosen = sorted(sorted(gaps, key=lambda g: -g[2])[: expected_n - 1], key=lambda g: g[0])
        pts = [first_w] + [(g[0] + g[1]) // 2 for g in chosen] + [last_w + 1]
        segs = []
        for a, b in zip(pts[:-1], pts[1:]):
            sub_ns = [j for j, r in enumerate(rms[a:b]) if r >= 0.008]
            if not sub_ns:
                segs.append(apply_fade(samples[a * win:b * win]))
            else:
                segs.append(apply_fade(samples[max(a, a + sub_ns[0] - 2) * win:min(b, a + sub_ns[-1] + 4) * win]))
        return segs

    return [apply_fade(samples[first_w * win:(last_w + 1) * win])]


def tighten_pauses(sr, seg, max_pause_s=0.14, keep_pause_s=0.07):
    win = max(1, int(0.01 * sr))
    n_wins = len(seg) // win
    if n_wins < 10:
        return seg
    keep_wins = max(1, int(keep_pause_s / 0.01))
    max_wins = max(keep_wins + 1, int(max_pause_s / 0.01))
    rms = [math.sqrt(sum(x * x for x in seg[i * win:(i + 1) * win]) / win) / 32768.0 for i in range(n_wins)]
    out, i = [], 0
    while i < n_wins:
        if rms[i] < 0.012:
            j = i
            while j < n_wins and rms[j] < 0.012:
                j += 1
            if (j - i) > max_wins and i > 2 and j < n_wins - 2:
                h = keep_wins // 2
                out.extend(seg[i * win:(i + h) * win])
                out.extend(seg[(j - (keep_wins - h)) * win:j * win])
            else:
                out.extend(seg[i * win:j * win])
            i = j
        else:
            out.extend(seg[i * win:(i + 1) * win])
            i += 1
    out.extend(seg[n_wins * win:])
    return out


def soft_ep_tone(freq, t, dur):
    env = min(1.0, t / 0.12) * math.exp(-max(0.0, t - 0.16) / (dur * 0.62))
    return (
        math.sin(2.0 * math.pi * freq * t) * 0.68
        + math.sin(2.0 * math.pi * freq * 2.0 * t) * 0.20 * math.exp(-t * 1.4)
        + math.sin(2.0 * math.pi * freq * 3.0 * t) * 0.06 * math.exp(-t * 2.4)
    ) * env


def render_music_bed(out_wav, spec):
    dur = spec["duration"]
    pulse_hz = spec["pulse_hz"]
    twist_at = spec["twist_at"]
    n_samples = int(SR_OUT * dur)
    left = [0.0] * n_samples
    right = [0.0] * n_samples

    for start_s, dur_s, chord_name in spec["music_cues"]:
        notes = CHORD_SHAPES[chord_name]
        i0 = int(start_s * SR_OUT)
        cnt = int(dur_s * SR_OUT)
        for k in range(cnt):
            idx = i0 + k
            if idx >= n_samples:
                break
            t = k / SR_OUT
            ml = mr = 0.0
            for j, f in enumerate(notes):
                st = t - j * 0.030
                if st <= 0.0:
                    continue
                v = soft_ep_tone(f, st, dur_s)
                pan = 0.5 + ((j - 2.0) * 0.12)
                ml += v * (1.0 - pan * 0.45)
                mr += v * (0.55 + pan * 0.45)
            left[idx] += ml * 0.14
            right[idx] += mr * 0.14

    if pulse_hz > 0.0:
        period = 1.0 / pulse_hz
        arp_notes = [220.0, 261.63, 293.66, 349.23, 293.66, 261.63]
        beat_idx, t_pos = 0, 0.0
        while t_pos < dur - 0.5:
            if abs(t_pos - twist_at) > 0.35:
                freq = arp_notes[beat_idx % len(arp_notes)]
                i0 = int(t_pos * SR_OUT)
                for k in range(int(0.24 * SR_OUT)):
                    idx = i0 + k
                    if idx >= n_samples:
                        break
                    pt = k / SR_OUT
                    env = min(1.0, pt / 0.008) * math.exp(-pt * 14.0)
                    v = (math.sin(2.0 * math.pi * freq * pt) * 0.8 + math.sin(4.0 * math.pi * freq * pt) * 0.18) * env
                    wl = 0.65 if (beat_idx % 2 == 0) else 0.42
                    left[idx] += v * 0.045 * wl
                    right[idx] += v * 0.045 * (1.07 - wl)
            beat_idx += 1
            t_pos += period

    fade_in, fade_out = int(0.08 * SR_OUT), int(0.45 * SR_OUT)
    for k in range(min(fade_in, n_samples)):
        w = k / fade_in
        left[k] *= w
        right[k] *= w
    for k in range(min(fade_out, n_samples)):
        w = 1.0 - (k / fade_out)
        left[n_samples - fade_out + k] *= w
        right[n_samples - fade_out + k] *= w

    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR_OUT)
        buf = bytearray()
        for i in range(n_samples):
            buf.extend(struct.pack("<hh", int(max(-1.0, min(1.0, math.tanh(left[i]))) * 32767), int(max(-1.0, min(1.0, math.tanh(right[i]))) * 32767)))
        wf.writeframes(buf)


def build_reel_audio(key, spec):
    print(f"=== Building {key} Audio & Sync Cues ({spec['duration']:.1f}s, voice={spec['voice']}) ===", flush=True)
    work_dir = os.path.join(AUDIO_DIR, f"_tmp_{key}")
    os.makedirs(work_dir, exist_ok=True)
    placed_clips = []
    subtitle_cues = []

    try:
        for act in spec["acts"]:
            raw_wav = os.path.join(AUDIO_DIR, f"{act['id']}_{spec['voice']}.wav")
            run_tts_with_retry(act["text"], spec["voice"], act["style"], raw_wav)
            sr, samples = read_wav_mono(raw_wav)
            segs = split_and_trim(sr, samples, len(act["slots"]), act.get("split_pick", "first"))

            if len(segs) == len(act["slots"]):
                if "chunks_per_slot" in act:
                    items = [(seg, slot, ch) for seg, slot, ch in zip(segs, act["slots"], act["chunks_per_slot"])]
                else:
                    items = [(segs[0], act["slots"][0], act["chunks"])]
            else:
                merged_slot = (act["slots"][0][0], act["slots"][-1][1])
                all_chunks = [c for sub in act.get("chunks_per_slot", [act.get("chunks", [])]) for c in sub]
                items = [(segs[0], merged_slot, all_chunks)]

            for j, (seg, (slot_s, slot_e), chunks) in enumerate(items):
                max_dur = max(0.3, slot_e - slot_s)
                if (len(seg) / sr) > max_dur:
                    seg = tighten_pauses(sr, seg, max_pause_s=0.14, keep_pause_s=0.07)
                seg_path = os.path.join(work_dir, f"{act['id']}_{j}.wav")
                fit_path = os.path.join(work_dir, f"{act['id']}_{j}_fit.wav")
                write_wav_mono(seg_path, sr, seg)
                seg_dur = len(seg) / sr
                tempo = min(1.28, seg_dur / max_dur) if seg_dur > max_dur else 1.0
                af = ["highpass=f=80"] + ([f"atempo={tempo:.4f}"] if tempo > 1.005 else [])
                subprocess.run(
                    ["ffmpeg", "-y", "-i", seg_path, "-af", ",".join(af), "-ar", str(SR_OUT), "-ac", "2", fit_path],
                    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
                actual_dur = seg_dur / tempo
                print(f"  [{key}] {act['id']}#{j}: @{slot_s:.2f}s (dur={actual_dur:.2f}s / win={max_dur:.2f}s, tempo={tempo:.2f}x)", flush=True)
                placed_clips.append((slot_s, fit_path))

                # Distribute kinetic subtitle chunks proportionally by character weight across actual speech duration
                weights = [max(1, len(c.replace(" ", ""))) for c in chunks]
                tot_w = sum(weights)
                cursor = slot_s
                for k, (ch, w) in enumerate(zip(chunks, weights)):
                    cd = actual_dur * (w / tot_w)
                    subtitle_cues.append({
                        "start": round(cursor, 3),
                        "end": round(cursor + cd if k < len(chunks) - 1 else slot_e + 0.08, 3),
                        "text": ch,
                    })
                    cursor += cd

            time.sleep(2.0)

        voice_wav = os.path.join(work_dir, f"{key}_voice.wav")
        inputs = ["-f", "lavfi", "-t", str(spec["duration"]), "-i", f"anullsrc=r={SR_OUT}:cl=stereo"]
        filters, labels = [], ["[0:a]"]
        for idx, (ds, path) in enumerate(placed_clips, start=1):
            inputs.extend(["-i", path])
            ms = int(ds * 1000)
            filters.append(f"[{idx}:a]adelay={ms}|{ms}[v{idx}]")
            labels.append(f"[v{idx}]")
        filters.append(
            f"{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0,"
            f"acompressor=threshold=-18dB:ratio=3:attack=8:release=120,treble=g=2.0:f=4500,volume=1.8[vout]"
        )
        subprocess.run(
            ["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", "[vout]", "-t", str(spec["duration"]), voice_wav],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

        music_wav = os.path.join(work_dir, f"{key}_music.wav")
        render_music_bed(music_wav, spec)

        filter_mix = (
            "[0:a]asplit=2[v_sc][v_mix];"
            "[1:a]volume=0.82[m_in];"
            "[m_in][v_sc]sidechaincompress=threshold=0.025:ratio=6:attack=15:release=260:makeup=1[m_duck];"
            "[v_mix][m_duck]amix=inputs=2:duration=first:normalize=0,"
            "alimiter=limit=0.92,loudnorm=I=-14:TP=-1.5:LRA=8[out]"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", voice_wav, "-i", music_wav,
                "-filter_complex", filter_mix, "-map", "[out]",
                "-t", str(spec["duration"]), "-ar", str(SR_OUT), "-ac", "2", spec["master_wav"],
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

        with open(spec["cues_json"], "w") as f:
            json.dump({"episode": key, "duration": spec["duration"], "subtitles": subtitle_cues}, f, indent=2)
        print(f"Saved {spec['master_wav']} + {spec['cues_json']}", flush=True)
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


def main():
    os.makedirs(AUDIO_DIR, exist_ok=True)
    parser = argparse.ArgumentParser()
    parser.add_argument("--reels", nargs="+", choices=["EP02", "EP03"], default=["EP02", "EP03"])
    args = parser.parse_args()
    for r in args.reels:
        build_reel_audio(r, REELS[r])


if __name__ == "__main__":
    main()
