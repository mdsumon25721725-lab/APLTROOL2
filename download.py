#!/usr/bin/env python3
"""Download - save a file or video from a link (for Termux)."""
import os
import sys
import urllib.request
from common import ensure, box, paint, pick, have

FOLDER = os.path.expanduser("~/storage/shared/Download")


def dest_folder():
    return FOLDER if os.path.isdir(FOLDER) else os.path.expanduser("~")


def file_download(url=None):
    url = url or input("  Link to the file: ").strip()
    if not url:
        print("  Nothing given.")
        return
    name = url.split("/")[-1].split("?")[0] or "apl-download"
    path = os.path.join(dest_folder(), name)
    print(f"  Saving to: {path}")
    try:
        urllib.request.urlretrieve(url, path)
        print(paint("  Done.", "green"))
    except Exception as e:
        print(paint(f"  Failed: {e}", "red"))


def video_download(url=None):
    url = url or input("  Video link: ").strip()
    if not url:
        print("  Nothing given.")
        return
    if not have("yt-dlp"):
        print("  Installing yt-dlp ...")
        import subprocess
        subprocess.run(["pip", "install", "--break-system-packages", "-q", "yt-dlp"])
    import subprocess
    out = os.path.join(dest_folder(), "%(title).60s.%(ext)s")
    subprocess.run(["yt-dlp", "-o", out, url])


ACTIONS = [
    ("file", "Download a plain file"),
    ("video", "Download a video (yt-dlp)"),
]


def do(action, extra=None):
    target = " ".join(extra) if extra else None
    {"file": file_download, "video": video_download}[action](target)


def menu():
    from common import simple_menu
    simple_menu("DOWNLOAD", ACTIONS, lambda a: do(a))


def main():
    args = sys.argv[1:]
    if not args:
        menu()
        return
    action = pick(ACTIONS, args[0])
    if not action:
        print("Words: " + ", ".join(w for w, _ in ACTIONS))
        return
    do(action, args[1:])


if __name__ == "__main__":
    main()
