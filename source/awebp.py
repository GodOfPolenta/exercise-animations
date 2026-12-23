# SPDX-License-Identifier: AGPL-3.0-or-later
"""awebp.py SHEETS OUT [ids]: finished sheets -> OUT/<id>-front.webp and -back.webp, animated, transparent, timing of anim.json inside (a loop shows the same pictures down and up)."""
import sys,os,json; from PIL import Image
S,O=sys.argv[1:3]; os.makedirs(O,exist_ok=True); L=sys.argv[3:] or [d for d in sorted(os.listdir(S)) if os.path.isdir(S+'/'+d)]
for e in L:
    a=json.load(open(f'{S}/{e}/anim.json')); W=a['frame']
    for v in('front','back'):
        im=Image.open(f'{S}/{e}/{v}.webp').convert('RGBA'); F=[im.crop((i%8*W,i//8*W,i%8*W+W,i//8*W+W)) for i in range(a['frames'])]; q=a['steps']; t=0; D=[]
        for _,m in q: D.append(round(t+m)-round(t)); t+=m
        p=f'{O}/{e}-{v}.webp'; F[q[0][0]].save(p,save_all=True,append_images=[F[i] for i,_ in q[1:]],duration=D,loop=0,quality=int(os.environ.get('Q','60')),alpha_quality=int(os.environ.get('AQ','40')),method=4,minimize_size=False,background=(0,0,0,0)); print(e,v,os.path.getsize(p)//1024,'KB',len(q),flush=True)
