# SPDX-License-Identifier: AGPL-3.0-or-later
"""fit.py names: smallest camera window that holds everything (man and gear) for both views over the whole movement: centre shift and size."""
from ren import *
b=Body(); uu=np.unique(b.F)
def corners(s):
    P=[]
    for p in s.p:
        v=p[3:]; t=int(p[1]); g=int(p[0])
        if g<=25 or g>=150: continue
        if t in(0,3):
            a,c=v[:3],v[3:6]; r=max(v[6],v[7] if t==0 else 0); d=unit(c-a); x=unit(np.cross(d,[.3,.5,.8])); y=np.cross(d,x); P+=[q+r*(x*np.cos(w)+y*np.sin(w)) for q in(a,c) for w in np.linspace(0,6.28,16)]
        elif t==2: R=np.stack([v[3:6],v[6:9],v[9:12]],1); P+=[v[:3]+R@(v[12:15]*A(i,j,k)) for i in(-1,1) for j in(-1,1) for k in(-1,1)]
    for Q,w in getattr(s,'sweep',[]): P+=list(Q)
    P+=[np.array(q) for q in getattr(s,'ez',None) or []]
    return np.array(P) if P else np.zeros((0,3))
import json,os,fcntl
CYC=lambda n:getattr(getattr(moves,n),"cyclic",False)   # a loop can jump: look at many moments
for n in sys.argv[1:] or list(VW):
    for v in(0,1):
        az,el,T,size=VW[n][1+v]; a,e=np.radians(az),np.radians(el); F=A(np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e)); Rr=unit(np.cross(A(0,0,1),F)); U=np.cross(F,Rr); T=A(*T); lo=A(9,9);hi=-lo
        for t in np.linspace(0,1,49 if CYC(n) else 9):
            s=scene_at(n,t); P=np.concatenate([b.pose(s)[uu],corners(s)]+([look.BUN_AT@b.headX[0].T+b.headX[1]] if WOMAN else []))-T; k=6/(6-P@F); q=np.stack([P@Rr*k,P@U*k],1); lo=np.minimum(lo,q.min(0)); hi=np.maximum(hi,q.max(0))
        c=(lo+hi)/2; w=(hi-lo).max()*1.05; T2=T+Rr*c[0]+U*c[1]; cut=max(-lo.min(),hi.max())*2/size
        print(f"{n} {v} now {size} fit {w:.2f} T {tuple(np.round(T2,3).tolist())} {'CUT %.2f'%cut if cut>1 else ''}",flush=True)
        with open(HERE+'.lock','w') as fh: fcntl.flock(fh,2); D=json.load(open(HERE+'cams'+SFX+'.json')) if os.path.exists(HERE+'cams'+SFX+'.json') else {}; D[f'{n}-{v}']=[*np.round(T2,3).tolist(),round(float(w),3)]; json.dump(D,open(HERE+'cams'+SFX+'.json.new','w')); os.replace(HERE+'cams'+SFX+'.json.new',HERE+'cams'+SFX+'.json')
