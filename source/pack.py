# SPDX-License-Identifier: AGPL-3.0-or-later
"""pack.py FRAMES OUT: finished frames -> OUT/<id>/front.webp, back.webp (transparent, 8 columns), anim.json. Exercises already packed are skipped."""
import sys,os,json; from PIL import Image
from ren import moves,VW
import clock
F,O=sys.argv[1:3]; W=560; os.makedirs(O,exist_ok=True)
for n in sys.argv[3:] or list(VW):
    f=getattr(moves,n); N=len(clock.frames(n)); P=[[f'{F}/{n}-{v}-{i:02d}.png' for i in range(N)] for v in(0,1)]; d=f'{O}/{f.id}'
    if os.path.exists(d+'/anim.json') or not all(os.path.exists(p) and os.path.getsize(p)>9999 for q in P for p in q): continue
    os.makedirs(d,exist_ok=True)
    for q,k in zip(P,('front','back')):
        S=Image.new('RGBA',(W*8,W*((N+7)//8)))
        for i,p in enumerate(q): S.paste(Image.open(p).convert('RGBA'),(i%8*W,i//8*W))
        S.save(f'{d}/{k}.webp',quality=86,method=4)
    m={}
    for k,x in VW[n][0].items(): b,_,s=k.partition(':'); m.setdefault(b,{})[s]=x
    top={k:max(v.values()) for k,v in m.items()}; side={k:sorted(v) for k,v in m.items() if '' not in v and len(v)==1}
    json.dump(dict(id=f.id,frame=W,cols=8,frames=N,cyclic=bool(f.cyclic),steps=clock.steps(n),prime=[k for k in top if top[k]==1],helper=[k for k in top if top[k]<1],one_side=side),open(d+'/anim.json','w'),indent=1); print(f.id,flush=True)
