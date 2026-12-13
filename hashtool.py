#!/usr/bin/env python3
"""Hash - compute or compare a file's checksum (for Termux)."""
import hashlib
import os
import sys
from common import box, paint, pick


def compute(path, algo):
    h = hashlib.new(algo)
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def show(path=None, algo="sha256"):
    path = path or input("  File path: ").strip()
    path = os.path.expanduser(path)
    if not os.path.isfile(path):
        print("  File not found.")
        return
    digest = compute(path, algo)
    box(f"{algo.upper()} CHECKSUM", [(digest, "green")])


def compare(path=None):
    path = path or input("  File path: ").strip()
    path = os.path.expanduser(path)
    if not os.path.isfile(path):
        print("  File not found.")
        return
    expected = input("  Expected checksum (md5 or sha256): ").strip().lower()
    algo = "md5" if len(expected) == 32 else "sha256"
    digest = compute(path, algo)
    if digest == expected:
        box("MATCH", [("The file matches the given checksum.", "green")])
    else:
        box("DOES NOT MATCH", [(f"Got: {digest}", "red"), ("The file may be corrupted or modified.", "red")])


ACTIONS = [
    ("sha256", "Show SHA-256 checksum"),
    ("md5", "Show MD5 checksum"),
    ("compare", "Compare a file to a known checksum"),
]


def do(action, extra=None):
    path = extra[0] if extra else None
    if action == "compare":
        compare(path)
    else:
        show(path, action)


def menu():
    from common import simple_menu
    simple_menu("HASH / CHECKSUM", ACTIONS, lambda a: do(a))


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
