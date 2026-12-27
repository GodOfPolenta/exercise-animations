# SPDX-License-Identifier: AGPL-3.0-or-later
"""Check that the index and the files agree, and that every animation opens and has passed its checks. Needs Pillow."""

import json
import re
import sys
from pathlib import Path

from checks import JSON, load, missing
from PIL import Image

REPO = Path(__file__).resolve().parent.parent
STYLES = {"drawn": REPO / "animations", "3d": REPO / "animations" / "3d", "3d-woman": REPO / "animations" / "3d-woman"}


def problems() -> list[str]:
    index = json.loads((REPO / "animations" / "index.json").read_text(encoding="utf-8"))
    muscles = set(json.loads((REPO / "figure" / "drawn" / "muscles.json").read_text(encoding="utf-8")))
    found = []
    for name, entry in index.items():
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
            found.append(f"{name}: the id must be lower case words joined by hyphens")
        if entry.get("main") not in ("front", "back"):
            found.append(f"{name}: main must be front or back")
        if not entry.get("name_en") or not entry.get("name_it"):
            found.append(f"{name}: a name is missing")
        if any(n != n.lower() for n in entry["names"]):
            found.append(f"{name}: names must be lower case")
        if unknown := set(entry["prime"] + entry["helper"]) - muscles:
            found.append(f"{name}: unknown muscles {sorted(unknown)}")
        if not (REPO / "icons" / f"{name}.webp").is_file():
            found.append(f"{name}: no icon")
        if not any(all((d / f"{name}-{v}.webp").is_file() for v in ("front", "back")) for d in STYLES.values()):
            found.append(f"{name}: no style has both views")
    for folder in STYLES.values():
        for path in sorted(folder.glob("*.webp")):
            if path.stem.rsplit("-", 1)[0] not in index:
                found.append(f"{path.name}: not in the index")
            with Image.open(path) as im:
                if im.size != (560, 560) or getattr(im, "n_frames", 1) < 2 or im.mode != "RGBA":
                    found.append(f"{path.name}: expected an animated, transparent, 560 px WebP")
    return found + missing(load(JSON))


if __name__ == "__main__":
    bad = problems()
    print("\n".join(bad) or "all good")
    sys.exit(bool(bad))
