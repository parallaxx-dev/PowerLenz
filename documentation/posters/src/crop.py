"""Crops a transparent render to the solid object, keeping a margin for its soft shadow."""
"""Crops a transparent render to the solid object, keeping a margin for its soft shadow."""
import sys
import subprocess

path = sys.argv[1]
box = subprocess.check_output(["magick", path, "-alpha", "extract", "-threshold", "45%", "-format", "%@", "info:"], text=True)
size, x, y = box.split("+")
w, h = map(int, size.split("x"))
m = round(w * 0.03)
subprocess.run(["magick", path, "-crop", f"{w + 2 * m}x{h + 2 * m}+{max(int(x) - m, 0)}+{max(int(y) - m, 0)}", "+repage", path], check=True)
print(path, w + 2 * m, "x", h + 2 * m)
