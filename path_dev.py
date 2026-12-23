"""The Path: Origins, DEV edition, on a computer.

    python path_dev.py          the DEV game   (web/index.html)
    python path_dev.py demo     the phone demo (web/demo.html)

This runs the same code as the DEV artifact, straight from this folder, in its own
phone-sized window. Edit web/index.html, refresh the window, and you see the change.
Needs only Python and a browser. The 2017-style desktop demo is still path_preview.py.
"""
import http.server
import os
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
GAMES = {"dev": ("index.html", 8765), "demo": ("demo.html", 8764)}  # one port each keeps their saves apart
TYPES = {".webp": "image/webp", ".png": "image/png", ".wav": "audio/wav",
         ".js": "text/javascript", ".html": "text/html; charset=utf-8"}


def handler(page):
    class Game(http.server.SimpleHTTPRequestHandler):
        extensions_map = {**http.server.SimpleHTTPRequestHandler.extensions_map, **TYPES}

        def __init__(self, *a, **k):
            super().__init__(*a, directory=os.path.join(HERE, "assets"), **k)

        def translate_path(self, path):
            # the page lives in web/, everything it loads lives in assets/
            if urllib.parse.urlsplit(path).path in ("/", "/index.html"):
                return os.path.join(HERE, "web", page)
            return super().translate_path(path)

        def end_headers(self):
            self.send_header("Cache-Control", "no-cache")
            self.send_header("X-The-Path", page)
            super().end_headers()

        def copyfile(self, source, outputfile):
            try:
                super().copyfile(source, outputfile)
            except ConnectionError:
                pass  # the window was closed or refreshed halfway through a file

        def log_message(self, *a):
            pass

        def log_error(self, fmt, *a):
            print("[game]", self.path, fmt % a)
    return Game


class Server(http.server.ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"  # on Windows this would let two copies share a port
    daemon_threads = True


def browser():
    """Chrome or Edge can open a page as a plain window, without tabs."""
    for name in ("google-chrome", "chromium", "chromium-browser", "microsoft-edge", "chrome", "msedge"):
        if shutil.which(name):
            return shutil.which(name)
    roots = [os.environ.get(k, "") for k in ("PROGRAMFILES", "PROGRAMFILES(X86)", "LOCALAPPDATA")]
    spots = [os.path.join(r, *p) for r in roots if r for p in
             (("Google", "Chrome", "Application", "chrome.exe"), ("Microsoft", "Edge", "Application", "msedge.exe"))]
    spots += ["/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"]
    return next((s for s in spots if os.path.exists(s)), None)


def show(url):
    exe = browser()
    if exe:
        try:
            subprocess.Popen([exe, "--app=" + url, "--window-size=430,860"],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return
        except OSError:
            pass
    webbrowser.open(url)


def already_running(url, page):
    try:
        with urllib.request.urlopen(url, timeout=2) as r:
            return r.headers.get("X-The-Path") == page
    except OSError:
        return False


def main():
    which = sys.argv[1].lower() if len(sys.argv) > 1 else "dev"
    if which not in GAMES:
        sys.exit("Use: python path_dev.py [dev|demo]")
    page, port = GAMES[which]
    url = f"http://localhost:{port}/"
    try:
        server = Server(("127.0.0.1", port), handler(page))
    except OSError:
        if already_running(url, page):
            return show(url)
        sys.exit(f"Something else is using port {port}. Close it and try again.")
    print(f"The Path: Origins ({which}) is at {url}\nClose this window or press Ctrl+C to stop.")
    show(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
