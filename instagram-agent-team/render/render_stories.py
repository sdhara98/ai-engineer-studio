#!/usr/bin/env python3
"""Render all 1080x1920 Story JPEGs (EP03-EP08 + Start Here) for @learnai4all."""

import base64
import json
import os
import shutil
import sys
import time

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from render_formats import launch_chrome
from series_v3_data import EPISODES_V3

HTML_PATH = os.path.join(ROOT, "story-stage.html")
OUT_DIR = os.path.join(os.path.dirname(ROOT), "assets")

EP03_STORY = {
    "pill": "@learnai4all · EP03 CHEAT SHEET",
    "head": "Stop Cleaning JSON",
    "sub": "With Regex.",
    "col": "#FF4D6D",
    "desc": "Begging prompts still leak markdown backticks. Enforce this structured output stack:",
    "rows": [
        ["00", "Prompt + Regex", "Breaks on backticks & trailing commas", "#FF4D6D", "row-danger"],
        ["01", "response_format", "Grammar locks every decoded token", "#38CCFF", ""],
        ["02", "Strict Tool Args", "strict=True before touching DB", "#14D994", ""],
        ["03", "Freeze KV Prefix", "Static schema first -> -90% cached", "#2EE6D1", ""],
        ["!!", "Schema Catch ★", "Keep objects flat (<= 2 levels)", "#FFCC38", "row-highlight"],
    ],
    "before": "Raw Prompt ──► ```json leak ──► JSONDecodeError",
    "after": "Strict Schema ──► Prefix Cache ──► 100% Valid JSON",
    "cta": "Watch the full EP03 Reel on the grid ↓",
}


def main():
    user_data = os.path.join(ROOT, "_chrome_profile_stories")
    shutil.rmtree(user_data, ignore_errors=True)
    os.makedirs(user_data, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)

    stories = [("story-03-ep03-json.jpg", EP03_STORY)]
    for ep_id, ep in EPISODES_V3.items():
        stories.append((f"story-{ep_id[2:].lower()}-{ep_id.lower()}-{ep['slug']}.jpg", ep["story"]))

    chrome, ws = launch_chrome(user_data)
    try:
        ws.call("Emulation.setDeviceMetricsOverride", {"width": 1080, "height": 1920, "deviceScaleFactor": 1, "mobile": False})
        ws.call("Page.navigate", {"url": f"file://{HTML_PATH}"})
        time.sleep(0.5)

        for filename, cfg in stories:
            out_path = os.path.join(OUT_DIR, filename)
            payload = {
                "pill": cfg["pill"],
                "head": cfg["head"],
                "sub": cfg["sub"],
                "subColor": cfg["col"],
                "desc": cfg["desc"],
                "rows": cfg["rows"],
                "footerHtml": (
                    f'<div class="pipe-box mono">'
                    f'<div class="pipe-row"><span class="pipe-tag" style="background:rgba(255,77,109,0.16);color:#FF4D6D;">BEFORE</span>'
                    f'<span style="color:#FDA4AF;">{cfg["before"]}</span></div>'
                    f'<div class="pipe-row"><span class="pipe-tag" style="background:rgba(20,217,148,0.16);color:#14D994;">AFTER</span>'
                    f'<span style="color:#A7F3D0;">{cfg["after"]}</span></div>'
                    f'</div>'
                ),
                "cta": cfg["cta"],
            }
            ws.call("Runtime.evaluate", {"expression": f"window.renderCustomStory({json.dumps(payload)})", "returnByValue": True})
            time.sleep(0.2)
            shot = ws.call("Page.captureScreenshot", {"format": "jpeg", "quality": 94, "fromSurface": True})
            with open(out_path, "wb") as f:
                f.write(base64.b64decode(shot["data"]))
            print(f"Wrote {out_path}", flush=True)
    finally:
        try:
            ws.close()
        except Exception:
            pass
        chrome.terminate()
        chrome.wait(timeout=5)
        shutil.rmtree(user_data, ignore_errors=True)


if __name__ == "__main__":
    main()
