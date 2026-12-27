# Instructions for agents (and humans)

This repository makes looping exercise animations by computing them. Whoever adds or changes one has to
reach the look and the quality of those already here. Everything needed is in these places:

| File | What |
| --- | --- |
| [docs/quality.md](docs/quality.md) | The fixed style, the measurable limits, the reviews an animation must pass, the mistakes already made. **Read it before touching a movement** |
| [docs/reviewers.md](docs/reviewers.md) | Who reviews what, question by question, for the movement, the pictures, the texts and the translations |
| [docs/checks.md](docs/checks.md) | Which checks every exercise has passed. Without a record there a check counts as not done |
| [source/README.md](source/README.md) | Setup, render, the scripts in the order they run |
| [README.md](README.md) | What the files are and how an app uses them |

## Rules

1. **Correct before beautiful.** People copy these figures, beginners too. An animation is published only
   after the checks and the independent reviews in `docs/quality.md` and `docs/reviewers.md`, with every finding fixed or answered. **All** the
   checks, every time, also after a last small correction; nobody has to ask for them again.
2. **Preview first.** Show the maintainer a trial video of a new set, both views, before the full render, and
   wait for the answer. Nothing already published is replaced without it either.
3. **Everything is ours or free.** Movements, gear and drawings are made here; the body comes from MakeHuman
   (CC0). Never copy, trace or feed to a model any licensed animation, picture or app content. A photo or a
   product page may tell you the proportions of a machine, nothing more, and never enters the repository.
4. **Nothing personal, no brands.** No names, places, photos of real people or homes, no makes or models of
   equipment, in files, commits, issues or pull requests.
5. **An id never changes its meaning.** Improve the files of an id at any time; a different exercise gets a new id.
6. Source files start with `SPDX-License-Identifier: AGPL-3.0-or-later`. English everywhere, except `name_it`,
   `names` and `README.it.md`.

## A new exercise, from start to end

1. Write down the technique from a real source (a textbook, a position stand, a trusted exercise library):
   start, end, range, grip, stance, what stays still, prime movers and helpers, which phase is the lift.
2. Write the function in `source/` (machines in `machines.py`, free weights and cables in `common.py`, and so
   on), with its muscles, two cameras and times.
3. `joints.py`, `warp.py`, `smooth.py`, `fit.py`, in this order, until the limits in `docs/quality.md` hold.
4. `review.py sheet`, `close`, `angles` and `pads`: look at it yourself, close up, and fix.
5. All the checks of `docs/reviewers.md`: measured (`audit.py`), technique, biomechanics, picture, texts, translations;
   corrections; then the second look at the **final** version by someone new.
6. Trial video, the maintainer's yes.
7. `make.py <id> --again`, then `index.json`, the counts in both READMEs, `python tools/checks.py record` and `stamp`, `python tools/check.py`, pull request.
   Look at a few finished files before opening it: the render can differ from the trial.
