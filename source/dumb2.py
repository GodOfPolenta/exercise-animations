# SPDX-License-Identifier: AGPL-3.0-or-later
"""More exercises with dumbbells and with a light barbell. Written like free.py: one function of t per exercise, 0 = start, 1 = end."""
from cables2 import *
from free import *

@add('pullover','bent-arm-dumbbell-pullover','Pullover con manubrio a braccia piegate',M(['pectoralis'],['latissimus','teres-major','triceps','serratus']),(58,12,(0,.10,.68),2.1),(122,20,(0,.10,.68),2.1),down=1.9,low=.35,up=1.3,high=.4)
def pullover(t):
    """Shoulder blades across the bench, hips a little lower: the elbows keep their bend while the weight goes in an arc from above the chest to behind the head."""
    s=S(); th=np.radians(9); c,q=np.cos(th),np.sin(th); R=np.stack([X,A(0,q,c),A(0,-c,q)],1); hip=A(0,0,.43)-R@A(0,-.118,.37); s.torso(hip,R)
    for m in(-1,1): s.leg(m,A(m*.17,.80,.09),A(m*.20,1,0),A(m*.14,.1,1))
    be=np.radians(mix(46,-74,t)); a=be-np.radians(mix(71,20,t)); g=.050; H=[]; ax=unit(A(0,mix(.10,-.12,t),1))
    for m in(-1,1): e=s.sho(m)+unit(A(m*mix(.02,.06,t),np.sin(be),np.cos(be)))*UPPER; r=A(0,np.sin(a),np.cos(a)); dx=(m*g-e[0])/FORE; d=A(dx,*(r[1:]*np.sqrt(1-dx*dx))); H.append((e,e+d*FORE))
    y,z=(H[0][1]+H[1][1])[1:]/2; p=A(0,y,z)
    for m,(e,h) in zip((-1,1),H): s.arm(m,A(m*g,y,z)+ax*.010,palm=ax,el=e,flat=unit(A(-m*.55,-1,0)-ax*(ax@A(-m*.55,-1,0))))   # palms under the upper plates, as in the overhead extension
    s.dumbbell(110,p+unit(A(0,-1,0))*.075-ax*.045,ax)
    y0=-.075; s.box(40,A(0,y0,.395),np.eye(3),A(.55,.150,.035),.012); s.tube(41,A(-.45,y0,.33),A(.45,y0,.33),.026)
    for i,m in enumerate((-1,1)): s.tube(42+i,A(m*.40,y0,.33),A(m*.40,y0,.03),.028); s.tube(44+i,A(m*.40,y0-.21,.03),A(m*.40,y0+.21,.03),.03,Z)
    s.head(-.12); s.folds(); return s,None

@add('incfly','incline-dumbbell-fly','Croci su panca inclinata',M(['pectoralis'],['deltoid-ant']),(-50,14,(0,0,.8),2.1),(-118,16,(0,0,.8),2.1))
def incfly(t):
    """Backrest at 30 degrees: the arms open like a hug in an upright plane, always with the same slight bend of the elbows."""
    s=S(); Rt=upright(-60); hip=A(0,0,.565); s.torso(hip,Rt); f=Rt[:,1]; b=Rt[:,2]; a=np.radians(mix(-7,88,t))
    for i,m in enumerate((-1,1)):
        s.leg(m,A(m*.22,.50,.09),unit(A(m*.25,1,0)),A(m*.2,.8,1)); d=unit(A(m*np.sin(a),mix(.05,.16,t),np.cos(a))); n=A(-m*np.cos(a),0,np.sin(a)); n=unit(n-d*(n@d)); h=s.sho(m)+d*.598; ax=unit(np.cross(d,n))
        s.arm(m,h,-n+Y*.12,n,bar=ax); s.dumbbell(110+5*i,h,ax)
    moves.adjustable_bench(s,hip-f*.110+b*((.110*Rt[2,1]-.104)/b[2]),b,.42,.80); s.head(-.04,back=.03); s.folds(crunch=.2); return s,None

