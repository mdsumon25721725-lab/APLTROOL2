#!/usr/bin/env python3
"""DevInfo - check your own phone's health and hardware (for Termux).
Battery, storage, memory, CPU and a quick health check."""

import json
import os
import platform
import shutil
import subprocess
import sys

W = 46
USE_COLOR = sys.stdout.isatty()
CODES = {"red": "31", "green": "32", "yellow": "33", "cyan": "36",
         "bold": "1", "dim": "2"}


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


def bar(percent, width=20):
    percent = max(0, min(100, percent))
    filled = int(width * percent / 100)
    return "[" + "█" * filled + "░" * (width - filled) + f"] {percent:.0f}%"


def getprop(key):
    try:
        out = subprocess.run(["getprop", key], capture_output=True, text=True, timeout=3)
        return out.stdout.strip() or None
    except Exception:
        return None


def read_file(path):
    try:
        with open(path) as f:
            return f.read().strip()
    except Exception:
        return None


def human(n):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} PB"


# ---------- data collectors ----------

def get_battery():
    try:
        out = subprocess.run(["termux-battery-status"], capture_output=True,
                             text=True, timeout=8)
        data = json.loads(out.stdout)
        return {
            "percent": data.get("percentage"),
            "status": data.get("status"),
            "health": data.get("health"),
            "temp": data.get("temperature"),
            "plugged": data.get("plugged"),
        }
    except Exception:
        pass
    base = "/sys/class/power_supply/battery/"
    cap = read_file(base + "capacity")
    if cap is None:
        return None
    temp = read_file(base + "temp")
    return {
        "percent": int(cap),
        "status": read_file(base + "status"),
        "health": (read_file(base + "health") or "").upper() or None,
        "temp": int(temp) / 10 if temp and temp.lstrip("-").isdigit() else None,
        "plugged": None,
    }


def get_memory():
    text = read_file("/proc/meminfo")
    if not text:
        return None
    info = {}
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 2 and parts[1].isdigit():
            info[parts[0].rstrip(":")] = int(parts[1]) * 1024
    total = info.get("MemTotal")
    avail = info.get("MemAvailable", info.get("MemFree"))
    if not total or avail is None:
        return None
    return {"total": total, "avail": avail}


def get_storage():
    path = os.path.expanduser("~")
    try:
        u = shutil.disk_usage(path)
        return {"total": u.total, "used": u.used, "free": u.free}
    except Exception:
        return None


def get_cpu():
    model = None
    text = read_file("/proc/cpuinfo")
    if text:
        for line in text.splitlines():
            if line.lower().startswith(("hardware", "model name")):
                model = line.split(":", 1)[1].strip()
                break
    try:
        load = os.getloadavg()
    except Exception:
        load = None
    return {"model": model, "cores": os.cpu_count(), "arch": platform.machine(), "load": load}


def get_uptime():
    text = read_file("/proc/uptime")
    if not text:
        return None
    secs = int(float(text.split()[0]))
    d, rem = divmod(secs, 86400)
    h, rem = divmod(rem, 3600)
    m = rem // 60
    return f"{d}d {h}h {m}m"


# ---------- screens ----------

def show_device():
    lines = [
        (f"Brand    : {getprop('ro.product.brand') or 'unknown'}", None),
        (f"Model    : {getprop('ro.product.model') or platform.node()}", None),
        (f"Android  : {getprop('ro.build.version.release') or 'unknown'}", None),
        (f"Kernel   : {platform.release()}", None),
        (f"Arch     : {platform.machine()}", None),
    ]
    up = get_uptime()
    if up:
        lines.append((f"Uptime   : {up}", None))
    box("DEVICE", lines)


def show_battery():
    b = get_battery()
    if not b:
        box("BATTERY", [("Battery info not available.", "yellow"),
                        ("Install the Termux:API app, then run:", None),
                        ("  pkg install termux-api", "dim")])
        return
    lines = []
    if b["percent"] is not None:
        color = "green" if b["percent"] >= 30 else "yellow" if b["percent"] >= 15 else "red"
        lines.append((bar(b["percent"]), color))
    if b["status"]:
        lines.append((f"Status   : {b['status']}", None))
    if b["health"]:
        color = "green" if b["health"] == "GOOD" else "red"
        lines.append((f"Health   : {b['health']}", color))
    if b["temp"] is not None:
        color = "green" if b["temp"] < 40 else "yellow" if b["temp"] < 45 else "red"
        lines.append((f"Temp     : {b['temp']} C", color))
    box("BATTERY", lines)


