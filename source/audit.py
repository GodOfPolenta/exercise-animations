# SPDX-License-Identifier: AGPL-3.0-or-later
"""The measurements of one or more exercises in one table: what a reviewer cannot see in a picture. Run it from source/.

    python audit.py squat rdl                     the man; MODEL=woman for her
    python audit.py --all                         every exercise of animations/index.json
    python audit.py --all --only 1/4              one share of the list, to run four side by side
    python audit.py --json OUT.json squat         also as data

For each exercise, over eleven moments of the movement:
    tempo      seconds of each phase, 0>1 and 1>0
    joints     elbow and knee at both ends, 0 is straight (drawn body, right/left)
    load       distance in mm from the bar, dumbbells or kettlebell to the nearest skin at the start and the end
    through    gear that goes into the body: mm, part, moment. Hands are left out, pads count from 25 mm
    arms       elbow and forearm that go into the trunk, the head or a leg: mm, part, moment, from 15 mm (some mm are soft tissue)
    floor      lowest skin in mm (0 is the floor) and how far a foot slides while it stands
    balance    how far the common centre of gravity (body and 20 kg of load) is from the ankles, forward and sideways,
               only for exercises that stand free on both feet or on one
    warnings   of the scene, such as a hand that does not reach

It finds doubts, it does not approve anything: that is for the reviewers.
"""

import argparse
import json
import sys
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("names", nargs="*")
parser.add_argument("--all", action="store_true")
parser.add_argument("--only", default="1/1")
parser.add_argument("--json")
args = parser.parse_args()
sys.argv = ["audit"]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import clock  # noqa: E402
import moves  # noqa: E402
import numpy as np  # noqa: E402
from ren import Body, scene_at, unit  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402

MOMENTS = np.linspace(0, 1, 11)
SKIN = 13380  # the first vertices of the mesh are the body, the rest are invisible helpers
HAND = ("finger", "metacarpal", "wrist")
SHARE = {"trunk": 0.51, "head": 0.08, "arm": 0.05, "thigh": 0.10, "shin": 0.06}  # of the weight of the body, limbs each

body = Body()
part = np.array([body.bones[j] for j in body.W.argmax(1)])[:SKIN]
seen = np.isin(np.arange(SKIN), np.unique(body.F))
hand = np.array([any(k in p for k in HAND) for p in part])
fore = np.array(["lowerarm" in p for p in part])

quads = body.F[(body.F < SKIN).all(1)]
FACES = np.concatenate([quads[:, [0, 1, 2]], quads[:, [0, 2, 3]]]) if quads.shape[1] == 4 else quads
LIMB = ("lowerarm", "upperarm", "wrist", "finger", "metacarpal", "shoulder", "clavicle")
ARM = {s: np.array([p.endswith(s) and p.startswith(LIMB) for p in part]) for s in (".R", ".L")}
ELBOW = {s: np.array([p.endswith(s) and p.startswith(("lowerarm", "upperarm02")) for p in part]) & seen for s in (".R", ".L")}


def ids() -> dict[str, str]:
    """id of the exercise: name of the function that moves it."""
    return {f.id: k for k, f in vars(moves).items() if isinstance(getattr(f, "id", None), str)}


def bend(a, b, c):
    return float(np.degrees(np.arccos(np.clip(unit(b - a) @ unit(c - b), -1, 1))))


def depth(skin, kind, v):
    """Distance of every point of the skin from one piece of gear, negative inside."""
    if kind == 2:
        q = abs((skin - v[:3]) @ np.stack([v[3:6], v[6:9], v[9:12]], 1)) - v[12:15]
    elif kind == 1:
        q = (np.linalg.norm((skin - v[:3]) @ np.stack([v[3:6], v[6:9], v[9:12]], 1) / v[12:15], axis=1) - 1)[:, None] * v[12:15].min()
    else:
        along = v[3:6] - v[:3]
        length = np.linalg.norm(along)
        x = (skin - v[:3]) @ along / length
        off = np.linalg.norm(skin - v[:3] - x[:, None] * along / length, axis=1)
        q = np.stack([off - v[6], abs(x - length / 2) - length / 2], 1)
    return np.linalg.norm(np.clip(q, 0, None), axis=1) + np.minimum(q.max(1), 0)


def sunk(skin, side):
    """How deep the elbow and forearm of one side go into the rest of the body: metres, part."""
    rest = np.flatnonzero(seen & ~ARM[side])
    faces = FACES[~ARM[side][FACES].any(1)]
    a, b, c = skin[faces[:, 0]], skin[faces[:, 1]], skin[faces[:, 2]]
    normal = np.zeros_like(skin)
    for k in range(3):
        np.add.at(normal, faces[:, k], np.cross(b - a, c - a))
    points = skin[ELBOW[side]]
    gap, near = cKDTree(skin[rest]).query(points)
    inside = np.einsum("ij,ij->i", points - skin[rest][near], normal[rest][near]) < 0
    worst = (0.0, "")
    for i in np.flatnonzero(inside)[np.argsort(-gap[inside])][:12]:  # sure only when the skin wraps the point all around
        u, v, w = a - points[i], b - points[i], c - points[i]
        lu, lv, lw = (np.linalg.norm(q, axis=1) for q in (u, v, w))
        solid = 2 * np.arctan2((u * np.cross(v, w)).sum(1), lu * lv * lw + (u * v).sum(1) * lw + (v * w).sum(1) * lu + (w * u).sum(1) * lv)
        if abs(solid.sum()) / (4 * np.pi) > 0.5:
            return float(gap[i]), str(part[rest][near[i]])
    return worst


