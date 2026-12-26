# SPDX-License-Identifier: AGPL-3.0-or-later
"""Exercises on gymnastic rings, on the rower and on the floor, and more with dumbbells. Written like common.py: one function of t per exercise, 0 = start, 1 = end."""
from sculpt import WOMAN
from common import *
ease=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))

def rings(s,hands,anchor,top,half=.42):
    """Two rings held at their lowest point and hung from an overhead bar. hands: left and right grip centre, anchor: |x| and y of the straps on the bar. The rings lean outwards so that the straps pass outside the arms."""
    for i,(m,h) in enumerate(zip((-1,1),hands)):
        a=A(m*anchor[0],anchor[1],top); up=unit(unit(a-h)+X*m*.38); ax=unit(Y-up*(up@Y)); r=.098; c=h+up*r; N=16
        P=[c+r*(ax*np.sin(q)-up*np.cos(q)) for q in np.linspace(0,2*np.pi,N+1)]
        for p,q in zip(P,P[1:]): s.cone(90+i,p,q,.0135,.0135)
        s.cone(92+i,c+up*r,a,.0075,.0075)
    s.cyl(94,A(-half-anchor[0]*.5,anchor[1],top),A(half+anchor[0]*.5,anchor[1],top),.019,.004)

@add('ringrow','ring-row','Trazioni orizzontali agli anelli',M(['latissimus','trapezius'],['deltoid-post','teres-major','infraspinatus',ARMF]),(62,8,(0,-.6,.8),2.2),(128,14,(0,-.6,.8),2.2),down=1.1,up=1.9,low=.35,high=.35)
def ringrow(t):
    """The body stays one straight line from the heels to the head; the chest rises to the rings, elbows close to the trunk."""
    s=S(); L=.8595; H=1.02; y0=-.94
    def body(i): zc=A(0,-np.cos(i),np.sin(i)); fr=A(0,np.sin(i),np.cos(i)); an=A(0,0,.09*np.sin(i)+.045*np.cos(i)+.004); return an,zc,fr
    grip=lambda i:(lambda b:b[0]+b[1]*(L+.300)+b[2]*.075)(body(i))
    i1=brentq(lambda i:grip(i)[2]-H,.2,1.3); y1=grip(i1)[1]
    def reach(i): an,zc,fr=body(i); return np.linalg.norm(an+zc*(L+.462)-A(0,y0,H))-.606
    i0=brentq(reach,.05,.9); i=mix(i0,i1,t); an,zc,fr=body(i); R=np.stack([X,fr,zc],1); s.torso(an+zc*L,R); hy=mix(y0,y1,t); hands=[]
    for m in(-1,1): s.leg(m,an+X*m*.088,unit(fr+A(0,.25,0)),fr,up=zc); h=A(m*mix(.215,.262,t),hy,H); s.arm(m,h,R@A(m*.40,-1,-.55),-X*m,bar=Y); hands.append(h)
    rings(s,hands,(.27,-.88),2.0); s.head(.05); s.folds(); return s,None

@add('ringpush','ring-push-up','Piegamenti agli anelli',M(['pectoralis'],['triceps','deltoid-ant','serratus','rectus-abdominis']),(-58,10,(0,-.5,.7),2.2),(-122,20,(0,-.5,.7),2.2),down=1.6,low=.25,up=1.3,high=.35)
def ringpush(t):
    """Like a push-up with the hands on low rings: they stay beside the chest, the body one line."""
    s=S(); L=.462+.8595; p=np.radians(66); toe=A(0,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); q=.015*Z-toe*.13+up*.09; H=.20; z0=H+.600; z=mix(z0,H+.205,t)
    an=A(0,-np.sqrt(L*L-(z0-q[2])**2),q[2]); i_=np.arcsin((z-an[2])/L); zc=A(0,np.cos(i_),np.sin(i_)); fr=A(0,np.sin(i_),-np.cos(i_)); R=np.stack([X,fr,zc],1); s.torso(an+zc*.8595,R); hands=[]
    for m in(-1,1): s.leg(m,an+X*m*.088,toe,fr,up=up); h=A(m*mix(.235,.275,t),mix(.0,-.02,t),H); s.arm(m,h,A(m*.55,-1,.25),-X*m,bar=Y); hands.append(h)
    rings(s,hands,(.33,.0),1.55); s.head(.14); s.folds(); return s,None