@add('dbneutral','neutral-grip-dumbbell-bench-press','Panca piana con manubri a presa neutra',M(['pectoralis'],['triceps','deltoid-ant','serratus']),(-50,20,(0,-.2,.6),2.0),(-122,24,(0,-.2,.6),2.0))
def dbneutral(t):
    """Palms facing each other: the elbows go down close to the trunk, about 30 degrees from it, the forearms stay upright."""
    s=S(); top=.45; hip=A(0,0,top+.112); s.torso(hip,lying()); s.bench(top,-.80,.10); q=t*t*(3-2*t)*.5+t*.5
    for m in(-1,1):
        toe=unit(A(m*.42,1,0)); s.leg(m,A(m*.30,.40,.09),toe,A(m*.25,.6,1)); d=slerp(A(m*.06,.05,1),slerp(A(m*.36,.62,.42),A(m*.46,.80,-.36),q),q)
        e=s.sho(m)+unit(d)*UPPER; h=e+unit(A(-m*.02,-.05*np.sin(np.pi*q),1))*(ARM_-UPPER); s.arm(m,h,None,-X*m,bar=Y,el=e); s.dumbbell(110+5*(m>0),h,Y)
    s.head(-.20,back=.004); s.folds(); return s,None

@add('seatrev','seated-bent-over-reverse-fly','Alzate posteriori da seduto con manubri',M(['deltoid-post'],['infraspinatus','teres-major','trapezius']),(38,10,(0,.12,.55),1.9),(140,20,(0,.12,.55),1.9),down=1.2,low=.3,up=1.9,high=.35)
def seatrev(t):
    """Seated, back flat and chest towards the thighs: the arms open to the sides up to the height of the shoulders, the trunk does not move."""
    s=S(); top=.45; hip=A(0,-.12,top+.080); R=upright(64); s.torso(hip,upright(55),R); y0=-.16; s.box(40,A(0,y0,top-.035),np.eye(3),A(.55,.150,.035),.012)
    for i,m in enumerate((-1,1)): s.tube(41+i,A(m*.40,y0,top-.07),A(m*.40,y0,.03),.026); s.tube(43+i,A(m*.40,y0-.20,.03),A(m*.40,y0+.20,.03),.028,Z); s.leg(m,A(m*.085,.30,.09),A(m*.06,1,0),A(m*.04,1,.5))
    s.tube(45,A(-.40,y0,.16),A(.40,y0,.16),.020,Z); zc=R[:,2]; fr=R[:,1]
    for i,m in enumerate((-1,1)):
        base=slerp(A(m*.16,.0,-1),unit(X*m+zc*.02),mix(0,.99,t)); e=s.sho(m)+unit(base)*UPPER; d=unit(base+(fr*.5*mix(.12,.30,t)-Z*.2*mix(.12,-.10,t))+zc*.05); h=e+d*FORE
        n=unit(np.cross(d,Y)); n=n*(1 if (n@(-X*m)+n@(-Z)*t)>0 else -1); ax=unit(np.cross(d,n)); s.arm(m,h,palm=n,bar=ax,el=e); s.dumbbell(110+5*i,h,ax)
    s.head(.20); s.folds(crunch=.5); return s,None

@add('tkick','dumbbell-triceps-kickback','Kickback per i tricipiti',right('triceps',helpers=('deltoid-post',)),(48,10,(0,.1,.7),2.0),(100,16,(0,.1,.7),2.0),down=1.2,low=.3,up=1.9,high=.4)
def tkick(t):
    """Left knee and hand on the bench: the right upper arm stays level beside the trunk, only the elbow opens."""
    s=S(); top=.415; R=upright(75); hip=A(.10,-.02,.905); s.torso(hip,R); s.bench(top,-.42,.72)
    s.leg(-1,A(.012,-.44,top+.052),unit(A(0,-.927,-.375)),A(0,.6,-1),up=A(0,.375,-.927)); s.leg(1,A(W(.26,.30),-.25,.09),unit(A(.12,1,0)),A(.1,1,0))
    sl,sr=s.sho(-1),s.sho(1); s.arm(-1,A(sl[0]-.005,sl[1]+.045,top+.023),A(-.35,-1,0),-Z-Y*.12,flat=unit(Y-Z*.12))
    e=sr+unit(A(W(.17,.25),-1,.02))*UPPER; a=np.radians(mix(-4,80,t)); d=unit(A(.12,-np.sin(a),-np.cos(a))); ax=unit(A(0,np.cos(a),-np.sin(a))); h=e+d*FORE; s.arm(1,h,palm=-X,bar=ax,el=e); s.dumbbell(110,h,ax); s.head(.28); s.folds(); return s,None

