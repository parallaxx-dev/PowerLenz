"""Exports the posters to print PDFs and PNG previews, and checks the layout.

Run:  ~/.local/share/poster-venv/bin/python export.py
"""
import subprocess
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
MM = 96 / 25.4
CHECK = """() => {
  const mm = 96 / 25.4, out = [];
  for (const tile of document.querySelectorAll('.tile, .mast')) {
    const R = tile.getBoundingClientRect(), name = (tile.className.match(/t-\\w+|team|mast/) || [tile.className])[0];
    if (tile.scrollHeight > tile.clientHeight + 2) out.push(`overflow ${name}: ${((tile.scrollHeight - tile.clientHeight)/mm).toFixed(1)} mm`);
    for (const c of tile.querySelectorAll('*')) {
      if (c.closest('svg') && c.tagName !== 'svg') continue;
      const r = c.getBoundingClientRect(); if (!r.width) continue;
      if (r.right > R.right + 1 || r.bottom > R.bottom + 1) { out.push(`spills ${name}: ${c.tagName}.${c.className.baseVal ?? c.className}`); break; }
    }
  }
  let small = new Set();
  for (const e of document.querySelectorAll('.sheet *')) {
    if (e.closest('svg') || e.closest('.phone') || !e.childNodes.length) continue;
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    const pt = parseFloat(getComputedStyle(e).fontSize) * 72 / 96;
    if (own && pt < 11.4) small.add(`${e.tagName}.${e.className} ${pt.toFixed(1)}pt`);
  }
  for (const s of document.querySelectorAll('svg.fig')) {
    const R = s.getBoundingClientRect();
    for (const t of s.querySelectorAll('text')) { const r = t.getBoundingClientRect();
      if (r.left < R.left - 1 || r.right > R.right + 1 || r.bottom > R.bottom + 2 || r.top < R.top - 2) out.push(`figure text outside: ${t.textContent}`); }
  }
  return {issues: out.concat([...small].map(x => 'small text ' + x))};
}"""


def main():
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for html in sorted(ROOT.glob("html/**/powerlenz-poster-*.html")):
            out = ROOT / "output" / html.parent.relative_to(ROOT / "html")
            out.mkdir(parents=True, exist_ok=True)
            page = browser.new_page(viewport={"width": round(426 * MM), "height": round(600 * MM)})
            page.emulate_media(media="print")
            page.goto(html.as_uri(), wait_until="networkidle")
            page.evaluate("document.fonts.ready")
            report = page.evaluate(CHECK)
            print(f"== {html.parent.name} {html.stem}")
            for issue in report["issues"][:25]:
                print("   ", issue)
            page.pdf(path=str(out / f"{html.stem}_A2-bleed.pdf"), width="426mm", height="600mm", print_background=True, prefer_css_page_size=True)
            page.screenshot(path=str(out / f"{html.stem}.png"))
            page.close()
        browser.close()
    for folder in sorted({p.parent for p in (ROOT / "output").rglob("powerlenz-poster-*.png")}):
        pngs = sorted(str(p) for p in folder.glob("powerlenz-poster-*.png"))
        pdfs = sorted(str(p) for p in folder.glob("powerlenz-poster-*.pdf"))
        subprocess.run(["magick", *pngs, "-bordercolor", "#777777", "-border", "24", "+append", str(folder / "side-by-side.png")], check=True)
        subprocess.run(["pdfunite", *pdfs, str(folder / "powerlenz-all-three_A2-bleed.pdf")], check=True)


if __name__ == "__main__":
    main()
