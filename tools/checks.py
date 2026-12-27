# SPDX-License-Identifier: AGPL-3.0-or-later
"""The register of what every published exercise has passed: docs/checks.json, and the readable list docs/checks.md.

    python tools/checks.py                                   write docs/checks.md again
    python tools/checks.py record RESULTS.json               add results, see below
    python tools/checks.py stamp id ...                      the published files are the ones that were checked
    python tools/checks.py open                              what is missing, exercise by exercise

RESULTS.json: {"id": {"technique": {"date": "2026-12-26", "result": "ok", "how": "what was looked at", "note": "..."}}}
Results: ok, minor (known and accepted, said in the note), fixed (a fault was found, corrected, and seen again by
someone new). A check that ended with an open fault is not written here: correct it first.

The files of an exercise are remembered by a short sum of their content. Files that change after the check make the
record invalid, and `tools/check.py` fails until the checks are done again and the exercise is stamped.
"""

import hashlib
import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
JSON, LIST, INDEX = REPO / "docs" / "checks.json", REPO / "docs" / "checks.md", REPO / "animations" / "index.json"
CHECKS = ("measured", "technique", "biomechanics", "picture", "second look", "text", "translation")
RESULTS = {"ok": "✓", "minor": "✓ ¹", "fixed": "✓ ²"}


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}


def save(register: dict) -> None:
    order = list(load(INDEX))
    register = {k: register[k] for k in sorted(register, key=lambda k: (order.index(k) if k in order else len(order), k))}
    JSON.write_text(json.dumps(register, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    LIST.write_text(readable(register), encoding="utf-8", newline="\n")


def files_sum(name: str) -> str:
    """Short sum of the animations of one exercise, in all styles."""
    total = hashlib.sha256()
    for folder in ("animations", "animations/3d", "animations/3d-woman"):
        for view in ("front", "back"):
            path = REPO / folder / f"{name}-{view}.webp"
            if path.is_file():
                total.update(f"{folder}/{view}".encode() + hashlib.sha256(path.read_bytes()).digest())
    return total.hexdigest()[:12]


def missing(register: dict) -> list[str]:
    found = []
    for name in load(INDEX):
        entry = register.get(name, {})
        if left := [c for c in CHECKS if entry.get("checks", {}).get(c, {}).get("result") not in RESULTS]:
            found.append(f"{name}: not checked: {', '.join(left)}")
        if entry.get("files") != files_sum(name):
            found.append(f"{name}: the files are not the ones that were checked")
    return found


def readable(register: dict) -> str:
    index, lines, notes = load(INDEX), [], []
    for name, entry in register.items():
        if name not in index:
            continue
        done = entry["checks"]
        cells = [RESULTS.get(done.get(c, {}).get("result"), "") for c in CHECKS]
        last = max((v["date"] for v in done.values()), default="")
        lines.append(f"| {name} | {' | '.join(cells)} | {last} |")
        said = [f"{c}: {done[c]['note']}" for c in CHECKS if done.get(c, {}).get("note")]
        if said:
            notes.append(f"- **{name}** " + " ".join(s.rstrip(".") + "." for s in said))
    head = " | ".join(c.capitalize() for c in CHECKS)
    return (
        "# What every exercise has passed\n\n"
        "Written by `tools/checks.py` from [checks.json](checks.json), which also says how each check was done; do not edit it by\n"
        "hand. What each check asks is in [reviewers.md](reviewers.md). An empty cell is a check still to do.\n\n"
        "✓ passed. ¹ passed with a small known thing, listed below. ² a fault was found, corrected and looked at again by\n"
        "someone new.\n\n"
        f"| Exercise | {head} | Last |\n| --- |{' --- |' * (len(CHECKS) + 1)}\n" + "\n".join(lines) + "\n\n## Notes\n\n" + "\n".join(notes) + "\n"
    )


def main(what: str = "write", *names: str) -> int:
    register = load(JSON)
    if what == "open":
        print("\n".join(missing(register)) or "every exercise has passed every check")
        return 0
    if what == "record":
        for name, checks in load(Path(names[0])).items():
            for check, result in checks.items():
                if check not in CHECKS or result.get("result") not in RESULTS or not result.get("date") or not result.get("how"):
                    sys.exit(f"{name}, {check}: needs a known check, date, result and how")
                register.setdefault(name, {"files": "", "checks": {}})["checks"][check] = result
    elif what == "stamp":
        for name in names:
            register[name]["files"] = files_sum(name)
    elif what != "write":
        sys.exit(__doc__)
    save(register)
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
