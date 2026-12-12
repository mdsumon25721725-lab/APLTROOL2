#!/usr/bin/env python3
"""APL Desktop - your own web control panel for all your tools (Termux).
Runs a small web server with your own design. Open it in any browser,
on this phone or on another device on the same Wi-Fi."""

import html
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import contextlib
import http.server
import urllib.parse

HERE = os.path.dirname(os.path.realpath(__file__))
REGISTRY = os.path.join(HERE, "tools.json")
PORT = 7000


def load_registry():
    with open(REGISTRY, encoding="utf-8") as f:
        return json.load(f)


def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


PAGE = """<!doctype html>
<html><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>APL Desktop</title>
<style>
  :root {
    --bg: #05060a; --panel: #0d1117; --line: #1e2430;
    --accent: #00e5ff; --accent2: #7c5cff; --text: #d7dee8; --dim: #6b7786;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0; background: var(--bg); color: var(--text);
    font-family: "Courier New", monospace; padding: 18px;
  }
  .logo { color: var(--accent); white-space: pre; font-size: 11px;
          line-height: 1.1; text-align: center; margin-bottom: 4px; }
  h1 { text-align: center; font-size: 15px; letter-spacing: 4px;
       color: var(--text); margin: 6px 0 2px; }
  .sub { text-align: center; color: var(--dim); font-size: 11px; margin-bottom: 18px; }
  .grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(150px,1fr));
          gap: 10px; max-width: 760px; margin: 0 auto; }
  .card { background: var(--panel); border: 1px solid var(--line); border-radius: 10px;
          padding: 12px; cursor: pointer; transition: border-color .15s; }
  .card:hover, .card:active { border-color: var(--accent); }
  .card .name { color: var(--accent); font-weight: bold; font-size: 13px; }
  .card .desc { color: var(--dim); font-size: 11px; margin-top: 4px; }
  form.run { max-width: 760px; margin: 18px auto 0; display: flex; gap: 8px; }
  input[type=text] { flex: 1; background: var(--panel); border: 1px solid var(--line);
       color: var(--accent); padding: 10px; border-radius: 8px; font-family: inherit; }
  button { background: var(--accent2); color: #fff; border: none; border-radius: 8px;
       padding: 10px 16px; font-family: inherit; }
  pre.out { max-width: 760px; margin: 16px auto; background: #000; color: #9dffb0;
       border: 1px solid var(--line); border-radius: 10px; padding: 14px;
       white-space: pre-wrap; word-break: break-word; font-size: 12px; max-height: 60vh;
       overflow-y: auto; }
  a.back { display: block; text-align: center; color: var(--dim); margin-top: 10px;
       font-size: 12px; text-decoration: none; }
</style></head>
<body>
<div class="logo">%(logo)s</div>
<h1>APL  DESKTOP</h1>
<div class="sub">your own tools - %(ip)s:%(port)s</div>
%(body)s
<script>
function go(cmd){ document.getElementById('cmd').value = cmd; document.getElementById('f').submit(); }
</script>
</body></html>"""

LOGO = r"""
  _____  ______   _
 |  _  \ | ___ \ | |
 | | | | | |_/ / | |
 | | | | |  __/  | |
 | |/ /  | |     | |____
 |___/   \_|     \_____/
"""


def home_html(reg):
    cards = []
    for name, info in reg.items():
        cmd = name
        cards.append(
            f'<div class="card" onclick="go(\'{html.escape(cmd)}\')">'
            f'<div class="name">{html.escape(name)}</div>'
            f'<div class="desc">{html.escape(info["description"])}</div></div>'
        )
    body = (
        '<div class="grid">' + "".join(cards) + "</div>"
        '<form class="run" id="f" action="/run" method="get">'
        '<input type="text" id="cmd" name="cmd" placeholder="type a command, e.g. network ip">'
        '<button type="submit">Run</button></form>'
    )
    return body


def output_html(cmd, text):
    body = (
        f'<pre class="out">$ apl {html.escape(cmd)}\n\n{html.escape(text)}</pre>'
        '<a class="back" href="/">&larr; back to APL Desktop</a>'
    )
    return body


def run_command(cmd, reg):
    parts = cmd.strip().split()
    if not parts:
        return "No command given."
    name = parts[0].lower()
    key = name if name in reg else next(
        (k for k, v in reg.items() if name in v.get("aliases", [])), None
    )
    if not key:
        matches = [k for k in reg if k.startswith(name)]
        key = matches[0] if len(matches) == 1 else None
    if not key:
        return f"No tool named '{name}'. Try one of: " + ", ".join(reg)
    entry = os.path.join(HERE, reg[key]["entry"])
    if not os.path.exists(entry):
        return f"Tool file missing: {reg[key]['entry']}"
    try:
        r = subprocess.run([sys.executable, entry] + parts[1:],
                            input="\n", capture_output=True, text=True, timeout=60)
        out = (r.stdout + r.stderr).strip()
        return out or "(no output - this tool may need an interactive menu; try adding a word, e.g. 'phone battery')"
    except subprocess.TimeoutExpired:
        return "Timed out (60s). Try a more specific command, e.g. 'network ip' instead of 'network'."
    except Exception as e:
        return f"Error: {e}"


class Handler(http.server.BaseHTTPRequestHandler):
    registry = {}

    def _send(self, body, code=200):
        data = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        ip = get_local_ip()
        if parsed.path == "/run":
            qs = urllib.parse.parse_qs(parsed.query)
            cmd = (qs.get("cmd") or [""])[0]
            text = run_command(cmd, self.registry)
            body = output_html(cmd, text)
        else:
            body = home_html(self.registry)
        page = PAGE % {"logo": LOGO, "ip": ip, "port": PORT, "body": body}
        self._send(page)

    def log_message(self, fmt, *args):
        print("  request:", self.path[:60])


def have(cmd):
    return shutil.which(cmd) is not None


def public_url_help():
    print()
    print("To reach this from OUTSIDE your Wi-Fi (public internet),")
    print("use a tunnel for YOUR OWN server. Two easy, free options:")
    print()
    print("  pkg install cloudflared")
    print(f"  cloudflared tunnel --url http://localhost:{PORT}")
    print()
    print("  -- or --")
    print()
    print("  pkg install openssh")
    print(f"  ssh -R 80:localhost:{PORT} nokey@localhost.run")
    print()
    print("Either command prints a public https:// link.")
    print("Only share that link with people you trust: anyone")
    print("with the link can run your tools from this page.")


def start():
    reg = load_registry()
    server = None
    port = PORT
    for p in range(PORT, PORT + 10):
        try:
            handler = type("H", (Handler,), {"registry": reg})
            server = http.server.ThreadingHTTPServer(("0.0.0.0", p), handler)
            port = p
            break
        except OSError:
            continue
    if not server:
        print("Could not open a port. Try again later.")
        return
    ip = get_local_ip()
    print()
    print("===== APL DESKTOP =====")
    print(f"On this phone   : http://localhost:{port}")
    print(f"Same Wi-Fi      : http://{ip}:{port}")
    public_url_help()
    print()
    print("Press CTRL+C to stop.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        print("\nAPL Desktop stopped.")


def main():
    args = sys.argv[1:]
    if args and args[0] in ("public", "tunnel"):
        public_url_help()
        return
    start()


if __name__ == "__main__":
    main()
