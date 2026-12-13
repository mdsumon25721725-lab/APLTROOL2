#!/usr/bin/env python3
"""Genpass - generate a strong random password (for Termux)."""
import secrets
import string
import sys
from common import box, paint, pick

WORDS = ["correct", "horse", "battery", "staple", "tiger", "river", "cloud",
         "orbit", "maple", "ember", "quartz", "willow", "comet", "delta",
         "raven", "pepper", "velvet", "signal", "anchor", "pixel"]


def random_chars(length=16, symbols=True):
    pool = string.ascii_letters + string.digits
    if symbols:
        pool += "!@#$%^&*()-_=+"
    return "".join(secrets.choice(pool) for _ in range(length))


def passphrase(words=4):
    picked = [secrets.choice(WORDS) for _ in range(words)]
    num = secrets.randbelow(90) + 10
    return "-".join(picked) + "-" + str(num)


def do_random(args=None):
    length = int(args[0]) if args else None
    if length is None:
        text = input("  Length (Enter = 16): ").strip()
        length = int(text) if text else 16
    pw = random_chars(length)
    box("RANDOM PASSWORD", [(pw, "green")])


def do_phrase(args=None):
    pw = passphrase()
    box("PASSPHRASE (easier to remember)", [(pw, "green")])


ACTIONS = [
    ("random", "Random characters (strongest)"),
    ("phrase", "Word-based passphrase"),
]


def do(action, extra=None):
    {"random": do_random, "phrase": do_phrase}[action](extra)


def menu():
    from common import simple_menu
    simple_menu("PASSWORD GENERATOR", ACTIONS, lambda a: do(a))


def main():
    args = sys.argv[1:]
    if not args:
        menu()
        return
    action = pick(ACTIONS, args[0])
    if not action:
        print("Words: " + ", ".join(w for w, _ in ACTIONS))
        return
    do(action, args[1:])


if __name__ == "__main__":
    main()
