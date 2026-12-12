#!/usr/bin/env python3
"""Speed - simple internet speed test (for Termux).
Measures latency, download and upload speed. Uses your data, about 13 MB."""

import socket
import sys
import time
import urllib.request

W = 46
USE_COLOR = sys.stdout.isatty()
CODES = {"red": "31", "green": "32", "yellow": "33", "cyan": "36", "bold": "1"}
DOWN_URL = "https://speed.cloudflare.com/__down?bytes=%d"
UP_URL = "https://speed.cloudflare.com/__up"
DOWN_BYTES = 10_000_000
UP_BYTES = 3_000_000


def paint(text, color):
    if not USE_COLOR or not color:
        return text
    return f"\033[{CODES[color]}m{text}\033[0m"


def fit(text):
    text = text if len(text) <= W - 2 else text[:W - 5] + "..."
    return text.ljust(W - 2)


def box(title, lines):
    print(paint("╔" + "═" * W + "╗", "cyan"))
    print(paint("║", "cyan") + " " + paint(fit(title), "bold") + " " + paint("║", "cyan"))
    print(paint("╠" + "═" * W + "╣", "cyan"))
    for text, color in lines:
        print(paint("║", "cyan") + " " + paint(fit(text), color) + " " + paint("║", "cyan"))
    print(paint("╚" + "═" * W + "╝", "cyan"))


def latency(host="1.1.1.1", port=443, tries=4):
    times = []
    for _ in range(tries):
        start = time.time()
        try:
            with socket.create_connection((host, port), timeout=3):
                times.append((time.time() - start) * 1000)
        except OSError:
            pass
    return sum(times) / len(times) if times else None


def download(url=None, size=DOWN_BYTES):
    url = url or (DOWN_URL % size)
    start = time.time()
    total = 0
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            while True:
                chunk = r.read(65536)
                if not chunk:
                    break
                total += len(chunk)
    except Exception:
        return None
    secs = time.time() - start
    return total * 8 / secs / 1e6 if total and secs > 0 else None


def upload(url=UP_URL, size=UP_BYTES):
    data = b"0" * size
    req = urllib.request.Request(url, data=data, method="POST",
                                 headers={"Content-Type": "application/octet-stream"})
    start = time.time()
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            r.read()
    except Exception:
        return None
    secs = time.time() - start
    return size * 8 / secs / 1e6 if secs > 0 else None


def fmt(value, unit):
    return f"{value:.1f} {unit}" if value is not None else "failed"


def main():
    print("  Testing latency ...")
    lat = latency()
    print("  Testing download (about 10 MB) ...")
    down = download()
    print("  Testing upload (about 3 MB) ...")
    up = upload()
    print()
    lines = [
        (f"Latency  : {fmt(lat, 'ms')}", "green" if lat is not None else "red"),
        (f"Download : {fmt(down, 'Mbps')}", "green" if down is not None else "red"),
        (f"Upload   : {fmt(up, 'Mbps')}", "green" if up is not None else "red"),
    ]
    if lat is None and down is None and up is None:
        lines.append(("", None))
        lines.append(("No internet connection found.", "red"))
    box("INTERNET SPEED TEST", lines)


if __name__ == "__main__":
    main()
