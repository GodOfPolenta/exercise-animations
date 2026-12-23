# SPDX-License-Identifier: AGPL-3.0-or-later
"""Muscles of the face and scalp as soft fields on the rest head: who is nearest, how far the next one is, and a coordinate across the fibres."""
import numpy as np
def fields(P):
    x,y,z=P.T; u=abs(x); Q=np.stack([u,y,z],1); A=lambda *v:np.array(v,float)
    def ell(c,r): c,r=A(*c),A(*r); return (np.sqrt((((Q-c)/r)**2).sum(1))-1)*r[[0,2]].min()
    def cap(a,b,r):
        a,b=A(*a),A(*b); d=b-a; t=np.clip((Q-a)@d/(d@d),0,1); return np.linalg.norm(Q-a-t[:,None]*d,axis=1)-r
    def across(a,b): d=A(*b)-A(*a); d/=np.linalg.norm(d); n=np.cross(d,A(*a)-A(0,.05,.80)); n/=np.linalg.norm(n); return (Q-A(*a))@n
    F={'oculi':(ell((.032,.132,.8215),(.027,.060,.0205)),np.hypot((u-.032)/1.25,z-.8215)),
       'oris':(ell((0,.160,.7665),(.030,.055,.0165)),np.hypot(u/1.7,z-.7665)),
       'front':(ell((.026,.115,.880),(.036,.075,.036)),u*(1+(z-.88)*3)),
       'temple':(ell((.075,.058,.862),(.030,.046,.040)),np.arctan2(y-.075,z-.790)*.06),
       'masseter':(cap((.063,.086,.790),(.060,.056,.738),.0165),across((.063,.086,.790),(.060,.056,.738))),
       'zygo':(cap((.054,.112,.802),(.031,.150,.770),.0085),across((.054,.112,.802),(.031,.150,.770))),
       'levator':(cap((.014,.158,.812),(.020,.158,.782),.0085),u),
       'cheek':(cap((.054,.098,.772),(.036,.138,.760),.0125),across((.054,.098,.772),(.036,.138,.760))),
       'chin':(ell((.015,.148,.739),(.022,.050,.0165)),u*1.2+(z-.74)*.4),
       'nose':(ell((0,.172,.803),(.0115,.05,.027)),z),
       'nape':(ell((.036,-.035,.805),(.036,.034,.032)),u),
       'cap':(np.full(len(P),.0045),u)}
    return list(F),np.stack([f[0] for f in F.values()],1),np.stack([f[1] for f in F.values()],1)
