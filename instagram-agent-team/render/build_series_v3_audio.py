#!/usr/bin/env python3
"""Generate EP04–EP08 Gemini TTS audio masters with dynamic non-overlapping beat timing + stage JSON + blueprints."""

import json
import math
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from series_v3_data import EPISODES_V3
from build_ep02_ep03_audio import (
    SR_OUT,
    read_wav_mono,
    write_wav_mono,
    split_and_trim,
    tighten_pauses,
    render_music_bed,
    render_sfx_track,
)

AUDIO_DIR = os.path.join(ROOT, "gemini_audio_v3")
OUT_JSON = os.path.join(ROOT, "series_v3_stage_data.json")
EP_DIR = os.path.join(os.path.dirname(ROOT), "episodes")


def synth_clip(text, voice, style, out_wav):
    if os.path.exists(out_wav) and os.path.getsize(out_wav) > 2000:
        return
    for model_name, is_38 in [("gemini-3.8-flash-lite-tts", True), ("gemini-3.1-flash-tts-preview", False)]:
        for attempt in range(3):
            cmd = ["gemini-api", "tts", text, "-m", model_name, "-v", voice, "--language", "en-US", "--out", out_wav]
            if is_38 and style:
                cmd.extend(["--style", style])
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode == 0 and os.path.exists(out_wav):
                return
            err = (res.stderr or "") + (res.stdout or "")
            if "429" in err or "rate_limit" in err or "too_many_requests" in err or "PERMISSION_DENIED" in err:
                if "per day" in err or "limit: 0" in err or "PERMISSION_DENIED" in err:
                    print(f"  [{model_name}] switching fallback...", flush=True)
                    break
                if attempt < 2:
                    print(f"  [{model_name}] RPM sleep 22s for {os.path.basename(out_wav)}", flush=True)
                    time.sleep(22)
                    continue
                break
            raise RuntimeError(f"TTS error ({model_name}): {err}")
    raise RuntimeError(f"All TTS models exhausted for {out_wav}")


def write_episode_markdown(ep_id, ep, ranges, duration):
    md_path = os.path.join(EP_DIR, f"{ep_id}-{ep['slug']}.md")
    lines = [
        f"# {ep_id} — {ep['title']}",
        "",
        f"- **Scheduled For:** `{ep['date']}` ({ep['day_label']} @ `7:30 PM IST`)",
        f"- **Source Sessions:** `{ep['sessions']}`",
        f"- **Format:** `V3` Multi-Scene Motion Retention Architecture (`{duration:.1f}s`, `1080×1920`, `30fps`, `3:4` center-safe top `@ y>=248px`)",
        f"- **Voice & Mix:** Gemini TTS (`{ep['voice']}`) + tactile SFX + sidechained 48kHz stereo bed",
        "",
        "## Spoken Script",
        "| Beat | Visual Window | Line |",
        "|---|---|---|",
    ]
    for a, (r0, r1) in zip(ep["acts"], ranges):
        lines.append(f"| `{a['id']}` | `{r0:.2f}–{r1:.2f}s` | *\"{a['text']}\"* |")
    lines.extend(["", "## Instagram Caption (In-App Self-Contained)", "```text", ep["caption"], "```", ""])
    with open(md_path, "w") as f:
        f.write("\n".join(lines))


