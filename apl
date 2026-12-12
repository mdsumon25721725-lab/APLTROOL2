#!/usr/bin/env python3
"""APL Tool - one place for all your tools (for Termux).
Usage:
  apl              -> menu (type a tool name and press Enter)
  apl list         -> show the command box
  apl update       -> upgrade APL Tool (new tools and fixes)
  apl NAME         -> run a tool (example: apl network)
  apl NAME WORD    -> run one action (example: apl bluetooth on)
"""
import json
import os
import subprocess
import sys

VERSION = "1.4"
HERE = os.path.dirname(os.path.realpath(__file__))
REGISTRY = os.path.join(HERE, "tools.json")
HW = 50  # total width of the hash boxes (fits a phone screen)
IN = HW - 6  # text width inside a hash row
USE_COLOR = sys.stdout.isatty()

CODES = {"red": "31", "green": "32", "yellow": "33", "blue": "94",
         "cyan": "36", "bold": "1", "dim": "2"}

LETTER_A = ["  .d88b.  ",
            " d8P  Y8b ",
            " 88    88 ",
            " 88888888 ",
            " 88    88 ",
            " 88    88 "]
LETTER_P = ["888888b. ",
            "88    88 ",
            "88    88 ",
            "888888P' ",
            "88       ",
            "88       "]
LETTER_L = ["88        ",
            "88        ",
            "88        ",
            "88        ",
            "88        ",
            "88888888  "]


def paint(text, color):
    if not USE_COLOR or not color:
        return text
    return f"\033[{CODES[color]}m{text}\033[0m"


def hash_line():
    return "#" * HW


def hash_row(text=""):
    text = text if len(text) <= IN else text[:IN - 3] + "..."
    return "##  " + text.ljust(IN) + "##"


def logo_lines():
    inner = HW - 4
    lines = []
    for a, p, l in zip(LETTER_A, LETTER_P, LETTER_L):
        lines.append("##" + (a + "   " + p + "   " + l).center(inner) + "##")
    return lines


def bottom_border(label="APLTROOL2"):
    mid = f" {label} "
    left = (HW - 10 - len(mid)) // 2
    right = HW - 10 - len(mid) - left
    return "#### " + "#" * left + mid + "#" * right + " ####"


def banner():
    if USE_COLOR:
        os.system("clear")
    blank = "##" + " " * (HW - 4) + "##"
    out = [hash_line(), blank] + logo_lines() + [blank]
    out.append("##" + f"TOOL MANAGER   v{VERSION}".center(HW - 4) + "##")
    out.append(blank)
    out.append(bottom_border())
    print(paint("\n".join(out), "blue"))


def load_registry():
    with open(REGISTRY, encoding="utf-8") as f:
        return json.load(f)


def command_box(reg):
    lines = [hash_line(),
             hash_row("COMMANDS    (type a name + Enter)"),
             hash_line()]
    out = [paint(x, "blue") for x in lines]
    for i, (name, info) in enumerate(reg.items(), 1):
        out.append(paint(hash_row(f"{i:>2}  {name:<9} {info['description']}"), "green"))
    out.append(paint(hash_line(), "blue"))
    out.append(paint(hash_row(" u  update      upgrade APL Tool"), "yellow"))
    out.append(paint(hash_row(" 0  exit"), "red"))
    out.append(paint(hash_line(), "blue"))
    out.append(paint(hash_row("Try:  apl network      apl bluetooth on"), "dim"))
    out.append(paint(hash_line(), "blue"))
    print("\n".join(out))


def resolve(name, reg):
    """Find a tool by name, alias, number or unique starting letters."""
    name = name.strip().lower()
    keys = list(reg)
    if name.isdigit() and 1 <= int(name) <= len(keys):
        return keys[int(name) - 1]
    if name in reg:
        return name
    for key, info in reg.items():
        if name in info.get("aliases", []):
            return key
    matches = [k for k in keys if k.startswith(name)] if name else []
    return matches[0] if len(matches) == 1 else None


def run(name, reg, args=()):
    key = resolve(name, reg)
    if key is None:
        print(f"No tool named '{name}'. See the list with: apl list")
        return
    entry = os.path.join(HERE, reg[key]["entry"])
    if not os.path.exists(entry):
        print(f"Tool file missing: {reg[key]['entry']}")
        print("Try: apl update")
        return
    subprocess.run([sys.executable, entry] + list(args))


def update():
    print(paint("\nUpgrading APL Tool ...", "yellow"))
    r = subprocess.run(["git", "-C", HERE, "pull"])
    try:
        os.chmod(os.path.join(HERE, "apl"), 0o755)
    except OSError:
        pass
    if r.returncode == 0:
        print(paint("Done. Restart apl to use the new version.", "green"))
    else:
        print(paint("Upgrade failed. Check your internet connection.", "red"))


def menu(reg):
    while True:
        banner()
        command_box(reg)
        try:
            c = input(paint("\n  Type a name > ", "bold")).strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if c in ("0", "exit", "quit", "q"):
            print("Bye!")
            break
        elif c in ("u", "update", "upgrade"):
            update()
            input("\nPress Enter to continue...")
        elif resolve(c, reg):
            run(c, reg)
            input("\nPress Enter to go back to the menu...")
        else:
            input("Not found. Press Enter...")


def main():
    reg = load_registry()
    args = sys.argv[1:]
    if not args:
        menu(reg)
    elif args[0] == "intro":
        banner()
        command_box(reg)
    elif args[0] in ("list", "ls"):
        command_box(reg)
    elif args[0] in ("update", "upgrade"):
        update()
    elif args[0] in ("help", "-h", "--help"):
        print(__doc__)
    else:
        run(args[0], reg, args[1:])


if __name__ == "__main__":
    main()
