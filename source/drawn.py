# SPDX-License-Identifier: AGPL-3.0-or-later
"""Drawn (science-book) version of the same exercises: same movements, gear, cameras and timing as the 3D man, dressed by anatomy.py. drawn.install() once per process."""
import numpy as np
from ren import *
import anatomy,figure,clock
D=anatomy.Anat
def install():
    figure.SHO[:]=(.193,0,.462); moves.Scene=D; moves.cablerow.__globals__['Scene']=moves.ohtri.__globals__['Scene']=D   # corrected exercises keep their own names
    for c in Man.__mro__[:2]:
        for k,f in vars(c).items():
            if k not in ('__init__','__module__','__doc__','__dict__','__weakref__') and not hasattr(D,k): setattr(D,k,f)
    _arm=D.arm; D.arm=lambda s,m,h,pole=None,*q,bend=None,**k:_arm(s,m,h-np.array([0,0,.018]) if Man.ex=='kbrow' and m<0 else h,A(m*1.1,-1,-.3) if Man.ex=='cablerow' else A(0,1,0) if Man.ex in('ohtri','bandtri') else pole,*q,**k)   # drawn arms: elbow outside the ribs; triceps in front when the arm is overhead
    D.thinnest=.0085; _ez=D.ezbar   # a drawn band keeps a white core between its two outlines
    def ezbar(s,*q,**k):
        _ez(s,*q,**k); [s.cone(figure.BAR,p,r,.0145,.0145,.002) for p,r in zip(s.ez,s.ez[1:])]
    D.ezbar=ezbar
    def ik(a,c,l1,l2,pole):   # never fully straight, and the bones stretch a hair instead of snapping
        d=np.linalg.norm(c-a); k=max(1.,d/((l1+l2)*.9925)); return IK(a,c,l1*k,l2*k,pole)
    figure.ik=ik
IK=figure.ik; TW={}
def joints(s): return np.concatenate([np.concatenate([np.asarray(q)[:3] for k,q in sorted(s.fr.items()) if k[:3] in('arm','leg')]),[s.fr['head'][0]]]).astype(float)
def times(n):
    """Even speed of the drawn man's joints, like warp.py."""
    if n in TW: return TW[n]
    f=getattr(moves,n)
    if f.cyclic or n=='curl21': TW[n]=None; return None
    T=np.r_[np.linspace(0,.1,14)**2*10,np.linspace(.125,.875,31),1-np.linspace(.1,0,14)**2*10]; P=np.array([joints(f(t)[0]) for t in T]); d=np.linalg.norm(np.diff(P,axis=0),axis=2).max(1)
    if d.sum()<.02: TW[n]=None; return None
    X=np.linspace(0,1,1601); r=np.interp(X,(T[1:]+T[:-1])/2,d/np.diff(T)); c=np.r_[0,np.cumsum((r[1:]+r[:-1])/2)]; TW[n]=(c/c[-1],X); return TW[n]
def scene(n,t):
    Man.ex=n; q=times(n); Man.now=t
    if q is not None: t=float(np.interp(t,*q))
    D.tab=None; D.bend0=0.; return getattr(moves,n)(t)[0]
def window(n,v):
    a,e,T,w=VW[n][1+v]; return (a,e,(T[0],T[1],T[2]-.035),w*1.05) if n=='cablerow' else (a,e,T,w)
def picture(n,t,v,W=560,ss=1.5,style='rifinita'): s=scene(n,t); return anatomy.paints(s,moves.cam(*window(n,v)),VW[n][0],W,ss,[style])[0],s.warn
