# SPDX-License-Identifier: AGPL-3.0-or-later
"""Stretches. Written like floor.py, with two rules of their own (docs/quality.md): t = 0 is the position before the stretch and t = 1 the stretch,
which is held; the colours mark the muscles that are stretched, not muscles that work."""
from legs2 import *
QF_=['rectus-femoris','vastus-lateralis','vastus-medialis']; SLOW=dict(down=2.3,low=3.4,up=2.1,high=.8)   # slowly in, held for two seconds, slowly out

def curl(s,i,*a):
    """Fingers of an open hand bent towards the palm: angles of the three bones. The drawn figure uses its hanging hand, see soft()."""
    s.relaxed=False
    if hasattr(s,'hand_'): s.hand_[i]['curl']=a
def soft(s):
    """Before the arm whose fingers lie round something: the drawn figure bends them as in a hanging hand."""
    s.relaxed=not hasattr(s,'hand_')

def wall(s,y,g=60,w=.38,h=1.70): s.box(g,A(0,y+.03,h/2),np.eye(3),A(w,.03,h/2),.004)
def yz(a): a=np.radians(a); return A(0,np.cos(a),np.sin(a))   # direction in the side plane: 0 = forward (towards the feet of who lies on the back), 90 = up
def flatleg(s,m,hip):
    """Leg stretched out on the floor by somebody on the back, toes up."""
    s.leg(m,A(m*.105,hip[1]+.850,.052),unit(A(m*.22,.22,1)),A(m*.05,0,1),up=unit(A(0,-1,.22)))
def bent(s,m,h,b,q,point=.0):
    """Leg in the side plane: thigh at b degrees from the floor, knee bent by q. Returns knee, thigh, shin and the front of the shin."""
    u=yz(b); f=yz(b-q); g=yz(b-q+90); k=h+u*.43; s.leg(m,k+f*.43,unit(g+f*point),None,up=unit(-f+g*point),kn=k); return k,u,f,g

@add('wallcalf','wall-calf-stretch','Allungamento del polpaccio al muro',right('gastrocnemius',helpers=('soleus',)),(86,5,(0,-.10,.85),2.0),(124,9,(0,-.10,.85),2.0),**SLOW)
def wallcalf(t):
    """Hands on the wall, the back leg almost straight with the heel down: the hips go forward until the calf pulls; the front knee bends."""
    s=S(); lean=mix(9,15,t); hy=mix(-.315,-.220,t); an=A(.10,-.640,.09); s.torso(A(0,hy,an[2]+np.sqrt(.853**2-(hy-an[1])**2)),upright(lean)); s.leg(1,an,Y,Y,up=Z); s.leg(-1,A(-.10,.010,.09),Y,A(-.05,1,.1))
    for m in(-1,1): s.arm(m,A(m*.205,.315-.026,1.285),A(m*.45,-.15,-1),Y,flat=unit(A(m*.08,0,1)))
    wall(s,.315); s.head(np.radians(lean)*.6); s.folds(); return s,None

@add('strapham','lying-hamstring-stretch','Allungamento dei femorali da sdraiato con cinghia',right(*HAM,helpers=('gastrocnemius',)),(60,10,(0,.05,.50),2.2),(118,18,(0,.05,.50),2.2),**SLOW)
def strapham(t):
    """On the back, a strap round the foot: the leg stays almost straight and comes up until the back of the thigh pulls; the other leg stays down."""
    s=S(); hip=A(0,0,.108); s.torso(hip,lying()); flatleg(s,-1,hip); h=hip+X*.088; k,u,f,g=bent(s,1,h,mix(48,82,t),9); an=k+f*.43; so=an+f*.092+g*.105; sm=(s.sho(-1)+s.sho(1))/2; d=unit(so-sm); H=[]
    for m in(-1,1): h_=A(m*.055,0,0)+sm+d*mix(.500,.360,t)+Z*.02; H.append(h_); s.arm(m,h_,A(m*1,.1,-.5),-X*m,bar=d)
    L,R_=H; P=[so-X*.062-f*.045,so-X*.050,so+X*.050,so+X*.062-f*.045]
    for j in range(4): elastic(s,122,[L+d*.0]+[p+g*(j-1.5)*.009 for p in P]+[R_],1.,.0055)
    for p,m in zip(H,(-1,1)): elastic(s,122,[p,p-d*.05,p-d*.09+A(m*.02,0,-.06)],1.,.0065)
    mat(s,-1.0,1.02,.42); s.head(.0,back=W(.041,.030)); s.folds(); return s,None

