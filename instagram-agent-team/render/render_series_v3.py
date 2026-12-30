#!/usr/bin/env python3
"""Preview frames and render EP04–EP08 Reels (1080x1920 @ 30fps) from series_v3_stage_data.json."""

import argparse
import json
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from render_formats import FPS, capture_png, launch_chrome, load_stage

HTML_PATH = os.path.join(ROOT, "reel-v3-stage.html")
DATA_JSON = os.path.join(ROOT, "series_v3_stage_data.json")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview-frames", action="store_true")
    parser.add_argument("--reels", nargs="+", default=None)
    args = parser.parse_args()

    with open(DATA_JSON) as f:
        stage_data = json.load(f)

    keys = args.reels or list(stage_data.keys())
    user_data = os.path.join(ROOT, "_chrome_profile_v3")
    tmp_dir = os.path.join(ROOT, "_tmp_v3")
    preview_dir = os.path.join(ROOT, "_preview_v3")
    shutil.rmtree(user_data, ignore_errors=True)
    os.makedirs(user_data, exist_ok=True)
    os.makedirs(tmp_dir, exist_ok=True)

    chrome, ws = launch_chrome(user_data)
    try:
        load_stage(ws, HTML_PATH)
        for key in keys:
            ep = stage_data[key]
            ws.call("Runtime.evaluate", {"expression": f"window.setEpisodeData({json.dumps(ep)})", "returnByValue": True})
            ranges = ep["ranges"]
            if args.preview_frames:
                os.makedirs(preview_dir, exist_ok=True)
                pts = [("00_cover", 0.0)] + [
                    (f"0{i+1}", round((r0 + r1) * 0.52, 2)) for i, (r0, r1) in enumerate(ranges)
                ]
                for tag, ts in pts:
                    out_png = os.path.join(preview_dir, f"{key}_{tag}.png")
                    with open(out_png, "wb") as f:
                        f.write(capture_png(ws, ts))
                print(f"Previewed {key} ({len(pts)} frames)", flush=True)
            else:
                dur = ep["duration"]
                total_frames = int(FPS * dur)
                silent_mp4 = os.path.join(tmp_dir, f"{key}_silent.mp4")
                print(f"Rendering {key} ({total_frames} frames / {dur:.1f}s)...", flush=True)
                ff = subprocess.Popen(
                    [
                        "ffmpeg", "-y", "-f", "image2pipe", "-vcodec", "png", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                        "-an", "-movflags", "+faststart", silent_mp4,
                    ],
                    stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                )
                for frame in range(total_frames):
                    ff.stdin.write(capture_png(ws, frame / FPS))
                ff.stdin.close()
                err = ff.stderr.read().decode(errors="ignore")
                if ff.wait() != 0:
                    raise RuntimeError(f"ffmpeg failed for {key}: {err}")

                subprocess.run(
                    [
                        "ffmpeg", "-y", "-i", silent_mp4, "-i", ep["wav"],
                        "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                        "-movflags", "+faststart", "-shortest", ep["out"],
                    ],
                    check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                )
                print(f"Built {ep['out']}", flush=True)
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
