#!/usr/bin/env python3
"""Security - audit and test your own system (for Termux).
Lynis (system audit), ClamAV (virus scan), Nikto (your own website),
John the Ripper (your own password strength). Installs tools on first use."""

import os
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


def run(cmd, timeout=None):
    try:
        r = subprocess.run(cmd, timeout=timeout)
        return r.returncode == 0
    except Exception:
        return False


def ensure(pkg, binname=None):
    binname = binname or pkg
    if have(binname):
        return True
    print(f"  Installing {pkg} ...")
    if not run(["pkg", "install", "-y", pkg]):
        print(paint(f"  Could not install {pkg}. Check your internet.", "red"))
        return False
    return True


def audit():
    if not ensure("lynis"):
        return
    print(paint("  Scanning only this device.", "yellow"))
    subprocess.run(["lynis", "audit", "system"])


def virus():
    if not ensure("clamav", "clamscan"):
        return
    print("  Updating the virus list (first time can take a while) ...")
    run(["freshclam"], timeout=180)
    path = input("  Folder or file to scan (Enter = your home folder): ").strip()
    path = path or "."
    subprocess.run(["clamscan", "-r", "--bell", "-i", path])


NIKTO_DIR = os.path.expanduser("~/.apl-security/nikto")
NIKTO_SCRIPT = os.path.join(NIKTO_DIR, "program.pl")


def ensure_nikto():
    if have("nikto"):
        return ["nikto"]
    if os.path.exists(NIKTO_SCRIPT):
        return ["perl", NIKTO_SCRIPT]
    print("  nikto is not a Termux package. Getting it from its own")
    print("  GitHub repo instead (same tool, different install method).")
    if not ensure("perl"):
        return None
    if not ensure("git"):
        return None
    os.makedirs(os.path.dirname(NIKTO_DIR), exist_ok=True)
    print("  Downloading nikto ...")
    if not run(["git", "clone", "--depth", "1",
                "https://github.com/sullo/nikto.git", NIKTO_DIR]):
        print(paint("  Download failed. Check your internet.", "red"))
        return None
    real = os.path.join(NIKTO_DIR, "program", "nikto.pl")
    if os.path.exists(real):
        os.symlink(real, NIKTO_SCRIPT) if not os.path.exists(NIKTO_SCRIPT) else None
        return ["perl", real]
    return None


def web():
    cmd = ensure_nikto()
    if not cmd:
        return
    box("NIKTO - WEBSITE SCAN", [
        ("Scan only a website YOU own or run.", "red"),
        ("Scanning someone else's site without", "red"),
        ("permission is illegal.", "red"),
    ])
    target = input("  Your website address (example: https://mysite.com): ").strip()
    if not target:
        print("  No address given.")
        return
    subprocess.run(cmd + ["-h", target])


COMMON_PASSWORDS = {
    "123456", "123456789", "qwerty", "password", "111111", "12345678",
    "abc123", "1234567", "password1", "12345", "iloveyou", "admin",
    "welcome", "monkey", "login", "princess", "qwerty123", "letmein",
    "000000", "1234", "dragon", "sunshine", "master", "football",
}


def estimate_strength(pw):
    import math
    pool = 0
    if any(c.islower() for c in pw):
        pool += 26
    if any(c.isupper() for c in pw):
        pool += 26
    if any(c.isdigit() for c in pw):
        pool += 10
    if any(not c.isalnum() for c in pw):
        pool += 32
    pool = pool or 1
    bits = len(pw) * math.log2(pool)
    guesses = 2 ** bits
    per_second = 1_000_000_000  # a fast offline attack, as a rough reference
    seconds = guesses / per_second
    if pw.lower() in COMMON_PASSWORDS:
        return 0, "Instantly (it's one of the most common passwords)"
    for limit, label in [(1, "Instantly"), (60, "Seconds"), (3600, "Minutes"),
                          (86400, "Hours"), (86400 * 30, "Days"),
                          (86400 * 365, "Months"), (86400 * 365 * 100, "Years")]:
        if seconds < limit:
            return bits, label
    return bits, "Centuries or more"


def builtin_password_check():
    import getpass
    box("PASSWORD STRENGTH CHECK (built-in)", [
        ("This checks the password on THIS device,", None),
        ("nothing is sent anywhere.", "dim"),
    ])
    pw = getpass.getpass("  Type the password to test (hidden): ")
    if not pw:
        print("  No password given.")
        return
    bits, label = estimate_strength(pw)
    rating = "weak" if bits < 40 else "medium" if bits < 65 else "strong"
    color = "red" if rating == "weak" else "yellow" if rating == "medium" else "green"
    box("RESULT", [
        (f"Length     : {len(pw)} characters", None),
        (f"Rating     : {rating}", color),
        (f"Rough time to crack: {label}", color),
        ("", None),
        ("Tip: use 12+ characters with mixed", "dim"),
        ("letters, numbers and symbols.", "dim"),
    ])


def password():
    if ensure("hashcat"):
        box("HASHCAT - PASSWORD STRENGTH", [
            ("Test only hashes of YOUR OWN accounts.", "red"),
            ("", None),
            ("1. Put the hash in a text file.", None),
            ("2. Hashcat tries to crack it to show", None),
            ("   how weak or strong it is.", None),
            ("", None),
            ("Example mode: 0 = MD5, 1000 = NTLM", "dim"),
        ])
        path = input("  Path to the hash file (Enter = skip, do a quick check instead): ").strip()
        if path:
            mode = input("  Hash mode number (Enter = 0 for MD5): ").strip() or "0"
            wordlist = input("  Wordlist path (Enter = rockyou-style skip): ").strip()
            cmd = ["hashcat", "-m", mode, "-a", "3", path]
            if wordlist:
                cmd = ["hashcat", "-m", mode, "-a", "0", path, wordlist]
            subprocess.run(cmd)
            print("  To see any cracked password: hashcat -m " + mode + " " + path + " --show")
            return
    builtin_password_check()


ACTIONS = [
    ("audit", "System security audit (Lynis)"),
    ("virus", "Scan for viruses (ClamAV)"),
    ("web", "Scan your own website (Nikto)"),
    ("password", "Test your own password (John)"),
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
    {"audit": audit, "virus": virus, "web": web, "password": password}[action]()


def menu():
    print(paint("Use only on your own device, website or accounts.", "yellow"))
    while True:
        print()
        box("SECURITY TOOLS - type a word", [(f"{w:<9}{label}", "green") for w, label in ACTIONS]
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
