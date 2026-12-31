# SPDX-License-Identifier: AGPL-3.0-or-later
"""What a reviewer looks at, before anything is rendered in full. Run it from source/.

    python review.py sheet OUT.png squat rdl            4 moments of both views, one row per exercise
    python review.py close OUT.png squat:0:90:0:hands:.9 ...    name:t:azimuth:elevation:part:size
    python review.py angles squat rdl                   joints of the drawn body, tempo and muscles
    python review.py pads machine-name ...              how far the skin is from every pad, in mm

Part: hands, hand, elbow, hip, knees, feet. Azimuth 0 is the front, 90 the side; size in metres.
Pads: negative means the body sinks into the pad. Upholstery gives a little, so 0 to -10 is good.
Several copies may run side by side: `--workers 4`.
"""

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

MOMENTS = (0.0, 0.33, 0.67, 1.0)
SKIN = 13380  # the first vertices of the mesh are the body, the rest are invisible helpers

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("what", choices=("sheet", "close", "angles", "pads"))
parser.add_argument("items", nargs="+")
parser.add_argument("--workers", type=int, default=2)
parser.add_argument("--frames", help=argparse.SUPPRESS)  # set for the workers this script starts
args = parser.parse_args()
sys.argv = ["review"]
sys.path.insert(0, str(Path(__file__).resolve().parent))


def pictures(names: list[str]) -> list[tuple[str, str]]:
    """(file, job) of every picture; a job is name:t for the sheet and the whole request for a close-up."""
    if args.what == "sheet":
        return [(f"{n}-{t}", f"{n}:{t}") for n in names for t in MOMENTS]
    return [(f"{i:02d}", job) for i, job in enumerate(names)]


def render(names: list[str], folder: str) -> None:
    from ren import Studio, scene_at

    studio = Studio(480, 12)
    studio.s.render.threads_mode, studio.s.render.threads = "FIXED", 1
    for file, job in pictures(names):
        try:
            os.close(os.open(f"{folder}/{file}.lock", os.O_CREAT | os.O_EXCL))
        except FileExistsError:
            continue
        name, t, *rest = job.split(":")
        if not rest:
            studio.frame(name, float(t), [0, 1], [f"{folder}/{file}-{v}.png" for v in (0, 1)])
            continue
        azimuth, elevation, part, size = rest
        f = scene_at(name, float(t)).fr
        at = {
            "hands": (f["arm0"][2] + f["arm1"][2]) / 2,
            "hand": f["arm1"][2],
            "lefthand": f["arm0"][2],
            "elbow": f["arm1"][1],
            "hip": f["pelvis"][0],
            "knees": (f["leg0"][1] + f["leg1"][1]) / 2,
            "feet": (f["leg0"][2] + f["leg1"][2]) / 2,
        }[part]
        camera = (float(azimuth), float(elevation), tuple(at), float(size))
        studio.frame(name, float(t), [0], [f"{folder}/{file}.png"], cams=[camera])


def paste(files: list[str], columns: int, out: str) -> None:
    from PIL import Image

    side = 330
    sheet = Image.new("RGB", (side * columns, side * -(-len(files) // columns)), (238, 240, 242))
    for i, file in enumerate(files):
        picture = Image.open(file).convert("RGBA").resize((side, side))
        sheet.paste(picture, (i % columns * side, i // columns * side), picture)
    sheet.save(out)


def angles(names: list[str]) -> None:
    import clock
    import numpy as np
    from ren import VW, Body, scene_at, unit

    def bend(a, b, c):
        return np.degrees(np.arccos(np.clip(unit(b - a) @ unit(c - b), -1, 1)))

    body = Body()
    print("elbow and knee: 0 = straight; upper arm: angle from the trunk; right/left, at t = 0, .25, .5, .75, 1")
    for name in names:
        rows = []
        for t in (0, 0.25, 0.5, 0.75, 1):
            scene = scene_at(name, t)
            body.pose(scene)  # the shoulder glides with the arm: measure the drawn joints, not the solved ones
            down = -scene.fr["torso"][1][:, 2]
            shoulder = [body.sh1[i][:2] for i in (1, 0)]
            elbow = [bend(*body.sh1[i][:2], scene.fr[f"arm{i}"][2]) for i in (1, 0)]
            arm = [np.degrees(np.arccos(np.clip(unit(e - s) @ down, -1, 1))) for s, e in shoulder]
            knee = [bend(*scene.fr[f"leg{i}"][:3]) for i in (1, 0)]
            rows.append(" ".join(f"{k} {a:.0f}/{b:.0f}" for k, (a, b) in (("elbow", elbow), ("arm", arm), ("knee", knee))))
        phases, loop = clock.segs(name)
        tempo = f"loop {loop:.2f} s" if phases is None else ", ".join(f"{a:g}>{b:g} {d:.2f} s" for d, a, b in phases if a != b)
        print(f"{name}\n  " + "\n  ".join(rows) + f"\n  tempo: {tempo}\n  muscles: {VW[name][0]}", flush=True)


def pads(names: list[str]) -> None:
    import numpy as np
    from ren import Body, cables, machines, scene_at

    found, draw = [], machines.pad

    def note(scene, centre, axes, half, group=40):
        found.append((centre, np.asarray(axes), np.asarray(half)))
        draw(scene, centre, axes, half, group)

    machines.pad = cables.pad = note
    body = Body()
    for name in names:
        for t in (0, 0.5, 1):
            found.clear()
            skin = body.pose(scene_at(name, t))[:SKIN]
            for centre, axes, half in found:
                local, thin = (skin - centre) @ axes, int(np.argmin(half))
                over = np.all([abs(local[:, k]) < half[k] for k in range(3) if k != thin], axis=0)
                gap = min((abs(local[over, thin]) - half[thin]).min() * 1000, 999) if over.any() else 999
                print(f"{name} t={t} pad at {np.round(centre, 2).tolist()}: {gap:.0f} mm", flush=True)


if args.frames:
    render(args.items, args.frames)
elif args.what == "angles":
    angles(args.items)
elif args.what == "pads":
    pads(args.items)
else:
    out, *names = args.items
    with tempfile.TemporaryDirectory() as folder:
        job = [sys.executable, __file__, args.what, *names, "--frames", folder]
        env = {**os.environ, "OMP_NUM_THREADS": "1"}
        running = [subprocess.Popen(job, env=env, stdout=subprocess.DEVNULL) for _ in range(args.workers)]
        if any([p.wait() for p in running]):
            sys.exit("a worker failed, see the messages above")
        if args.what == "sheet":
            paste([f"{folder}/{n}-{t}-{v}.png" for n in names for v in (0, 1) for t in MOMENTS], 8, out)
        else:
            paste([f"{folder}/{file}.png" for file, _ in pictures(names)], min(6, len(names)), out)
