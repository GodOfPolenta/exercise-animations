# SPDX-License-Identifier: AGPL-3.0-or-later
"""warp.py names: the poses are solved from the bar, so near a straight elbow or knee the joint rushes. This finds when each pose must come for the body to move at an even speed (the soft start and stop are added by the timeline). Writes warp.json."""
from ren import *
import json,fcntl,os
from scipy.ndimage import gaussian_filter1d as gf
b=Body(); U=np.unique(b.F)[::4]
for n in sys.argv[1:]:
    WARP.pop(n,None)
    if getattr(moves,n).cyclic or n in('curl21','quadstand','pushpress'): continue   # curl 21: the forearm must be level exactly half way; standing quad stretch: hand and foot meet, already even; push press: the bottom of the dip is a real turn
    T=np.unique(np.r_[np.linspace(0,1,41),.1*np.linspace(0,1,13)**2,1-.1*np.linspace(0,1,13)**2]); T=T[np.r_[True,np.diff(T)>4e-4]]; T[-1]=1.; P=[]
    for t in T: P.append(b.pose(scene_at(n,t))[U])
    v=np.linalg.norm(np.diff(np.array(P),axis=0),axis=2); d=.85*np.quantile(v,.99,axis=1)+.15*np.sqrt((v**2).mean(1))*2.5
    if d.sum()<.02: continue
    X=np.linspace(0,1,1601); r=np.interp(X,(T[1:]+T[:-1])/2,d/np.diff(T)); c=np.r_[0,np.cumsum((r[1:]+r[:-1])/2)]; c/=c[-1]; w=np.interp(np.linspace(0,1,129),c,X); g=gf(2*np.r_[-w[:0:-1],w,2-w[-2::-1]],1.2)[128:257]/2; g[0]=0; g[-1]=1
    with open(HERE+'.lock','w') as fh: fcntl.flock(fh,2); Q=json.load(open(HERE+'warp'+SFX+'.json')) if os.path.exists(HERE+'warp'+SFX+'.json') else {}; Q[n]=np.round(g,5).tolist(); json.dump(Q,open(HERE+'warp'+SFX+'.json.new','w')); os.replace(HERE+'warp'+SFX+'.json.new',HERE+'warp'+SFX+'.json')
    print(n,'time of first/last 10%% of poses %.2f %.2f'%(np.interp(.1,g,np.linspace(0,1,129)),1-np.interp(.9,g,np.linspace(0,1,129))),flush=True)
