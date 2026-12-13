#!/usr/bin/env python3
"""Site - check if a website is up, and its SSL certificate (for Termux)."""
import socket
import ssl
import sys
import time
import urllib.request
from datetime import datetime
from common import box, paint, pick

TIMEOUT = 8


def normalise(addr):
    if not addr.startswith(("http://", "https://")):
        addr = "https://" + addr
    return addr


def check(target=None):
    target = target or input("  Website address: ").strip()
    if not target:
        print("  Nothing given.")
        return
    url = normalise(target)
    host = url.split("//", 1)[1].split("/", 1)[0]
    lines = [(f"Address  : {url}", None)]
    try:
        ip = socket.gethostbyname(host)
        lines.append((f"DNS      : resolves to {ip}", "green"))
    except socket.gaierror:
        lines.append(("DNS      : could not resolve", "red"))
        box("SITE CHECK", lines)
        return
    start = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "APLTool"})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            ms = (time.time() - start) * 1000
            lines.append((f"Status   : {r.status} (up)", "green"))
            lines.append((f"Response : {ms:.0f} ms", None))
    except Exception as e:
        lines.append((f"Status   : down ({type(e).__name__})", "red"))
    box("SITE CHECK", lines)


def ssl_check(target=None):
    target = target or input("  Website address: ").strip()
    if not target:
        print("  Nothing given.")
        return
    host = normalise(target).split("//", 1)[1].split("/", 1)[0]
    lines = [(f"Host     : {host}", None)]
    try:
        ctx = ssl.create_default_context()
        with socket.create_connection((host, 443), timeout=TIMEOUT) as sock:
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                cert = ssock.getpeercert()
        expires = datetime.strptime(cert["notAfter"], "%b %d %H:%M:%S %Y %Z")
        days = (expires - datetime.utcnow()).days
        color = "green" if days > 14 else "yellow" if days > 0 else "red"
        lines.append(("Valid    : yes", "green"))
        lines.append((f"Expires  : {expires.date()} ({days} days left)", color))
        issuer = dict(x[0] for x in cert.get("issuer", []))
        lines.append((f"Issuer   : {issuer.get('organizationName', '?')[:28]}", None))
    except Exception as e:
        lines.append((f"Could not check: {type(e).__name__}", "red"))
    box("SSL CERTIFICATE", lines)


ACTIONS = [
    ("check", "Check if a site is up"),
    ("ssl", "Check its SSL certificate"),
]


def do(action, extra=None):
    target = " ".join(extra) if extra else None
    {"check": check, "ssl": ssl_check}[action](target)


def menu():
    from common import simple_menu
    simple_menu("SITE CHECK", ACTIONS, lambda a: do(a))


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
