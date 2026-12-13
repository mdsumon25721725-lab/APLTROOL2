#!/usr/bin/env python3
"""GeoIP - look up roughly where a public IP or site is located.
Uses only public, free lookup info - same as any 'IP lookup' website."""
import json
import socket
import sys
import urllib.request
from common import box, paint, pick


def lookup(target=None):
    target = target or input("  IP address or website (Enter = my own IP): ").strip()
    ip = target
    if target and not target.replace(".", "").isdigit():
        try:
            ip = socket.gethostbyname(target.replace("https://", "").replace("http://", "").split("/")[0])
        except socket.gaierror:
            print("  Could not resolve that address.")
            return
    url = f"http://ip-api.com/json/{ip or ''}"
    try:
        with urllib.request.urlopen(url, timeout=8) as r:
            data = json.loads(r.read().decode())
    except Exception as e:
        print(paint(f"  Lookup failed: {e}", "red"))
        return
    if data.get("status") != "success":
        print(paint("  Could not look that up.", "red"))
        return
    box("IP / LOCATION LOOKUP", [
        (f"IP       : {data.get('query')}", None),
        (f"City     : {data.get('city')}, {data.get('regionName')}", None),
        (f"Country  : {data.get('country')}", None),
        (f"ISP      : {data.get('isp', '?')[:30]}", None),
    ])


ACTIONS = [("lookup", "Look up an IP or site")]


def menu():
    lookup()


def main():
    args = sys.argv[1:]
    if not args:
        menu()
        return
    if pick(ACTIONS, args[0]):
        lookup(" ".join(args[1:]) or None)
    else:
        lookup(" ".join(args))


if __name__ == "__main__":
    main()
