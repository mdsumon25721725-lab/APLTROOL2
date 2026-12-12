#!/usr/bin/env python3
"""APL Tool - one place for all your tools (for Termux).
Usage:
  apl                   -> home screen (type a command and press Enter)
  apl list              -> show all commands
  apl update            -> upgrade APL Tool (new tools and fixes)
  apl NAME              -> open a tool (example: apl network)
  apl NAME WORD         -> run one action (example: apl network scan)
"""
import json
import os
import shutil
import subprocess
import sys

VERSION = "1.5"
HERE = os.path.dirname(os.path.realpath(__file__))
REGISTRY = os.path.join(HERE, "tools.json")
USE_COLOR = sys.stdout.isatty()

CODES = {"red": "31", "green": "32", "yellow": "33", "blue": "94",
         "cyan": "36", "bold": "1", "dim": "2"}

BIG_A = ["        db        ",
         "       d88b       ",
         "      d8''8b      ",
         "     d8'  '8b     ",
         "    d8YaaaaY8b    ",
         "   d8''''''''8b   ",
         "  d8'        '8b  ",
         " d8'          '8b "]
BIG_P = ["888888db  ",
         "88     88 ",
         "88     88 ",
         "88    d88 ",
         "888888'   ",
         "88        ",
         "88        ",
         "88        "]
BIG_L = ["88        ",
         "88        ",
         "88        ",
         "88        ",
         "88        ",
         "88        ",
         "88        ",
         "8888888888"]


def term_width():
    return shutil.get_terminal_size((80, 24)).columns


def paint(text, color):
    if not USE_COLOR or not color:
        return text
    return f"\033[{CODES[color]}m{text}\033[0m"


def logo_lines(hw):
    """Big APL logo inside a ## frame of total width hw."""
    inner = hw - 4
    blank = "##" + " " * inner + "##"
    out = ["#" * hw, blank]
    if hw >= 52:
        for a, p, l in zip(BIG_A, BIG_P, BIG_L):
            out.append("##" + (a + "   " + p + "   " + l).center(inner) + "##")
    else:
        out.append("##" + "A  P  L".center(inner) + "##")
    out.append(blank)
    out.append("##" + f"TOOL MANAGER  v{VERSION}".center(inner) + "##")
    out.append(blank)
    label = " APLTROOL2 "
    left = (hw - 10 - len(label)) // 2
    right = hw - 10 - len(label) - left
    out.append("#### " + "#" * left + label + "#" * right + " ####")
    return out


def banner():
    if USE_COLOR:
        os.system("clear")
    hw = 52 if term_width() >= 52 else max(30, term_width() - 1)
    print(paint("\n".join(logo_lines(hw)), "blue"))


def load_registry():
    with open(REGISTRY, encoding="utf-8") as f:
        return json.load(f)


def all_commands(reg):
    rows = []
    for name, info in reg.items():
        cmds = info.get("commands") or [[name, info["description"]]]
        rows.extend(cmds)
    rows.append(["update", "Upgrade APL Tool"])
    return rows


def show_commands(reg, header="[+] Commands:"):
    limit = term_width() - 1
    print()
    print(paint(header, "green"))
    for cmd, desc in all_commands(reg):
        line = f"[+] {('apl ' + cmd):<20} # {desc}"
        print(paint(line[:limit], "green"))


def home(reg, installed=False):
    banner()
    print()
    if installed:
        print(paint("[=] APL Tool installed successfully", "green"))
        show_commands(reg, "[+] To start APL, type:")
    else:
        show_commands(reg)


def resolve(name, reg):
    """Find a tool by name, alias or unique starting letters."""
    name = name.strip().lower()
    if name in reg:
        return name
    for key, info in reg.items():
        if name in info.get("aliases", []):
            return key
    matches = [k for k in reg if k.startswith(name)] if name else []
    return matches[0] if len(matches) == 1 else None


def run(name, reg, args=()):
    key = resolve(name, reg)
    if key is None:
        print(f"No tool named '{name}'. See all commands with: apl list")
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
        home(reg)
        try:
            text = input(paint("\n[?] Type a command > ", "bold")).strip().lower()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        parts = text.split()
        if parts and parts[0] == "apl":
            parts = parts[1:]
        if not parts:
            continue
        if parts[0] in ("0", "exit", "quit", "q"):
            print("Bye!")
            break
        if parts[0] in ("u", "update", "upgrade"):
            update()
            input("\nPress Enter to continue...")
        elif resolve(parts[0], reg):
            run(parts[0], reg, parts[1:])
            input("\nPress Enter to go back...")
        else:
            input("Command not found. Press Enter...")


def main():
    reg = load_registry()
    args = sys.argv[1:]
    if not args:
        menu(reg)
    elif args[0] == "intro":
        home(reg)
    elif args[0] == "installed":
        home(reg, installed=True)
    elif args[0] in ("list", "ls"):
        show_commands(reg)
    elif args[0] in ("update", "upgrade"):
        update()
    elif args[0] in ("help", "-h", "--help"):
        print(__doc__)
    else:
        run(args[0], reg, args[1:])


if __name__ == "__main__":
    main()
