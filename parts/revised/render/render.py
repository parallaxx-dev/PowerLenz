"""Renders the product views. Run enclosure.py first (it writes the STL files).

    ~/.local/share/poster-venv/bin/python render.py [view ...]      # needs network once for three.js
Poster views have transparent backgrounds and go to documentation/posters/assets/renders/; the rest go to ../renders/.
"""
import base64, functools, http.server, subprocess, sys, threading
from pathlib import Path
from playwright.sync_api import sync_playwright

REV = Path(__file__).resolve().parent.parent
POSTER = REV.parent.parent / "documentation/posters/assets/renders"
VIEWS = ["poster-hero", "poster-exploded", "poster-board", "hero", "power-end", "sensor-end", "top", "underside", "cartridge", "board"]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def main():
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(REV)))
    threading.Thread(target=server.serve_forever, daemon=True).start()
    (REV / "renders").mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
        for view in sys.argv[1:] or VIEWS:
            page = browser.new_page()
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(f"http://127.0.0.1:{server.server_port}/render/view.html?view={view}")
            try:
                page.wait_for_function("window.result", timeout=400000)
            except Exception:
                raise SystemExit(f"{view} failed: {errors}")
            out = POSTER / {"poster-hero": "hero.png", "poster-exploded": "exploded.png", "poster-board": "board.png"}[view] if view.startswith("poster") else REV / "renders" / f"{view}.png"
            out.write_bytes(base64.b64decode(page.evaluate("window.result").split(",")[1]))
            if view.startswith("poster"):      # trim to the product, keeping a margin for the shadow
                subprocess.run(["magick", str(out), "-bordercolor", "none", "-border", "1", "-trim", "+repage", "-bordercolor", "none", "-border", "40", str(out)], check=True)
            print(view, "ok", flush=True)
            page.close()
        browser.close()
    server.shutdown()


if __name__ == "__main__":
    main()
