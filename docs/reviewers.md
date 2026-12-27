# The reviewers

Every animation passes **all** of the checks below, each done by a reviewer who looks at one thing only and did not
make the animation. How many agents share the work does not matter; that no check is skipped does. A check is done
again, by the reviewers it concerns, after **every** change of a movement, also a last small one: the author looking
at it again is not a check. [checks.json](checks.json) records what each exercise has passed; without a record there
the check counts as not done.

| Check | Question | Needed for |
| --- | --- | --- |
| `measured` | Do the numbers hold? `source/audit.py`, `smooth.py`, `fit.py`, `contact.py` | every figure |
| `technique` | Would a coach show it like this to a beginner? | the movement |
| `biomechanics` | Are joints, muscles, balance, resistance and tempo right? | the movement |
| `picture` | Hands, contacts, clipping, gear, colours, camera, close up | every figure and style |
| `second look` | Is it still right after the corrections? Someone new, over the final version | the movement |
| `text` | Do the written points match the animation and the technique? | each exercise |
| `translation` | Is each language correct and natural, with the same meaning? | each language |

## What every reviewer gets

- The pictures: four moments of both views for the man, the woman and the drawn style (`review.py sheet`), close-ups
  on request (`review.py close`), and for a finished set the published files.
- The numbers: the line of `audit.py` for each exercise and figure, angles and tempo.
- The paths of `docs/quality.md`, of this file and of the source of the movement.
- **Not** the author's opinion, and not what an earlier reviewer said, except in the second look when asked.

Reviewers change no files. They report one line per exercise: `OK`, `minor` or `fix`, and for a `fix` what is seen, in
which picture or number, and the exact change in centimetres or degrees. They answer the questions one by one, for
every exercise, before they give a verdict: a general impression is how a mistake passes. A disputed point needs a
source that was opened, not remembered. They say what they could not judge.

## Technique

A strength coach. For every exercise, with the pictures and the numbers next to each other:

1. **Start:** where is the load, and does it rest or hang where it should? (A press from the shoulders starts on the
   shoulders, a squat bar lies on the upper back, a deadlift starts on the floor over the middle of the foot.)
2. **End:** where does the load stop, and does it get there? Compare the distance in `audit.py` with what the technique
   asks: *touches the chest* means 0 mm, not "near". **This is the mistake that passed the first reviews of the
   overhead press: the bar turned round 6 cm in front of the chest.**
3. **Every repetition:** the way back ends exactly where the way out began.
4. **Range:** complete at both ends, not beyond. Is the shortened end really short, the stretched end really stretched?
5. **Path** of the load, seen from the side: straight, curved, close to the body?
6. **Grip, stance, bench, seat:** width, palms, feet, angle of the backrest, height of the pulley.
7. **What stays still**, and does it?
8. **Name:** is this the exercise people know under this name, and the usual version of it?

## Biomechanics

1. **Prime movers and helpers:** right ones, none missing, none that hardly work.
2. **Joint angles** at both ends against what is known; no joint at or beyond its limit; elbows and knees 5 to 15 degrees
   short of straight.
3. **Balance:** standing free, the common centre of gravity stays over the feet the whole time (`audit.py`).
4. **Resistance:** does it pull in the direction the muscle works against, from the first moment to the last?
5. **Order and tempo:** joints move in the right order; which phase is the lift, and are both times right?
6. **Back:** neutral where it should be, bent where the exercise bends it.

## Picture

1. **Hands:** on the handle, thumb round it, palm the right way, both the same, at the start, half way and the end.
2. **Contacts:** what should touch touches, for the man **and** the woman; `through`, `load` and `arms` of `audit.py`.
3. **Clipping:** nothing passes through anything, half way too.
4. **Gear:** complete, plausible, moves as it would.
5. **Colours:** the working muscles can be seen; one-sided ones on the right side in every style.
6. **Same movement** in all three: man, woman, drawn. The drawn style has a body of its own: a contact that is right in
   3D can be a gap or a cut there.
7. **Camera:** inside the frame, the important thing visible in at least one view.

## Second look

Someone who has not seen any earlier version, over the final one, with the questions of technique and picture. Needed
after any correction, however small.

## Text and translation

For the short points and the longer instructions in the app that shows the animations. One reviewer for the technique:
start, end, range, breathing and warnings agree with the animation and with a source, nothing dangerous or invented.
One for each language: grammar, natural words of the gym, one term for one thing, same meaning in all languages, length.
The style rules of the texts are in the repository of the app (liftTracker, `docs/design.md`).

## After the review

1. Correct every `fix`, or answer it with a reason and a source. `minor` when it is cheap.
2. Run the scripts again, then the second look.
3. Show the maintainer a preview, also when only one published movement changes, and wait for the yes.
4. Write the result into `checks.json` with `python tools/checks.py`, which also writes the readable list
   [checks.md](checks.md).
