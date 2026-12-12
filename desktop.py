#!/usr/bin/env python3
"""APL Desktop - a full graphical desktop from Termux, like Kali's desktop.
Browser, file manager, text editor and terminal, all inside a VNC desktop
with your own APL look. Connect with any VNC viewer app."""

import os
import shutil
import socket
import subprocess
import sys

W = 46
USE_COLOR = sys.stdout.isatty()
CODES = {"red": "31", "green": "32", "yellow": "33", "cyan": "36", "bold": "1", "dim": "2"}
DISPLAY = ":1"
PORT = 5901
VNC_DIR = os.path.expanduser("~/.vnc")
HERE = os.path.dirname(os.path.realpath(__file__))

PACKAGES = ["tigervnc", "xfce4", "xfce4-terminal", "mousepad", "xarchiver", "imagemagick"]
EXTRA_TRY = ["chromium", "firefox"]  # best effort, not all devices/repos have these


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


def run(cmd, timeout=None, quiet=False):
    try:
        if quiet:
            r = subprocess.run(cmd, timeout=timeout, capture_output=True)
        else:
            r = subprocess.run(cmd, timeout=timeout)
        return r.returncode == 0
    except Exception:
        return False


def have(cmd):
    return shutil.which(cmd) is not None


def is_running():
    pid_file = os.path.join(VNC_DIR, f"localhost{DISPLAY}.pid")
    if not os.path.exists(pid_file):
        return False
    try:
        with open(pid_file) as f:
            pid = int(f.read().strip())
        os.kill(pid, 0)
        return True
    except (OSError, ValueError):
        return False


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def install():
    if have("vncserver") and have("xfce4-session"):
        print(paint("  Core desktop is already installed.", "green"))
    else:
        print("  Adding the X11 package repo (needed for the desktop) ...")
        run(["pkg", "install", "-y", "x11-repo"], quiet=True)
        run(["pkg", "update", "-y"], quiet=True)
        print("  Installing desktop packages (this can take a few minutes) ...")
        ok = run(["pkg", "install", "-y"] + PACKAGES)
        if not ok:
            print(paint("  Install failed. Check your internet and try again.", "red"))
            return False
        print(paint("  Core desktop installed.", "green"))
    missing = [p for p in EXTRA_TRY if not have(p)]
    if missing:
        print("  Trying to add a browser (optional) ...")
        for pkg in missing:
            if run(["pkg", "install", "-y", pkg], quiet=True):
                print(paint(f"  Installed: {pkg}", "green"))
                break
        else:
            print(paint("  No in-desktop browser available on this device.", "yellow"))
            print("  You can still use your phone's own browser app")
            print("  side by side with the desktop.")
    if not have("convert"):
        print("  Adding the wallpaper tool (imagemagick) ...")
        run(["pkg", "install", "-y", "imagemagick"], quiet=True)
    write_apl_wallpaper()
    return True


BUNDLED_WALLPAPER = os.path.join(HERE, "wallpaper.jpg")


def write_apl_wallpaper():
    """Use your own wallpaper.jpg if it is included with APL Tool.
    Otherwise draw a simple APL-branded wallpaper with ImageMagick,
    or fall back to a solid colour background if neither is available."""
    os.makedirs(VNC_DIR, exist_ok=True)
    dest = os.path.join(VNC_DIR, "apl-wallpaper.png")
    if os.path.exists(BUNDLED_WALLPAPER):
        shutil.copyfile(BUNDLED_WALLPAPER, dest)
        return dest
    if have("convert"):
        run(["convert", "-size", "1280x720", "xc:#0b0f14",
             "-gravity", "center", "-fill", "#00e5ff",
             "-pointsize", "90", "-annotate", "+0-20", "APL",
             "-fill", "#6b7786", "-pointsize", "22",
             "-annotate", "+0+60", "DESKTOP", dest], quiet=True)
    return dest if os.path.exists(dest) else None