_u=lambda t,a,b:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
@add('quadstand','standing-quad-stretch','Allungamento del quadricipite in piedi',right('rectus-femoris',helpers=QF_[1:]),(86,5,(0,.05,.95),2.2),(122,9,(0,.05,.95),2.2),down=2.8,low=3.4,up=2.4,high=.8)
def quadstand(t):
    """One hand on the wall: the heel comes up behind, the hand of the same side takes the foot and brings the heel to the buttock, the knee stays beside the other one."""
    s=S(); hip=A(-.030*_u(t,0,.3),-.030,.940); s.torso(hip,upright(mix(1,-1,t)),rz(-12*_u(t,.2,.7))@upright(mix(2,0,t))); s.leg(-1,A(-.085,-.055,.09),unit(A(-.08,1,0)),Y); o,R=s.fr['pelvis']; h=o+R@A(.088,0,0)
    a=mix(4,3,_u(t,0,.6))-12*_u(t,.40,1); q=mix(14,152,_u(t,0,.92)); r=np.radians(a-q); f=A(0,np.sin(r),-np.cos(r)); g=A(0,np.cos(r),np.sin(r)); c=np.radians(mix(-10,58,_u(t,.22,.88)))
    k=h+A(0,np.sin(np.radians(a)),-np.cos(np.radians(a)))*.43; an=k+f*.43; toe=g*np.cos(c)+f*np.sin(c); up=g*np.sin(c)-f*np.cos(c); s.deck=-.12*_u(t,.0,.16); s.leg(1,an,toe,None,up=up,kn=k); s.deck=0.
    w=_u(t,.14,.92); p=an+toe*W(.074,.080)+up*W(.030,.028); q0=s.sho(1)+A(.085,.03,-.595); mid=s.sho(1)+unit(A(.10,-.40,-.95))*.56; hd=(1-w)**2*q0+2*w*(1-w)*mid+w*w*p+X*.103*np.sin(np.pi*_u(t,.30,1)); w=_u(t,.48,1); v=hd-s.sho(1); hd=s.sho(1)+v*(lambda x,L:-.010*np.logaddexp(-x/.010,-L/.010)/x)(np.linalg.norm(v),W(.568,.553)); soft(s); s.arm(1,hd,A(.35,-1,.2),unit(slerp(-X,unit(-up-X*.2),w)),flat=unit(slerp(-Z,unit(-X*.95+toe*.15),w))); curl(s,1,mix(8,46,w**2),mix(16,100,w**2),mix(22,130,w**2))
    y=.47; s.arm(-1,A(-.215,y-.026,1.30),A(-.4,-.1,-1),Y,flat=unit(A(-.08,0,1))); wall(s,y); s.head(); s.folds(); return s,None

@add('hipflexor','kneeling-hip-flexor-stretch','Allungamento dei flessori dell\'anca in ginocchio',right('rectus-femoris',helpers=('tensor-fasciae',)),(60,7,(0,.10,.62),1.75),(122,9,(0,.10,.62),1.75),**SLOW)
def hipflexor(t):
    """Right knee on the mat, left foot in front: trunk upright, the whole pelvis moves forward until the front of the hip pulls."""
    s=S(); k=A(.092,0,.047); a=np.radians(mix(-2,20,t)); h=k+A(0,np.sin(a),np.cos(a))*.4285; s.torso(h-X*.092,upright(mix(1,-5,t)),upright(mix(2,0,t))); kneel(s,1,k,.005); s.leg(-1,A(-.105,.545,.09),unit(A(-.06,1,0)),A(-.05,1,.6)); hips(s); mat(s,-.62,.86,.36); s.head(); s.folds(crunch=.2); return s,None

