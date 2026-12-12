#!/usr/bin/env python3
"""Files Setup - send and receive files on your own phone (for Termux).
Bluetooth send (share menu), received files, USB help, Wi-Fi send/receive.
Use only with your own devices and a trusted Wi-Fi or hotspot."""

import datetime
import functools
import html
import http.server
import json
import os
import re
import socket
import subprocess
import sys
from email.parser import BytesParser
from email.policy import HTTP

W = 46
PAGE_SIZE = 12
MAX_UPLOAD = 150 * 1024 * 1024  # 150 MB per upload (kept in memory)
HOME = os.path.expanduser("~")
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


def run(cmd, timeout=15):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode == 0, (r.stdout + r.stderr).strip()
    except FileNotFoundError:
        return False, f"'{cmd[0]}' not found"
    except subprocess.TimeoutExpired:
        return False, "timed out"
    except Exception as e:
        return False, str(e)


def human(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


# ---------- storage ----------

def shared_root():
    for p in (os.path.join(HOME, "storage", "shared"), "/sdcard", "/storage/emulated/0"):
        if os.path.isdir(p):
            try:
                os.listdir(p)
                return p
            except OSError:
                continue
    return None


def need_storage():
    root = shared_root()
    if not root:
        print(paint("  Storage is not set up yet.", "yellow"))
        print("  Run option 1 first and allow the permission.")
    return root


def setup_storage():
    if shared_root():
        print(paint("  Storage access is already working.", "green"))
        return
    print("  A permission popup will appear. Tap ALLOW.")
    subprocess.run(["termux-setup-storage"])
    print("  After allowing, close Termux, open it again")
    print("  and run this tool once more.")


# ---------- browsing ----------

def entries(path, dirs_only=False):
    try:
        names = [n for n in os.listdir(path) if not n.startswith(".")]
    except OSError:
        return []
    dirs = sorted(n for n in names if os.path.isdir(os.path.join(path, n)))
    items = [(n, True) for n in dirs]
    if not dirs_only:
        files = [n for n in names if os.path.isfile(os.path.join(path, n))]
        files.sort(key=lambda n: -os.path.getmtime(os.path.join(path, n)))
        items += [(n, False) for n in files]
    return items


def browse(root, mode, start=None):
    """mode 'file' -> returns a file path, mode 'folder' -> returns a folder path."""
    cur = start if start and os.path.isdir(start) else root
    page = 0
    while True:
        items = entries(cur, dirs_only=(mode == "folder"))
        pages = max(1, (len(items) + PAGE_SIZE - 1) // PAGE_SIZE)
        page = min(page, pages - 1)
        shown = items[page * PAGE_SIZE:(page + 1) * PAGE_SIZE]
        rel = cur.replace(root, "Phone", 1)
        print()
        print(paint("  " + rel[-40:], "bold"))
        if not shown:
            print("  (empty)")
        for i, (name, is_dir) in enumerate(shown, 1):
            if is_dir:
                print(paint(f"  {i:>2}  [DIR] {name[:30]}", "cyan"))
            else:
                size = human(os.path.getsize(os.path.join(cur, name)))
                print(f"  {i:>2}  {name[:24]:<24} {size}")
        if pages > 1:
            print(paint(f"  page {page + 1}/{pages}  (n = next, p = previous)", "dim"))
        hint = "  number = open, u = up, q = cancel"
        if mode == "folder":
            hint = "  number = open, s = SELECT this, u = up, q = cancel"
        print(paint(hint, "dim"))
        try:
            c = input(paint("  > ", "bold")).strip().lower()
        except (EOFError, KeyboardInterrupt):
            return None
        if c == "q":
            return None
        if c == "u":
            if cur != root:
                cur = os.path.dirname(cur)
                page = 0
        elif c == "n":
            page = min(pages - 1, page + 1)
        elif c == "p":
            page = max(0, page - 1)
        elif c == "s" and mode == "folder":
            return cur
        elif c.isdigit() and 1 <= int(c) <= len(shown):
            name, is_dir = shown[int(c) - 1]
            path = os.path.join(cur, name)
            if is_dir:
                cur, page = path, 0
            else:
                return path
        else:
            print("  Invalid choice.")


def browse_files():
    root = need_storage()
    if root:
        browse(root, "file")


# ---------- Bluetooth / share ----------

def send_file():
    root = need_storage()
    if not root:
        return
    print("  Pick the file to send:")
    path = browse(root, "file")
    if not path:
        return
    print(f"\n  Sending: {os.path.basename(path)}")
    ok, out = run(["termux-share", "-a", "send", path], timeout=20)
    if ok:
        print(paint("  Share menu opened on your phone.", "green"))
        print("  Choose Bluetooth, then pick your other phone.")
        print("  (Bluetooth must be ON and the phones paired.)")
    else:
        print(paint("  Could not open the share menu.", "yellow"))
        print("  Install the Termux:API app and run:")
        print("    pkg install termux-api")
        print("  Or open the file in your gallery / file")
        print("  manager, tap Share, then choose Bluetooth.")


def received_dirs(root):
    return [os.path.join(root, "Download", "Bluetooth"),
            os.path.join(root, "Bluetooth"),
            os.path.join(root, "Download", "APL-Received"),
            os.path.join(root, "Download")]


def received_files():
    root = need_storage()
    if not root:
        return
    found = []
    seen = set()
    for d in received_dirs(root):
        if not os.path.isdir(d):
            continue
        for n in os.listdir(d):
            p = os.path.join(d, n)
            if os.path.isfile(p) and not n.startswith(".") and p not in seen:
                seen.add(p)
                found.append(p)
    found.sort(key=os.path.getmtime, reverse=True)
    if not found:
        print("  No files found yet in Download or Bluetooth folders.")
        return
    lines = []
    for p in found[:15]:
        when = datetime.datetime.fromtimestamp(os.path.getmtime(p)).strftime("%d %b")
        folder = os.path.basename(os.path.dirname(p))
        lines.append((f"{os.path.basename(p)[:22]:<22} {human(os.path.getsize(p)):>8} {when}", None))
        lines.append((f"   in: {folder}", "dim"))
    box("RECENT FILES (newest first)", lines)
    print(f"  Folder: {root}/Download")


# ---------- Wi-Fi ----------

def get_ips():
    ips = []
    for target in (("8.8.8.8", 80), ("10.255.255.255", 1)):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(target)
            ip = s.getsockname()[0]
            if not ip.startswith("127.") and ip not in ips:
                ips.append(ip)
        except OSError:
            pass
        finally:
            s.close()
    return ips


def start_server(handler, title, extra_lines):
    server = None
    port = 8080
    for p in range(8080, 8091):
        try:
            server = http.server.ThreadingHTTPServer(("0.0.0.0", p), handler)
            port = p
            break
        except OSError:
            continue
    if not server:
        print(paint("  Could not open a port. Try again later.", "red"))
        return
    ips = get_ips()
    lines = [("On the OTHER phone, open a browser and", None),
             ("type this address:", None), ("", None)]
    if ips:
        for ip in ips:
            lines.append((f"  http://{ip}:{port}", "green"))
    else:
        lines.append(("  http://<this phone IP>:%d" % port, "yellow"))
        lines.append(("  (see your Wi-Fi/hotspot settings)", "dim"))
    lines.append(("", None))
    lines += extra_lines
    lines.append(("Press CTRL+C here to stop.", "red"))
    box(title, lines)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        print(paint("\n  Server stopped.", "yellow"))


class QuietSend(http.server.SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        print("  request:", self.path[:40])


def wifi_send():
    root = need_storage()
    if not root:
        return
    print("  Choose the folder to share (files inside")
    print("  it can be downloaded by the other phone).")
    start = os.path.join(root, "Download")
    folder = browse(root, "folder", start=start)
    if not folder:
        return
    print(paint("  Both phones must be on the same Wi-Fi", "yellow"))
    print(paint("  or one phone's hotspot. Trusted network only.", "yellow"))
    handler = functools.partial(QuietSend, directory=folder)
    start_server(handler, "WI-FI SEND (sharing a folder)",
                 [(f"Sharing: {os.path.basename(folder) or 'Phone'}", "cyan"), ("", None)])


PAGE = ("<!doctype html><html><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>Send files</title></head>"
        "<body style='font-family:sans-serif;padding:20px'>"
        "<h2>Send files to this phone</h2>"
        "<form method='post' enctype='multipart/form-data'>"
        "<input type='file' name='f' multiple><br><br>"
        "<button type='submit'>Upload</button></form>%s</body></html>")


def safe_name(name):
    name = os.path.basename(name.replace("\\", "/"))
    name = re.sub(r"[^\w.\- ()]", "_", name).lstrip(".")
    return name or "file"


def unique_path(folder, name):
    path = os.path.join(folder, name)
    base, ext = os.path.splitext(name)
    n = 1
    while os.path.exists(path):
        path = os.path.join(folder, f"{base}_{n}{ext}")
        n += 1
    return path


def save_parts(content_type, body, folder):
    raw = b"Content-Type: " + content_type.encode() + b"\r\n\r\n" + body
    msg = BytesParser(policy=HTTP).parsebytes(raw)
    saved = []
    if not msg.is_multipart():
        return saved
    os.makedirs(folder, exist_ok=True)
    for part in msg.iter_parts():
        filename = part.get_filename()
        if not filename:
            continue
        data = part.get_payload(decode=True) or b""
        path = unique_path(folder, safe_name(filename))
        with open(path, "wb") as f:
            f.write(data)
        saved.append(os.path.basename(path))
    return saved


class ReceiveHandler(http.server.BaseHTTPRequestHandler):
    save_dir = ""

    def reply(self, code, body):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self.reply(200, PAGE % "")

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_UPLOAD:
            self.reply(413, PAGE % "<p>File too big (limit 150 MB) or empty.</p>")
            return
        body = self.rfile.read(length)
        saved = save_parts(self.headers.get("Content-Type", ""), body, self.save_dir)
        for name in saved:
            print(paint(f"  received: {name}", "green"))
        if saved:
            names = "".join(f"<li>{html.escape(n)}</li>" for n in saved)
            self.reply(200, PAGE % f"<p>Saved on the phone:</p><ul>{names}</ul>")
        else:
            self.reply(400, PAGE % "<p>No file received.</p>")

    def log_message(self, fmt, *args):
        pass


def wifi_receive():
    root = need_storage()
    if not root:
        return
    folder = os.path.join(root, "Download", "APL-Received")
    os.makedirs(folder, exist_ok=True)
    print(paint("  Both phones must be on the same Wi-Fi", "yellow"))
    print(paint("  or one phone's hotspot. Trusted network only.", "yellow"))
    handler = type("Handler", (ReceiveHandler,), {"save_dir": folder})
    start_server(handler, "WI-FI RECEIVE (get files)",
                 [("Saved in: Download/APL-Received", "cyan"), ("", None)])


# ---------- USB ----------

def usb_help():
    ok, out = run(["termux-usb", "-l"], timeout=8)
    if ok:
        try:
            devices = json.loads(out)
        except Exception:
            devices = []
        if devices:
            print(paint(f"  {len(devices)} USB device(s) detected.", "green"))
        else:
            print(paint("  No USB device detected right now.", "yellow"))
    else:
        print(paint("  USB check needs Termux:API (optional).", "dim"))
    print()
    box("USB CABLE FILE TRANSFER", [
        ("1. Plug the cable into both devices.", None),
        ("2. On the phone, pull down the notice", None),
        ("   'Charging via USB', tap it and choose", None),
        ("   'File transfer'.", None),
        ("3. On a PC the phone shows as a drive.", None),
        ("   Copy files to or from it.", None),
        ("", None),
        ("Phone to phone: use a file manager app", None),
        ("with OTG/MTP support on the host phone.", None),
        ("", None),
        ("Copied files then show up in options", "green"),
        ("2 and 4 of this tool.", "green"),
        ("", None),
        ("Termux alone cannot read another", "dim"),
        ("phone's USB storage without root.", "dim"),
    ])


# ---------- menu ----------

ACTIONS = [
    ("setup", "Setup storage access (first)"),
    ("browse", "Browse my files"),
    ("send", "Send a file (Bluetooth/share)"),
    ("received", "Received files"),
    ("share", "Wi-Fi: share a folder"),
    ("receive", "Wi-Fi: get files"),
    ("usb", "USB cable help and check"),
]

def pick(items, c):
    """Accept a word, a number, or unique starting letters."""
    c = c.strip().lower()
    words = [w for w, _ in items]
    if c.isdigit() and 1 <= int(c) <= len(words):
        return words[int(c) - 1]
    if c in words:
        return c
    matches = [w for w in words if w.startswith(c)] if c else []
    return matches[0] if len(matches) == 1 else None


def do(action):
    {"setup": setup_storage, "browse": browse_files, "send": send_file,
     "received": received_files, "share": wifi_send, "receive": wifi_receive,
     "usb": usb_help}[action]()


def menu():
    while True:
        print()
        box("FILES - type a word", [(f"{w:<9}{label}", "green") for w, label in ACTIONS]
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
