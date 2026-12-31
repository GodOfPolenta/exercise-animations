# Exercise animations

*[Italiano](README.it.md)*

Looping animations of 226 gym exercises, front and back, with the working muscles in
colour. Two styles share the same movements: a figure rendered in 3D, man or woman, and a drawing in
the manner of an anatomy book. The scripts that make them are here too, so you can change
an exercise or draw your own equipment.

The set shows the equipment of one home gym (rack, adjustable bench, barbell, dumbbells,
lat machine with low pulley, jammer arms, landmine, dip station, rings, rower, treadmill) and
the machines of a commercial gym: leg press, chest and shoulder press, rows, leg extension and
curls, abductor and adductor, pec deck, hack squat, calf machines, treadmill, bike, elliptical and
stair climber. Elastic bands and exercises without any equipment are there too. It was made for
[liftTracker](https://github.com/PolentaLabs/liftTracker), a self-hosted workout logger,
and works in any other project. If you need another exercise or another machine,
[ask for it here](https://github.com/PolentaLabs/exercise-animations/issues/new/choose).

| 3D | Drawn |
| --- | --- |
| ![Back squat, 3D](animations/3d/back-squat-front.webp) | ![Back squat, drawn](animations/back-squat-front.webp) |

## What is in here

| Path | What |
| --- | --- |
| `animations/<id>-front.webp`, `<id>-back.webp` | Drawn style: animated WebP, 560 px, transparent, meant for a light background |
| `animations/3d/` | The same files in the 3D style |
| `animations/3d-woman/` | The same again, shown by a woman |
| `animations/index.json` | Every exercise: names, side to show first, equipment, muscles |
| `icons/<id>.webp` | One still per exercise, 384 px; `icons-woman/` with the woman |
| `figure/` | The standing 3D figure for a muscle map, front and back. In `*-map.png` the grey value of each pixel is the number of the muscle in `numbers.json` (0 = none) |
| `figure/woman/` | The same with the woman |
| `figure/drawn/` | The same in the drawn style, as SVG with one path per muscle |
| `docs/quality.md` | The style, the limits and the reviews every animation has to pass |
| `docs/reviewers.md`, `docs/checks.md` | What each reviewer asks, and what every exercise has passed |
| `source/` | The scripts that make all of it ([how to use them](source/README.md)) |

An entry of `index.json`:

```json
"hip-thrust": {
  "name_en": "Hip thrust",
  "name_it": "Hip thrust",
  "main": "front",
  "equipment": ["barbell", "bench"],
  "prime": ["gluteus-maximus"],
  "helper": ["biceps-femoris"],
  "free_exercise_db": ["Barbell_Hip_Thrust"],
  "names": []
}
```

- `main`: the side that shows the exercise best.
- `prime` and `helper`: muscles in full and in lighter colour, named as in `figure/drawn/muscles.json`.
- `free_exercise_db`: ids of the matching exercises in
  [free-exercise-db](https://github.com/yuhonas/free-exercise-db), for apps that use that catalog.
- `gear`: `"gym"` on an entry that shows on a gym machine an exercise that is also here on home
  equipment, with the same `free_exercise_db` id. Pick one of the two. The flat walk on the
  treadmill carries it too: the walk at home is uphill. `"home"` marks home equipment whose machine is not here yet: do
  not show it to someone who uses the machine.
- `names`: other names, in lower case, to match exercises people typed in themselves.

## Use it in your app

Copy the files you need, or download the repository at a fixed commit:

```
https://codeload.github.com/PolentaLabs/exercise-animations/tar.gz/<commit>
```

Name an exact commit rather than `main`, so that your app changes only when you decide.
An id never changes its meaning; files may be improved at any time.

## Change or add an exercise

1. Change the movement in `source/` and render it: `python source/make.py <id> --again`.
   You can also make the two WebP files with any other tool.
2. For a new exercise, add its entry to `animations/index.json` and its icon to `icons/`.
3. Run `python tools/check.py` and open a pull request.

Only add artwork you made yourself or that its licence lets you share, and no logos.

## Licence

[GNU AGPL v3.0 or later](LICENSE), for the scripts and for the pictures. You may use, change
and share them, also in a paid product, as long as what you pass on stays under the same
licence with its source.

The body starts from the [MakeHuman](https://github.com/makehumancommunity/mpfb2) base mesh
and its targets, which are [CC0](source/makehuman/LICENSE.md). Muscles, movements,
equipment and pictures are this project's own, made with an AI assistant. The joint angles
were compared with published studies where we found some; this is not training or medical advice.
