# SPDX-License-Identifier: AGPL-3.0-or-later
"""Timing: every picture is one moment of the real movement, already with its soft start and soft stop, so the player only shows them one after the other. frames(n): positions 0..1 to render; steps(n): [[picture, milliseconds], ...] for one loop."""
from ren import moves
FPS=26; HOLD=.6   # pictures per second of the slowest way; the pauses of the timeline are shortened because the movement already slows down on its own
def ease(u): return u**3*(10-15*u+6*u*u)
def segs(n):
    f=getattr(moves,n); S=[]
    if f.cyclic: return None,f.timeline[-1][0]
    for (a,x),(b,y) in zip(f.timeline,f.timeline[1:]):
        if S and x!=y and S[-1][1]!=S[-1][2] and (S[-1][2]-S[-1][1])*(y-x)>0: S[-1][0]+=b-a; S[-1][2]=y   # same direction without a pause: one movement
        else: S.append([b-a,x,y])
    return S,None
def build(n):
    S,cyc=segs(n)
    if S is None: k=round(cyc*32); return [i/k for i in range(k)],[[i,round(1000*cyc/k,1)] for i in range(k)]
    K={}; F=[]; at={}
    for d,x,y in S:
        if x!=y: p=(min(x,y),max(x,y)); K[p]=max(K.get(p,0),round(d*FPS))
    def ix(p,j):
        t=round(p[0]+(p[1]-p[0])*ease(j/K[p]),6)
        if t not in at: at[t]=len(F); F.append(t)
        return at[t]
    for p in sorted(K): [ix(p,j) for j in range(K[p]+1)]
    st=[]
    for d,x,y in S:
        if x==y: st.append([at[round(float(x),6)],round(1000*d*HOLD,1)]); continue
        p=(min(x,y),max(x,y)); k=K[p]; r=range(k) if y>x else range(k,0,-1); st+=[[ix(p,j),round(1000*d/k,1)] for j in r]
    out=[]
    for i,m in st:
        if out and out[-1][0]==i: out[-1][1]=round(out[-1][1]+m,1)
        else: out.append([i,m])
    return F,out
frames=lambda n:build(n)[0]
steps=lambda n:build(n)[1]
if __name__=='__main__':
    import sys
    N=0
    for n in sys.argv[1:]: F,s=build(n); N+=2*len(F); print(n,len(F),'pictures, loop %.2f s'%(sum(m for _,m in s)/1000),s[:3])
    print('pictures in all',N)
