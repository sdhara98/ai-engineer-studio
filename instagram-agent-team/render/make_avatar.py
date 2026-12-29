#!/usr/bin/env python3
"""Render crisp 1080x1080 PNG profile avatar for @learnai4all."""

import base64
import os
import shutil
import time
from render_formats import launch_chrome

ROOT = os.path.dirname(os.path.abspath(__file__))
HTML_PATH = os.path.join(ROOT, "avatar-stage.html")
OUT_PNG = os.path.join(os.path.dirname(ROOT), "assets", "learnai4all-profile-avatar.png")


def main():
    user_data = os.path.join(ROOT, "_chrome_profile_avatar")
    shutil.rmtree(user_data, ignore_errors=True)
    os.makedirs(user_data, exist_ok=True)
    os.makedirs(os.path.dirname(OUT_PNG), exist_ok=True)

    chrome, ws = launch_chrome(user_data)
    try:
        ws.call("Emulation.setDeviceMetricsOverride", {"width": 1080, "height": 1080, "deviceScaleFactor": 1, "mobile": False})
        ws.call("Page.navigate", {"url": f"file://{HTML_PATH}"})
        time.sleep(0.5)
        shot = ws.call("Page.captureScreenshot", {"format": "png", "fromSurface": True})
        with open(OUT_PNG, "wb") as f:
            f.write(base64.b64decode(shot["data"]))
        print(f"Wrote {OUT_PNG}")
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