def show_storage():
    s = get_storage()
    if not s:
        box("STORAGE", [("Storage info not available.", "yellow")])
        return
    pct = s["used"] / s["total"] * 100
    color = "green" if pct < 80 else "yellow" if pct < 90 else "red"
    box("STORAGE", [
        (bar(pct), color),
        (f"Total    : {human(s['total'])}", None),
        (f"Used     : {human(s['used'])}", None),
        (f"Free     : {human(s['free'])}", None),
    ])


def show_memory_cpu():
    m = get_memory()
    if m:
        used = m["total"] - m["avail"]
        pct = used / m["total"] * 100
        color = "green" if pct < 80 else "yellow" if pct < 90 else "red"
        box("MEMORY (RAM)", [
            (bar(pct), color),
            (f"Total    : {human(m['total'])}", None),
            (f"Free     : {human(m['avail'])}", None),
        ])
    else:
        box("MEMORY (RAM)", [("Memory info not available.", "yellow")])
    c = get_cpu()
    lines = [(f"Cores    : {c['cores']}", None), (f"Arch     : {c['arch']}", None)]
    if c["model"]:
        lines.insert(0, (f"CPU      : {c['model']}", None))
    if c["load"]:
        lines.append((f"Load     : {c['load'][0]:.2f} {c['load'][1]:.2f} {c['load'][2]:.2f}", None))
    box("CPU", lines)


def health_check():
    lines = []
    problems = 0

    def ok(msg):
        lines.append(("[ OK ]  " + msg, "green"))

    def warn(msg):
        nonlocal problems
        problems += 1
        lines.append(("[WARN]  " + msg, "red"))

    b = get_battery()
    if b:
        if b["health"] and b["health"] != "GOOD":
            warn(f"Battery health: {b['health']}")
        else:
            ok("Battery health looks fine")
        if b["temp"] is not None and b["temp"] >= 45:
            warn(f"Battery is hot ({b['temp']} C)")
        elif b["temp"] is not None:
            ok(f"Battery temperature {b['temp']} C")
        if b["percent"] is not None and b["percent"] < 15:
            warn(f"Battery is low ({b['percent']}%)")
    else:
        lines.append(("[ -- ]  Battery: no data", "yellow"))

    s = get_storage()
    if s:
        pct = s["used"] / s["total"] * 100
        if pct >= 90:
            warn(f"Storage almost full ({pct:.0f}%)")
        else:
            ok(f"Storage usage {pct:.0f}%")

    m = get_memory()
    if m:
        free_pct = m["avail"] / m["total"] * 100
        if free_pct < 10:
            warn(f"RAM is very low ({free_pct:.0f}% free)")
        else:
            ok(f"RAM free {free_pct:.0f}%")

    lines.append(("", None))
    if problems:
        lines.append((f"{problems} problem(s) found.", "red"))
    else:
        lines.append(("Everything looks good.", "green"))
    box("QUICK HEALTH CHECK", lines)


def full_report():
    show_device()
    show_battery()
    show_storage()
    show_memory_cpu()
    health_check()


ACTIONS = [
    ("full", "Full report"),
    ("battery", "Battery"),
    ("storage", "Storage"),
    ("memory", "Memory and CPU"),
    ("health", "Quick health check"),
]

def pick(items, c):
    """Accept a word, a number, or unique starting letters."""
    c = c.strip().lower()
    words = [w for w, _ in items]
    if c.isdigit() and 1 <= int(c) <= len(words):
        return words[int(c) - 1]
    if c in words:
        return c
    matches = [w for w in words if w.startswith(c)] if c else []
    return matches[0] if len(matches) == 1 else None


def do(action):
    {"full": full_report, "battery": show_battery, "storage": show_storage,
     "memory": show_memory_cpu, "health": health_check}[action]()


def menu():
    while True:
        print()
        box("PHONE HEALTH - type a word", [(f"{w:<9}{label}", "green") for w, label in ACTIONS]
            + [("exit     Exit", "red")])
        try:
            c = input(paint("\n  Choose > ", "bold")).strip().lower()
        except (EOFError, KeyboardInterrupt):
            break
        print()
        if c in ("0", "exit", "quit", "q"):
            break
        action = pick(ACTIONS, c)
        if action:
            do(action)
        else:
            print("Not found. Type one of the words above.")


def main():
    args = sys.argv[1:]
    if not args:
        menu()
        return
    action = pick(ACTIONS, args[0])
    if not action:
        print("Words: " + ", ".join(w for w, _ in ACTIONS))
        return
    do(action)


if __name__ == "__main__":
    main()