@add('ringdip','ring-dip','Dip agli anelli',VW['dip'][0],(-46,5,(0,.05,1.2),2.4),(-138,8,(0,.05,1.2),2.4))
def ringdip(t):
    """The rings stay close to the hips; the shoulders go down until the upper arms are level."""
    s=S(); zb=1.12; dz=mix(.620,.370,t); lean=mix(2,20,t); R=upright(lean); sh=A(0,mix(.01,.12,t),zb+dz); s.torso(sh-R@A(0,0,.462),R); hip=s.fr['pelvis'][0]; hands=[]
    for m in(-1,1): s.leg(m,hip+A(m*.055,-.20,-.77),A(0,.75,-.7),Y,up=A(0,.7,.75)); h=A(m*mix(.262,.285,t),.02,zb); s.arm(m,h,A(m*.06,-1,-.05),-X*m,bar=Y); hands.append(h)
    rings(s,hands,(.36,.02),2.28); s.head(np.radians(lean)*.6); s.folds(); return s,None

@add('barpush','triceps-pushdown','Pushdown con barra',M(['triceps']),(48,8,(0,.25,1.05),2.4),(128,8,(0,.25,1.05),2.4),down=1.2,up=1.9)
def barpush(t):
    """Palms down on a short straight bar; the elbows stay at the sides, only the forearms move."""
    s=S(); stand(s,.13,12,.0,12); p=column(s,A(0,.92,0),-Y,.06+.42*t,1,True,out=.50); fl=np.radians(mix(106,7,t)); d=A(0,np.sin(fl),-np.cos(fl)); n=A(0,-np.cos(fl),-np.sin(fl)); H=[]
    for m in(-1,1): e=s.sho(m)+unit(A(m*.04,.03,-1))*UPPER; H.append((e,s.wrist(m,e,d,n,mix(-4,6,t),X)))
    for m,(e,h) in zip((-1,1),H): s.arm(m,h,palm=n,el=e,bend=mix(-4,6,t))
    c=(H[0][1]+H[1][1])/2; u=unit(p-c); s.cyl(90,c-X*.27,c+X*.27,.0145); s.cyl(92,c+u*.012,c+u*.06,.012); s.line(91,p,c+u*.05); s.head(.0); s.folds(); return s,None

@add('onearmtri','one-arm-triceps-extension','Tricipiti a un braccio con manubrio',{'triceps:R':1},(-40,6,(0,0,1.1),2.1),(146,8,(0,0,1.1),2.1),down=1.3,up=1.9,low=.3,high=.35)
def onearmtri(t):
    """The upper arm stays beside the head; the dumbbell goes down behind it and back up. The other hand rests on the hip."""
    s=S(); stand(s,.14,12,.0,2); be=np.radians(6); fl=np.radians(mix(8,122,t)); a=be-fl; e=s.sho(1)+unit(A(.10,np.sin(be),np.cos(be)))*UPPER; d=unit(A(mix(-.10,-.07,t),np.sin(a),np.cos(a))); h=e+d*FORE; n=unit(-X-d*(d@-X)); ax=unit(np.cross(d,n)); s.arm(1,h,palm=n,bar=ax,el=e); s.dumbbell(110,h,ax)
    o,R=s.fr['pelvis']; s.arm(-1,o+R@A(-.180,.030,.115),A(-1,-.35,.0),R@A(1,-.1,0),flat=R@A(.25,.75,-.62)); s.head(.02); s.folds(); return s,None