def set_xstartup():
    os.makedirs(VNC_DIR, exist_ok=True)
    wallpaper = write_apl_wallpaper()
    path = os.path.join(VNC_DIR, "xstartup")
    apply_script = os.path.join(VNC_DIR, "apply-wallpaper.sh")
    lines = ["#!/data/data/com.termux/files/usr/bin/sh"]
    lines.append('xsetroot -solid "#0b0f14" &')
    lines.append("xfce4-session &")
    if wallpaper:
        with open(apply_script, "w") as f:
            f.write(
                "#!/data/data/com.termux/files/usr/bin/sh\n"
                "# Wait for the desktop to be ready, then paint the APL wallpaper\n"
                "# on every monitor/workspace property xfdesktop exposes.\n"
                "for i in $(seq 1 20); do\n"
                "  pgrep -x xfdesktop >/dev/null 2>&1 && break\n"
                "  sleep 1\n"
                "done\n"
                "sleep 2\n"
                f'PROPS=$(xfconf-query -c xfce4-desktop -l 2>/dev/null | grep last-image)\n'
                'if [ -z "$PROPS" ]; then\n'
                '  PROPS="/backdrop/screen0/monitor0/workspace0/last-image\n'
                '/backdrop/screen0/monitorVNC-0/workspace0/last-image"\n'
                "fi\n"
                'echo "$PROPS" | while read -r PROP; do\n'
                '  [ -z "$PROP" ] && continue\n'
                f'  xfconf-query -c xfce4-desktop -p "$PROP" -s "{wallpaper}" 2>/dev/null\n'
                '  STYLEPROP=$(echo "$PROP" | sed "s/last-image/image-style/")\n'
                '  xfconf-query -c xfce4-desktop -p "$STYLEPROP" -s 5 2>/dev/null\n'
                "done\n"
                "xfdesktop --reload 2>/dev/null\n"
            )
        os.chmod(apply_script, 0o755)
        lines.append(f'"{apply_script}" &')
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    os.chmod(path, 0o755)


def start():
    if not have("vncserver"):
        print("  Desktop is not installed yet.")
        if not install():
            return
    else:
        install()  # make sure optional apps/wallpaper stay up to date
    if is_running():
        print(paint("  Desktop is already running.", "yellow"))
        show_connect_info()
        return
    set_xstartup()
    pwd_file = os.path.join(VNC_DIR, "passwd")
    if not os.path.exists(pwd_file):
        print("  Set a VNC password now (you will type it in the viewer app).")
        run(["vncpasswd"])
    print("  Starting APL Desktop ...")
    run(["vncserver", DISPLAY, "-localhost", "no", "-geometry", "1280x720"])
    show_connect_info()


def stop():
    if not is_running():
        print(paint("  Desktop is not running.", "yellow"))
        return
    run(["vncserver", "-kill", DISPLAY])
    print(paint("  APL Desktop stopped.", "green"))


def show_connect_info():
    ip = get_local_ip()
    apps = ["Terminal (xfce4-terminal)", "File manager (Thunar)",
            "Text editor (Mousepad)", "Archive tool (Xarchiver)"]
    if have("chromium"):
        apps.insert(0, "Browser (Chromium)")
    elif have("firefox"):
        apps.insert(0, "Browser (Firefox)")
    lines = [("1. Install a VNC viewer app", None),
             ("   (example: bVNC, free on Play Store)", "dim"),
             ("2. Add a new connection to:", None),
             (f"   {ip}:{PORT}   (same Wi-Fi)", "green"),
             (f"   localhost:{PORT}   (this phone only)", "green"),
             ("3. Enter the VNC password you set.", None),
             ("", None),
             ("Apps inside your desktop:", "bold")]
    for a in apps:
        lines.append((f"  - {a}", None))
    lines.append(("", None))
    lines.append(("Stop anytime with: apl desktop stop", "yellow"))
    box("APL DESKTOP - CONNECT INFO", lines)


def status():
    if is_running():
        box("DESKTOP STATUS", [("Running on display " + DISPLAY, "green")])
        show_connect_info()
    else:
        box("DESKTOP STATUS", [("Not running.", "yellow"),
                               ("Start it with: apl desktop start", None)])


ACTIONS = [
    ("install", "Install the desktop and apps"),
    ("start", "Start APL Desktop"),
    ("stop", "Stop APL Desktop"),
    ("status", "Show if it is running + connect info"),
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
    {"install": install, "start": start, "stop": stop, "status": status}[action]()


def menu():
    while True:
        print()
        box("APL DESKTOP (full GUI, like Kali)", [(f"{w:<9}{label}", "green") for w, label in ACTIONS]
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
