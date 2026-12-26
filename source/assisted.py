# SPDX-License-Identifier: AGPL-3.0-or-later
"""Assisted versions with a band or with the feet, and more exercises on the floor and on the dip tower. Written like common.py: one function of t per exercise, 0 = start, 1 = end."""
from rings import *
from sculpt import WOMAN
FLOOR=.021 if WOMAN else .056   # elbow above the floor when the arm rests on it

def band(s,g,P,r=.011):
    """An elastic band through the points P."""
    for i,(a,b) in enumerate(zip(P,P[1:])): u=unit(b-a)*r*.7; s.cone(g+i,a-u,b+u,r,r)   # a little longer, so the corners close

@add('bandpull','assisted-pull-up','Trazioni con elastico',VW['pullup'][0],(38,-2,(0,.1,1.2),2.8),(166,3,(0,.1,1.2),2.8),down=1.2,low=.35,up=2.1,high=.35)
def bandpull(t):
    """Both feet stand in a long band looped over the bar; it helps most at the bottom."""
    s=S(); zb=2.20; g=.29; lean=mix(-3,-13,t); R=upright(lean); drop=mix(.600,.095,t); sy=mix(-.110,-.195,t); s.torso(A(0,sy,zb-drop)-R@A(0,0,.462),R); hip=s.fr['pelvis'][0]; F=[]
    for m in(-1,1): an=hip+A(m*.055,.300,-.796); s.leg(m,an,A(0,1,.08),Y,up=A(0,-.08,1)); s.arm(m,A(m*g,0,zb),A(m*.75,-.12,-1),Y); F.append(an+unit(A(0,1,.08))*.095-unit(A(0,-.08,1))*.100)
    top=A(0,0,zb); band(s,120,[top+X*-.022+Z*.012,F[0]+A(-.050,0,.035),F[0]+A(-.038,0,0),F[1]+A(.038,0,0),F[1]+A(.050,0,.035),top+X*.022+Z*.012])
    s.cyl(126,top-X*.034,top+X*.034,.026,.006); moves.rack(s,0,-1.05,2.25,.60,zbar=zb); s.head(mix(.02,.20,t)); s.folds(); return s,None

@add('banddip','assisted-dip','Dip con elastico',VW['dip'][0],(-62,6,(0,.05,1.1),2.5),(-132,8,(0,.05,1.1),2.5),down=1.9,low=.35,up=1.2,high=.45)
def banddip(t):
    """The band hangs between the two grips and the knees rest on it."""
    s=S(); zb=1.30; dz=mix(.620,.380,t); lean=mix(3,20,t); R=upright(lean); sh=A(0,mix(.02,.185,t),zb+dz); s.torso(sh-R@A(0,0,.462),R); hip=s.fr['pelvis'][0]; K=[]
    for m in(-1,1):
        u=unit(A(m*.03,.36,-1)); k=hip+A(m*.080,0,0)+u*.43; f=unit(A(0,-1,-.32)); s.leg(m,k+f*.43,unit(A(0,-.55,-1)),None,up=unit(A(0,-1,.55)),kn=k); K.append(k+f*.075+A(0,0,-.052)); s.arm(m,A(m*.262,.02,zb),A(-m*.02,-1,-.05),-X*m,bar=Y)
    P=[A(-.262,-.050,zb+.017),K[0]+A(-.045,0,.012),K[0],K[1],K[1]+A(.045,0,.012),A(.262,-.050,zb+.017)]; band(s,120,P)
    for i,m in enumerate((-1,1)): s.cyl(126+i,A(m*.262,-.072,zb),A(m*.262,-.032,zb),.024,.005)
    station(s,.50,-1,out=.15,gd=.262); s.head(np.radians(lean)*.6); s.folds(); return s,None

@add('ringpull','ring-pull-up','Trazioni agli anelli con i piedi a terra',M(['latissimus'],['teres-major',ARMF,'trapezius',FA]),(48,6,(0,0,1.1),2.4),(140,8,(0,0,1.1),2.4),down=1.2,low=.35,up=3.0,high=.4)
def ringpull(t):
    """The feet stay on the floor and help only as much as needed; the way down is slow."""
    s=S(); H=1.54; lean=mix(0,-12,t); R=upright(lean); drop=mix(.606,.105,t); sh=A(0,mix(-.03,-.110,t),H-drop); s.torso(sh-R@A(0,0,.462),R); hip=s.fr['pelvis'][0]; p=np.radians(mix(0,44,ease(.0,1.,t))); hands=[]
    for m in(-1,1):
        toe=A(m*.14*np.cos(p),np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); ball=A(m*.115,.190,.015); s.leg(m,ball-toe*.13+up*(.09-.015*np.cos(p)),toe,A(m*.22,1,.1),up=up); h=A(m*mix(.215,.235,t),0,H); s.arm(m,h,A(m*mix(.55,.12,t),-.30,-1),-X*m,bar=Y); hands.append(h)
    rings(s,hands,(.27,0),2.42); s.head(mix(.02,.18,t)); s.folds(crunch=.4*(1-t)); return s,None

