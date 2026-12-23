# SPDX-License-Identifier: AGPL-3.0-or-later
"""Second round of corrections, after two independent reviewers looked at all the exercises. Same idea as fixes.py, applied after more.py."""
import inspect,fixes,moves,more
from views import V as VW
def patch(n,*subs):
    f=getattr(moves,n); src=fixes.SRC.get(n); src=src or inspect.getsource(f); src=src[src.index('def '):]
    for a,b in subs: assert a in src,(n,a); src=src.replace(a,b)
    fixes.SRC[n]=src; ns=dict(vars(moves)); ns.update(f.__globals__); exec(src,ns); g=ns[n]; g.__dict__.update(f.__dict__); setattr(moves,n,g)
def install():
    # floor hand lifts at once, raised arm in one line with the trunk; the leg that moves starts resting on the mat like the other one
    patch('birddog',('r=min(ARM-.004,(sr[2]-.026-.02*min(1,8*t))/max(np.cos(an),.01)) if an<1.5 else ARM-.004','S_=t*t*(3-2*t); r=mix(min(ARM-.004,(sr[2]-.026)/np.cos(np.radians(6))),ARM+.040,S_)-.075*np.sin(np.pi*t)**2'),('mix(6,97,t)','mix(6,91,t)'),
      ('s.leg(-1,k+f*.43+Z*0,toe,None,up=unit(-f*.9*t+fr*(-0)-(1-t)*fr*-1),kn=k)','q_=min(1,t/.35); q_=q_*q_*(3-2*q_); a0=A(-.088,-.425,.052); hh=s.fr["pelvis"][0]+s.fr["pelvis"][1]@A(-.088,0,0); k0=ik(hh,a0,.43,.43,A(0,.6,-1)); k_=hh+unit(mix(k0-hh,k-hh,q_))*.43; f_=unit(mix(unit(a0-k0),f,q_)); s.leg(-1,k_+f_*.43,unit(mix(unit(A(0,-.927,-.375)),toe,q_)),None,up=unit(mix(A(0,.375,-.927),unit(-f*.9*t+(1-t)*fr),q_)),kn=k_)'))
    # a light plate held against the chest with both hands
    patch('backext',("for i,m in enumerate((1,-1)): s.arm(m,o+R@A(-m*.105,.138+.030*i,.425-.035*i),R@A(m*.55,.10,-1),-R[:,1],flat=R@A(-m*.72,-.42,.60))","s.disc(120,o+R@A(0,.150,.350),R[:,1],.013,.125); [s.arm(m,o+R@A(m*.128,.150,.350),R@A(m*.8,-.1,-1),R@A(-m,0,0),bar=R[:,2]) for m in(-1,1)]"))
    # the handle finishes at the navel, clear of the thighs
    patch('cablerow',('mix(A(0,.637,.41),A(0,.185,.335),t)','mix(A(0,.637,.435),A(0,.200,.425),t)'),('A(m*.22,-1,-.55)','A(m*.30,-1,-.40)'),('column(s,A(0,1.10,0),-Y,.02+.36*t,1,False)','column(s,A(0,1.10,0),-Y,.02+.36*t,1,False,h=1.45)'))
    patch('preacher',('mix(56,166,t)','mix(56,150,t)'),('s.head(-.25)','s.head(.02)'))
    patch('pushdown',('th=unit(th+Z*.5*t)','th=unit(th+Z*.12*t)'),('rope(s,H,p,mix(.20,.30,t))','rope(s,H,p,np.sqrt(max(.30**2-(np.linalg.norm(H[0]-H[1])/2)**2,.01)))'),('A(m*mix(-.38,.10,t)','A(m*mix(-.38,.02,t)'),('out=.50)','out=.50,h=1.98)'))
    # presses: elbows under the bar, forearms upright
    patch('ohp',('A(m*mix(.25,.55,min(1,2*t)),mix(.75,.25,t),-1+.6*t)','A(m*mix(.16,.42,t),mix(.75,.42,t),-1+.5*t)'),('bar+X*m*.265','bar+X*m*.280'))
    patch('jshoulder',('A(m*mix(.45,.6,t),mix(.5,.2,t),-1+.5*t)','A(m*mix(.36,.42,t),mix(.6,.4,t),-1+.5*t)'))
    patch('dbpress',('A(m*mix(.9,.7,q),mix(.5,.3,q),-1)','A(m*mix(.75,.45,q),mix(.55,.45,q),-1)'))
    patch('cablecrunch',('column(s,A(0,.86,0),-Y,.06+.36*t,1,True,out=.52)','column(s,A(0,1.02,0),-Y,.06+.36*t,1,True,out=.60,h=1.90)'))
    for n in('pulldown','closepulldown'): patch(n,('column(s,A(0,.80,0)','column(s,A(0,.90,0)'),('out=.55)','out=.65)'),('s.tube(95,A(0,.80,.80)','s.tube(95,A(0,.90,.80)'))
    patch('walk',('upright(5),rz(-tw)@upright(5)','upright(9),rz(-tw)@upright(10)'),('np.radians(38+8*','np.radians(64+12*'))
    patch('calf',('mix(-13,38,t)','mix(-21,38,t)'))
    patch('jleg',('A(.555,.012,.13)','A(.555,.012,.165)'),('c+tg*.004+u*.06','c+tg*.004+u*.035'),('rack(s,py-1.25,py)','rack(s,py-1.25,py,1.72)'))
    patch('jchest',('rack(s,','rack_(s,')); patch('jrow',('rack(s,','rack_(s,'))
    for n in('cablelat','ohtri'): patch(n,('1,False)','1,False,h=1.62)'))
    VW['latraise']=({'deltoid-lat':1,'deltoid-post':.5,'trapezius':.5},)+VW['latraise'][1:]
    az=lambda n,v,a,e=None: VW.__setitem__(n,tuple(q if i!=v+1 else (a,q[1] if e is None else e)+tuple(q[2:]) for i,q in enumerate(VW[n])))
    az('ohtri',0,40); az('jchest',0,-20,14); az('hipthrust',1,72,10)
def rack_(s,yf,yb,*a,**k): moves.rack(s,yf,yb,1.90,**k)
moves.rack_=rack_
