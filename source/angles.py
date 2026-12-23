# SPDX-License-Identifier: AGPL-3.0-or-later
"""angles.py names: joint angles (degrees) of every exercise along the movement, to compare with published biomechanics."""
from ren import *
an=lambda a,b:np.degrees(np.arccos(np.clip(unit(a)@unit(b),-1,1)))
for n in sys.argv[1:] or list(VW):
    print('##',n)
    for t in (0,.5,1):
        s,_=getattr(moves,n)(t); f=s.fr; o,R=f['torso']; H,P=f['pelvis'][:2] ; r=[]
        r.append(f"trunk {np.degrees(np.arctan2(R[1,2],R[2,2])):.0f}"); r.append(f"pelvis {np.degrees(np.arctan2(P[1,2],P[2,2])):.0f}")
        for i in(1,0):
            h,k,a=f[f'leg{i}'][:3]; sh,e,w=f[f'arm{i}'][:3]; ft=s.foot.get(i)
            u=e-sh; uT=R.T@u; m=1 if i else -1
            r.append(f"[{'R' if i else 'L'}] hip {180-an(P[:,2],k-h):.0f} knee {180-an(h-k,a-k):.0f} shin {np.degrees(np.arctan2((k-a)[1],(k-a)[2])):.0f} ankle {(an(k-a,ft[1])-90) if ft else 0:.0f}pf | elev {an(u,-R[:,2]):.0f} abd {np.degrees(np.arctan2(uT[0]*m,-uT[2])):.0f} plane(0 side,90 front) {np.degrees(np.arctan2(uT[1],uT[0]*m)):.0f} elbow {180-an(sh-e,w-e):.0f} forearm-vert {an(w-e,A(0,0,1)):.0f}")
        g=[abs(f[f'arm1'][2][0]-f['arm0'][2][0]),abs(f['arm1'][0][0]-f['arm0'][0][0]),abs(f['leg1'][2][0]-f['leg0'][2][0])]; r.append(f"grip/shoulder {g[0]/g[1]:.2f} stance/shoulder {g[2]/g[1]:.2f}")
        print(t,' '.join(r))
    print('muscles',{k:v for k,v in VW[n][0].items()})
