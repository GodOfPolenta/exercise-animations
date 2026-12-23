# SPDX-License-Identifier: AGPL-3.0-or-later
"""full.py OUT part names...: complete animations, two views, 560 px; workers share the list through lock files, finished frames are kept."""
from ren import *; import os
out=sys.argv[1]; os.makedirs(out,exist_ok=True); z=Studio(560,24); z.s.render.threads_mode='FIXED'; z.s.render.threads=1
import clock
for n in sys.argv[2:]:
    for i,t in enumerate(clock.frames(n)):
        P=[f'{out}/{n}-{v}-{i:02d}.png' for v in(0,1)]
        try: os.close(os.open(f'{out}/{n}-{i:02d}.lock',os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
        z.frame(n,t,[0,1],P)
    print(n,flush=True)
