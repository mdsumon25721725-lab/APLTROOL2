#!/usr/bin/env python3
"""Speaker - control the sound on your own phone and Bluetooth speaker (Termux).
Volume, test sound, media keys and Bluetooth on/off.
Note: some actions need the Termux:API app, and Bluetooth on/off or media keys
need root or ADB permission on many phones."""

import json
import subprocess
import sys

W = 46
USE_COLOR = sys.stdout.isatty()
CODES = {"red": "31", "green": "32", "yellow": "33", "cyan": "36", "bold": "1"}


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


def run(cmd, timeout=10):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode == 0, (r.stdout + r.stderr).strip()
    except FileNotFoundError:
        return False, f"'{cmd[0]}' not found"
    except subprocess.TimeoutExpired:
        return False, "timed out"
    except Exception as e:
        return False, str(e)


def need_api():
    print(paint("  This needs the Termux:API app and package:", "yellow"))
    print("    1. Install the Termux:API app (F-Droid)")
    print("    2. Run: pkg install termux-api")


def open_settings():
    ok, out = run(["am", "start", "-a", "android.settings.BLUETOOTH_SETTINGS"])
    if ok:
        print(paint("  Bluetooth settings opened.", "green"))
        print("  Pair or connect your speaker there, then come back.")
    else:
        print(paint("  Could not open settings: " + out[:60], "red"))
        print("  Open Bluetooth settings manually from your phone.")


def bt_power(turn_on):
    word = "enable" if turn_on else "disable"
    ok, out = run(["svc", "bluetooth", word])
    if not ok:
        ok, out = run(["su", "-c", f"svc bluetooth {word}"])
    if ok:
        print(paint(f"  Bluetooth {word}d.", "green"))
    else:
        print(paint("  Android did not allow this.", "red"))
        print("  Without root or ADB, apps cannot switch Bluetooth.")
        print("  Use option 1 to open Bluetooth settings instead.")


def get_volume():
    ok, out = run(["termux-volume"], timeout=6)
    if not ok:
        return None
    try:
        for item in json.loads(out):
            if item.get("stream") == "music":
                return item["volume"], item["max_volume"]
    except Exception:
        pass
    return None


def show_volume():
    v = get_volume()
    if not v:
        need_api()
        return None
    vol, mx = v
    filled = int(20 * vol / mx) if mx else 0
    print(f"  Volume: [{'█' * filled}{'░' * (20 - filled)}] {vol}/{mx}")
    return v


def set_volume(value):
    ok, out = run(["termux-volume", "music", str(value)], timeout=6)
    if not ok:
        need_api()
        return False
    return True


def volume_menu():
    while True:
        v = show_volume()
        if not v:
            return
        vol, mx = v
        print("  + = up, - = down, or type a number (0-%d), Enter = back" % mx)
        c = input(paint("  Volume > ", "bold")).strip()
        if c == "":
            return
        if c == "+":
            set_volume(min(mx, vol + 1))
        elif c == "-":
            set_volume(max(0, vol - 1))
        elif c.isdigit() and 0 <= int(c) <= mx:
            set_volume(int(c))
        else:
            print("  Invalid value.")


def test_sound():
    ok, out = run(["termux-tts-speak", "Speaker test. Can you hear me?"], timeout=15)
    if ok:
        print(paint("  Test sound played on the current audio output.", "green"))
    else:
        need_api()


def media_key(name, code):
    ok, out = run(["input", "keyevent", str(code)], timeout=5)
    if not ok:
        ok, out = run(["su", "-c", f"input keyevent {code}"], timeout=5)
    if ok:
        print(paint(f"  Sent: {name}", "green"))
    else:
        print(paint("  Android did not allow media keys here.", "red"))
        print("  This needs root or ADB permission.")
        print("  Use your speaker buttons or the phone player.")


def menu():
    while True:
        print()
        box("SPEAKER CONTROL", [
            ("1  Open Bluetooth settings (pair/connect)", "green"),
            ("2  Bluetooth ON", "green"),
            ("3  Bluetooth OFF", "green"),
            ("4  Volume", "green"),
            ("5  Play sound test", "green"),
            ("6  Play / Pause", "green"),
            ("7  Next track", "green"),
            ("8  Previous track", "green"),
            ("0  Exit", "red"),
        ])
        try:
            c = input(paint("\n  Choose > ", "bold")).strip()
        except (EOFError, KeyboardInterrupt):
            break
        print()
        if c == "1":
            open_settings()
        elif c == "2":
            bt_power(True)
        elif c == "3":
            bt_power(False)
        elif c == "4":
            volume_menu()
        elif c == "5":
            test_sound()
        elif c == "6":
            media_key("play/pause", 85)
        elif c == "7":
            media_key("next", 87)
        elif c == "8":
            media_key("previous", 88)
        elif c == "0":
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    menu()
