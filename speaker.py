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
        print("  Opening Bluetooth settings so you can tap it.")
        open_settings()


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


ACTIONS = [
    ("settings", "Open Bluetooth settings"),
    ("on", "Bluetooth ON"),
    ("off", "Bluetooth OFF"),
    ("volume", "Volume menu"),
    ("up", "Volume up"),
    ("down", "Volume down"),
    ("test", "Play sound test"),
    ("play", "Play / Pause"),
    ("next", "Next track"),
    ("prev", "Previous track"),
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


def step_volume(delta):
    v = get_volume()
    if not v:
        need_api()
        return
    vol, mx = v
    set_volume(max(0, min(mx, vol + delta)))
    show_volume()


def do(action, extra=None):
    if action == "settings":
        open_settings()
    elif action == "on":
        bt_power(True)
    elif action == "off":
        bt_power(False)
    elif action == "volume":
        if extra and extra.isdigit():
            if set_volume(int(extra)):
                show_volume()
        else:
            volume_menu()
    elif action == "up":
        step_volume(1)
    elif action == "down":
        step_volume(-1)
    elif action == "test":
        test_sound()
    elif action == "play":
        media_key("play/pause", 85)
    elif action == "next":
        media_key("next", 87)
    elif action == "prev":
        media_key("previous", 88)


def menu():
    while True:
        print()
        box("BLUETOOTH - type a word", [(f"{w:<9}{label}", "green") for w, label in ACTIONS]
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
    do(action, args[1] if len(args) > 1 else None)


if __name__ == "__main__":
    main()