@add('figurefour','figure-four-stretch','Allungamento del gluteo da sdraiato (figura 4)',right(GL,helpers=('gluteus-medius',)),(58,12,(0,-.10,.40),1.9),(18,24,(0,-.10,.40),1.9),**SLOW)
def figurefour(t):
    """On the back, right ankle on the left thigh just below the knee: both hands behind the left thigh bring it towards the chest."""
    s=S(); hip=A(0,0,.097); s.torso(hip,lying(),lie(2)); b=mix(W(110,113),W(126,128),t); k,u,f,g=bent(s,-1,hip-X*.088,b,mix(91,97,t)); n=yz(b+90)
    an=k-u*.055+n*W(.112,.108)-X*.050; e=unit(an-(hip+X*.088)); s.leg(1,an,unit(u*.9+n*.35-X*.1),A(1,.05,.12),up=unit(X+n*.2))
    p=hip-X*.088+u*.205-n*W(.105,.100)
    for m in(-1,1): s.arm(m,p+X*(m*.045+.02)-n*(.012 if m>0 else 0),A(m*1,.1,.6) if m>0 else A(m*1,.1,-.7),n,flat=unit(-X*m+u*.15))
    mat(s,-1.0,.50,.42); s.head(.05,back=W(.030,.022)); s.folds(crunch=.3); return s,None

@add('kneechest','single-knee-to-chest','Ginocchio al petto da sdraiato',{**right(GL,),'erector-spinae':.5},(60,10,(0,.0,.32),2.1),(120,18,(0,.0,.32),2.1),**SLOW)
def kneechest(t):
    """On the back, both hands on the shin just below the knee: the thigh comes to the chest, the other leg stays stretched on the floor."""
    s=S(); hip=A(0,0,.108); s.torso(hip,lying(),lie(2)); flatleg(s,-1,hip); k,u,f,g=bent(s,1,hip+X*.088,mix(W(121,122),139,t),mix(W(114,117),134,t),.35)
    for m in(-1,1): s.arm(m,k+f*W(.070,.055)+g*W(.060,.055)+X*(m*.050-.012)+g*(.010 if m<0 else 0),A(m*1,.1,-.3),-g,flat=unit(-X*m+f*.25))
    mat(s,-1.0,1.02,.42); s.head(.05,back=W(.032,.024)); s.folds(crunch=.4*t); return s,None

@add('butterfly','butterfly-stretch','Allungamento a farfalla',M(['adductors'],[]),(28,14,(0,.12,.38),1.5),(-52,10,(0,.12,.38),1.5),**SLOW)
def butterfly(t):
    """Sitting, soles together, hands on the feet: the knees sink towards the floor and the trunk leans a little forward from the hips, back long."""
    s=S(); lean=mix(9,23,t); s.torso(A(0,-.02,W(.112,.106)),upright(lean)); z=mix(.62,.20,t)
    for m in(-1,1): s.leg(m,A(m*.072,.285,.062),unit(A(m*.10,1,.0)),A(m*1,.05,z),up=unit(A(m*1,-.10,.12))); soft(s); s.arm(m,A(m*.108,W(.350,.330),.082),A(m*1,-.5,.2),unit(A(-m*1,0,-.25)),flat=unit(A(-m*.12,1,-.15))); curl(s,0 if m<0 else 1,30,62,84)
    mat(s,-.42,.62,.62); s.head(np.radians(lean)*.6); s.folds(crunch=.3*t); return s,None

