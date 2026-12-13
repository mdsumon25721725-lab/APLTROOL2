#!/usr/bin/env python3
"""Backup - zip a folder with a timestamp (for Termux)."""
import os
import shutil
import sys
import datetime
from common import box, paint, pick

OUT_DIR = os.path.expanduser("~/storage/shared/Download")


def make(path=None):
    path = path or input("  Folder to back up (full path): ").strip()
    path = os.path.expanduser(path)
    if not os.path.isdir(path):
        print("  That folder was not found.")
        return
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
    name = os.path.basename(path.rstrip("/")) or "backup"
    out_folder = OUT_DIR if os.path.isdir(OUT_DIR) else os.path.expanduser("~")
    out_path = os.path.join(out_folder, f"{name}-{stamp}")
    print("  Zipping ... this can take a while for large folders.")
    archive = shutil.make_archive(out_path, "zip", path)
    size = os.path.getsize(archive)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            break
        size /= 1024
    box("BACKUP DONE", [
        (f"Saved to: {archive}", "green"),
        (f"Size: {size:.1f} {unit}", None),
    ])


ACTIONS = [("make", "Back up a folder")]


def menu():
    make()


def main():
    args = sys.argv[1:]
    if not args:
        menu()
        return
    if pick(ACTIONS, args[0]):
        make(" ".join(args[1:]) or None)
    else:
        make(" ".join(args))


if __name__ == "__main__":
    main()
