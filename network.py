#!/usr/bin/env python3
"""NetCheck - a simple tool to check your own network (for Termux).
Use only on your own network and your own IP."""

import socket
import sys
import subprocess
import ipaddress
import urllib.request
from concurrent.futures import ThreadPoolExecutor

COMMON_PORTS = {
    21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
    80: "HTTP", 110: "POP3", 143: "IMAP", 443: "HTTPS", 445: "SMB",
    3306: "MySQL", 3389: "RDP", 5432: "PostgreSQL", 8080: "HTTP-Alt",
}

WARNING = """
WARNING: Scan only your own network and your own devices.
Scanning someone else's IP or network without permission is illegal.
"""


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def get_public_ip():
    for url in ("https://api.ipify.org", "https://ifconfig.me/ip"):
        try:
            with urllib.request.urlopen(url, timeout=5) as r:
                return r.read().decode().strip()
        except Exception:
            continue
    return None


def check_port(ip, port, timeout=1.0):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(timeout)
    try:
        return port if s.connect_ex((ip, port)) == 0 else None
    except OSError:
        return None
    finally:
        s.close()


def grab_banner(ip, port, timeout=1.0):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(timeout)
        s.connect((ip, port))
        if port in (80, 8080):
            s.sendall(b"HEAD / HTTP/1.0\r\n\r\n")
        banner = s.recv(80).decode(errors="ignore").strip().splitlines()
        s.close()
        return banner[0][:30] if banner else ""
    except Exception:
        return ""


def port_scan(ip, ports=None, extended=False):
    ports = ports or (list(range(1, 1025)) if extended else list(COMMON_PORTS))
    label = "all 1-1024 ports (nmap-style)" if extended else "common ports"
    print(f"\nScanning {ip} ({label}) ...")
    with ThreadPoolExecutor(max_workers=150) as ex:
        results = ex.map(lambda p: check_port(ip, p), ports)
    open_ports = [p for p in results if p]
    if open_ports:
        for p in open_ports:
            service = COMMON_PORTS.get(p, "unknown")
            banner = grab_banner(ip, p) if extended else ""
            extra = f"  {banner}" if banner else ""
            print(f"  [OPEN] {p:<6} {service:<10}{extra}")
    else:
        print("  No open ports found.")


def ping(host):
    try:
        r = subprocess.run(["ping", "-c", "1", "-W", "1", host],
                           capture_output=True, timeout=3)
        return r.returncode == 0
    except Exception:
        return False


def device_scan():
    local = get_local_ip()
    net = ipaddress.ip_network(local + "/24", strict=False)
    print(f"\nScanning network {net} (this may take a while)...")
    hosts = [str(h) for h in net.hosts()]
    with ThreadPoolExecutor(max_workers=60) as ex:
        alive = [h for h, ok in zip(hosts, ex.map(ping, hosts)) if ok]
    for h in alive:
        try:
            name = socket.gethostbyaddr(h)[0]
        except OSError:
            name = "-"
        tag = " (you)" if h == local else ""
        print(f"  {h:<16} {name}{tag}")
    print(f"Total devices found: {len(alive)}")


def connectivity_check():
    print()
    for host in ("8.8.8.8", "1.1.1.1"):
        print(f"  Ping {host}: {'OK' if ping(host) else 'FAILED'}")
    try:
        print(f"  DNS (google.com): {socket.gethostbyname('google.com')}")
    except OSError:
        print("  DNS: FAILED")


def show_ips():
    print(f"\n  Local IP : {get_local_ip()}")
    pub = get_public_ip()
    print(f"  Public IP: {pub or 'not found'}")


import shutil


def nmap_installed():
    return shutil.which("nmap") is not None


def install_nmap():
    print("Installing nmap ...")
    r = subprocess.run(["pkg", "install", "-y", "nmap"])
    return r.returncode == 0


def run_nmap(args):
    if not nmap_installed():
        print("nmap is not installed yet.")
        if not install_nmap():
            print("Install failed. Check your internet and try again.")
            return
        print("nmap installed.\n")
    if not args:
        print("Scan only your own devices.")
        print("Usage: apl network nmap <ip>   (example: apl network nmap 192.168.1.1)")
        local = get_local_ip()
        print(f"Your own IP is: {local}")
        c = input("Scan your own IP now? (y/n): ").strip().lower()
        if c != "y":
            return
        args = [local]
    subprocess.run(["nmap"] + args)


ACTIONS = [
    ("ip", "Show my local and public IP"),
    ("ports", "Port scan (local IP)"),
    ("deepscan", "Deep scan all ports (nmap-style)"),
    ("nmap", "Install/run real nmap on your own IP"),
    ("public", "Port scan (my own public IP)"),
    ("scan", "Scan devices on my Wi-Fi"),
    ("ping", "Ping and DNS check"),
]

def pick(items, c):
    """Accept a word, a number, or unique starting letters."""
    c = c.strip().lower()
    c = {"devices": "scan", "device": "scan"}.get(c, c)
    words = [w for w, _ in items]
    if c.isdigit() and 1 <= int(c) <= len(words):
        return words[int(c) - 1]
    if c in words:
        return c
    matches = [w for w in words if w.startswith(c)] if c else []
    return matches[0] if len(matches) == 1 else None


def do(action):
    if action == "ip":
        show_ips()
    elif action == "ports":
        port_scan(get_local_ip())
    elif action == "deepscan":
        port_scan(get_local_ip(), extended=True)
    elif action == "nmap":
        run_nmap([])
    elif action == "public":
        pub = get_public_ip()
        if pub:
            print(f"This is your own public IP: {pub}")
            port_scan(pub)
        else:
            print("Could not find public IP. Check your internet.")
    elif action == "scan":
        device_scan()
    elif action == "ping":
        connectivity_check()


def menu():
    print(WARNING)
    while True:
        print("\n===== NetCheck =====")
        for word, label in ACTIONS:
            print(f"  {word:<9}{label}")
        print("  exit     Exit")
        print("\nType a word and press Enter.")
        try:
            c = input("> ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            break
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
    if action == "nmap":
        run_nmap(args[1:])
        return
    if action in ("ports", "public", "scan", "deepscan"):
        print("Scan only your own network and your own devices.")
    do(action)


if __name__ == "__main__":
    main()
