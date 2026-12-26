# SPDX-License-Identifier: AGPL-3.0-or-later
"""Closes the hand of the rest body around a bar of a given radius: the palm touches it, then every finger joint turns until its phalanx touches. Result in the frame of the hand."""
import numpy as np
from sculpt import unit,WOMAN
C={}; GAPS={}; LEAN={2:.13,3:.0,4:-.05,5:-.13}   # the fingers lean against each other
def close(b,l,g0,r,a=.076,yaws=(0,)):
    if (l,round(r,4),a) in C: return C[l,round(r,4),a]
    J=b.J; c={'l':'L','r':'R'}[l]; fu,n,pk=g0['fu'],g0['n'],unit(g0['pk']); w0=J[l+'-hand']; ix={k:i for i,k in enumerate(b.bones)}
    fing={j:[ix[f'finger{j}-{e}.{c}'] for e in(1,2,3)] for j in range(1,6)}; palmb=[ix[f'metacarpal{j}.{c}'] for j in range(1,5)]+[ix['wrist.'+c]]
    W=b.W; pal=np.where((W[:,palmb].sum(1)>.6)&b.used)[0]; pal=pal[(b.V[pal]-w0)@fu>.035]
    def gap(P,o,ax,lim=.060): d=P-o; t=d@ax; q=np.linalg.norm(d-t[:,None]*ax,axis=1)-r; q=q[abs(t)<lim]; return q.min() if len(q) else 9.
    best=None
    for y in yaws:      # the bar crosses the palm at a slant: from the root of the index finger to the heel of the hand
        for s in(-1,1):
            ax=unit(pk*np.cos(np.radians(y))+s*fu*np.sin(np.radians(y))); lo,hi=-.02,.08
            for _ in range(22):
                m=(lo+hi)/2; o=w0+fu*a+n*m
                if gap(b.V[pal],o,ax)<-.0035: lo=m
                else: hi=m
            if best is None or hi<best[0]-.0004: best=(hi,ax,y*s)
    h,ax,y=best; o=w0+fu*a+n*h; ang={}; chain={}
    for j in range(2,6):
        P=[J[f'{l}-finger-{j}-{e}'] for e in(1,2,3,4)]; an=[0,0,0]; vs=[np.where(W[:,fing[j][e]]>.55)[0] for e in range(3)]
        def pose(an):
            p=P[0]; out=[]
            for e in range(3):
                d0=unit(P[e+1]-P[e]); q=np.radians(an[e]); d1=unit(fu*np.cos(q)+n*np.sin(q)+pk*LEAN[j]); R=fr(d1,pk)@fr(d0,unit(pk-d0*(pk@d0))).T; out.append((R,p-R@P[e])); p=p+R@(P[e+1]-P[e])
            return out
        best=(9.,)       # a fist: the middle joint bends most, the last one about half as much; the flesh may flatten a few millimetres
        for give in(0,.003,.006,.010):   # a small hand round a thick handle: the flesh gives a little more
            if len(best)>1: break
            for a1 in range(36,77 if WOMAN and give<.010 else 101,4):   # a finger that would miss the handle and close on itself is the last choice
                X=pose((a1,a1,a1)); g1=gap(b.V[vs[0]]@X[0][0].T+X[0][1],o,ax,.09)
                if g1<-.006-give: continue
                for f2 in range(40,116,5):
                    X=pose((a1,a1+f2,a1+f2)); g2=gap(b.V[vs[1]]@X[1][0].T+X[1][1],o,ax,.09)
                    if g2<-.006-give: continue
                    for k in(.4,.55,.7,.85):
                        X=pose((a1,a1+f2,a1+f2*(1+k))); g3=gap(b.V[vs[2]]@X[2][0].T+X[2][1],o,ax,.09)
                        if g3<-.005-give: continue
                        q=abs(g1+.003)+abs(g2+.004)+abs(g3+.003)+.004*max(0,k-.6)
                        if q<best[0]: best=(q,(a1,a1+f2,a1+f2*(1+k)),(g1,g2,g3))
        an=best[1]; GAPS[l,j]=best[2]
        ang[j]=tuple(an); X=pose(an); chain[j]=[X[e][0]@P[e]+X[e][1] for e in range(3)]+[X[2][0]@P[3]+X[2][1]]
    # thumb: round the other side of the bar and over the fingers
    P=[J[f'{l}-finger-1-{e}'] for e in(1,2,3,4)]; vs=[np.where(W[:,fing[1][e]]>.55)[0] for e in range(3)]; vs=[v[::max(1,len(v)//60)] for v in vs]
    seg=[(chain[k][e],chain[k][e+1],.0066-.0006*e) for k in(2,3) for e in range(3)]
    def free(Q):       # distance from the bar and from the closed fingers
        g=gap(Q,o,ax,.12)
        for u,v,rr in seg: d=v-u; t=np.clip((Q-u)@d/(d@d),0,1); g=min(g,(np.linalg.norm(Q-u-t[:,None]*d,axis=1)-rr).min())
        return g
    D0=[unit(P[e+1]-P[e]) for e in range(3)]; F=np.stack([pk,n,fu],1); best=(9.,); goal=(chain[2][2]*.5+chain[2][3]*.5)*.5+(chain[3][2]*.5+chain[3][3]*.5)*.5+n*.013   # the tip presses on index and middle finger
    def put(e,p,q,k):
        c_=np.radians(q); d1=unit(n*np.cos(c_)+fu*np.sin(c_)+pk*k); s1=unit(np.cross(pk,d1)); s1=s1*(1 if s1@(o-p)>0 else -1); R=fr(d1,s1)@fr(D0[e],unit(n-D0[e]*(n@D0[e]))).T; return R,p-R@P[e],d1,s1
    LT=[np.linalg.norm(P[e+1]-P[e]) for e in range(3)]
    for q1 in range(-30,41,10):
        for k1 in(-.8,-.4,.0,.3):
            A1=put(0,P[0],q1,k1); g1=free(b.V[vs[0]]@A1[0].T+A1[1])
            if g1<-.005: continue
            p1=A1[0]@P[1]+A1[1]
            for q2 in range(-20,81,10):
                for k2 in(-.2,.0,.3,.7,1.2):
                    A2=put(1,p1,q2,k2)
                    if A2[2]@A1[2]<.45: continue
                    p2=A2[0]@P[2]+A2[1]; dg=np.linalg.norm(p2-goal)
                    if abs(dg-LT[2])*1.2>best[0]: continue
                    g2=free(b.V[vs[1]]@A2[0].T+A2[1])
                    if g2<-.004: continue
                    for q3 in range(0,121,15):
                        for k3 in(.2,.6,1.2,2.5):
                            A3=put(2,p2,q3,k3)
                            if A3[2]@A2[2]<.25 or np.linalg.norm(p2+A3[2]*LT[2]-goal)*1.2>best[0]: continue
                            g3=free(b.V[vs[2]]@A3[0].T+A3[1])
                            if g3<-.003: continue
                            q=abs(g1)*.2+abs(g2+.002)*.5+abs(g3+.001)*1.5+1.2*np.linalg.norm(A3[0]@P[3]+A3[1]-goal)
                            if q<best[0]: best=(q,(A1,A2,A3),(q1,k1,q2,k2,q3,k3),(g1,g2,g3))
    GAPS[l,1]=(*best[3],np.linalg.norm(best[1][2][0]@P[3]+best[1][2][1]-goal)); th=[(F.T@v[2],F.T@v[3]) for v in best[1]]; T=best[2]
    C[l,round(r,4),a]=dict(lean=LEAN,cost=sum(abs(np.array(GAPS[l,q])).sum() for q in range(2,6)),thumb=th,T=T,a=a,h=h,ax=ax,yaw=y,ang=ang,o=o); return C[l,round(r,4),a]
def fr(z,y): z=unit(z); y=unit(y-z*(y@z)); return np.stack([np.cross(y,z),y,z],1)
if __name__=='__main__':
    from pose import *
    b=Body()
    for r,a in((.0145,.070),(.0145,.076),(.018,.076),(.0215,.074),(.0215,.080)):
        g=close(b,'r',b.an.hand_[1],r,a); print(r,a,round(g['h'],4),g['T'],{k:tuple(map(int,v)) for k,v in g['ang'].items()},{k[1]:np.round(np.array(v)*1000,1).tolist() for k,v in GAPS.items() if k[0]=='r'},flush=True)