@add('fwdlunge','dumbbell-lunge','Affondi con manubri',{QUAD_+':R':1 for QUAD_ in QUAD}|{GL+':R':1}|{'biceps-femoris:R':.5,'semitendinosus:R':.5,'adductors:R':.5,'soleus:R':.5,'gastrocnemius:R':.5},(66,6,(0,.2,.90),2.0),(122,8,(0,.2,.9),2.0))
def fwdlunge(t):
    """A long step forward, then straight down; the front foot stays flat, the back one on its toes."""
    s=S(); q=ease(0,.84,t); hy=mix(0,.445,t); hz=mix(.94,.545,t**1.25); s.torso(A(0,hy,hz),upright(mix(1,6,t))); s.leg(1,A(.10,mix(-.055,.720,q),.09+.085*np.sin(np.pi*q)),unit(A(0,1,.22*np.sin(np.pi*q))),Y,up=A(0,-.22*np.sin(np.pi*q),1))
    p=np.radians(mix(0,50,t)); toe=A(-.05,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); ball=A(-.10,.075,.015*t); s.leg(-1,ball-toe*.13+up*.09,toe,Y,up=up)
    for i,m in enumerate((-1,1)): h=s.sho(m)+A(m*.06,.02,-.615); s.arm(m,h,A(0,-1,0),-X*m,bar=Y); s.dumbbell(110+5*i,h,Y)
    s.head(np.radians(3)); s.folds(); return s,None

@add('dbsquat','dumbbell-squat','Squat con manubri',M([*QUAD,GL],['adductors',*HAM,ES]),(-44,8,(0,0,.8),1.95),(-138,8,(0,0,.8),1.95))
def dbsquat(t):
    """The dumbbells hang beside the legs with straight arms; the knees follow the toes."""
    s=S(); lean=mix(2,33,t); s.torso(A(0,mix(.0,-.265,t),mix(.935,.475,t)),upright(lean)); o=np.radians(20)
    for i,m in enumerate((-1,1)):
        toe=A(m*np.sin(o),np.cos(o),0); s.leg(m,A(m*.145,-.055,.09),toe,toe+Z*.02); q=s.sho(m); h=q+unit(A(m*mix(.105,.27,ease(0,.55,t)),mix(.02,-.03,t),-1))*ARM_; s.arm(m,h,A(m*.1,-1,0),-X*m,bar=Y); s.dumbbell(110+5*i,h,Y)
    s.head(np.radians(lean)*.55); s.folds(crunch=t); return s,None

@add('dbrdl','dumbbell-romanian-deadlift','Stacco rumeno con manubri',M([GL,*HAM],[ES,'adductors',FA]),(-56,8,(0,-.06,.9),2.1),(-126,8,(0,-.06,.9),2.1))
def dbrdl(t):
    """The hips go back with the knees almost still; the dumbbells slide down along the thighs, the back stays flat."""
    s=S(); lean=mix(3,68,t); a=np.radians(lean); hy=mix(.0,-.385,t); ch=mix(.852,.822,t); s.torso(A(0,hy,.09+np.sqrt(ch**2-(hy+.055)**2)),upright(lean)); by=mix(.195,.075,ease(0,1,t)*.6+.4*t); g=.185; q=s.sho(1); z=q[2]-np.sqrt(ARM_**2-(g-q[0])**2-(q[1]-by)**2)
    for i,m in enumerate((-1,1)): toe=A(m*.17,1,0); s.leg(m,A(m*.115,-.055,.09),toe,toe); h=A(m*g,by,z); s.arm(m,h,A(m*.4,-1,0),-Y); s.dumbbell(110+5*i,h,X)
    s.head(a*.30); s.folds(); return s,None

