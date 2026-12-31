# Style and quality

What makes these animations look like one set, and what each has to pass before it is published.

## The fixed style

These are decisions, not suggestions. A reviewer does not question them, a new exercise does not change them.

| Subject | Choice |
| --- | --- |
| Figure (3D) | A muscular man, like a statue that moves: grey-white skin, fibres and edges of every muscle visible, pale tendons |
| Clothing | None, barefoot, a smooth groin as in an anatomy atlas |
| Face | Swept-back hair, short beard, real eyes, calm look. Nobody in particular, never made from a photo |
| Muscles | Prime movers red, helpers light orange, everything else grey. The colour follows the muscle, with a soft edge |
| Gear | Dark grey, plain, no writing, simplified to what explains the movement. It must work: what turns has a pivot, what is pulled hangs on its cable, plates and stacks rise in the lift |
| Views | Two. `front` sees more of the front of the body, `back` more of the back, both turned enough to read the movement. `main` is the one that shows it best |
| Picture | 560 px, transparent, made for a light stage (`#eef0f2`), body and gear inside the frame in every picture |
| Loop | Start, end, start. Soft start and soft stop at both ends; the player adds no easing |
| Drawn style | Same movements, gear, windows and times, in the manner of an anatomy book |

## Measurable limits

| What | Limit | How |
| --- | --- | --- |
| Lifting phase | 1.1 to 1.6 s | `review.py angles` |
| Lowering phase | 1.7 to 2.3 s, never faster than the lift. Mind which one is which: a squat starts by lowering, a row by lifting | `review.py angles` |
| Evenness | Jump in speed under 5 mm, up to 10 only at the very start or end | `smooth.py` |
| Skin against a pad | 0 to 10 mm into it where the body rests, about 20 mm where flesh is pressed hard; no gap | `review.py pads` |
| Wrists | In line with the forearm, slightly open under a bar; the palm closed around the handle | `review.py close` |
| Elbows and knees | Never locked: 5 to 15 degrees left at the straight end | `review.py angles` |
| Reach | No `short by` in the warnings of the scene: the hand must get where the gear is | the scene's `warn` |
| Window | No `CUT` from `fit.py`: run it a second time and it must be silent | `fit.py` |

### Stretches

A stretch is a position that is held, not a repetition, so `source/stretch.py` has rules of its own:

- **Tempo:** slowly in (2 to 3 s), the stretch held for about 2 s, slowly out (2 to 2.5 s), a short rest. The two seconds
  only show that it is held: how long to hold it for is in the texts (15 to 30 s for most people). No bouncing.
- **`t = 0`** is the position before the stretch, already in place; **`t = 1`** the stretch, at a range most people reach.
- **Colours:** red is the muscle that is stretched most, light orange what is stretched with it. No colour for muscles
  that work. A muscle that cannot be seen (the hip flexors in depth) is named in the texts, not painted on a neighbour.
- Joints that must not give way stay still: lower back, neck, the knee of the standing leg.

## Checks by eye, close up

A picture of the whole figure hides mistakes. Before any review, look at `review.py close` for:

- **Hands**: on the handle at both ends and half way, palm the right way round for the grip, thumb around it,
  thumb and fingers not through the bar, left and right the same.
- **Contact**: hips, back, chest, thighs, shins and heels on the pads and plates they should rest on; feet flat
  where the exercise wants them flat, balls of the feet on the step where it does not.
- **Clipping**: no limb through the body, no lever, cable or frame through a limb, over the whole movement. A
  lever that is clear at both ends can still pass through a post half way. `arms` of `audit.py` tells how deep elbow
  and forearm go into the trunk: up to about 55 mm on the man and 45 mm on the woman is an arm that rests against the
  ribs, more has to be looked at close up; a correction of an elbow can push it in (it happened with a row).
- **Gear**: levers turn about the joint or pivot they should, nothing floats, nothing ends in the air.
- **Muscles**: the coloured ones can be seen in at least one view, better in `main`. If not, turn the camera.
- **Face and neck**: head in line with the trunk, eyes open, nothing in front of them that looks broken.

