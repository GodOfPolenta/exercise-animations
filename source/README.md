# Making the animations

Everything is computed: `moves.py`, `more.py`, `common.py`, `rings.py`, `assisted.py`, `machines.py`, `cardio.py`, `cables.py`, `free.py`, `bodyweight.py`, `kettle.py`, `bands.py`, `floor.py`, `gym2.py`, `cables2.py`, `dumb2.py`, `legs2.py` and `stretch.py` describe each exercise as joint positions
over time, Blender renders the 3D style and a small ray tracer draws the other one.

## Set up (Windows, nothing installed yet)

```powershell
winget install --id Git.Git
winget install --id astral-sh.uv
git clone https://github.com/PolentaLabs/exercise-animations
cd exercise-animations
uv venv --python 3.13
.venv\Scripts\activate
uv pip install -r source\requirements.txt
```

Blender comes as the Python package `bpy`; you do not need the program. The drawn style also
needs a C++ compiler called `g++`, for example from `winget install --id BrechtSanders.WinLibs.POSIX.UCRT`.
On Linux and macOS the steps are the same with your own package manager.

## Render

```
python source/make.py back-squat                both styles, both views and the icon
python source/make.py back-squat --style 3d     one style only
python source/make.py back-squat --again        after changing a movement
python source/make.py --all --gpu --workers 4   everything, on an NVIDIA card
```

The first run takes half a minute more to build the body (`rest.npz`). A picture takes a few
seconds on a processor, and an exercise has about 50 per view. Finished files go straight to
`animations/` and `icons/`; frames stay in `build/`.

## Change a movement

Each exercise is a function of `t`, 0 at the start and 1 at the end, that places hips, trunk,
hands, feet and equipment; the elbows and knees are solved. `figure.py` has the building
blocks and `gear.py` the machines, in metres, so your own bench or rack is a few numbers.

1. Edit the exercise in `moves.py`, `more.py`, `common.py`, `rings.py`, `assisted.py`, `machines.py`, `cardio.py`, `cables.py`, `free.py`, `bodyweight.py`, `kettle.py`, `bands.py`, `floor.py`, `gym2.py`, `cables2.py`, `dumb2.py`, `legs2.py` or `stretch.py`. `fixes.py` to `fixes5.py`
   correct some of them afterwards, in that order: look there too. `views.py` holds the
   muscles and the two cameras.
2. Run these from `source/` with the short name of the exercise (the name of its function).
   Each one uses the result of the one before:

   ```
   python joints.py squat    wrists, forearms and side of the elbow over the whole movement
   python warp.py squat      even speed, or the elbow snaps near the end
   python smooth.py squat    prints the jumps in speed: under 5 mm is good
   python fit.py squat       camera windows, so nothing leaves the frame
   ```
3. Look closely, before any render: `review.py` makes sheets and close-ups and measures joints and pads.

   ```
   python review.py sheet sheet.png squat               four moments, both views
   python review.py close hands.png squat:0:90:0:hands:.9
   python review.py angles squat                        joints, tempo, muscles
   python review.py pads hack                           mm between skin and pads
   python contact.py                                    contacts of the woman against those of the man
   ```
   [docs/quality.md](../docs/quality.md) says what to look for and who has to review it.
4. Look at a trial before rendering everything: `python prev.py trial squat:0`, then
   `python pv.py trial trial.mp4 squat:0` (0 is the front, 1 the back; needs ffmpeg).

`clock.py` decides which moments are drawn. The soft start and stop are already in the
pictures, so a player must not add its own easing.

## Other scripts

- `heat3d.py ../figure 1470` makes the 3D muscle map figure (`MODEL=woman heat3d.py ../figure/woman 1470` hers), `heat.py ../figure/drawn` the drawn one (needs potrace).
- `strands.py` makes the hair, brows and lashes of the woman. `CLOTHES=1` dresses her in a top and shorts.
- `angles.py squat` prints the joint angles, to compare with published biomechanics.
- `tile.py` makes contact sheets for a review, `video.py` films finished sheets.
