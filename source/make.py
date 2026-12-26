# SPDX-License-Identifier: AGPL-3.0-or-later
"""Render exercises and put the finished files where they belong in this repository.

    python source/make.py back-squat                 both styles, front and back, and the icon
    python source/make.py back-squat --style 3d      one style only (3d, drawn or icon)
    python source/make.py back-squat --model woman   the female figure, in animations/3d-woman and icons-woman
    python source/make.py --all --gpu --workers 4    everything, on a graphics card

Frames go to `build/`, which git ignores. A run that was interrupted continues where it
stopped; `--again` starts from nothing, which you need after changing a movement.
"""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
BUILD = REPO / "build"


def run(*jobs: list) -> None:
    """Run scripts of this folder side by side and stop if one fails."""
    running = [subprocess.Popen([sys.executable, *map(str, job)], cwd=HERE) for job in jobs]
    if any([p.wait() for p in running]):
        sys.exit("a step failed, see the messages above")


def prepare(drawn: bool) -> None:
    """Things made once from the sources: the sculpted body and, if needed, the ray tracer of the drawn style."""
    if not (HERE / ("rest-woman.npz" if os.environ.get("MODEL") == "woman" else "rest.npz")).exists():
        run(["rest.py"])
    tracer = HERE / ("march.exe" if os.name == "nt" else "march")
    if drawn and not tracer.exists():
        subprocess.run(["g++", "-O3", "-pthread", "march.cpp", "-o", tracer.name], cwd=HERE, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("exercises", nargs="*", help="ids, as in animations/index.json")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--style", choices=("3d", "drawn", "icon"), action="append")
    parser.add_argument("--model", choices=("man", "woman"), default="man", help="the woman exists in the 3D style only")
    parser.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    parser.add_argument("--gpu", action="store_true", help="render the 3D style on an NVIDIA card (OptiX)")
    parser.add_argument("--again", action="store_true", help="throw away the frames of these exercises first")
    args = parser.parse_args()
    if args.gpu:
        os.environ["GPU"] = "1"
    woman = args.model == "woman"
    if woman:
        os.environ["MODEL"] = "woman"  # read by sculpt.py
        if "drawn" in (args.style or ()):
            sys.exit("the drawn style has only the man")
        args.style = args.style or ["3d", "icon"]
    suffix = "-woman" if woman else ""
    os.environ.update(PYTHONUTF8="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
    prepare(drawn=not args.style or "drawn" in args.style)

    sys.path.insert(0, str(HERE))
    from ren import VW, moves  # needs the files made by prepare()

    short = {getattr(moves, n).id: n for n in VW if hasattr(getattr(moves, n, None), "id")}
    wanted = list(short) if args.all else args.exercises
    unknown = [e for e in wanted if e not in short]
    if not wanted or unknown:
        sys.exit(f"unknown exercises: {unknown}" if unknown else "name at least one exercise, or use --all")
    names = [short[e] for e in wanted]

    for style in args.style or ("3d", "drawn", "icon"):
        frames, sheets = BUILD / (style + suffix) / "frames", BUILD / (style + suffix) / "sheets"
        frames.mkdir(parents=True, exist_ok=True)
        for exercise, name in zip(wanted, names):
            for lock in frames.glob(f"{name}-*.lock"):  # left by a run that was interrupted
                part = lock.stem.removeprefix(f"{name}-")
                pictures = [f"{name}-{part}.png"] if style == "drawn" else [f"{name}-{v}-{part}.png" for v in (0, 1)]
                if not all((frames / p).exists() for p in pictures):
                    lock.unlink()
            if args.again:
                for old in [*frames.glob(f"{name}-*"), *frames.glob(f"{name}.png")]:
                    old.unlink()
            shutil.rmtree(sheets / exercise, ignore_errors=True)
        if style == "icon":
            from PIL import Image

            (REPO / f"icons{suffix}").mkdir(exist_ok=True)
            run(["icons.py", frames, *names])
            for exercise, name in zip(wanted, names):
                Image.open(frames / f"{name}.png").save(REPO / f"icons{suffix}" / f"{exercise}.webp", quality=86, method=6)
            continue
        run(*[["full.py" if style == "3d" else "dfull.py", frames, *names]] * args.workers)
        run(["pack.py", frames, sheets, *names])
        run(["awebp.py", sheets, REPO / "animations" / (f"3d{suffix}" if style == "3d" else ""), *wanted])
    print("done:", ", ".join(wanted), "- now run: python tools/check.py")


if __name__ == "__main__":
    main()