@add('ezcurl','ez-bar-curl','Curl con bilanciere EZ',M(['biceps'],['brachialis',FA]),(-34,6,(0,.05,.9),1.9),(-146,8,(0,.05,.9),1.9),down=1.2,up=2.0,low=.3,high=.35)
def ezcurl(t):
    """Hands on the slanted parts of the bar, elbows still at the sides."""
    s=S(); stand(s,.13,12,.0,1); a=np.radians(mix(16,136,t)); d=A(0,np.sin(a),-np.cos(a)); N=A(0,np.cos(a),np.sin(a)); w=mix(-6,8,t); wa=np.radians(w); Nb=N*np.cos(wa)-d*np.sin(wa); gx=.205; H={}
    for m in(-1,1):
        e=s.sho(m)+unit(A(m*.05,.12,-1))*UPPER; bar=unit(X*m*np.cos(np.radians(22))+Nb*np.sin(np.radians(22))); h=s.wrist(m,e,d,N,w,bar); d1=unit(A(m*gx-e[0],h[1]-e[1],h[2]-e[2])); n1=unit(N-d1*(N@d1)); H[m]=(e,s.wrist(m,e,d1,n1,w,bar),n1,bar)
    c=(H[1][1]+H[-1][1])/2; c[0]=0
    for m in(-1,1): e,h,n1,bar=H[m]; s.arm(m,h,palm=n1,el=e,bar=bar,bend=w)
    s.ezbar(c,Nb); s.head(.0); s.folds(); return s,None

@add('superman','superman','Superman',M([ES],[GL,*HAM,'trapezius','deltoid-post']),(-64,12,(0,0,.25),2.4),(-118,28,(0,0,.25),2.4),down=1.1,low=.7,up=1.3,high=.45)
def superman(t):
    """Face down: chest, arms and legs leave the floor together, a little; the eyes stay on the floor."""
    s=S(); a=np.radians(mix(0,17,t)); R=np.stack([X,-Z,Y],1); zc=A(0,np.cos(a),np.sin(a)); Rc=np.stack([X,np.cross(zc,X),zc],1); z0=mix(.136,.100,min(1,1.5*t)) if WOMAN else mix(.136,.112,t); s.torso(A(0,0,z0),R,Rc); b=np.radians(mix(-9.2,15,t)); c=np.radians(mix(-5,13,t))
    for m in(-1,1):
        q=s.sho(m); d=unit(A(m*.10,np.cos(b),np.sin(b))); s.arm(m,q+d*.600,A(m*1,0,.2),-Z,flat=unit(d+Y*.3)); h=A(m*.088,0,z0); u=unit(A(m*.05,-np.cos(c),np.sin(c))); s.leg(m,h+u*.8595,unit(u-Z*mix(.45,.25,t)),-Z,up=unit(A(0,-.1,-1)))
    mat(s,-1.15,1.32,.38); s.head(mix(.0,-.02,t)); s.folds(); return s,None

@add('diamond','diamond-push-up','Piegamenti a diamante',M(['triceps'],['pectoralis','deltoid-ant','serratus','rectus-abdominis']),(-58,12,(0,-.5,.3),2.1),(-118,26,(0,-.5,.3),2.1),down=1.6,low=.25,up=1.2,high=.35)
def diamond(t):
    """Hands together under the chest, thumbs and forefingers almost touching; the elbows go back along the body."""
    s=S(); L=.462+.8595; p=np.radians(66); toe=A(0,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); q=.015*Z-toe*.13+up*.09; z0=.555; z=mix(z0,.235,t)
    an=A(0,-np.sqrt(L*L-(z0-q[2])**2),q[2]); i_=np.arcsin((z-an[2])/L); zc=A(0,np.cos(i_),np.sin(i_)); fr=A(0,np.sin(i_),-np.cos(i_)); R=np.stack([X,fr,zc],1); s.torso(an+zc*.8595,R)
    for m in(-1,1): s.leg(m,an+X*m*.088,toe,fr,up=up); s.arm(m,A(m*.078,-.075,.026),A(m*.62,-1,.25),-Z,flat=unit(A(-m*.55,1,0)))
    mat(s,-1.50,.30); s.head(.16); s.folds(); return s,None

