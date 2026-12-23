# SPDX-License-Identifier: AGPL-3.0-or-later
"""prev.py OUT name:view ...: quick frames of one view (560 px) for a trial video; workers share the list."""
from ren import *; import os,clock
out=sys.argv[1]; os.makedirs(out,exist_ok=True); z=Studio(560,20); z.s.render.threads_mode='FIXED'; z.s.render.threads=1
for q in sys.argv[2:]:
    n,v=q.split(':')
    for i,t in enumerate(clock.frames(n)):
        try: os.close(os.open(f'{out}/{n}-{v}-{i:02d}.lock',os.O_CREAT|os.O_EXCL))
        except FileExistsError: continue
        z.frame(n,t,[int(v)],[f'{out}/{n}-{v}-{i:02d}.png'])
