#!/usr/bin/env python3
"""Cooler - help keep the phone cooler for gaming (for Termux).
Honest limits: without root, nothing can force the CPU to run cooler.
This shows the real temperature and does what IS possible: freeing RAM
(via the Power/ADB tool if connected) and giving real cooling tips."""

import os
import sys
from common import box, paint, run, have


def read_file(path):
    try:
        with open(path) as f:
            return f.read().strip()
    except Exception:
        return None


def battery_temp():
    temp = read_file("/sys/class/power_supply/battery/temp")
    if temp and temp.lstrip("-").isdigit():
        return int(temp) / 10
    return None


def ram_free_percent():
    text = read_file("/proc/meminfo")
    if not text:
        return None
    info = {}
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1].isdigit():
            info[parts[0].rstrip(":")] = int(parts[1])
    total = info.get("MemTotal")
    avail = info.get("MemAvailable", info.get("MemFree"))
    if not total or avail is None:
        return None
    return avail / total * 100


def status():
    lines = []
    temp = battery_temp()
    if temp is not None:
        color = "green" if temp < 38 else "yellow" if temp < 43 else "red"
        lines.append((f"Temperature : {temp} C", color))
        if temp >= 43:
            lines.append(("  -> getting hot, take a short break", "red"))
    else:
        lines.append(("Temperature : not available", "yellow"))
    free = ram_free_percent()
    if free is not None:
        color = "green" if free > 25 else "yellow" if free > 10 else "red"
        lines.append((f"RAM free    : {free:.0f}%", color))
    box("PHONE STATUS", lines)


def free_ram():
    if have("adb"):
        print("  Trying to close background apps via ADB (Power tool) ...")
        ok, out = run(["adb", "shell", "am", "kill-all"], capture=True, timeout=10)
        if ok:
            print(paint("  Background apps closed where possible.", "green"))
            return
    print(paint("  ADB not connected, so this can only close", "yellow"))
    print(paint("  Termux's own background jobs, not other apps.", "yellow"))
    print("  For real effect: run 'apl power pair' once, then")
    print("  run 'apl cooler free' again.")


def tips():
    box("REAL WAYS TO KEEP IT COOLER", [
        ("- Lower screen brightness: apl brightness", "green"),
        ("- Close other open apps (recent apps button)", "green"),
        ("- Take off the phone case while gaming", "green"),
        ("- Do not charge while gaming (charging heats", "green"),
        ("  the phone a lot)", "green"),
        ("- Turn off Bluetooth/torch if not needed", "green"),
        ("- Lower in-game graphics settings", "green"),
        ("- Rest the phone for a minute if it gets hot", "green"),
    ])


ACTIONS = [
    ("status", "Show temperature and free RAM"),
    ("free", "Try to free RAM (needs Power/ADB)"),
    ("tips", "Real tips to keep it cooler"),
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
    {"status": status, "free": free_ram, "tips": tips}[action]()


def menu():
    status()
    while True:
        print()
        box("COOLER - type a word", [(f"{w:<9}{label}", "green") for w, label in ACTIONS]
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
