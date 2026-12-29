#!/usr/bin/env python3
"""Render EP01 v3 1080x1920 MP4 cleanly via Headless Chrome CDP + ffmpeg."""

import argparse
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
WAV_SFX = os.path.join(ROOT, "ep01-sfx-master.wav")
OUT_SFX_MP4 = os.path.join(ROOT, "ep01-sfx-only.mp4")
OUT_VO_MP4 = os.path.join(ROOT, "ep01-with-vo.mp4")

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FPS = 30
DUR = 32.0
TOTAL_FRAMES = int(FPS * DUR)  # 960 frames @ 1080x1920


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
                raise EOFError("WebSocket closed by Chrome")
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


def render_vo_wav(vo_wav_path):
    segments = [
        (0.08, "Already write backend code? Stop learning AI backwards."),
        (2.50, "Master these eight layers, in this exact order."),
        (5.30, "One: fast-track backend, streaming, rate limits, retries."),
        (7.90, "Two: master LLMs, JSON schemas, caching, tool calls."),
        (10.50, "Three: build real RAG, hybrid search, reranking, citations."),
        (13.95, "Four, the secret weapon: evals right here."),
        (15.05, "Test twenty queries before adding agents."),
        (17.90, "Five: bounded agents, MCP tools, memory, checkpoints."),
        (20.40, "Six: system design, smart routing, caching, fallbacks."),
        (22.80, "Seven: attack your own agent, then guard every boundary."),
        (25.20, "Eight: deploy with v L L M, quantization, and unit cost."),
        (27.80, "One weekend at a time, while keeping your day job. Save this roadmap."),
    ]
    tmp_dir = os.path.join(ROOT, "_tmp_vo")
    os.makedirs(tmp_dir, exist_ok=True)
    inputs = ["-i", WAV_SFX]
    filter_parts = ["[0:a]volume=0.82[sfx]"]
    mix_labels = ["[sfx]"]
    for idx, (start_s, text) in enumerate(segments):
        aiff = os.path.join(tmp_dir, f"vo_{idx}.aiff")
        subprocess.run(["say", "-v", "Daniel", "-r", "202", "-o", aiff, text], check=True)
        inputs.extend(["-i", aiff])
        ms = int(start_s * 1000)
        lbl = f"[v{idx}]"
        filter_parts.append(f"[{idx+1}:a]adelay={ms}|{ms},volume=1.35{lbl}")
        mix_labels.append(lbl)

    mix_expr = "".join(mix_labels) + f"amix=inputs={len(mix_labels)}:duration=first:normalize=0,alimiter=limit=0.95[out]"
    filter_complex = ";".join(filter_parts + [mix_expr])
    subprocess.run(
        ["ffmpeg", "-y", *inputs, "-filter_complex", filter_complex, "-map", "[out]", "-ar", "48000", "-ac", "2", vo_wav_path],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--preview-frames", action="store_true")
    args = parser.parse_args()

    port = 9244
    user_data = os.path.join(ROOT, "_chrome_profile")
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

        if args.preview_frames:
            sample_dir = os.path.join(ROOT, "_preview_frames")
            os.makedirs(sample_dir, exist_ok=True)
            for name, t in [("01_hook", 0.3), ("02_evals_gold", 15.2), ("03_finale", 28.5)]:
                ws.call("Runtime.evaluate", {"expression": f"window.renderAt({t:.5f})", "returnByValue": True})
                shot = ws.call("Page.captureScreenshot", {"format": "png", "fromSurface": True})
                p = os.path.join(sample_dir, f"{name}.png")
                with open(p, "wb") as f:
                    f.write(base64.b64decode(shot["data"]))
                print(f"Saved {p}")
            ws.close()
            return

        ff = subprocess.Popen(
            [
                "ffmpeg", "-y", "-f", "image2pipe", "-vcodec", "png", "-r", str(FPS), "-i", "-",
                "-i", WAV_SFX, "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", OUT_SFX_MP4,
            ],
            stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
        )

        for frame in range(TOTAL_FRAMES):
            t = frame / FPS
            ws.call("Runtime.evaluate", {"expression": f"window.renderAt({t:.5f})", "returnByValue": True})
            shot = ws.call("Page.captureScreenshot", {"format": "png", "fromSurface": True})
            ff.stdin.write(base64.b64decode(shot["data"]))
            if frame % 150 == 0:
                print(f"Rendered {frame}/{TOTAL_FRAMES} frames ({t:.1f}s)...", flush=True)

        ff.stdin.close()
        err = ff.stderr.read().decode(errors="ignore")
        if ff.wait() != 0:
            raise RuntimeError(f"ffmpeg failed: {err}")
        print(f"Built {OUT_SFX_MP4}")

        vo_mix_wav = os.path.join(ROOT, "ep01-vo-sfx-mix.wav")
        render_vo_wav(vo_mix_wav)
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", OUT_SFX_MP4, "-i", vo_mix_wav,
                "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT_VO_MP4,
            ],
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        print(f"Built {OUT_VO_MP4}")
        ws.close()
    finally:
        chrome.terminate()
        chrome.wait(timeout=5)


if __name__ == "__main__":
    main()
