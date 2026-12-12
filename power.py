#!/usr/bin/env python3
"""Power - root-like abilities on your own phone, without rooting.
Uses Android's own Wireless Debugging (ADB), the same system Shizuku
uses. No bootloader unlock, no root, no warranty risk."""

import shutil
import subprocess
import sys

W = 46
USE_COLOR = sys.stdout.isatty()
CODES = {"red": "31", "green": "32", "yellow": "33", "cyan": "36", "bold": "1", "dim": "2"}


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


def have(cmd):
    return shutil.which(cmd) is not None


def run(cmd, timeout=None, capture=False):
    try:
        if capture:
            r = subprocess.run(cmd, timeout=timeout, capture_output=True, text=True)
            return r.returncode == 0, (r.stdout + r.stderr).strip()
        r = subprocess.run(cmd, timeout=timeout)
        return r.returncode == 0, ""
    except Exception as e:
        return False, str(e)


def ensure_adb():
    if have("adb"):
        return True
    print("  Installing adb (android-tools) ...")
    ok, _ = run(["pkg", "install", "-y", "android-tools"])
    if not ok:
        print(paint("  Install failed. Check your internet.", "red"))
        return False
    return True


def connected_device():
    ok, out = run(["adb", "devices"], capture=True)
    if not ok:
        return None
    for line in out.splitlines()[1:]:
        if line.strip().endswith("device"):
            return line.split()[0]
    return None


def explain():
    box("ABOUT THIS (no root, no bootloader)", [
        ("This uses Android's own Wireless", None),
        ("Debugging (ADB) - a developer feature", None),
        ("built into every Android phone.", None),
        ("", None),
        ("It does NOT unlock the bootloader and", "green"),
        ("does NOT need root. It just lets apps", "green"),
        ("like this one run a few extra system", "green"),
        ("commands, the same way Shizuku works.", "green"),
        ("", None),
        ("Limits: it turns off if you reboot", "dim"),
        ("(you reconnect in a few seconds), and", "dim"),
        ("a few things still need real root.", "dim"),
    ])


def pair():
    if not ensure_adb():
        return
    box("STEP 1 - TURN ON WIRELESS DEBUGGING", [
        ("1. Open phone Settings > About phone", None),
        ("2. Tap 'Build number' 7 times", None),
        ("   (skip if Developer options exists)", "dim"),
        ("3. Go to Settings > Developer options", None),
        ("4. Turn on 'Wireless debugging'", None),
        ("5. Tap 'Pair device with pairing code'", None),
    ])
    ip_port = input("  Pairing address shown (ip:port): ").strip()
    code = input("  6-digit pairing code shown: ").strip()
    if not ip_port or not code:
        print("  Needed both the address and the code.")
        return
    ok, out = run(["adb", "pair", ip_port], capture=False)
    print("  If asked for the code, it was typed above; if adb",
          "  did not ask, run manually: adb pair %s" % ip_port)
    print()
    print("  Now look at the MAIN wireless debugging screen")
    print("  (not the pairing one) for its own ip:port.")
    conn = input("  Wireless debugging address (ip:port): ").strip()
    if conn:
        ok, out = run(["adb", "connect", conn], capture=True)
        print(" ", out or ("Connected." if ok else "Could not connect."))
    status()


def status():
    dev = connected_device()
    if dev:
        box("STATUS", [(f"Connected: {dev}", "green"),
                        ("Power features are available.", "green")])
    else:
        box("STATUS", [("Not connected.", "yellow"),
                        ("Run: apl power pair", None)])


def adb_shell(args, label):
    if not connected_device():
        print(paint("  Not connected. Run: apl power pair", "yellow"))
        return
    ok, out = run(["adb", "shell"] + args, capture=True)
    if ok:
        print(paint(f"  {label}: done.", "green"))
    else:
        print(paint(f"  {label} failed: {out[:120]}", "red"))


def bt_on():
    adb_shell(["svc", "bluetooth", "enable"], "Bluetooth ON")


def bt_off():
    adb_shell(["svc", "bluetooth", "disable"], "Bluetooth OFF")


def wifi_toggle(on):
    adb_shell(["svc", "wifi", "enable" if on else "disable"],
              "Wi-Fi " + ("ON" if on else "OFF"))


def grant():
    if not connected_device():
        print(paint("  Not connected. Run: apl power pair", "yellow"))
        return
    print("  Example: com.termux android.permission.CAMERA")
    pkg = input("  App package name: ").strip()
    perm = input("  Permission to grant: ").strip()
    if not pkg or not perm:
        print("  Needed both values.")
        return
    adb_shell(["pm", "grant", pkg, perm], f"Grant {perm} to {pkg}")


def shell():
    if not connected_device():
        print(paint("  Not connected. Run: apl power pair", "yellow"))
        return
    print("  Opening an elevated adb shell. Type 'exit' to leave.")
    subprocess.run(["adb", "shell"])


ACTIONS = [
    ("about", "What this is and its limits"),
    ("pair", "Connect wireless debugging (once)"),
    ("status", "Check connection status"),
    ("bton", "Bluetooth ON"),
    ("btoff", "Bluetooth OFF"),
    ("wifion", "Wi-Fi ON"),
    ("wifioff", "Wi-Fi OFF"),
    ("grant", "Force-grant a permission to an app"),
    ("shell", "Open a raw elevated shell"),
]


def pick(items, c):
    c = c.strip().lower()
    words = [w for w, _ in items]
    if c.isdigit() and 1 <= int(c) <= len(words):
        return words[int(c) - 1]
    if c in words:
        return c
    matches = [w for w in words if w.startswith(c)] if c else []
    return matches[0] if len(matches) == 1 else None


def do(action):
    {"about": explain, "pair": pair, "status": status, "bton": bt_on, "btoff": bt_off,
     "wifion": lambda: wifi_toggle(True), "wifioff": lambda: wifi_toggle(False),
     "grant": grant, "shell": shell}[action]()


def menu():
    while True:
        print()
        box("POWER (root-like, no root) - type a word", [(f"{w:<9}{label}", "green") for w, label in ACTIONS]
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
