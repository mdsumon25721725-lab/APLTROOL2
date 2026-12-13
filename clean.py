#!/usr/bin/env python3
"""Clean - clear cache and junk files in Termux (for Termux)."""
import os
import shutil
import subprocess
import sys
from common import box, paint, pick, run


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


def folder_size(path):
    total = 0
    for root, _, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total


def cache():
    cache_dir = os.path.expanduser("~/../usr/var/cache/apt/archives")
    cache_dir = "/data/data/com.termux/files/usr/var/cache/apt/archives"
    before = folder_size(cache_dir) if os.path.isdir(cache_dir) else 0
    print("  Clearing package cache ...")
    run(["apt", "clean"])
    print(paint(f"  Freed about {human(before)}.", "green"))


def tmp():
    tmp_dir = os.environ.get("TMPDIR", "/data/data/com.termux/files/usr/tmp")
    if not os.path.isdir(tmp_dir):
        print("  No temp folder found.")
        return
    before = folder_size(tmp_dir)
    for name in os.listdir(tmp_dir):
        path = os.path.join(tmp_dir, name)
        try:
            shutil.rmtree(path) if os.path.isdir(path) else os.remove(path)
        except OSError:
            pass
    print(paint(f"  Freed about {human(before)} of temp files.", "green"))


def pipcache():
    print("  Clearing pip cache ...")
    run(["pip", "cache", "purge"])
    print(paint("  Done.", "green"))


ACTIONS = [
    ("cache", "Clear package download cache"),
    ("tmp", "Clear temp files"),
    ("pip", "Clear pip cache"),
]


def do(action, extra=None):
    {"cache": cache, "tmp": tmp, "pip": pipcache}[action]()


def menu():
    from common import simple_menu
    simple_menu("CLEAN", ACTIONS, lambda a: do(a))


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
