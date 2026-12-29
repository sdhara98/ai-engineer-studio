#!/usr/bin/env python3
"""Render 1080x1920 Story PNG previews for @learnai4all."""

import base64
import os
import shutil
import time
from render_formats import launch_chrome

ROOT = os.path.dirname(os.path.abspath(__file__))
HTML_PATH = os.path.join(ROOT, "story-stage.html")
OUT_DIR = os.path.join(os.path.dirname(ROOT), "assets")


def main():
    user_data = os.path.join(ROOT, "_chrome_profile_stories")
    shutil.rmtree(user_data, ignore_errors=True)
    os.makedirs(user_data, exist_ok=True)
    os.makedirs(OUT_DIR, exist_ok=True)

    chrome, ws = launch_chrome(user_data)
    try:
        ws.call("Emulation.setDeviceMetricsOverride", {"width": 1080, "height": 1920, "deviceScaleFactor": 1, "mobile": False})
        ws.call("Page.navigate", {"url": f"file://{HTML_PATH}"})
        time.sleep(0.5)

        cards = [
            ("start_here", os.path.join(OUT_DIR, "story-01-start-here.png")),
            ("ab_poll", os.path.join(OUT_DIR, "story-02-format-poll.png")),
        ]
        for mode, out_path in cards:
            ws.call("Runtime.evaluate", {"expression": f"window.renderStory('{mode}')", "returnByValue": True})
            time.sleep(0.2)
            shot = ws.call("Page.captureScreenshot", {"format": "png", "fromSurface": True})
            with open(out_path, "wb") as f:
                f.write(base64.b64decode(shot["data"]))
            print(f"Wrote {out_path}")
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
