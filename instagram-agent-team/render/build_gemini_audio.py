#!/usr/bin/env python3
"""Generate Gemini 3.8 Flash TTS narration + studio chord-pulse beds and master EP01 Formats A-D."""

import argparse
import math
import os
import shutil
import struct
import subprocess
import sys
import time
import wave

ROOT = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(ROOT, "gemini_audio")
SR_OUT = 48000

CHORD_SHAPES = {
    "Dm9": [73.42, 146.83, 220.00, 261.63, 329.63],
    "Bbmaj7": [58.27, 174.61, 220.00, 293.66, 349.23],
    "Gm9": [98.00, 146.83, 233.08, 293.66, 440.00],
    "Fmaj7": [87.31, 174.61, 220.00, 261.63, 329.63],
    "C9sus": [65.41, 196.00, 261.63, 293.66, 392.00],
    "Am7": [55.00, 164.81, 220.00, 261.63, 392.00],
}

SPECS = {
    "A": {
        "video_in": os.path.join(ROOT, "ep01-silent-ready.mp4"),
        "video_out": os.path.join(ROOT, "ep01-formatA-cinema.mp4"),
        "duration": 32.0,
        "voice": "charon",
        "pulse_hz": 0.0,
        "twist_at": 13.2,
        "cues": [
            (0.0, 5.6, "Dm9"),
            (5.6, 7.6, "Bbmaj7"),
            (13.2, 4.6, "Gm9"),
            (17.8, 4.9, "Fmaj7"),
            (22.7, 4.8, "C9sus"),
            (27.5, 4.5, "Dm9"),
        ],
        "acts": [
            {
                "id": "A1_hook",
                "style": "crisp, confident documentary host, concise phrasing",
                "text": "Wrong order. <long pause> Eight layers. Real sequence.",
                "slots": [(0.08, 2.52), (2.65, 5.48)],
            },
            {
                "id": "A2_layers123",
                "style": "clear, steady technical storyteller",
                "text": "One: harden your backend pipes. <long pause> Two: master LLMs and caching. <long pause> Three: ship cited hybrid RAG.",
                "slots": [(5.66, 8.02), (8.16, 10.52), (10.66, 13.08)],
            },
            {
                "id": "A3_evals_twist",
                "style": "crisp, emphatic reveal, clean pace without dragging",
                "text": "Step four — the secret layer: run twenty evals BEFORE agents.",
                "slots": [(13.26, 17.65)],
            },
            {
                "id": "A4_layers5678",
                "style": "clear, brisk, authoritative momentum",
                "text": "Five: bounded MCP agents. <long pause> Six: smart routing. <long pause> Seven: block prompt injection. <long pause> Eight: benchmark deploy cost.",
                "slots": [(17.86, 20.22), (20.36, 22.62), (22.76, 25.02), (25.16, 27.38)],
            },
            {
                "id": "A5_cta",
                "style": "warm, inspiring, concise closing",
                "text": "One weekend at a time. Build all eight in public.",
                "slots": [(27.56, 31.70)],
            },
        ],
    },
    "B": {
        "video_in": os.path.join(ROOT, "ep01-formatB-terminal.mp4"),
        "video_out": os.path.join(ROOT, "ep01-formatB-terminal.mp4"),
        "duration": 24.0,
        "voice": "alnilam",
        "pulse_hz": 2.0,
        "twist_at": 11.0,
        "cues": [
            (0.0, 2.8, "Dm9"),
            (2.8, 2.7, "Fmaj7"),
            (5.5, 2.7, "Bbmaj7"),
            (8.2, 2.8, "C9sus"),
            (11.0, 4.2, "Gm9"),
            (15.2, 2.8, "Am7"),
            (18.0, 3.0, "Bbmaj7"),
            (21.0, 3.0, "Dm9"),
        ],
        "acts": [
            {
                "id": "B1_hook",
                "style": "crisp, urgent senior engineer warning",
                "text": "Stop starting AI with agents.",
                "slots": [(0.08, 2.68)],
            },
            {
                "id": "B2_code123",
                "style": "crisp, confident code walkthrough, concise pace",
                "text": "Stream SSE with retries. <long pause> Enforce strict JSON schemas. <long pause> Use hybrid RAG search.",
                "slots": [(2.86, 5.42), (5.56, 8.12), (8.26, 10.88)],
            },
            {
                "id": "B3_evals_twist",
                "style": "firm, emphatic insight, clean pace",
                "text": "Step four fixes it: run twenty evals BEFORE agents.",
                "slots": [(11.06, 15.05)],
            },
            {
                "id": "B4_code5678",
                "style": "tight, disciplined technical delivery",
                "text": "Cap MCP steps and route smart. <long pause> Block injection, benchmark deploy.",
                "slots": [(15.26, 17.90), (18.06, 20.88)],
                "split_pick": "first",
            },
            {
                "id": "B5_cta",
                "style": "warm, crisp closing call to action",
                "text": "Save this order — ship one per weekend.",
                "slots": [(21.06, 23.75)],
            },
        ],
    },
    "C": {
        "video_in": os.path.join(ROOT, "ep01-formatC-kinetic.mp4"),
        "video_out": os.path.join(ROOT, "ep01-formatC-kinetic.mp4"),
        "duration": 20.0,
        "voice": "sadachbia",
        "pulse_hz": 2.5,
        "twist_at": 9.2,
        "cues": [
            (0.0, 1.9, "Dm9"),
            (1.9, 1.9, "Am7"),
            (3.8, 1.8, "Fmaj7"),
            (5.6, 1.8, "C9sus"),
            (7.4, 1.8, "Bbmaj7"),
            (9.2, 3.0, "Gm9"),
            (12.2, 3.2, "Fmaj7"),
            (15.4, 3.0, "Bbmaj7"),
            (18.4, 1.6, "Dm9"),
        ],
        "acts": [
            {
                "id": "C1_hook",
                "style": "fast, punchy, energetic tech creator hook",
                "text": "Wrong order. <long pause> Eight steps. Zero PhD needed.",
                "slots": [(0.06, 1.82), (1.94, 3.72)],
            },
            {
                "id": "C2_steps123",
                "style": "snappy, rhythmic creator cadence",
                "text": "Backend audit. <long pause> Master LLMs. <long pause> Cited RAG.",
                "slots": [(3.85, 5.52), (5.65, 7.32), (7.45, 9.12)],
            },
            {
                "id": "C3_evals_twist",
                "style": "sharp emphasis, crisp pace",
                "text": "The twist: twenty evals BEFORE agents.",
                "slots": [(9.26, 12.08)],
            },
            {
                "id": "C4_endgame",
                "style": "brisk, high-momentum closer",
                "text": "MCP agents. <long pause> System design. <long pause> AI security. <long pause> Scale and deploy. <long pause> Day one next.",
                "slots": [(12.24, 13.74), (13.84, 15.34), (15.44, 16.94), (17.04, 18.34), (18.44, 19.85)],
            },
        ],
    },
    "D": {
        "video_in": os.path.join(ROOT, "ep01-formatD-blueprint.mp4"),
        "video_out": os.path.join(ROOT, "ep01-formatD-blueprint.mp4"),
        "duration": 26.0,
        "voice": "achird",
        "pulse_hz": 1.5,
        "twist_at": 10.6,
        "cues": [
            (0.0, 2.6, "Dm9"),
            (2.6, 2.6, "Fmaj7"),
            (5.2, 2.6, "C9sus"),
            (7.8, 2.8, "Bbmaj7"),
            (10.6, 3.6, "Gm9"),
            (14.2, 2.6, "Am7"),
            (16.8, 2.4, "Fmaj7"),
            (19.2, 2.4, "C9sus"),
            (21.6, 2.0, "Bbmaj7"),
            (23.6, 2.4, "Dm9"),
        ],
        "acts": [
            {
                "id": "D1_hook",
                "style": "friendly, relatable peer hook, concise pace",
                "text": "Stop guessing your AI path.",
                "slots": [(0.08, 2.48)],
            },
            {
                "id": "D2_tiles123",
                "style": "warm, clear educational guide, brisk pace",
                "text": "First: backend audit. <long pause> Second: JSON and caching. <long pause> Third: hybrid RAG.",
                "slots": [(2.65, 5.10), (5.25, 7.70), (7.85, 10.48)],
            },
            {
                "id": "D3_evals_twist",
                "style": "encouraging, emphasizing the key takeaway cleanly",
                "text": "Step four: test twenty queries before agents.",
                "slots": [(10.62, 14.15)],
            },
            {
                "id": "D4_tiles5678",
                "style": "steady, confident checklist walkthrough",
                "text": "MCP agents. <long pause> Smart routing. <long pause> Security guardrails. <long pause> Deploy cost.",
                "slots": [(14.25, 16.70), (16.85, 19.10), (19.25, 21.50), (21.65, 23.50)],
            },
            {
                "id": "D5_cta",
                "style": "warm, inspiring sign-off, concise",
                "text": "Bookmark this — Day one drops next.",
                "slots": [(23.60, 25.92)],
            },
        ],
    },
}


