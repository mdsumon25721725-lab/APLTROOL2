#!/usr/bin/env python3
"""APL Tool - one place for all your tools (for Termux).
Usage:
  apl              -> menu (pick a tool by serial number)
  apl list         -> list all tools
  apl update       -> upgrade APL Tool (new tools and fixes)
  apl X            -> run a tool directly (example: apl netcheck)
"""
import json
import os
import subprocess
import sys

VERSION = "1.1"
HERE = os.path.dirname(os.path.realpath(__file__))
REGISTRY = os.path.join(HERE, "tools.json")
W = 46  # inner width of the boxes (fits a phone screen)
USE_COLOR = sys.stdout.isatty()

CODES = {"red": "31", "green": "32", "yellow": "33", "blue": "34",
         "magenta": "35", "cyan": "36", "bold": "1", "dim": "2"}

LOGO = r"""
    _    ____  _
   / \  |  _ \| |
  / _ \ | |_) | |
 / ___ \|  __/| |___
/_/   \_\_|   |_____|
"""


def paint(text, color):
    if not USE_COLOR or not color:
        return text
    return f"\033[{CODES[color]}m{text}\033[0m"


def fit(text):
    text = text if len(text) <= W - 2 else text[:W - 5] + "..."
    return text.ljust(W - 2)


def top():
    print(paint("╔" + "═" * W + "╗", "cyan"))


def mid():
    print(paint("╠" + "═" * W + "╣", "cyan"))


def bottom():
    print(paint("╚" + "═" * W + "╝", "cyan"))


def row(text="", color=None):
    print(paint("║", "cyan") + " " + paint(fit(text), color) + " " + paint("║", "cyan"))


def banner():
    if USE_COLOR:
        os.system("clear")
    print(paint(LOGO, "cyan"))
    print(paint("      T  O  O  L   M  A  N  A  G  E  R", "bold"))
    print(paint(f"      version {VERSION}  |  type 'apl' to start", "dim"))
    print()


def load_registry():
    with open(REGISTRY, encoding="utf-8") as f:
        return json.load(f)


def run(name, reg, args=()):
    if name not in reg:
        print(f"No tool named '{name}'. See the list with: apl list")
        return
    entry = os.path.join(HERE, reg[name]["entry"])
    if not os.path.exists(entry):
        print(f"Tool file missing: {reg[name]['entry']}")
        print("Try: apl update")
        return
    subprocess.run([sys.executable, entry] + list(args))


def show_list(reg):
    top()
    row("  #  TOOL       DESCRIPTION", "bold")
    mid()
    for i, (name, info) in enumerate(reg.items(), 1):
        row(f"{i:>3}  {name:<9}  {info['description']}", "green")
    mid()
    row("  U  Upgrade APL Tool", "yellow")
    row("  0  Exit", "red")
    bottom()


def update():
    print(paint("\nUpgrading APL Tool ...", "yellow"))
    r = subprocess.run(["git", "-C", HERE, "pull"])
    if r.returncode == 0:
        print(paint("Done. Restart apl to use the new version.", "green"))
    else:
        print(paint("Upgrade failed. Check your internet connection.", "red"))


def menu(reg):
    names = list(reg)
    while True:
        banner()
        show_list(reg)
        c = input(paint("\n  Choose > ", "bold")).strip().lower()
        if c == "0":
            print("Bye!")
            break
        elif c == "u":
            update()
            input("\nPress Enter to continue...")
        elif c.isdigit() and 1 <= int(c) <= len(names):
            run(names[int(c) - 1], reg)
            input("\nPress Enter to go back to the menu...")
        else:
            input("Invalid choice. Press Enter...")


def main():
    reg = load_registry()
    args = sys.argv[1:]
    if not args:
        menu(reg)
    elif args[0] in ("list", "ls"):
        show_list(reg)
    elif args[0] in ("update", "upgrade"):
        update()
    elif args[0] in ("help", "-h", "--help"):
        print(__doc__)
    else:
        run(args[0], reg, args[1:])


if __name__ == "__main__":
    main()