@add('greatstretch','worlds-greatest-stretch','World\'s greatest stretch',{**right('rectus-femoris'),'gluteus-maximus:L':.5,'pectoralis:L':.5,'obliques':.5},(-52,9,(0,.05,.55),2.0),(118,5,(0,.05,.55),2.0),down=2.6,low=3.0,up=2.3,high=.9)
def greatstretch(t):
    """A long lunge with the left foot in front, the hands on the floor on the two sides of it: the right hand stays, the left arm opens towards the ceiling and the eyes follow it."""
    s=S(); q=_u(t,0,1); hip=A(0,-.02,mix(.385,.375,q)); s.torso(hip,upright(mix(W(67,70),W(50,54),q))@rz(4*q),upright(mix(W(72,77),W(46,49),q))@rz(58*q)); s.leg(-1,A(-.115,.46,.09),unit(A(-.06,1,0)),A(-.25,1,.5)); toe,up,an=tiptoe(58,-.855); s.leg(1,an+X*.10,toe,A(.05,.25,-1),up=up)
    s.arm(1,A(.165,.455,.026),A(1,-.6,.1),-Z,flat=unit(A(.10,1,0))); sh=s.sho(-1); h0=A(-.325,W(.425,.420),.030); d0=unit(h0-sh); d1=unit(A(-1,.35,-.05)); d2=unit(A(-.28,-.06,1)); d=slerp(slerp(d0,d1,q),slerp(d1,d2,q),q); L=mix(np.linalg.norm(h0-sh),W(.588,.565),_u(t,.0,.85))*(1-W(.05,.04)*np.sin(np.pi*min(1.,t/.8))**2); n=slerp(-Z,unit(A(-.9,.45,-.25)),q); f=slerp(unit(A(-.05,1,0)),d,_u(t,.05,.45)); s.arm(-1,sh+d*L,A(-1,-.4,.1),n,flat=unit(f-n*(f@n)))
    mat(s,-1.02,.80,.42); headturn(s,50*q,mix(.35,-.12,q)); s.folds(crunch=.4); return s,None

# --- back, shoulders, arms
def headturn(s,q,pitch=0.):
    """The head turns by q degrees about the neck, positive to the left."""
    o,R=s.fr['torso']; Q=R@rz(q); c=A(0,-.022,.50); s.fr['torso']=(o+R@c-Q@c,Q); s.head(pitch); s.fr['torso']=(o,R)
def headtilt(s,q,pitch=0.):
    """The head leans towards one shoulder by q degrees, positive to the left."""
    o,R=s.fr['torso']; a=np.radians(-q); Q=R@np.array([[np.cos(a),0,np.sin(a)],[0,1,0],[-np.sin(a),0,np.cos(a)]]); c=A(0,-.022,.50); s.fr['torso']=(o+R@c-Q@c,Q); s.head(pitch); s.fr['torso']=(o,R)
def prone(a): a=np.radians(a); z=A(0,np.cos(a),np.sin(a)); return np.stack([X,np.cross(z,X),z],1)   # face down, head towards +y, raised by a degrees

@add('cat','cat-stretch','Posizione del gatto',M([ES],['trapezius','latissimus']),(68,8,(0,.12,.40),1.6),(142,16,(0,.12,.40),1.6),**SLOW)
def cat(t):
    """On hands and knees: the pelvis tucks under, the back goes up into an arch and the head hangs."""
    s=S(); e=0 if hasattr(s,'hand_') else 1; hip=A(0,mix(-.005,.055,t),mix(.475,W(.480,.489),t)+.018*e); s.torso(hip,prone(mix(13,62,t)),prone(mix(14,-8,t)+5*e))   # the drawn figure has no shoulder blades that reach: a little higher
    for m in(-1,1): kneel(s,m,A(m*.092,.003,.043),.006); s.arm(m,A(m*.190,.490,.026),A(m*.35,-1,0),-Z,flat=Y)
    mat(s,-.66,.78,.42); s.head(mix(.12,-.68,t)); s.folds(crunch=t); return s,None

@add('childpose','childs-pose','Posizione del bambino',M([ES,'latissimus'],[GL,'teres-major','trapezius']),(66,9,(0,.05,.32),1.7),(142,22,(0,.05,.32),1.7),**SLOW)
def childpose(t):
    """From hands and knees the hips go back to the heels, the chest sinks between the thighs, the arms stay stretched in front."""
    s=S(); a=np.radians(mix(2,66,t)); k=A(0,0,.045); hip=k+A(0,-np.sin(a),np.cos(a))*.4285; s.torso(hip,prone(mix(13,4,t)),prone(mix(14,-9,t)))
    for m in(-1,1): s.leg(m,A(m*mix(.115,.075,t),-.4285,mix(.050,.060,t)),unit(A(-m*.15,-.927,-.33)),A(0,.6,-1),up=A(0,.375,-.927),kn=A(m*.165,0,.045)); s.arm(m,A(m*.195,mix(W(.590,.535),W(.668,.680),t),.026),A(m*.5,-1,.3),-Z,flat=Y)
    mat(s,-.66,.86,.42); s.head(mix(.12,.02,t)); s.folds(crunch=.6*t); return s,None

