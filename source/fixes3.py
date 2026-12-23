# SPDX-License-Identifier: AGPL-3.0-or-later
"""Third round of corrections, after the second review: what the user has to see (muscle at work) comes first. Applied after fixes2.py."""
from fixes2 import patch
from views import V as VW
def install():
    for n in('pulldown','closepulldown'):   # thigh rollers nearer the knees, on their own post: the weights pass behind it
        patch(n,('enumerate((.245,.345))','enumerate((.285,.385))'),('s.tube(95,A(0,.90,.80),A(0,.295,.80),.022,Z); s.tube(96,A(0,.295,.80),A(0,.295,.665),.02)',
          's.tube(95,A(0,.61,.80),A(0,.335,.80),.022,Z); s.tube(96,A(0,.335,.80),A(0,.335,.665),.02); s.tube(47,A(0,.61,.82),A(0,.61,.03),.026,X); s.tube(48,A(0,.59,.03),A(0,.90,.03),.026,Z)'))
    patch('legraise',('upright(mix(2,-30,k))','upright(mix(2,-44,k))'),('mix(3,90,k)','mix(3,97,k)'))
    patch('csrow',('A(m*.265,.095,.165)','A(m*.245,.085,.140)'),('A(m*.35,-1,-.15)','A(m*.10,-1,-.30)'))
    patch('walk',('21*np.cos(2*np.pi*(p+.5))+2','17*np.cos(2*np.pi*(p+.5))-4'),('64+12*','60+8*'),('A(m*.30,1.08,.27)','A(m*.30,1.08,.315)'))
    patch('deadbug',('s.head(.0,back=.0)','s.head(.0,back=.012)'))
    patch('jleg',('s.arm(m,A(m*.168,.06,.445),A(m*.35,-1,.0),A(-m,0,.1),bar=Y)','s.arm(m,A(m*.215,.03,.500),A(m*.45,-1,.0),-Z,flat=unit(A(-m*.12,1,-.12)))'))
    patch('backext',('.150,.350),R@A(m*.8,-.1,-1)','.150,.350),R@A(m*1,-.1,-.7)'))
    patch('hipthrust',('piv=A(0,0,.43)','piv=A(0,0,mix(.43,.416,t))'))
    c=lambda n,*d,**k: VW.__setitem__(n,({**{a:b for a,b in VW[n][0].items() if a not in d},**{a.replace('_','-').replace('--',':'):b for a,b in k.items()}},)+VW[n][1:])
    c('hipthrust','vastus-lateralis','vastus-medialis','rectus-femoris'); c('latraise',deltoid_ant=.5); c('sideplank','deltoid-lat','gluteus-medius'); VW['sideplank'][0].update({'deltoid-lat:R':.5,'gluteus-medius:R':.5})
    az=lambda n,v,a,e: VW.__setitem__(n,tuple(q if i!=v+1 else (a,e)+tuple(q[2:]) for i,q in enumerate(VW[n])))
    for q in CAMS: az(*q)
CAMS=[('pullup',1,108,4),('latraise',0,-36,10),('lunge',1,-128,8),('split',1,-128,8),('dbpress',1,-112,10),('hipthrust',0,46,0),('hipthrust',1,111,3),('plank',0,74,-1.5)]
