"""Renders the mock enclosure and board with headless Chromium (three.js).

Run:  ~/.local/share/poster-venv/bin/python render.py [view ...]
"""
import base64
import functools
import http.server
import sys
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
SIZES = {"hero": (3600, 2300), "exploded": (2600, 2900), "clamp": (4200, 3600)}     # assets/renders/board.png comes from kicad-cli


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


def main():
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(ROOT)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    out = ROOT / "assets/renders"
    out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        for view in sys.argv[1:] or SIZES:
            w, h = SIZES[view]
            page = browser.new_page(viewport={"width": 800, "height": 600})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("console", lambda m: m.type == "error" and errors.append(m.text))
            page.goto(f"http://127.0.0.1:{server.server_port}/src/render.html?view={view}&w={w}&h={h}")
            try:
                page.wait_for_function("window.result", timeout=420000)
            except Exception:
                raise SystemExit(f"render {view} failed: {errors}")
            data = page.evaluate("window.result").split(",")[1]
            (out / f"{view}.png").write_bytes(base64.b64decode(data))
            print(view, w, h, "ok", errors[:2])
            page.close()
        browser.close()
    server.shutdown()


if __name__ == "__main__":
    main()