@add('plankup','plank-to-push-up','Plank con piegamento',M(['rectus-abdominis','triceps'],['obliques','serratus','deltoid-ant','pectoralis']),(-58,12,(0,-.5,.3),2.1),(-118,26,(0,-.5,.3),2.1),down=2.8,low=.35,up=2.8,high=.35)
def plankup(t):
    """From the forearms to the hands, one arm after the other; the hips turn as little as possible."""
    s=S(); L=.462+.8595; p=np.radians(66); toe=A(0,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); q=.015*Z-toe*.13+up*.09; an=A(0,-1.262,q[2]); lo,hi=.045+UPPER,.574
    r=np.radians(17)*(ease(.24,.56,t)-ease(.70,1,t)); zl=mix(lo,hi,ease(.70,1,t)); z=zl+.193*np.sin(r); i_=np.arcsin((z-an[2])/L); zc=A(0,np.cos(i_),np.sin(i_)); fr=A(0,np.sin(i_),-np.cos(i_)); Q=np.stack([X,fr,zc],1); from pose import rotv; R=rotv(zc,-r)@Q; s.torso(an+zc*.8595,Q,R)
    for m,a,b in((1,.0,.34),(-1,.46,.80)):
        s.leg(m,an+X*m*.088,toe,fr,up=up); k=ease(a,b,t); h=mix(A(m*.185,.335,.030),A(m*.225,.045,.026),k)+Z*.055*np.sin(np.pi*k); s.arm(m,h,unit(mix(A(m*.10,-.25,-1),A(m*.70,-1,.1),k)),-Z,flat=unit(A(-m*.05,1,0)))
    mat(s,-1.45,.55); s.head(.14); s.folds(); return s,None

@add('rower','rowing-machine','Vogatore',M(['latissimus',*QUAD],[GL,*HAM,'trapezius','deltoid-post',ES,ARMF]),(62,8,(0,.25,.7),2.4),(122,14,(0,.25,.7),2.4),down=1.1,low=.2,up=1.9,high=.2)
def rower(t):
    """Legs first, then the trunk, last the arms; the way back is the same in reverse. The handle travels level."""
    s=S(); leg=ease(-.12,.66,t); body=ease(.28,.90,t); arm=ease(.50,1.06,t); an=A(0,.62,.325); d=mix(.500,.835,leg); hz=.610; hy=an[1]-np.sqrt(d*d-(hz-an[2])**2); lean=mix(27,-17,body); R=upright(lean); s.torso(A(0,hy,hz),R); sh=s.sho(1); ze=.845
    y0=sh[1]+np.sqrt(ARM_**2-(sh[2]-ze)**2); y1=(A(0,hy,hz)+R@A(0,.150,.26))[1]; bar=A(0,mix(y0,y1,arm),ze); toe=unit(A(0,.62,.78)); up=unit(A(0,-.78,.62)); F=np.stack([X,toe,up],1)
    for i,m in enumerate((-1,1)):
        s.leg(m,an+X*m*.125,toe,A(m*.10,-.3,1),up=up); s.arm(m,bar+X*m*.175,A(m*.42,-1,-.50),unit(-Z-Y*.15)); s.box(44+i,an+X*m*.125-up*.100+toe*.05,F,A(.060,.165,.010),.005)
    s.cyl(90,bar-X*.25,bar+X*.25,.0150); e=A(0,1.12,.78); s.line(91,e,bar)
    s.tube(40,A(0,-.72,.44),A(0,.98,.40),.034,Z); s.box(41,A(0,hy-.01,.492),np.eye(3),A(.150,.125,.022),.016); s.box(42,A(0,hy-.01,.452),np.eye(3),A(.055,.085,.022),.006)
    s.tube(43,A(0,-.66,.43),A(0,-.66,.03),.03); s.tube(46,A(-.24,-.66,.03),A(.24,-.66,.03),.03); s.tube(47,A(-.30,1.22,.03),A(.30,1.22,.03),.03); s.tube(48,A(0,.95,.40),A(0,1.22,.03),.034,X); s.tube(49,A(-.17,.70,.22),A(.17,.70,.22),.024); s.tube(50,A(0,.70,.40),A(0,.70,.22),.024)
    s.disc(51,A(0,1.22,.50),X,.075,.270); s.tube(52,A(0,1.12,.70),A(0,1.10,.84),.030,X); s.tube(53,A(0,1.12,.84),A(0,1.06,1.10),.018,X); s.box(54,A(0,1.05,1.13),rotx(-.35),A(.085,.014,.055),.008); s.head(np.radians(lean)*.5); s.folds(crunch=.5*(1-body)); return s,None
