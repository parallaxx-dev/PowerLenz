"""Downloads the poster fonts (open licence, Google Fonts) into assets/fonts.css, embedded as data URIs."""
import base64
import re
import urllib.request
from pathlib import Path

A = Path(__file__).resolve().parent.parent / "assets"
CSS = ["Bricolage+Grotesque:opsz,wght@12..96,400..800",
       "IBM+Plex+Sans:ital,wght@0,400..700;1,400", "Roboto:wght@400..700"]
BROWSER = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"


def get(url, agent=BROWSER):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": agent}), timeout=90).read()


out = []
for spec in CSS:
    css = get(f"https://fonts.googleapis.com/css2?family={spec}&display=block").decode()
    for name, block in re.findall(r"/\* ([\w-]+) \*/\s*(@font-face \{.*?\})", css, re.S):
        if name in ("latin", "latin-ext", "greek"):
            url = re.search(r"url\((https://fonts\.gstatic\.com/[^)]+\.woff2)\)", block).group(1)
            data = get(url)
            assert data[:4] == b"wOF2"
            out.append(block.replace(url, "data:font/woff2;base64," + base64.b64encode(data).decode()))
(A / "fonts.css").write_text("\n".join(out))
