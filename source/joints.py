# SPDX-License-Identifier: AGPL-3.0-or-later
"""joints.py names: finds, over the whole movement at once, where the free elbows go and how the forearm turns, so that wrists stay in range and nothing jumps. Writes joints.json."""
from ren import *
import json,fcntl,os
from scipy.ndimage import gaussian_filter1d as gf
b=Body(); T=np.linspace(0,1,17); sm=lambda v,cyc:gf(np.asarray(v,float),1.1,mode='wrap' if cyc else 'nearest')
for n in sys.argv[1:] or list(VW):
    TAB.pop(n,None); WARP.pop(n,None); cyc=getattr(moves,n).cyclic; out={}; C=[getattr(scene_at(n,t),'costs',{}) for t in T]
    for i in(0,1):
        if not all(i in c for c in C): continue
        K=np.array([c[i] for c in C]); W=Man.SW; J=((W[:,None]-W[None])/7.)**2; D=K[0].copy(); back=[]     # shortest path: cheap elbows, small steps
        for k in K[1:]: q=D[:,None]+J; back.append(q.argmin(0)); D=q.min(0)+k
        p=[int(D.argmin())]
        for a in back[::-1]: p.append(int(a[p[-1]]))
        out[i]={'w':np.round(sm(W[p[::-1]],cyc),2).tolist()}
    TAB[n]={i:dict(v) for i,v in out.items()}; RR=[]
    MF={0:180.,1:180.}
    for t in T:
        s=scene_at(n,t); b.pose(s); RR.append(dict(b.rch))
        for i in(0,1): a,e,w=s.fr[f'arm{i}'][:3]; MF[i]=min(MF[i],float(np.degrees(np.arccos(np.clip(unit(e-a)@unit(w-e),-1,1)))))
    for i in(0,1):   # upper arm length: the arm is almost straight, never locked, where the hand is furthest
        d=max(q[i][0] for q in RR); L=RR[0][i][1]; out.setdefault(i,{})['u']=round(float(np.clip(d/b.soft-L,.256 if MF[i]<28 else .285,.315 if WOMAN else .292)),4)
        p=gf(np.array([q[i][2] for q in RR]),1.3,axis=0,mode='wrap' if cyc else 'nearest'); out[i]['p']=np.round(p/np.maximum(np.linalg.norm(p,axis=1,keepdims=True),1e-6),4).tolist()   # side of the elbow, where it is well bent counts most
    TAB[n]={i:dict(v) for i,v in out.items()}; R={0:[],1:[]}
    for t in T:
        s=scene_at(n,t); b.raw={}; b.pose(s)
        for i in(0,1): R[i].append(b.raw.get(i,(0,0)))
    for i in(0,1):
        fl,ta=np.array(R[i]).T; ok=fl>28
        if ok.any():
            v=np.degrees(np.unwrap(np.radians(np.where(ok,ta,np.nan)[ok]))); v=v-360*np.round(v.mean()/360); y=np.clip(np.interp(T,T[ok],v),-75,75)
        else: a=np.radians(ta*2); m=np.degrees(np.arctan2(np.sin(a).mean(),np.cos(a).mean()))/2; y=np.full(len(T),np.clip(m,-45,45))   # straight all along: the shoulder does the turning
        out.setdefault(i,{})['ta']=np.round(sm(y,cyc),1).tolist()
    with open(HERE+'.lock','w') as fh: fcntl.flock(fh,2); Q=json.load(open(HERE+'joints'+SFX+'.json')) if os.path.exists(HERE+'joints'+SFX+'.json') else {}; Q[n]=out; json.dump(Q,open(HERE+'joints'+SFX+'.json.new','w')); os.replace(HERE+'joints'+SFX+'.json.new',HERE+'joints'+SFX+'.json')
    print(n,{i:{k:[round(v[0]),round(v[8]),round(v[-1])] if isinstance(v,list) else v for k,v in q.items() if k!='p'} for i,q in out.items()},flush=True)