@add('kneeacross','lying-knee-across-body','Torsione da sdraiato con ginocchio incrociato',{**right(GL,helpers=('gluteus-medius',)),'erector-spinae':.5,'obliques':.5},(22,24,(0,-.05,.30),2.1),(126,24,(0,-.05,.30),2.1),**SLOW)
def kneeacross(t):
    """On the back: the opposite hand guides the bent right knee across the body towards the floor, both shoulders stay down, the right arm is stretched to the side."""
    s=S(); w=np.radians(mix(8,56,t)); w2=np.radians(mix(8,76,t)); T=np.array([[np.cos(w),0,np.sin(w)],[0,1,0],[-np.sin(w),0,np.cos(w)]]); T=T.T if (T@Z)[0]>0 else T; R=T@lying(); hip=A(-.02*t,0,mix(.108,.142,t)); c=lie(-4*t); T=T@np.array([[np.cos(w2-w),0,-np.sin(w2-w)],[0,1,0],[np.sin(w2-w),0,np.cos(w2-w)]]); s.torso(hip,R,c); flat_=hip+R@A(-.088,0,0)
    h=hip+R@A(.088,0,0); u=T@yz(mix(112,92,t)); f=T@yz(mix(8,-3,t)); k=h+u*.43; g=T@yz(mix(98,87,t)); s.leg(1,k+f*.43,unit(g+f*.3),None,up=unit(-f+g*.3),kn=k); s.leg(-1,A(-.10,.850,.055),unit(A(-.22-.5*t,.22,1)),unit(A(-.1-.4*t,0,1)),up=unit(A(0,-1,.22)))
    p=k-u*.050+T@X*.030+(T@Z)*.05; s.arm(-1,p,A(-1,.5,1),-(T@X),flat=unit(f*.6+u*.5)); q=s.sho(1); s.arm(1,q+unit(A(1,.12,-.10))*.600,A(.2,1,-.4),Z,flat=unit(A(1,.10,-.03))); mat(s,-1.0,1.02,.60); s.head(.0,back=W(.041,.030)); s.folds(crunch=.2); return s,None

@add('crossshoulder','cross-body-shoulder-stretch','Allungamento della spalla con braccio incrociato',right('deltoid-post',helpers=('infraspinatus','teres-major')),(28,6,(0,.05,1.25),1.35),(140,10,(0,.05,1.25),1.35),**SLOW)
def crossshoulder(t):
    """The right arm lies across the chest, almost straight; the left forearm behind it brings it closer. The shoulder stays low, the trunk does not turn."""
    s=S(); stand(s,.10,8,.0,1); sh=s.sho(1); a=np.radians(mix(13,40,t)); d=unit(A(-np.sin(a),np.cos(a),.14)); kk=W(.965,.945); el=sh+d*UPPER*kk; f=unit(d+A(0,W(.24,.36),.03)); s.arm(1,el+f*FORE*kk,None,unit(np.cross(Z,d)),flat=f,el=el)
    c=el+f*.03+unit(np.cross(d,Z))*-.0; n=unit(np.cross(Z,d)); n=n if n[1]<0 else -n; p=el-d*.045-n*W(.060,.050); w=s.sho(-1); e=ik(w,p+Z*.05-A(0,0,.10),UPPER,FORE,A(-.7,.4,-.8)); s.arm(-1,p,A(-.7,.5,-1),n,flat=unit(-d+Z*.22-n*((-d+Z*.22)@n))); s.head(); s.folds(); return s,None

