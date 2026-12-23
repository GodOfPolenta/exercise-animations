# SPDX-License-Identifier: AGPL-3.0-or-later
"""dfull.py OUT names...: all pictures of the drawn version, same names and timing as full.py; workers share the list."""
import sys,os; out=sys.argv[1]; names=sys.argv[2:]; sys.argv=['x']; os.makedirs(out,exist_ok=True)
import drawn,clock; from PIL import Image; drawn.install()
for n in names:
    for i,t in enumerate(clock.frames(n)):
        for v in(0,1):
            try: os.close(os.open(f'{out}/{n}-{v}-{i:02d}.lock',os.O_CREAT|os.O_EXCL))
            except FileExistsError: continue
            a,w=drawn.picture(n,t,v); p=f'{out}/{n}-{v}-{i:02d}.png'; Image.fromarray(a).save(p+'.tmp','PNG'); os.replace(p+'.tmp',p); w and print(n,i,w,flush=True)
