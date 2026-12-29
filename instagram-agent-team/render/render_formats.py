#!/usr/bin/env python3
"""Preview key PNG frames and render EP01 Formats B, C, and D (1080x1920 @ 30fps) with warm ambient chord scores."""

import argparse
import base64
import json
import math
import os
import shutil
import socket
import struct
import subprocess
import time
import urllib.request
import wave

ROOT = os.path.dirname(os.path.abspath(__file__))
CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FPS = 30
SR = 48000

# Harmonic progressions tuned to each format's exact edit points (warm Dm9 / Bbmaj7 / Fmaj7 / C9sus4 palette)
CHORD_SHAPES = {
    "Dm9": [73.42, 146.83, 220.00, 261.63, 329.63],
    "Bbmaj7": [58.27, 174.61, 220.00, 293.66, 349.23],
    "Gm9": [98.00, 146.83, 233.08, 293.66, 440.00],
    "Fmaj7": [87.31, 174.61, 220.00, 261.63, 329.63],
    "C9sus": [65.41, 196.00, 261.63, 293.66, 392.00],
    "Am7": [55.00, 164.81, 220.00, 261.63, 392.00],
}

FORMATS = {
    "B": {
        "name": "Format B - Live Terminal & Code Diff",
        "html": os.path.join(ROOT, "ep01-formatB-terminal.html"),
        "out": os.path.join(ROOT, "ep01-formatB-terminal.mp4"),
        "duration": 24.0,
        "preview_times": [
            ("01_hook", 1.2),
            ("02_backend", 4.1),
            ("03_evals_twist", 13.0),
            ("04_mid_late", 17.0),
            ("05_finale", 22.8),
        ],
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
    },
    "C": {
        "name": "Format C - Fast Kinetic Editorial",
        "html": os.path.join(ROOT, "ep01-formatC-kinetic.html"),
        "out": os.path.join(ROOT, "ep01-formatC-kinetic.mp4"),
        "duration": 20.0,
        "preview_times": [
            ("01_hook", 0.9),
            ("02_step02", 6.5),
            ("03_evals_twist", 10.6),
            ("04_step07", 16.1),
            ("05_finale", 19.2),
        ],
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
    },
    "D": {
        "name": "Format D - High-Save Bento Roadmap Grid",
        "html": os.path.join(ROOT, "ep01-formatD-blueprint.html"),
        "out": os.path.join(ROOT, "ep01-formatD-blueprint.mp4"),
        "duration": 26.0,
        "preview_times": [
            ("01_hook", 1.2),
            ("02_early", 6.5),
            ("03_evals_twist", 12.2),
            ("04_late", 20.5),
            ("05_finale", 24.8),
        ],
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
    },
}