@add('revcurl','reverse-barbell-curl','Curl inverso con bilanciere',M(['brachioradialis'],['brachialis','biceps','forearm-extensors']),(-34,6,(0,.05,.9),1.95),(-146,8,(0,.05,.9),1.95),down=1.2,up=2.0,low=.3,high=.35)
def revcurl(t):
    """The backs of the hands look forward and then up; elbows still at the sides, wrists in line with the forearms."""
    s=S(); stand(s,.13,12,.0,1); a=np.radians(mix(20,138,t)); d=A(0,np.sin(a),-np.cos(a)); n=-A(0,np.cos(a),np.sin(a)); w=mix(4,-4,t); H=[]
    for m in(-1,1): e=s.sho(m)+unit(A(m*.05,.14,-1))*UPPER; H.append((e,s.wrist(m,e,d,n,w,X)))
    for m,(e,h) in zip((-1,1),H): s.arm(m,h,palm=n,el=e,bend=w)
    c=(H[0][1]+H[1][1])/2; s.barbell(A(0,c[1],c[2]),r=.125,half=.018,inner=.60,sleeve=.24); s.head(.0); s.folds(); return s,None

@add('crosscurl','cross-body-hammer-curl','Curl a martello incrociato',right('brachialis','brachioradialis',helpers=('biceps','forearm-flexors')),(24,6,(0,.03,.93),2.0),(112,8,(0,.03,.93),2.0),down=1.2,up=2.0,low=.3,high=.35)
def crosscurl(t):
    """Thumb up all the way: the right forearm crosses the front of the body towards the left shoulder, the elbow stays at the side."""
    s=S(); stand(s,.12,12,.0,1); a=np.radians(mix(8,124,t)); y=np.radians(mix(0,70,t**1.4))
    e=s.sho(1)+unit(A(mix(W(.27,.31),.05,t),mix(.07,.53,t),-1))*UPPER; d=A(-np.sin(y)*np.sin(a),np.cos(y)*np.sin(a),-np.cos(a)); ax=A(-np.sin(y)*np.cos(a),np.cos(y)*np.cos(a),np.sin(a)); h=e+d*FORE+X*.020*(1-t)
    s.arm(1,h,palm=A(-np.cos(y),-np.sin(y),0),bar=ax,el=e); s.dumbbell(110,h,ax)
    a=np.radians(8); d=A(0,np.sin(a),-np.cos(a)); e=s.sho(-1)+unit(A(-.27,.07,-1))*UPPER; h=e+d*FORE-X*.020; ax=A(0,np.cos(a),np.sin(a)); s.arm(-1,h,palm=X,bar=ax,el=e); s.dumbbell(115,h,ax)
    s.head(); s.folds(); return s,None

@add('spider','spider-curl','Spider curl',M(['biceps'],['brachialis','brachioradialis']),(56,8,(0,.05,.72),2.0),(28,10,(0,.05,.72),2.0),down=1.2,up=2.0,low=.3,high=.35)
def spider(t):
    """Chest on the inclined bench, shoulders past its end: the upper arms hang straight down and stay there, only the elbows bend."""
    s=S(); i_=np.radians(45); zc=A(0,np.cos(i_),np.sin(i_)); fr=A(0,np.sin(i_),-np.cos(i_)); R=np.stack([X,fr,zc],1); hip=A(0,-.20,.825); s.torso(hip,R)
    for m in(-1,1): s.leg(m,A(m*.35,-.62,.131),unit(A(m*.1,1,-.35)),A(m*.5,.6,-.4),up=A(0,.35,1))
    a=np.radians(mix(14,126,t)); d=A(0,np.sin(a),-np.cos(a)); n=A(0,np.cos(a),np.sin(a)); w=mix(-6,8,t); H=[]
    for m in(-1,1): e=s.sho(m)+A(m*.02,.02,-1)*UPPER; H.append((e,s.wrist(m,e,d,n,w,X)))
    for m,(e,h) in zip((-1,1),H): s.arm(m,h,palm=n,el=e,bend=w)
    c=(H[0][1]+H[1][1])/2; s.barbell(A(0,c[1],c[2]),r=.125,half=.018,inner=.60,sleeve=.24)
    moves.adjustable_bench(s,hip+fr*.128-zc*.18,zc,.12,.58,top_w=.10); s.head(.15); s.folds(); return s,None
