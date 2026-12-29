#!/usr/bin/env python3
"""Render EP01 1080x1920 silent-ready MP4 + warm ambient-music MP4 (zero TTS/robotic SFX)."""

import base64
import json
import os
import socket
import struct
import subprocess
import time
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
HTML_PATH = os.path.join(ROOT, "ep01-render-stage.html")
AMBIENT_WAV = os.path.join(ROOT, "ep01-ambient-music.wav")
OUT_SILENT_MP4 = os.path.join(ROOT, "ep01-silent-ready.mp4")
OUT_AMBIENT_MP4 = os.path.join(ROOT, "ep01-ambient-music.mp4")

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FPS = 30
DUR = 32.0
TOTAL_FRAMES = int(FPS * DUR)


class SimpleWS:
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
            d = self.sock.recv(n)
            if not d:
                raise EOFError("WebSocket closed")
            chunks.append(d)
            n -= len(d)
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


def main():
    port = 9245
    user_data = os.path.join(ROOT, "_chrome_profile_v4")
    os.makedirs(user_data, exist_ok=True)
    chrome = subprocess.Popen(
        [
            CHROME_BIN, "--headless=new", "--disable-gpu-sandbox", "--use-gl=angle", "--use-angle=metal",
            f"--remote-debugging-port={port}", f"--user-data-dir={user_data}",
            "--window-size=1080,1920", "--force-device-scale-factor=1", "--hide-scrollbars",
            f"file://{HTML_PATH}",
        ],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )

    try:
        ws_url = None
        for _ in range(40):
            try:
                pages = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/json").read())
                for p in pages:
                    if p.get("type") == "page":
                        ws_url = p["webSocketDebuggerUrl"]
                        break
                if ws_url:
                    break
            except Exception:
                time.sleep(0.25)
        if not ws_url:
            raise RuntimeError("Could not connect to Headless Chrome DevTools")

        ws = SimpleWS(ws_url)
        ws.call("Emulation.setDeviceMetricsOverride", {"width": 1080, "height": 1920, "deviceScaleFactor": 1, "mobile": False})
        time.sleep(0.6)

        # Build silent-ready H.264 MP4 (ideal for adding trending IG Reels audio directly!)
        ff = subprocess.Popen(
            [
                "ffmpeg", "-y", "-f", "image2pipe", "-vcodec", "png", "-r", str(FPS), "-i", "-",
                "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                "-an", "-movflags", "+faststart", OUT_SILENT_MP4,
            ],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )

        for frame in range(TOTAL_FRAMES):
            t = frame / FPS
            ws.call("Runtime.evaluate", {"expression": f"window.renderAt({t:.5f})", "returnByValue": True})
            shot = ws.call("Page.captureScreenshot", {"format": "png", "fromSurface": True})
            ff.stdin.write(base64.b64decode(shot["data"]))
            if frame % 160 == 0:
                print(f"Rendered {frame}/{TOTAL_FRAMES} frames ({t:.1f}s)...", flush=True)

        ff.stdin.close()
        err = ff.stderr.read().decode(errors="ignore")
        if ff.wait() != 0:
            raise RuntimeError(f"ffmpeg failed: {err}")
        print(f"Built {OUT_SILENT_MP4}")

        # Mux warm minimal ambient Rhodes underscore -> ep01-ambient-music.mp4
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", OUT_SILENT_MP4, "-i", AMBIENT_WAV,
                "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                "-movflags", "+faststart", "-shortest", OUT_AMBIENT_MP4,
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        print(f"Built {OUT_AMBIENT_MP4}")
        ws.close()
    finally:
        chrome.terminate()
        chrome.wait(timeout=5)


if __name__ == "__main__":
    main()