class SimpleWS:
    """Minimal RFC-6455 WebSocket client with multi-frame payload reassembly for CDP screenshots."""

    def __init__(self, ws_url):
        rest = ws_url[5:]
        host_port, path = rest.split("/", 1)
        host, port = host_port.split(":")
        self.sock = socket.create_connection((host, int(port)), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode()
        req = (
            f"GET /{path} HTTP/1.1\r\nHost: {host_port}\r\nUpgrade: websocket\r\n"
            f"Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode())
        buf = b""
        while b"\r\n\r\n" not in buf:
            buf += self.sock.recv(4096)
        self._extra = buf.split(b"\r\n\r\n", 1)[1]
        self._msg_id = 0

    def _recv_exact(self, n):
        chunks = []
        if self._extra:
            take = self._extra[:n]
            chunks.append(take)
            self._extra = self._extra[n:]
            n -= len(take)
        while n > 0:
            data = self.sock.recv(n)
            if not data:
                raise EOFError("WebSocket closed")
            chunks.append(data)
            n -= len(data)
        return b"".join(chunks)

    def _send_text(self, text):
        data = text.encode("utf-8")
        mask = os.urandom(4)
        header = bytearray([0x81])
        length = len(data)
        if length < 126:
            header.append(0x80 | length)
        elif length < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", length))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", length))
        header.extend(mask)
        self.sock.sendall(bytes(header) + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def _recv_frame(self):
        fragments = []
        while True:
            b1, b2 = self._recv_exact(2)
            fin = (b1 & 0x80) != 0
            opcode = b1 & 0x0F
            length = b2 & 0x7F
            if length == 126:
                length = struct.unpack("!H", self._recv_exact(2))[0]
            elif length == 127:
                length = struct.unpack("!Q", self._recv_exact(8))[0]
            if (b2 & 0x80) != 0:
                mask = self._recv_exact(4)
                raw = bytearray(self._recv_exact(length))
                for i in range(length):
                    raw[i] ^= mask[i % 4]
                payload = bytes(raw)
            else:
                payload = self._recv_exact(length)
            if opcode == 0x9:
                continue
            if opcode == 0x8:
                raise EOFError("WebSocket closed")
            fragments.append(payload)
            if fin:
                break
        return b"".join(fragments).decode("utf-8")

    def call(self, method, params=None):
        self._msg_id += 1
        cid = self._msg_id
        self._send_text(json.dumps({"id": cid, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(self._recv_frame())
            if msg.get("id") == cid:
                if "error" in msg:
                    raise RuntimeError(msg["error"])
                return msg.get("result", {})

    def close(self):
        self.sock.close()


def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def soft_ep_tone(freq, t, dur):
    """Warm filtered electric-piano / felt-pad partial blend."""
    env = min(1.0, t / 0.12) * math.exp(-max(0.0, t - 0.16) / (dur * 0.58))
    return (
        math.sin(2.0 * math.pi * freq * t) * 0.72
        + math.sin(2.0 * math.pi * freq * 2.0 * t) * 0.18 * math.exp(-t * 1.4)
        + math.sin(2.0 * math.pi * freq * 3.0 * t) * 0.06 * math.exp(-t * 2.4)
    ) * env


def render_chord_wav(out_wav, duration, cues):
    """Synthesize a clean stereo Rhodes/felt-pad underscore synced to format cues."""
    total_samples = int(SR * duration)
    left = [0.0] * total_samples
    right = [0.0] * total_samples

    for start_s, dur_s, chord_name in cues:
        notes = CHORD_SHAPES[chord_name]
        i0 = int(start_s * SR)
        cnt = int(dur_s * SR)
        for k in range(cnt):
            idx = i0 + k
            if idx >= total_samples:
                break
            t = k / SR
            mix_l = mix_r = 0.0
            for j, freq in enumerate(notes):
                stagger_t = t - j * 0.032
                if stagger_t <= 0.0:
                    continue
                val = soft_ep_tone(freq, stagger_t, dur_s)
                pan = 0.5 + ((j - 2.0) * 0.12)
                mix_l += val * (1.0 - pan * 0.45)
                mix_r += val * (0.55 + pan * 0.45)
            left[idx] += mix_l * 0.115
            right[idx] += mix_r * 0.115

    fade_in = int(0.07 * SR)
    fade_out = int(0.32 * SR)
    for k in range(min(fade_in, total_samples)):
        w = k / fade_in
        left[k] *= w
        right[k] *= w
    for k in range(min(fade_out, total_samples)):
        w = 1.0 - (k / fade_out)
        left[total_samples - fade_out + k] *= w
        right[total_samples - fade_out + k] *= w

    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        buf = bytearray()
        for i in range(total_samples):
            buf.extend(
                struct.pack(
                    "<hh",
                    int(max(-1.0, min(1.0, math.tanh(left[i]))) * 32767),
                    int(max(-1.0, min(1.0, math.tanh(right[i]))) * 32767),
                )
            )
        wf.writeframes(buf)


def launch_chrome(user_data):
    port = find_free_port()
    proc = subprocess.Popen(
        [
            CHROME_BIN,
            "--headless=new",
            "--disable-gpu-sandbox",
            "--use-gl=angle",
            "--use-angle=metal",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={user_data}",
            "--window-size=1080,1920",
            "--force-device-scale-factor=1",
            "--hide-scrollbars",
            "about:blank",
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    ws_url = None
    for _ in range(40):
        try:
            pages = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/json").read())
            for page in pages:
                if page.get("type") == "page":
                    ws_url = page["webSocketDebuggerUrl"]
                    break
            if ws_url:
                break
        except Exception:
            time.sleep(0.2)
    if not ws_url:
        proc.terminate()
        raise RuntimeError("Could not connect to Headless Chrome DevTools")

    ws = SimpleWS(ws_url)
    ws.call(
        "Emulation.setDeviceMetricsOverride",
        {"width": 1080, "height": 1920, "deviceScaleFactor": 1, "mobile": False},
    )
    return proc, ws


def load_stage(ws, html_path):
    ws.call("Page.navigate", {"url": f"file://{html_path}"})
    for _ in range(50):
        res = ws.call(
            "Runtime.evaluate",
            {"expression": "typeof window.renderAt === 'function'", "returnByValue": True},
        )
        if res.get("result", {}).get("value") is True:
            time.sleep(0.25)
            return
        time.sleep(0.1)
    raise RuntimeError(f"Timed out loading {html_path}")


def capture_png(ws, t):
    ws.call("Runtime.evaluate", {"expression": f"window.renderAt({t:.5f})", "returnByValue": True})
    shot = ws.call("Page.captureScreenshot", {"format": "png", "fromSurface": True})
    return base64.b64decode(shot["data"])


def run_preview_frames(ws, keys, preview_dir):
    os.makedirs(preview_dir, exist_ok=True)
    for key in keys:
        cfg = FORMATS[key]
        load_stage(ws, cfg["html"])
        for tag, ts in cfg["preview_times"]:
            out_png = os.path.join(preview_dir, f"fmt{key}_{tag}.png")
            with open(out_png, "wb") as f:
                f.write(capture_png(ws, ts))
            print(f"Previewed {out_png} @ {ts:.1f}s", flush=True)


def run_full_render(ws, keys, tmp_dir):
    os.makedirs(tmp_dir, exist_ok=True)
    for key in keys:
        cfg = FORMATS[key]
        dur = cfg["duration"]
        total_frames = int(FPS * dur)
        silent_mp4 = os.path.join(tmp_dir, f"fmt{key}_silent.mp4")
        wav_path = os.path.join(tmp_dir, f"fmt{key}_ambient.wav")

        print(f"Rendering {cfg['name']} ({total_frames} frames / {dur:.1f}s)...", flush=True)
        render_chord_wav(wav_path, dur, cfg["cues"])
        load_stage(ws, cfg["html"])

        ff = subprocess.Popen(
            [
                "ffmpeg", "-y", "-f", "image2pipe", "-vcodec", "png", "-r", str(FPS), "-i", "-",
                "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                "-an", "-movflags", "+faststart", silent_mp4,
            ],
            stdin=subprocess.PIPE,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.PIPE,
        )
        for frame in range(total_frames):
            t = frame / FPS
            ff.stdin.write(capture_png(ws, t))
            if frame % 180 == 0 and frame > 0:
                print(f"  Format {key}: {frame}/{total_frames} frames ({t:.1f}s)", flush=True)

        ff.stdin.close()
        err = ff.stderr.read().decode(errors="ignore")
        if ff.wait() != 0:
            raise RuntimeError(f"ffmpeg video encode failed for Format {key}: {err}")

        subprocess.run(
            [
                "ffmpeg", "-y", "-i", silent_mp4, "-i", wav_path,
                "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", "-shortest", cfg["out"],
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print(f"Built {cfg['out']}", flush=True)


def main():
    parser = argparse.ArgumentParser(description="Render EP01 Formats B, C, D")
    parser.add_argument("--preview-frames", action="store_true", help="Capture key PNG samples only")
    parser.add_argument("--formats", nargs="+", choices=["B", "C", "D"], default=["B", "C", "D"])
    args = parser.parse_args()

    user_data = os.path.join(ROOT, "_chrome_profile_formats")
    tmp_dir = os.path.join(ROOT, "_tmp_formats")
    preview_dir = os.path.join(ROOT, "_preview_frames_formats")

    shutil.rmtree(user_data, ignore_errors=True)
    os.makedirs(user_data, exist_ok=True)
    chrome, ws = launch_chrome(user_data)

    try:
        if args.preview_frames:
            run_preview_frames(ws, args.formats, preview_dir)
        else:
            run_full_render(ws, args.formats, tmp_dir)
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