def measure(name: str) -> dict:
    out = {"load": {}, "through": {}, "warnings": [], "joints": {}, "arms": {}, "balance": [], "floor": []}
    feet, rests = [], False
    for t in MOMENTS:
        scene = scene_at(name, t)
        skin = body.pose(scene)[:SKIN]
        out["warnings"] += [w for w in scene.warn if w not in out["warnings"]]
        fr, load, middle = scene.fr, [], []
        for p in scene.p:
            group, kind, v = int(p[0]), int(p[1]), p[3:]
            if group <= 25 or kind not in (0, 1, 2, 3) or group >= 150:
                continue
            carried = group < 40 or 90 <= group < 150
            keep = seen & ~hand & ~(fore if carried else np.zeros(SKIN, bool))
            d = depth(skin[keep], kind, v)
            i = int(d.argmin())
            where = str(part[keep][i])
            if carried:
                load.append((float(d[i]) * 1000, where))
                middle.append(v[:3] if kind in (1, 2) else (v[:3] + v[3:6]) / 2)
            elif d[i] < 0.005 and not where.startswith(("foot", "toe")):
                rests = True
            pad = not carried and kind == 2 and v[12:15].min() > 0.02
            if d[i] * 1000 < (-25 if pad else -8):
                worst = out["through"].get(group)
                if worst is None or d[i] * 1000 < worst[0]:
                    out["through"][group] = [round(float(d[i]) * 1000), where, round(float(t), 1)]
        for side in ARM:
            deep, where = sunk(skin, side)
            if deep > 0.015 and deep * 1000 > out["arms"].get(side[1], [0])[0]:
                out["arms"][side[1]] = [round(deep * 1000), where, round(float(t), 1)]
        if t in (0, 1) and load:
            mm, where = min(load)
            out["load"][str(int(t))] = [round(mm), where]
        if t in (0, 1):
            elbow = [round(bend(*body.sh1[i][:2], fr[f"arm{i}"][2])) for i in (1, 0)]
            out["joints"][str(int(t))] = {"elbow": elbow, "knee": [round(bend(*fr[f"leg{i}"][:3])) for i in (1, 0)]}
        out["floor"].append(round(float(skin[seen][:, 2].min()) * 1000))
        feet.append([fr[f"leg{i}"][2] for i in (1, 0)])
        origin, axes = fr["torso"]
        up = axes[:, 2]
        mass = SHARE["trunk"] * (origin + up * 0.28) + SHARE["head"] * fr["head"][0]
        for i in (0, 1):
            arm, leg = fr[f"arm{i}"], fr[f"leg{i}"]
            mass = mass + SHARE["arm"] * arm[1] + SHARE["thigh"] * (leg[0] * 0.57 + leg[1] * 0.43) + SHARE["shin"] * (leg[1] * 0.4 + leg[2] * 0.6)
        total = SHARE["trunk"] + SHARE["head"] + 2 * (SHARE["arm"] + SHARE["thigh"] + SHARE["shin"])
        if middle:
            mass, total = mass + 0.27 * np.mean(middle, 0), total + 0.27
        out["balance"].append(mass / total)
    feet = np.array(feet)
    down = feet[:, :, 2] < 0.105
    slide = [np.linalg.norm(np.diff(feet[:, i, :2], axis=0), axis=1)[down[1:, i] & down[:-1, i]] for i in (0, 1)]
    out["slide"] = round(max([float(s.max()) if len(s) else 0 for s in slide]) * 1000)
    out["floor"] = [min(out["floor"]), max(out["floor"])]
    if down.all(0).any() and not rests and skin[seen & hand][:, 2].min() > 0.08:
        base = np.array([feet[k][down[k]].mean(0) for k in range(len(feet))])
        away = np.array(out["balance"]) - base
        out["balance"] = {"forward": [round(float(x) * 1000) for x in (away[:, 1].min(), away[:, 1].max())], "side": round(float(abs(away[:, 0]).max()) * 1000)}
    else:
        out["balance"] = None
    phases, loop = clock.segs(name)
    out["tempo"] = f"loop {loop:.2f}" if phases is None else ", ".join(f"{a:g}>{b:g} {d:.2f}" for d, a, b in phases if a != b)
    return out


def line(k, r):
    j = r["joints"]
    return " | ".join(
        [
            k,
            r["tempo"],
            f"elbow {j['0']['elbow']}>{j['1']['elbow']} knee {j['0']['knee']}>{j['1']['knee']}",
            "load " + " > ".join(f"{a} {b}" for a, b in r["load"].values()) if r["load"] else "no load",
            "through " + ", ".join(f"{g}: {a} {b} t{t}" for g, (a, b, t) in r["through"].items()) if r["through"] else "clear",
            "arms " + ", ".join(f"{s} {a} {b} t{t}" for s, (a, b, t) in r["arms"].items()) if r["arms"] else "arms free",
            f"floor {r['floor'][0]}..{r['floor'][1]} slide {r['slide']}",
            f"balance {r['balance']['forward']} side {r['balance']['side']}" if r["balance"] else "supported",
            "; ".join(r["warnings"]) or "no warnings",
        ]
    )


if __name__ == "__main__":
    known = ids()
    index = json.loads((Path(__file__).resolve().parent.parent / "animations" / "index.json").read_text(encoding="utf-8"))
    names = [known[i] for i in index] if args.all else [known.get(n, n) for n in args.names]
    k, n = map(int, args.only.split("/"))
    found = {}
    for name in names[k - 1 :: n]:
        found[getattr(moves, name).id] = r = measure(name)
        print(line(f"{getattr(moves, name).id} ({name})", r), flush=True)
    if args.json:
        Path(args.json).write_text(json.dumps(found, indent=1), encoding="utf-8")