@add('ohtriceps','overhead-triceps-stretch','Allungamento dei tricipiti sopra la testa',right('triceps',helpers=('latissimus','teres-major')),(30,6,(0,.0,1.40),1.45),(146,8,(0,.0,1.40),1.45),**SLOW)
def ohtriceps(t):
    """The right elbow points to the ceiling, the hand hangs behind the neck; the left hand on the elbow brings it a little further behind the head."""
    s=S(); stand(s,.10,8,.0,0); sh=s.sho(1); a=np.radians(mix(26,18,t)); b=np.radians(mix(11,W(1,4),t)); d=unit(A(np.sin(a),np.sin(b),np.cos(a))); el=sh+d*UPPER; fx=np.radians(mix(58,38,t)); b_=A(-.42,-.90,0); b_=unit(b_-d*(b_@d)); f=-d*np.cos(fx)+b_*np.sin(fx); s.arm(1,el+f*FORE,None,unit(A(0,1,-.4)),flat=unit(f+A(-.15,0,-.1)),el=el)
    n=unit(A(.45,-.70,.60)); p=el+n*.034-A(.012,0,0); soft(s); s.arm(-1,p,A(-1,-.5,.5),-n,flat=unit(A(.80,-.15,-.58))); curl(s,0,48,100,132); s.head(-.50); s.folds(); return s,None

@add('doorchest','doorway-chest-stretch','Allungamento dei pettorali allo stipite della porta',M(['pectoralis'],['deltoid-ant']),(-40,7,(0,.05,1.0),2.2),(-138,8,(0,.05,1.0),2.2),**SLOW)
def doorchest(t):
    """Forearms on the two sides of a door, elbows at the height of the shoulders: the body goes forward through it until the chest pulls, without arching the back."""
    s=S(); hy=mix(-.115,.095,t); lean=mix(1,5,t); an=A(.10,-.335,.09); hz=an[2]+np.sqrt(.853**2-(hy-an[1])**2); s.torso(A(0,hy,hz),upright(lean)); s.leg(1,an,Y,Y,up=Z); s.leg(-1,A(-.10,.125,.09),Y,A(-.05,1,.1)); x=.425; yw=.045; zz=1.37
    for i,m in enumerate((-1,1)): sh=s.sho(m); dy,dz=yw-W(.066,.040)-sh[1],zz-sh[2]; el=sh+A(m*np.sqrt(UPPER**2-dy*dy-dz*dz),dy,dz); h=el+unit(A(0,.02,1))*FORE; s.arm(m,h,None,Y,flat=unit(A(-m*.02,.0,1)),el=el); s.box(60+i,A(m*(x+.045),yw+.055,1.0),np.eye(3),A(.085,.055,1.0),.004)
    s.box(62,A(0,yw+.055,2.04),np.eye(3),A(x+.130,.055,.04),.004); s.head(); s.folds(); return s,None

@add('sideneck','side-neck-stretch','Allungamento laterale del collo',right('trapezius'),(14,6,(0,.0,1.30),1.25),(166,8,(0,.0,1.30),1.25),**SLOW)
def sideneck(t):
    """The head leans to the left, the left hand only rests on it; the right shoulder stays low."""
    s=S(); stand(s,.10,8,.0,0); q=mix(6,36,t); headtilt(s,q); c,H=s.fr['head']; v=unit(A(.72,.02,.70)); p=c+H@v*W(.110,.112); soft(s); s.arm(-1,p,A(-1,.1,.4),-H@v,flat=unit(H@A(.68,.0,-.74))); curl(s,0,44,72,90); hangs(s,1,.13,.05); s.folds(); return s,None

@add('forearmstretch','kneeling-forearm-stretch','Allungamento degli avambracci in ginocchio',M(['forearm-flexors'],[]),(66,9,(0,.10,.42),1.6),(142,14,(0,.10,.42),1.6),**SLOW)
def forearmstretch(t):
    """On hands and knees, palms down and fingers towards the knees: with straight arms the hips go slowly back until the inside of the forearms pulls."""
    s=S(); a=np.radians(mix(-4,24,t)); k=A(0,0,.045); hip=k+A(0,-np.sin(a),np.cos(a))*.4285; s.torso(hip,prone(mix(12,W(17,25),t)),prone(mix(12,W(17,25),t)))
    for m in(-1,1): kneel(s,m,k+X*m*.092,.005); s.arm(m,A(m*.215,.260,.026),A(m*.3,1,0),-Z,flat=unit(A(m*.12,-1,0)))
    mat(s,-.66,.72,.42); s.head(.10); s.folds(); return s,None
