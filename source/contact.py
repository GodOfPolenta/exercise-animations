# SPDX-License-Identifier: AGPL-3.0-or-later
"""How far the skin is from every piece of gear, for one figure, and pads that fit another figure.

    MODEL=man   python contact.py measure ../build/contact/man names...
    MODEL=woman python contact.py measure ../build/contact/woman names...
    python contact.py compare ../build/contact names...     contacts of the man that she misses or goes through
    python contact.py pads ../build/contact names...        writes pads-woman.json: each pad thicker or thinner so she touches it as he does

Measured without the hands, at the start, half way and at the end. Negative: the body goes in.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
BY_HAND = {"kneeraise": {"17": [1, 1.0, 14.0]}, "rower": {"5": [2, 1.0, -14.0]}, "seatcalf": {"19": [2, 1.0, -16.0]}}  # thin plates, not taken for pads
what, folder, *names = sys.argv[1:]


def measure():
    sys.argv = ["x"]
    import numpy as np
    import ren
    from ren import Body, scene_at

    if os.environ.get("NOPADS"):
        ren.PADS.clear()
    os.makedirs(folder, exist_ok=True)
    body = Body()
    part = np.array([body.bones[j] for j in body.W.argmax(1)])[:13380]  # the rest of the mesh is invisible
    hand = np.array([any(k in p for k in ("finger", "metacarpal", "wrist")) for p in part])
    keep = np.isin(np.arange(13380), np.unique(body.F)) & ~hand
    part = part[keep]
    for name in names:
        moments = []
        for t in (0, 0.5, 1.0):
            scene = scene_at(name, t)
            skin, index, rows = body.pose(scene)[:13380][keep], -1, []
            discs = {int(d[0]) for d in scene.discs}
            for p in scene.p:
                group, kind, v = int(p[0]), int(p[1]), p[3:]
                if group <= 25 or group >= 150:
                    continue
                index += 1
                if kind == 2:
                    axes = np.stack([v[3:6], v[6:9], v[9:12]], 1)
                    local = (skin - v[:3]) @ axes
                    q, thin = abs(local) - v[12:15], int(np.argmin(v[12:15]))
                    is_pad = bool((v[12:15].min() > 0.03 and v[15] > 0.011) or group == 40)
                elif kind in (0, 3):
                    along = v[3:6] - v[:3]
                    length = np.linalg.norm(along)
                    x = (skin - v[:3]) @ along / length
                    off = np.linalg.norm(skin - v[:3] - x[:, None] * along / length, axis=1)
                    q, thin = np.stack([off - v[6], abs(x - length / 2) - length / 2], 1), 0
                    is_pad = bool(v[6] > 0.03 and length > 0.2 and group not in discs)
                else:
                    continue
                d = np.linalg.norm(np.clip(q, 0, None), axis=1) + np.minimum(q.max(1), 0)
                i = int(d.argmin())
                side = float(np.sign(local[i, thin])) if kind == 2 else 1.0
                face = is_pad and int(q[i].argmax()) == thin
                rows.append([index, kind, round(float(d[i]) * 1000, 1), str(part[i]), face, thin, side])
            i = int(skin[:, 2].argmin())
            rows.append([-1, 9, round(float(skin[i, 2]) * 1000, 1), str(part[i]), False, 0, 1.0])
            moments.append(rows)
        json.dump(moments, open(f"{folder}/{name}.json", "w"))


def both(name):
    man, woman = (json.load(open(f"{folder}/{m}/{name}.json")) for m in ("man", "woman"))
    return [[(a, b) for a, b in zip(m, w)] for m, w in zip(man, woman)]


def compare():
    for name in names:
        found = {}
        for t, rows in zip((0, 0.5, 1), both(name)):
            for a, b in rows:
                m, w = a[2], b[2]
                if (m < 8 and w - max(m, -6) > 9) or (w < -6 and w < m - 5):
                    kind = {0: "bar", 2: "box", 3: "bar", 9: "floor"}[a[1]]
                    found.setdefault(f"{kind} {a[0]}", []).append(f"{t}: {m:.0f} > {w:.0f} {b[3]}")
        if found:
            print(name, "|", " | ".join(f"{k} " + ", ".join(v) for k, v in found.items()))


def pads():
    path = HERE + "pads-woman.json"
    out = json.load(open(path)) if os.path.exists(path) else {}
    for name in names:
        out[name] = {}
        moments = both(name)
        for k in range(len(moments[0])):
            a, b = [m[k][0] for m in moments], [m[k][1] for m in moments]
            if not any(q[4] for q in a + b):
                continue
            m, w = min(q[2] for q in a), min(b, key=lambda q: q[2])
            if m < -20 and w[2] > m:  # a bar pad against the belly at the start: not where it rests
                continue
            target = min(max(m, -8), 3) if m < 8 else -4
            if m >= 8 and w[2] > -6 or abs(w[2] - target) < 4 or abs(w[2] - m) < 7 or not w[4]:
                continue
            out[name][str(w[0])] = [w[5], w[6], round(min(max(w[2] - target, -26), 26), 1)]
    for name, more in BY_HAND.items():
        if name in names:
            out[name].update(more)
    json.dump({k: v for k, v in out.items() if v}, open(path, "w"))
    print({k: v for k, v in out.items() if v})


{"measure": measure, "compare": compare, "pads": pads}[what]()
