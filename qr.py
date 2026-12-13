#!/usr/bin/env python3
"""QR - make a QR code from text or a link (for Termux)."""
import os
import sys
from common import ensure, paint, pick

OUT = os.path.expanduser("~/storage/shared/Download/apl-qr.png")


def make(text=None):
    text = text or input("  Text or link: ").strip()
    if not text:
        print("  Nothing given.")
        return
    if not ensure("qrencode"):
        return
    print()
    import subprocess
    subprocess.run(["qrencode", "-t", "ANSIUTF8", text])
    print()
    folder = os.path.expanduser("~/storage/shared/Download")
    if os.path.isdir(folder):
        path = os.path.join(folder, "apl-qr.png")
        subprocess.run(["qrencode", "-o", path, text])
        print(paint(f"  Also saved as an image: Download/apl-qr.png", "green"))
    else:
        print("  Run 'apl files setup' once to also save it as an image.")


ACTIONS = [("make", "Make a QR code")]


def do(action, extra=None):
    make(" ".join(extra) if extra else None)


def menu():
    make()


def main():
    args = sys.argv[1:]
    if not args:
        menu()
        return
    if pick(ACTIONS, args[0]):
        do("make", args[1:])
    else:
        make(" ".join(args))


if __name__ == "__main__":
    main()
