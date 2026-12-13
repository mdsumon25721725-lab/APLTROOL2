"""Shared helpers for APL Tool scripts (box UI, colours, install helper)."""
import shutil
import subprocess
import sys

W = 46
USE_COLOR = sys.stdout.isatty()
CODES = {"red": "31", "green": "32", "yellow": "33", "cyan": "36", "bold": "1", "dim": "2"}


def paint(text, color=None):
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
    for item in lines:
        text, color = item if isinstance(item, tuple) else (item, None)
        print(paint("║", "cyan") + " " + paint(fit(text), color) + " " + paint("║", "cyan"))
    print(paint("╚" + "═" * W + "╝", "cyan"))


def have(cmd):
    return shutil.which(cmd) is not None


def run(cmd, timeout=None, capture=False, quiet=False):
    try:
        if capture:
            r = subprocess.run(cmd, timeout=timeout, capture_output=True, text=True)
            return r.returncode == 0, (r.stdout + r.stderr).strip()
        r = subprocess.run(cmd, timeout=timeout,
                            capture_output=quiet, text=quiet)
        return r.returncode == 0, ""
    except Exception as e:
        return False, str(e)


def ensure(pkg, binname=None):
    binname = binname or pkg
    if have(binname):
        return True
    print(f"  Installing {pkg} ...")
    ok, out = run(["pkg", "install", "-y", pkg])
    if not ok:
        print(paint(f"  Could not install {pkg}. Check your internet.", "red"))
        return False
    return True


def pick(items, c):
    c = c.strip().lower()
    words = [w for w, _ in items]
    if c.isdigit() and 1 <= int(c) <= len(words):
        return words[int(c) - 1]
    if c in words:
        return c
    matches = [w for w in words if w.startswith(c)] if c else []
    return matches[0] if len(matches) == 1 else None


def simple_menu(title, actions, do):
    while True:
        print()
        box(title + " - type a word", [(f"{w:<9}{label}", "green") for w, label in actions]
            + [("exit     Exit", "red")])
        try:
            c = input(paint("\n  Choose > ", "bold")).strip().lower()
        except (EOFError, KeyboardInterrupt):
            break
        print()
        if c in ("0", "exit", "quit", "q"):
            break
        action = pick(actions, c)
        if action:
            do(action)
        else:
            print("Not found. Type one of the words above.")


def simple_main(actions, do):
    args = sys.argv[1:]
    if not args:
        return None  # caller should run menu()
    action = pick(actions, args[0])
    if not action:
        print("Words: " + ", ".join(w for w, _ in actions))
        return []
    do(action, args[1:])
    return True
