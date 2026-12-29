#!/usr/bin/env python3
"""Re-mix VO onto existing ep01-sfx-only.mp4 with zero overlapping speech or cutoff."""

import os
import subprocess

ROOT = os.path.dirname(os.path.abspath(__file__))
WAV_SFX = os.path.join(ROOT, "ep01-sfx-master.wav")
OUT_SFX_MP4 = os.path.join(ROOT, "ep01-sfx-only.mp4")
OUT_VO_MP4 = os.path.join(ROOT, "ep01-with-vo.mp4")
VO_MIX_WAV = os.path.join(ROOT, "ep01-vo-sfx-mix.wav")


def get_dur(path):
    res = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", path],
        text=True,
    )
    return float(res.strip())


def main():
    segments = [
        (0.08, 2.30, "Already write backend code? Stop learning AI backwards."),
        (2.48, 5.05, "Master these eight layers, in this exact order."),
        (5.25, 7.65, "One: fast-track backend — streaming, rate limits, retries."),
        (7.85, 10.25, "Two: master LLMs — JSON schemas, caching, tool calls."),
        (10.45, 12.95, "Three: build real RAG — hybrid search, rerank, citations."),
        (13.92, 14.95, "Four: early evals, right here."),
        (15.05, 17.65, "Test twenty real queries before adding agents."),
        (17.85, 20.15, "Five: bounded agents — MCP tools, memory, checkpoints."),
        (20.35, 22.55, "Six: system design — routing, caching, fallbacks."),
        (22.75, 24.95, "Seven: break your own agent, then guard every boundary."),
        (25.15, 27.35, "Eight: deploy with v L L M, and track unit cost."),
        (27.75, 31.65, "One weekend at a time, keeping your day job. Save this roadmap."),
    ]
    tmp_dir = os.path.join(ROOT, "_tmp_vo")
    os.makedirs(tmp_dir, exist_ok=True)
    inputs = ["-i", WAV_SFX]
    filter_parts = ["[0:a]volume=0.80[sfx]"]
    mix_labels = ["[sfx]"]

    for idx, (start_s, end_s, text) in enumerate(segments):
        raw_aiff = os.path.join(tmp_dir, f"raw_{idx}.aiff")
        subprocess.run(["say", "-v", "Daniel", "-r", "212", "-o", raw_aiff, text], check=True)
        d = get_dur(raw_aiff)
        max_allowed = end_s - start_s
        tempo = 1.0
        if d > max_allowed:
            tempo = min(1.45, (d / max_allowed) * 1.03)
        inputs.extend(["-i", raw_aiff])
        ms = int(start_s * 1000)
        lbl = f"[v{idx}]"
        atempo_str = f"atempo={tempo:.3f}," if tempo > 1.01 else ""
        filter_parts.append(f"[{idx+1}:a]{atempo_str}adelay={ms}|{ms},volume=1.35{lbl}")
        mix_labels.append(lbl)

    mix_expr = "".join(mix_labels) + f"amix=inputs={len(mix_labels)}:duration=first:normalize=0,alimiter=limit=0.95[out]"
    filter_complex = ";".join(filter_parts + [mix_expr])
    subprocess.run(
        ["ffmpeg", "-y", *inputs, "-filter_complex", filter_complex, "-map", "[out]", "-ar", "48000", "-ac", "2", VO_MIX_WAV],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", OUT_SFX_MP4, "-i", VO_MIX_WAV,
            "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT_VO_MP4,
        ],
        check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    print(f"Re-muxed clean VO track -> {OUT_VO_MP4}")


if __name__ == "__main__":
    main()
