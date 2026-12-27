# SPDX-License-Identifier: AGPL-3.0-or-later
"""icons.py OUT names...: one still per exercise for the small icon: main view, the most telling moment, the picture closes in on the man (gear may run out of it)."""
from ren import *; import os,json
out=sys.argv[1]; os.makedirs(out,exist_ok=True); W=384; z=Studio(W,48); uu=np.unique(z.b.F)
BACK={'latraise','pushdown','pulldown','pullup','pullupbar','cablerow','lmrow','jrow','csrow','revfly','closepulldown','backext','legcurl','calf','rdl','hipthrust','deadlift','bbrow','dbrow','shrug','facepull','chinup','sapd','ringrow','superman','dbrdl','barpush','bandpull','ringpull','benchrow','mrow','revpec','standcalf','proncurl','asspull','onepull','pullthrough','slrdl','farmer'}   # exercises that show their muscles from behind
T={'sumo':.3,'dbfly':.3,'arnold':.7,'inccurl':.6,'conccurl':.6,'decline':.35,'slrdl':.8,'stepup':.45,'kbswing':.95,'farmer':.2,'chestdip':.85,'seatbb':.7,'smithbench':.35,'smithincline':.4,'asspull':.85,'cablecurl':.6,'onepull':.75,'lowfly':.8,'adductor':0,'seatcurl':.35,'bandpull':.85,'banddip':.8,'ringpull':.8,'kneeraise':.9,'ohdb':.6,'jincline':.4,'floorpress':.5,'bridge':1,'pulldown':.75,'closepulldown':.75,'walk':.1,'landmine':0,'curl21':.6,'hammer':.6,'preacher':.6,'legext':.9,'calf':1,'bench':.35,'jchest':.4,'pullup':.85,'pullupbar':.85,'dip':.8,'deadlift':.3,'bbcurl':.6,'dbcurl':.6,'incdb':.4,'dbbench':.6,'incbb':.4,'cgbench':.5,'chinup':.8,'sapd':.5,'skull':.6,'ezcurl':.6,'ringrow':.85,'ringdip':.8,'rower':.6,'onearmtri':.6,'barpush':.8,'mchest':.4,'mshoulder':.8,'benchrow':.85,'mlegext':.9,'pecdeck':.55}
for n in sys.argv[2:]:
    v=1 if n in BACK else 0; t=T.get(n,1); P=f'{out}/{n}.png'
    if os.path.exists(P): continue
    az,el,_,_=VW[n][1+v]; a,e=np.radians(az),np.radians(el); F=A(np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e)); R=unit(np.cross(A(0,0,1),F)); U=np.cross(F,R); s=scene_at(n,t); V=z.b.pose(s)[uu]
    q=np.stack([V@R,V@U],1); lo,hi=q.min(0),q.max(0); c=(lo+hi)/2; w=(hi-lo).max()*1.10; C=R*c[0]+U*c[1]+F*(V@F).mean(); z.frame(n,t,[0],[P],cams=[(az,el,tuple(C),w)]); print(n,flush=True)
