# SPDX-License-Identifier: AGPL-3.0-or-later
"""smooth.py names: how evenly the body moves. For 33 positions of the movement: size of the jumps in speed (second difference, mm) of the skin and of the swelling, where, and the elbow and knee angles."""
from ren import *
b=Body(); U=np.unique(b.F); ref=look.lengths(scene_at('curl21',0.)[0] if isinstance(scene_at('curl21',0.),tuple) else scene_at('curl21',0.)); nmb=np.array([b.bones[j] for j in b.W.argmax(1)])
an=lambda a,m,c:np.degrees(np.arccos(np.clip(unit(m-a)@unit(c-m),-1,1)))
for n in sys.argv[1:]:
    T=np.linspace(0,1,33); P=[];S=[];E=[];K=[]
    for t in T: s=scene_at(n,t); P.append(b.pose(s)[U]); S.append(look.swell(s,ref)); E.append([an(b.sh1[i][0],b.sh1[i][1],s.fr[f'arm{i}'][2]) for i in(0,1)]); K.append([an(*s.fr[f'leg{i}'][:3]) for i in(0,1)])
    P=np.array(P);S=np.array(S); v=np.linalg.norm(np.diff(P,axis=0),axis=2); a=np.linalg.norm(np.diff(P,2,axis=0),axis=2)*1000; q=np.quantile(a,.995,axis=1); k=int(q.argmax()); w=np.argsort(-a[k])[:40]; parts=','.join(sorted(set(nmb[U[w]])))
    e=np.abs(np.diff(S,2,axis=0))*1000; i=np.unravel_index(e.argmax(),e.shape); E=np.array(E);K=np.array(K)
    print(f"{n:14s} jump {q.max():5.1f} mm at {T[k+1]:.2f} (median {np.median(q):.1f}) {parts[:70]:70s} | swell jump {e.max():.1f} at {T[i[0]+1]:.2f} {look.name[i[1]]} range {1000*np.ptp(S,axis=0).max():.0f} | elbow {E[0,1]:.0f}>{E[-1,1]:.0f} step {np.abs(np.diff(E,axis=0)).max():.0f} knee step {np.abs(np.diff(K,axis=0)).max():.0f}",flush=True)
