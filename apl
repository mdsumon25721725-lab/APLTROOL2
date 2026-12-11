#!/usr/bin/env python3
"""APL Tool - one place for all your tools (for Termux).
Usage:
  apl              -> menu (pick a tool by serial number)
  apl list         -> list all tools
  apl update       -> get new tools and updates
  apl X            -> run a tool directly (example: apl netcheck)
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.realpath(__file__))
REGISTRY = os.path.join(HERE, "tools.json")


def load_registry():
    with open(REGISTRY, encoding="utf-8") as f:
        return json.load(f)


def run(name, reg, args=()):
    if name not in reg:
        print(f"No tool named '{name}'. See the list with: apl list")
        return
    entry = os.path.join(HERE, reg[name]["entry"])
    subprocess.run([sys.executable, entry] + list(args))


def show_list(reg):
    print("\n===== APL Tool: Available Tools =====")
    for i, (name, info) in enumerate(reg.items(), 1):
        print(f"{i}. {name:<12} - {info['description']}")


def menu(reg):
    names = list(reg)
    while True:
        show_list(reg)
        print("0. Exit")
        c = input("\nEnter a number to run a tool: ").strip()
        if c == "0":
            break
        if c.isdigit() and 1 <= int(c) <= len(names):
            run(names[int(c) - 1], reg)
        else:
            print("Invalid number.")


def update():
    print("Updating APL Tool ...")
    subprocess.run(["git", "-C", HERE, "pull"])


def main():
    reg = load_registry()
    args = sys.argv[1:]
    if not args:
        menu(reg)
    elif args[0] in ("list", "ls"):
        show_list(reg)
    elif args[0] == "update":
        update()
    elif args[0] in ("help", "-h", "--help"):
        print(__doc__)
    else:
        run(args[0], reg, args[1:])


if __name__ == "__main__":
    main()