@add('kneeraise','parallel-bar-knee-raise','Ginocchia al petto alle parallele',M(['rectus-abdominis'],['obliques','rectus-femoris','tensor-fasciae']),(58,5,(0,.2,1.1),2.5),(22,6,(0,.2,1.1),2.5),down=1.4,low=.4,up=2.0,high=.35)
def kneeraise(t):
    """Forearms on the pads, back against the pad; the knees come up until the pelvis tilts, without swinging."""
    s=S(); zb=1.30; y0=-.20; ye=y0+.205; el=A(.290,ye,zb+.092); k=t; Rc=upright(0); Rp=upright(mix(0,-30,ease(.0,1.,k))); yc=y0+.200
    z=brentq(lambda z:np.linalg.norm(A(0,yc,z)+Rc@SHO-el)-UPPER,el[2]-.45,el[2]+.05); ch=A(0,yc,z); hip=ch+Rc@A(0,0,.16)-Rp@A(0,0,.16); s.torso(hip,Rp,Rc)
    a=np.radians(mix(5,117,k)); b=a-np.radians(mix(14,112,k))
    for m in(-1,1):
        q=hip+Rp@A(m*.080,0,0); u=A(0,np.sin(a),-np.cos(a)); f=A(0,np.sin(b),-np.cos(b)); n=A(0,np.cos(b),np.sin(b)); kn=q+u*.43; s.leg(m,kn+f*.43,unit(n+f*.55),None,up=unit(n*.55-f),kn=kn)
        s.arm(m,A(m*.300,y0+.545,zb+.080),palm=-X*m,bar=Z,el=el*A(m,1,1))
    station(s,y0,1); s.head(mix(.02,.12,t)); s.folds(crunch=t); return s,None

@add('jincline','jammer-incline-press','Spinta inclinata con jammer arms',M(['pectoralis','deltoid-ant'],['triceps']),(-20,14,(0,.1,.95),2.6),(-104,10,(0,.1,.95),2.6),down=1.2,low=.45,up=1.8,high=.5)
def jincline(t):
    """Like the chest press on the jammer arms with a steeper back rest and the pivots one hole higher."""
    return moves.jchest(t,back=55,pz=1.80,off=.205,eh=-.35)

@add('ohdb','overhead-dumbbell-extension','Estensioni tricipiti con manubrio a due mani',M(['triceps']),(-34,8,(0,0,1.1),2.1),(142,8,(0,0,1.1),2.1),down=1.9,low=.35,up=1.3,high=.35)
def ohdb(t):
    """Both palms push up against the upper plates; the elbows point forward and up and hardly move."""
    s=S(); stand(s,.14,12,.0,1); be=np.radians(mix(24,13,t)); fl=np.radians(mix(45,120,t)); a=be-fl; g=.050; H=[]
    ax=unit(A(0,mix(.05,-.10,t),1))
    for m in(-1,1): e=s.sho(m)+unit(A(m*mix(-.10,.02,t),np.sin(be),np.cos(be)))*UPPER; r=A(0,np.sin(a),np.cos(a)); dx=(m*g-e[0])/FORE; d=A(dx,*(r[1:]*np.sqrt(1-dx*dx))); H.append((e,e+d*FORE,d))
    y,z=(H[0][1]+H[1][1])[1:]/2; c=A(0,y,z)
    for m,(e,h,d) in zip((-1,1),H): s.arm(m,A(m*g,y,z)+ax*.010,palm=ax,el=e,flat=unit(A(-m*.55,-1,0)-ax*(ax@A(-m*.55,-1,0))))
    s.dumbbell(110,c+unit(A(0,-1,0))*.075-ax*.045,ax); s.head(.04); s.folds(); return s,None

@add('floorpress','dumbbell-floor-press','Distensioni con manubri a terra',M(['pectoralis','triceps'],['deltoid-ant']),(48,24,(0,-.2,.35),2.0),(128,26,(0,-.2,.35),2.0),down=1.8,low=.55,up=1.2,high=.45)
def floorpress(t):
    """On the floor with bent knees: the upper arms come to rest gently on the floor, forearms upright."""
    s=S(); hip=A(0,0,.110); s.torso(hip,lying()); q=t*t*(3-2*t)*.5+t*.5
    for m in(-1,1):
        s.leg(m,A(m*.15,.40,.09),unit(A(m*.1,1,0)),A(m*.1,.3,1)); sh=s.sho(m); dz=(FLOOR-sh[2])/UPPER; h_=unit(A(m*.80,.60,0))*np.sqrt(1-dz*dz); lo=A(h_[0],h_[1],dz)
        d=slerp(A(m*(.20 if WOMAN else .10),.03,1),slerp(A(m*.62,.36,.40),lo,q),q); e=sh+unit(d)*UPPER; h=e+unit(A(-m*.10*np.sin(np.pi*q)-m*(.0 if WOMAN else .03),.0,1))*(ARM_-UPPER); s.arm(m,h,A(m*.7,.4,-1),Y,el=e); s.dumbbell(110+5*(m>0),h,X)
    mat(s,-.95,.70,.55); s.head(.0,back=.012); s.folds(); return s,None

@add('bridge','glute-bridge','Ponte glutei',M([GL],[HAM,'adductors',ES]),(64,8,(0,-.1,.3),2.0),(112,4,(0,-.1,.3),2.0),down=1.1,low=.5,up=1.7,high=.35)
def bridge(t):
    """Shoulders and feet on the floor; the hips rise until knees, hips and shoulders make one line, without arching the back."""
    s=S(); th=np.radians(mix(0,27,t)); zc=A(0,-np.cos(th),-np.sin(th)); fr=A(0,-np.sin(th),np.cos(th)); R=np.stack([X,fr,zc],1); hip=A(0,-.462,.108)-zc*.462; s.torso(hip,R)
    for m in(-1,1): s.leg(m,A(m*.12,.40,.09),unit(A(m*.08,1,0)),A(m*.10,.1,1)); q=s.sho(m); s.arm(m,A(m*.32,q[1]+.560,.026),A(m*1,-.1,.2),-Z,flat=unit(A(m*.05,1,0)))
    mat(s,-.95,.60,.42); s.head(mix(.05,-.36,t),neck=A(0,mix(-.022,.012,t),.50),back=mix(.026,-.012,t)); s.folds(); return s,None