## The independent reviews

The author does not see their own mistakes, so **whoever made an animation never approves it**. The checks, the
questions of each reviewer, what to give them and what to do with the answers are in [reviewers.md](reviewers.md);
what every exercise has passed is in [checks.md](checks.md). All of them, every time a movement changes.

Common points of technique they have caught here: hands reversed at the start of a press, a shoulder press that
ends behind the head, a chest press that drifts upwards, elbows inside the ribs at the end of a row, a leg press
so deep that the pelvis would lift, bars that turn round some centimetres before they touch the chest, the back or the
legs, a dumbbell held in the air in front of the chest, lunges that stop halfway, too much ankle bend with a straight knee, lifting and lowering swapped.

## Lessons learned

- **Measure contact on the mesh.** Perspective makes a gap look like contact and the other way round. Only the
  first 13380 vertices of the body are skin, the rest are invisible helpers.
- **Measure the elbow on the drawn body.** The shoulder glides with the arm, so angles from the solved skeleton
  alone are off (`review.py angles` does it right, `angles.py` gives the solved ones).
- **Near a straight elbow or knee the joint rushes.** `warp.py` spreads the speed; if a jump is left, begin or
  end a few degrees earlier.
- **Run the scripts again in order** after any change of movement: joints, warp, smooth, fit. A change of gear
  alone needs only `fit.py`.
- **`fixes*.py` patch functions by their text.** If an assertion there fails, the function it patches was edited.
- **A lever sets the path of the hand.** If the hand ends in the wrong place, move the pivot, not the hand: a high
  pivot for a press that must stay level, one at shoulder height for an overhead press, a low one for a row.
- **The seat height is a body measure.** With the feet on the floor and thighs level, the hips are about 0.55 m up.
- **A cable has to pull from the first moment.** Let the plates rise by the length that is pulled out (`cable` in
  `cables.py`), measured from the end where the cable is shortest: a pulley in the wrong place shows at once, because
  the stack stands still. Stand so close to a low pulley that a curl is loaded from the start.
- **Measure cables and straps against the arms too.** The straps of a single handle cut into the wrist when two hands
  hold it: use a short rope with the cable leaving above the hands. A bar that starts in front of the thighs can hide
  in them.
- **One-sided muscles (`:L`, `:R`) belong to the body, not to the room:** when the trunk turns or sits off centre the side
  comes from the limb or from the chest's own frame. Look at the start, the middle and the end of the drawn style too.

## A different figure

Another body (a woman, another build) is not a change of skin. Grips, seats, pads, reach and clothing move with its
proportions, so all the limits, the close-ups and the reviews start again on it, for every exercise. Its muscles,
joints, speeds and windows are its own files. Movements, gear, colours, light and tempo stay the same, so that both
figures read as one set.

A face goes wrong quickly. Keep the ordinary proportions of the base body and add only small changes: big eyes, a small
chin and full lips together looked like an alien, not like a woman. Hair, brows and lashes are real strands
(`strands.py`), painted ones look like a helmet. Lips and eye sockets stay light, because they are all that is left of a
face at the size of a phone. Look at the muscle areas of a new body from every side, coloured one by one: on her they are measured on her own shape, except on the back, where they come from the man, or the latissimus gets a ragged edge. She wears nothing, like the man: a muscle figure of an atlas, smooth and without details;
`CLOTHES=1` dresses her in a sports top and shorts. Show three faces, near and at the size of the app, before rendering a set.

`MODEL=woman` in front of any script, or `make.py --model woman`, works on the female figure (3D style only): limbs as
long as the man's, so movements and gear hold, and her own `*-woman.json` files. Order for a changed movement:
`joints.py`, `warp.py`, `smooth.py`, `fit.py`, then `contact.py`, which measures every contact of both figures with the
gear and makes her pads a little thicker or thinner, so that she touches them as he does. Hands that would press a
dumbbell into her wider hips go further out (`OUT` in `ren.py`).