def run_tts_with_retry(text, voice, style, out_wav):
    if os.path.exists(out_wav) and os.path.getsize(out_wav) > 2000:
        return

    models = [
        ("gemini-3.8-flash-lite-tts", True),
        ("gemini-3.8-flash-tts", True),
        ("gemini-3.1-flash-tts-preview", False),
        ("gemini-2.5-flash-preview-tts", False),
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
                # Daily cap exhausted -> advance immediately to next model bucket
                if "per day" in err or "limit: 0" in err:
                    print(f"  [{model_name}] daily cap reached; trying fallback model...", flush=True)
                    break
                if attempt < 2:
                    wait_s = 22
                    print(f"  [{model_name}] RPM limit on {os.path.basename(out_wav)}, sleeping {wait_s}s...", flush=True)
                    time.sleep(wait_s)
                    continue
                break
            raise RuntimeError(f"TTS failed ({model_name}) for {out_wav}: {err}")
    raise RuntimeError(f"TTS exhausted all fallback models for {out_wav}")


def read_wav_mono(path):
    with wave.open(path, "rb") as wf:
        assert wf.getnchannels() == 1 and wf.getsampwidth() == 2
        sr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    samples = list(struct.unpack(f"<{len(raw)//2}h", raw))
    return sr, samples


def write_wav_mono(path, sr, samples):
    with wave.open(path, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        clamped = [max(-32767, min(32767, int(s))) for s in samples]
        wf.writeframes(struct.pack(f"<{len(clamped)}h", *clamped))


def split_by_silence(sr, samples, expected_n, split_pick="longest"):
    """Split a mono PCM clip at natural <long pause> gaps cleanly with soft edges."""
    win = max(1, int(0.01 * sr))  # 10ms RMS window
    n_wins = len(samples) // win
    rms = []
    for i in range(n_wins):
        chunk = samples[i * win:(i + 1) * win]
        rms.append(math.sqrt(sum(x * x for x in chunk) / len(chunk)) / 32768.0)

    # Trim outer leading/trailing silence (<0.008)
    thresh_outer = 0.008
    non_silent = [i for i, r in enumerate(rms) if r >= thresh_outer]
    if not non_silent:
        return [samples]
    first_w = max(0, non_silent[0] - 2)
    last_w = min(n_wins - 1, non_silent[-1] + 4)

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

    # Identify all contiguous silent runs inside [first_w, last_w]
    thresh_gap = 0.012
    gaps = []
    in_gap = False
    g_start = 0
    for i in range(first_w, last_w + 1):
        if rms[i] < thresh_gap:
            if not in_gap:
                in_gap = True
                g_start = i
        else:
            if in_gap:
                in_gap = False
                if i - g_start >= 16:  # >=160ms silence gap
                    gaps.append((g_start, i, i - g_start))

    # Pick (expected_n - 1) major silence gaps cleanly sorted in time
    if len(gaps) >= expected_n - 1:
        if split_pick == "first":
            # Prefer chronological major gaps (>=250ms first, else longest)
            major = [g for g in gaps if g[2] >= 25]
            pool = major if len(major) >= expected_n - 1 else gaps
            chosen = pool[: expected_n - 1]
        else:
            chosen = sorted(sorted(gaps, key=lambda g: -g[2])[: expected_n - 1], key=lambda g: g[0])
        cuts = [(g[0] + g[1]) // 2 for g in chosen]
        pts = [first_w] + cuts + [last_w + 1]
        segs = []
        for a, b in zip(pts[:-1], pts[1:]):
            # Trim outer silence per sub-segment
            sub_rms = rms[a:b]
            ns = [j for j, r in enumerate(sub_rms) if r >= thresh_outer]
            if not ns:
                segs.append(apply_fade(samples[a * win:b * win]))
            else:
                sa = max(a, a + ns[0] - 2) * win
                sb = min(b, a + ns[-1] + 4) * win
                segs.append(apply_fade(samples[sa:sb]))
        return segs

    # Fallback: keep cohesive act if pause gaps weren't distinct
    return [apply_fade(samples[first_w * win:(last_w + 1) * win])]


def tighten_internal_pauses(sr, seg, max_pause_s=0.14, keep_pause_s=0.08):
    """Shorten overly long silent pauses inside a single phrase without changing speech rate."""
    win = max(1, int(0.01 * sr))
    n_wins = len(seg) // win
    if n_wins < 10:
        return seg
    keep_wins = max(1, int(keep_pause_s / 0.01))
    max_wins = max(keep_wins + 1, int(max_pause_s / 0.01))
    rms = [math.sqrt(sum(x * x for x in seg[i * win:(i + 1) * win]) / win) / 32768.0 for i in range(n_wins)]

    out = []
    i = 0
    while i < n_wins:
        if rms[i] < 0.012:
            j = i
            while j < n_wins and rms[j] < 0.012:
                j += 1
            if (j - i) > max_wins and i > 2 and j < n_wins - 2:
                half = keep_wins // 2
                out.extend(seg[i * win:(i + half) * win])
                out.extend(seg[(j - (keep_wins - half)) * win:j * win])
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
    """Render warm 48kHz stereo Rhodes + gentle sub-pulse + soft marimba groove."""
    dur = spec["duration"]
    pulse_hz = spec["pulse_hz"]
    twist_at = spec["twist_at"]
    n_samples = int(SR_OUT * dur)
    left = [0.0] * n_samples
    right = [0.0] * n_samples

    # Layer 1: Warm electric-piano chords synced to cuts
    for start_s, dur_s, chord_name in spec["cues"]:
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

    # Layer 2: Subtle rhythmic muted marimba/sub pulse (zero harsh noise!)
    if pulse_hz > 0.0:
        period = 1.0 / pulse_hz
        arp_notes = [220.0, 261.63, 293.66, 349.23, 293.66, 261.63]
        beat_idx = 0
        t_pos = 0.0
        while t_pos < dur - 0.5:
            # Skip pulse right on the dramatic twist pause
            if abs(t_pos - twist_at) > 0.35:
                freq = arp_notes[beat_idx % len(arp_notes)]
                i0 = int(t_pos * SR_OUT)
                plink_len = int(0.24 * SR_OUT)
                for k in range(plink_len):
                    idx = i0 + k
                    if idx >= n_samples:
                        break
                    pt = k / SR_OUT
                    env = min(1.0, pt / 0.008) * math.exp(-pt * 14.0)
                    v = (math.sin(2.0 * math.pi * freq * pt) * 0.8 + math.sin(4.0 * math.pi * freq * pt) * 0.18) * env
                    w_l = 0.65 if (beat_idx % 2 == 0) else 0.42
                    w_r = 1.07 - w_l
                    left[idx] += v * 0.045 * w_l
                    right[idx] += v * 0.045 * w_r
            beat_idx += 1
            t_pos += period

    fade_in = int(0.08 * SR_OUT)
    fade_out = int(0.45 * SR_OUT)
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
            buf.extend(
                struct.pack(
                    "<hh",
                    int(max(-1.0, min(1.0, math.tanh(left[i]))) * 32767),
                    int(max(-1.0, min(1.0, math.tanh(right[i]))) * 32767),
                )
            )
        wf.writeframes(buf)


def build_voice_track(fmt_key, spec, work_dir):
    dur = spec["duration"]
    placed_clips = []

    for act in spec["acts"]:
        raw_wav = os.path.join(AUDIO_DIR, f"{act['id']}_{spec['voice']}.wav")
        run_tts_with_retry(act["text"], spec["voice"], act["style"], raw_wav)
        sr, samples = read_wav_mono(raw_wav)
        segs = split_by_silence(sr, samples, len(act["slots"]), act.get("split_pick", "longest"))

        if len(segs) == len(act["slots"]):
            slot_list = list(zip(segs, act["slots"]))
        else:
            # Cohesive act fallback spanning act's outer window
            merged_start = act["slots"][0][0]
            merged_end = act["slots"][-1][1]
            slot_list = [(segs[0], (merged_start, merged_end))]

        for j, (seg, (slot_s, slot_e)) in enumerate(slot_list):
            max_dur = max(0.3, slot_e - slot_s)
            if (len(seg) / sr) > max_dur:
                seg = tighten_internal_pauses(sr, seg, max_pause_s=0.14, keep_pause_s=0.07)
            seg_path = os.path.join(work_dir, f"{act['id']}_seg{j}.wav")
            fit_path = os.path.join(work_dir, f"{act['id']}_fit{j}.wav")
            write_wav_mono(seg_path, sr, seg)
            seg_dur = len(seg) / sr
            tempo = 1.0
            if seg_dur > max_dur:
                tempo = min(1.32, seg_dur / max_dur)
            af = ["highpass=f=80"]
            if tempo > 1.005:
                af.append(f"atempo={tempo:.4f}")
            subprocess.run(
                ["ffmpeg", "-y", "-i", seg_path, "-af", ",".join(af), "-ar", str(SR_OUT), "-ac", "2", fit_path],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            final_dur = seg_dur / tempo
            print(f"  [{fmt_key}] {act['id']}#{j}: placed @{slot_s:.2f}s (dur={final_dur:.2f}s / window={max_dur:.2f}s, tempo={tempo:.2f}x)", flush=True)
            placed_clips.append((slot_s, fit_path))

        time.sleep(1.5)  # Gentle pacing between TTS requests

    voice_master = os.path.join(work_dir, f"fmt{fmt_key}_voice.wav")
    inputs = ["-f", "lavfi", "-t", str(dur), "-i", f"anullsrc=r={SR_OUT}:cl=stereo"]
    filters = []
    labels = ["[0:a]"]
    for idx, (delay_s, path) in enumerate(placed_clips, start=1):
        inputs.extend(["-i", path])
        ms = int(delay_s * 1000)
        filters.append(f"[{idx}:a]adelay={ms}|{ms}[v{idx}]")
        labels.append(f"[v{idx}]")

    filters.append(
        f"{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0,"
        f"acompressor=threshold=-18dB:ratio=3:attack=8:release=120,"
        f"treble=g=2.0:f=4500,volume=1.8[vout]"
    )
    subprocess.run(
        ["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", "[vout]", "-t", str(dur), voice_master],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    return voice_master


def master_format(fmt_key, spec):
    print(f"=== Mastering Audio for Format {fmt_key} ({spec['duration']:.1f}s, voice={spec['voice']}) ===", flush=True)
    work_dir = os.path.join(AUDIO_DIR, f"_tmp_{fmt_key}")
    os.makedirs(work_dir, exist_ok=True)
    try:
        voice_wav = build_voice_track(fmt_key, spec, work_dir)
        music_wav = os.path.join(work_dir, f"fmt{fmt_key}_music.wav")
        render_music_bed(music_wav, spec)

        master_wav = os.path.join(AUDIO_DIR, f"fmt{fmt_key}_master.wav")
        # Duck music cleanly underneath voice with sidechaincompress, then finalize loudness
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
                "-t", str(spec["duration"]), "-ar", str(SR_OUT), "-ac", "2", master_wav,
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )

        # Mux cleanly onto existing H.264 video stream without re-encoding video
        tmp_mp4 = spec["video_out"] + ".mux.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", spec["video_in"], "-i", master_wav,
                "-map", "0:v:0", "-map", "1:a:0",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", "-shortest", tmp_mp4,
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        shutil.move(tmp_mp4, spec["video_out"])
        print(f"Mastered {spec['video_out']}", flush=True)
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


def main():
    os.makedirs(AUDIO_DIR, exist_ok=True)
    parser = argparse.ArgumentParser(description="Build Gemini voice + music audio masters for EP01 Formats A-D")
    parser.add_argument("--formats", nargs="+", choices=["A", "B", "C", "D"], default=["A", "B", "C", "D"])
    args = parser.parse_args()

    for key in args.formats:
        master_format(key, SPECS[key])


if __name__ == "__main__":
    main()