def build_one(ep_id, ep):
    work_dir = os.path.join(AUDIO_DIR, f"_tmp_{ep_id}")
    os.makedirs(work_dir, exist_ok=True)
    placed, subs, scene_bounds = [], [], []
    chord_names = ["Dm9", "Bbmaj7", "Fmaj7", "C9sus", "Gm9", "Dm9"]

    try:
        print(f"=== {ep_id} ({ep['date']}, voice={ep['voice']}) ===", flush=True)
        # Use 1-call batch TTS when per-act clips are not yet cached (saves 5x daily quota!)
        has_any_per_act = any(
            os.path.exists(os.path.join(AUDIO_DIR, f"{a['id']}_{ep['voice']}.wav"))
            for a in ep["acts"]
        )
        batched_segs = None
        if not has_any_per_act:
            full_wav = os.path.join(AUDIO_DIR, f"{ep_id.lower()}_full_{ep['voice']}.wav")
            joined = " <long pause> ".join(a["text"] for a in ep["acts"])
            synth_clip(joined, ep["voice"], "urgent, crisp senior tech creator cadence", full_wav)
            sr_b, sam_b = read_wav_mono(full_wav)
            parts = split_and_trim(sr_b, sam_b, len(ep["acts"]), split_pick="longest")
            if len(parts) == len(ep["acts"]):
                batched_segs = [(sr_b, p) for p in parts]

        cursor = 0.08
        for idx, act in enumerate(ep["acts"]):
            if batched_segs is not None:
                sr, samples = batched_segs[idx]
            else:
                raw_wav = os.path.join(AUDIO_DIR, f"{act['id']}_{ep['voice']}.wav")
                synth_clip(act["text"], ep["voice"], act["style"], raw_wav)
                sr, samples = read_wav_mono(raw_wav)
            seg = tighten_pauses(sr, samples, max_pause_s=0.14, keep_pause_s=0.06)
            win = max(1, int(0.01 * sr))
            n_w = len(seg) // win
            ns = [i for i in range(n_w) if (math.sqrt(sum(x * x for x in seg[i * win:(i + 1) * win]) / win) / 32768.0) >= 0.008]
            if ns:
                seg = list(seg[max(0, ns[0] - 2) * win : min(n_w, ns[-1] + 4) * win])
            else:
                seg = list(seg)

            fade = min(len(seg) // 4, int(0.012 * sr))
            for k in range(fade):
                w = k / max(1, fade)
                seg[k] = int(seg[k] * w)
                seg[-1 - k] = int(seg[-1 - k] * w)

            seg_path = os.path.join(work_dir, f"{act['id']}.wav")
            fit_path = os.path.join(work_dir, f"{act['id']}_fit.wav")
            write_wav_mono(seg_path, sr, seg)
            seg_dur = len(seg) / sr
            # Natural crisp pacing (cap max speedup cleanly at 1.18x; target <= 4.3s per beat)
            tempo = max(1.06, min(1.18, seg_dur / 3.85 if seg_dur > 3.85 else 1.10))
            af = ["highpass=f=80", f"atempo={tempo:.4f}"]
            subprocess.run(["ffmpeg", "-y", "-i", seg_path, "-af", ",".join(af), "-ar", str(SR_OUT), "-ac", "2", fit_path], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

            actual_dur = seg_dur / tempo
            s0 = round(cursor, 3)
            end_at = round(s0 + actual_dur, 3)
            print(f"  [{ep_id}] {act['id']}: @{s0:.2f}s->{end_at:.2f}s (tempo={tempo:.2f}x)", flush=True)
            placed.append((s0, fit_path))

            weights = [max(1, len(c.replace(" ", ""))) for c in act["chunks"]]
            tot_w = sum(weights)
            c_cur = s0
            for ch, w in zip(act["chunks"], weights):
                cd = actual_dur * (w / tot_w)
                subs.append({"start": round(c_cur, 3), "end": round(c_cur + cd, 3), "text": ch})
                c_cur += cd

            gap = 0.30 if idx == 3 else (0.35 if idx == 5 else 0.16)
            next_start = round(end_at + gap, 3)
            scene_bounds.append([0.0 if idx == 0 else scene_bounds[-1][1], round(end_at + gap * 0.55, 3) if idx < 5 else next_start])
            cursor = next_start
            time.sleep(1.2)

        total_dur = round(math.ceil(cursor * 10.0) / 10.0, 1)
        scene_bounds[-1][1] = total_dur
        ranges = scene_bounds

        music_cues = [(r0, max(0.5, r1 - r0), chord_names[i]) for i, (r0, r1) in enumerate(ranges)]
        dip_s = max(0.5, ranges[4][0] - 0.18)
        sfx_cues = [
            ("impact", 0.08),
            ("whoosh", max(0.2, ranges[1][0] - 0.05)),
            ("click", round(ranges[1][0] + 1.10, 2)),
            ("whoosh", max(0.2, ranges[2][0] - 0.05)),
            ("click", round(ranges[2][0] + 1.30, 2)),
            ("whoosh", max(0.2, ranges[3][0] - 0.05)),
            ("click", round(ranges[3][0] + 1.05, 2)),
            ("shimmer", round(ranges[3][0] + 2.55, 2)),
            ("impact", round(ranges[4][0] + 0.06, 2)),
            ("whoosh", max(0.2, ranges[5][0] - 0.05)),
        ]

        spec = {
            "duration": total_dur,
            "voice": ep["voice"],
            "pulse_hz": 2.2,
            "twist_at": ranges[4][0],
            "dip_windows": [(dip_s, ranges[4][0] + 0.02)],
            "music_cues": music_cues,
            "sfx_cues": sfx_cues,
        }

        voice_wav = os.path.join(work_dir, f"{ep_id}_voice.wav")
        inputs = ["-f", "lavfi", "-t", str(total_dur), "-i", f"anullsrc=r={SR_OUT}:cl=stereo"]
        filters, labels = [], ["[0:a]"]
        for i, (ds, path) in enumerate(placed, start=1):
            inputs.extend(["-i", path])
            filters.append(f"[{i}:a]adelay={int(ds*1000)}|{int(ds*1000)}[v{i}]")
            labels.append(f"[v{i}]")
        filters.append(f"{''.join(labels)}amix=inputs={len(labels)}:duration=first:normalize=0,acompressor=threshold=-18dB:ratio=3:attack=8:release=120,treble=g=2.0:f=4500,volume=1.8[vout]")
        subprocess.run(["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(filters), "-map", "[vout]", "-t", str(total_dur), voice_wav], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        music_wav = os.path.join(work_dir, f"{ep_id}_music.wav")
        render_music_bed(music_wav, spec)
        sfx_wav = os.path.join(work_dir, f"{ep_id}_sfx.wav")
        render_sfx_track(sfx_wav, spec)
        master_wav = os.path.join(AUDIO_DIR, f"{ep_id.lower()}_master.wav")
        filter_mix = "[0:a]asplit=2[v_sc][v_mix];[1:a]volume=0.82[m_in];[m_in][v_sc]sidechaincompress=threshold=0.025:ratio=6:attack=15:release=260:makeup=1[m_duck];[v_mix][m_duck][2:a]amix=inputs=3:duration=first:normalize=0,alimiter=limit=0.92,loudnorm=I=-14:TP=-1.5:LRA=8[out]"
        subprocess.run(["ffmpeg", "-y", "-i", voice_wav, "-i", music_wav, "-i", sfx_wav, "-filter_complex", filter_mix, "-map", "[out]", "-t", str(total_dur), "-ar", str(SR_OUT), "-ac", "2", master_wav], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        write_episode_markdown(ep_id, ep, ranges, total_dur)
        return {"subs": subs, "scenes": ep["scenes"], "ranges": ranges, "duration": total_dur, "wav": master_wav, "out": os.path.join(ROOT, f"{ep_id.lower()}-{ep['slug']}.mp4")}
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--reels", nargs="+", default=None)
    args = parser.parse_args()

    os.makedirs(AUDIO_DIR, exist_ok=True)
    os.makedirs(EP_DIR, exist_ok=True)
    stage_payload = {}
    if os.path.exists(OUT_JSON):
        with open(OUT_JSON) as f:
            stage_payload = json.load(f)
    targets = args.reels or list(EPISODES_V3.keys())
    for ep_id in targets:
        stage_payload[ep_id] = build_one(ep_id, EPISODES_V3[ep_id])
        with open(OUT_JSON, "w") as f:
            json.dump(stage_payload, f, indent=2)
    print(f"Saved {len(targets)} episodes into -> {OUT_JSON}", flush=True)


if __name__ == "__main__":
    main()
