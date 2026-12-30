#!/usr/bin/env python3
"""Sync subtitle JSON cues, preview key PNG frames, and render EP02 & EP03 Reels (1080x1920 @ 30fps)."""

import argparse
import json
import os
import re
import shutil
import subprocess
from render_formats import FPS, capture_png, launch_chrome, load_stage

ROOT = os.path.dirname(os.path.abspath(__file__))
AUDIO_DIR = os.path.join(ROOT, "gemini_audio_v2")

TARGETS = {
    "EP02": {
        "html": os.path.join(ROOT, "ep02-stage.html"),
        "cues": os.path.join(ROOT, "ep02_cues.json"),
        "wav": os.path.join(AUDIO_DIR, "ep02_master.wav"),
        "out": os.path.join(ROOT, "ep02-ai-api-504-timeout.mp4"),
        "duration": 24.0,
        "previews": [("01_hook", 1.1), ("02_fail", 4.1), ("03_sse", 7.8), ("04_idemp", 13.7), ("05_catch", 17.2), ("06_cta", 21.6)],
    },
    "EP03": {
        "html": os.path.join(ROOT, "ep03-stage.html"),
        "cues": os.path.join(ROOT, "ep03_cues.json"),
        "wav": os.path.join(AUDIO_DIR, "ep03_master.wav"),
        "out": os.path.join(ROOT, "ep03-stop-regex-llm-json.mp4"),
        "duration": 23.5,
        "previews": [
            ("00_cover", 0.0),
            ("01_crash", 1.1),
            ("02_regex", 4.1),
            ("03_schema", 8.0),
            ("04_cache", 14.1),
            ("05_catch", 17.5),
            ("06_cta", 21.4),
        ],
    },
}


def inject_subtitles_into_html(html_path, cues_path):
    with open(cues_path, "r") as f:
        cues = json.load(f)["subtitles"]
    with open(html_path, "r") as f:
        html = f.read()
    payload = "/*SUBS_START*/" + json.dumps(cues, ensure_ascii=False) + "/*SUBS_END*/"
    updated = re.sub(r"/\*SUBS_START\*/.*?/\*SUBS_END\*/", lambda _: payload, html, flags=re.DOTALL)
    with open(html_path, "w") as f:
        f.write(updated)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview-frames", action="store_true")
    parser.add_argument("--reels", nargs="+", choices=["EP02", "EP03"], default=["EP02", "EP03"])
    args = parser.parse_args()

    for key in args.reels:
        inject_subtitles_into_html(TARGETS[key]["html"], TARGETS[key]["cues"])

    user_data = os.path.join(ROOT, "_chrome_profile_ep23")
    tmp_dir = os.path.join(ROOT, "_tmp_ep23")
    preview_dir = os.path.join(ROOT, "_preview_ep23")
    shutil.rmtree(user_data, ignore_errors=True)
    os.makedirs(user_data, exist_ok=True)
    os.makedirs(tmp_dir, exist_ok=True)

    chrome, ws = launch_chrome(user_data)
    try:
        if args.preview_frames:
            os.makedirs(preview_dir, exist_ok=True)
            for key in args.reels:
                cfg = TARGETS[key]
                load_stage(ws, cfg["html"])
                for tag, ts in cfg["previews"]:
                    out_png = os.path.join(preview_dir, f"{key}_{tag}.png")
                    with open(out_png, "wb") as f:
                        f.write(capture_png(ws, ts))
                    print(f"Previewed {out_png} @ {ts:.1f}s", flush=True)
        else:
            for key in args.reels:
                cfg = TARGETS[key]
                dur = cfg["duration"]
                total_frames = int(FPS * dur)
                silent_mp4 = os.path.join(tmp_dir, f"{key}_silent.mp4")

                print(f"Rendering {key} ({total_frames} frames / {dur:.1f}s)...", flush=True)
                load_stage(ws, cfg["html"])
                ff = subprocess.Popen(
                    [
                        "ffmpeg", "-y", "-f", "image2pipe", "-vcodec", "png", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                        "-an", "-movflags", "+faststart", silent_mp4,
                    ],
                    stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                )
                for frame in range(total_frames):
                    t = frame / FPS
                    ff.stdin.write(capture_png(ws, t))
                    if frame % 180 == 0 and frame > 0:
                        print(f"  {key}: {frame}/{total_frames} ({t:.1f}s)", flush=True)
                ff.stdin.close()
                err = ff.stderr.read().decode(errors="ignore")
                if ff.wait() != 0:
                    raise RuntimeError(f"ffmpeg failed for {key}: {err}")

                subprocess.run(
                    [
                        "ffmpeg", "-y", "-i", silent_mp4, "-i", cfg["wav"],
                        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", "-shortest", cfg["out"],
                    ],
                    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
                print(f"Built {cfg['out']}", flush=True)
    finally:
        try:
            ws.close()
        except Exception:
            pass
        chrome.terminate()
        chrome.wait(timeout=5)
        shutil.rmtree(user_data, ignore_errors=True)
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    main()
