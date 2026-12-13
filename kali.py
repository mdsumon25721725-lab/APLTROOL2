#!/usr/bin/env python3
"""Kali - run real Kali Linux inside Termux, no root needed.
Uses proot-distro (an official Termux tool) to run Kali as a
contained environment. This is the same approach Kali NetHunter's
rootless mode uses."""

import subprocess
import sys
from common import box, paint, have, run, ensure


def ensure_proot():
    return ensure("proot-distro")


def is_installed():
    ok, out = run(["proot-distro", "list"], capture=True, timeout=15)
    return ok and "kali" in out.lower() and "installed" in out.lower()


def install():
    if not ensure_proot():
        return
    print("  Downloading Kali Linux (can take several minutes,")
    print("  and a few hundred MB of data) ...")
    ok, _ = run(["proot-distro", "install", "kali"])
    if ok:
        print(paint("  Kali Linux installed.", "green"))
    else:
        print(paint("  Install failed. Check your internet and storage space.", "red"))


def start():
    if not have("proot-distro"):
        print("  Kali is not installed yet.")
        install()
        if not have("proot-distro"):
            return
    print(paint("  Entering Kali Linux ... type 'exit' to leave.", "cyan"))
    subprocess.run(["proot-distro", "login", "kali"])


def start_root():
    if not have("proot-distro"):
        print("  Kali is not installed yet.")
        install()
        if not have("proot-distro"):
            return
    print(paint("  Entering Kali Linux as its own root user (still", "cyan"))
    print(paint("  not your phone's root - this is inside the Kali", "cyan"))
    print(paint("  environment only). Type 'exit' to leave.", "cyan"))
    subprocess.run(["proot-distro", "login", "kali", "--user", "root"])


def install_tools():
    print("  This runs inside Kali: apt update && apt install <tools>")
    pkgs = input("  Tool names to install (e.g. hydra sqlmap): ").strip()
    if not pkgs:
        print("  Nothing given.")
        return
    cmd = f"apt update -y && apt install -y {pkgs}"
    subprocess.run(["proot-distro", "login", "kali", "--", "bash", "-c", cmd])


def remove():
    confirm = input("  Type YES to remove Kali and free its space: ").strip()
    if confirm == "YES":
        run(["proot-distro", "remove", "kali"])
        print(paint("  Removed.", "green"))
    else:
        print("  Cancelled.")


def about():
    box("ABOUT THIS (no root)", [
        ("Runs a full Kali Linux as a Termux", None),
        ("'container' using proot-distro, an", None),
        ("official Termux tool. No root, no", "green"),
        ("bootloader unlock needed.", "green"),
        ("", None),
        ("Inside Kali you get apt, and can", None),
        ("install Kali's own security tools", None),
        ("(nmap, hydra, sqlmap, etc).", None),
        ("", None),
        ("Use only on your own systems or ones", "red"),
        ("you have permission to test.", "red"),
    ])


ACTIONS = [
    ("about", "What this is"),
    ("install", "Install Kali Linux (first time)"),
    ("start", "Enter the Kali terminal"),
    ("tools", "Install extra tools inside Kali"),
    ("remove", "Remove Kali to free space"),
]


def pick_local(items, c):
    c = c.strip().lower()
    words = [w for w, _ in items]
    if c.isdigit() and 1 <= int(c) <= len(words):
        return words[int(c) - 1]
    if c in words:
        return c
    matches = [w for w in words if w.startswith(c)] if c else []
    return matches[0] if len(matches) == 1 else None


def do(action):
    {"about": about, "install": install, "start": start,
     "tools": install_tools, "remove": remove}[action]()


def menu():
    while True:
        print()
        box("KALI LINUX (no root) - type a word", [(f"{w:<9}{label}", "green") for w, label in ACTIONS]
            + [("exit     Exit", "red")])
        try:
            c = input(paint("\n  Choose > ", "bold")).strip().lower()
        except (EOFError, KeyboardInterrupt):
            break
        print()
        if c in ("0", "exit", "quit", "q"):
            break
        action = pick_local(ACTIONS, c)
        if action:
            do(action)
        else:
            print("Not found. Type one of the words above.")


def main():
    args = sys.argv[1:]
    if not args:
        menu()
        return
    action = pick_local(ACTIONS, args[0])
    if not action:
        print("Words: " + ", ".join(w for w, _ in ACTIONS))
        return
    do(action)


if __name__ == "__main__":
    main()
