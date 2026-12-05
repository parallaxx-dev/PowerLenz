"""Writes the poster blueprint views (top and sensor end of the enclosure) to documentation/posters/cad/views.json.

    ~/.local/share/cad-venv/bin/python drawing.py
"""
import json
import sys
from pathlib import Path

REV = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REV))
import enclosure as E  # noqa: E402
from build123d import Compound, Pos  # noqa: E402

parts = [E.sleeve_blank(), E.cap_blank()]
whole = Compound(children=parts)
b = whole.bounding_box()
whole = Pos(-(b.min.X + b.max.X) / 2, -(b.min.Y + b.max.Y) / 2, -(b.min.Z + b.max.Z) / 2) * whole


def view(origin, up):
    visible, _ = whole.project_to_viewport(origin, up, (0, 0, 0))
    out = []
    for e in visible:
        n = max(2, int(e.length / 0.8) + 1)
        out.append([[round(p.X, 3), round(p.Y, 3)] for p in (e.position_at(i / (n - 1)) for i in range(n))])
    return {"visible": out}


data = {"views": {"top": view((0, 0, 3000), (0, -1, 0)), "end": view((3000, 0, 0), (0, 1, 0))},
        "dims": {"W": b.size.X, "H": b.size.Y, "D": b.size.Z}}
data["views"]["end"] = view((3000, 0, 0), (0, 1, 0))
(REV.parent.parent / "documentation/posters/cad/views.json").write_text(json.dumps(data))
print({k: round(v, 1) for k, v in data["dims"].items()})
