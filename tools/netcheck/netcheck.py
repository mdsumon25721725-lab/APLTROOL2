#!/usr/bin/env python3
"""NetCheck - a simple tool to check your own network (for Termux).
Use only on your own network and your own IP."""

import socket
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


def port_scan(ip, ports=None):
    ports = ports or list(COMMON_PORTS)
    print(f"\nScanning {ip} ...")
    with ThreadPoolExecutor(max_workers=100) as ex:
        results = ex.map(lambda p: check_port(ip, p), ports)
    open_ports = [p for p in results if p]
    if open_ports:
        for p in open_ports:
            print(f"  [OPEN] {p:<6} {COMMON_PORTS.get(p, 'unknown')}")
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


def menu():
    print(WARNING)
    while True:
        print("""
===== NetCheck =====
1. Show my local and public IP
2. Port scan (local IP)
3. Port scan (my own public IP)
4. Scan devices on my Wi-Fi
5. Ping and DNS check
0. Exit""")
        c = input("Choice: ").strip()
        if c == "1":
            show_ips()
        elif c == "2":
            port_scan(get_local_ip())
        elif c == "3":
            pub = get_public_ip()
            if pub:
                print(f"This is your own public IP: {pub}")
                port_scan(pub)
            else:
                print("Could not find public IP. Check your internet.")
        elif c == "4":
            device_scan()
        elif c == "5":
            connectivity_check()
        elif c == "0":
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    menu()
