# SPDX-License-Identifier: AGPL-3.0-or-later
"""More exercises with a barbell, dumbbells and a kettlebell. Written like common.py: one function of t per exercise, 0 = start, 1 = end."""
from cables import *
from common import *
from cardio import bump, ground

def floor_leg(by,dy,lean,legs,w,ay):
    """Hips and bar height of a pull with straight arms and a wide stance: like hinge(), but the ankles are w from the middle."""
    R=upright(lean); c=R@A(0,0,.462); hy=by+dy-c[1]; hz=.09+np.sqrt(legs**2-(hy-ay)**2-(w-.088)**2); return A(0,hy,hz),R,hz+c[2]-np.sqrt(ARM_**2-dy**2-(SG-.193)**2)
SG,SW_,SY=.225,.37,-.045   # half grip, half stance, depth of the ankles
_sq=np.linspace(0,1,9); _sbar=np.array([.015,.032,.040,.0505,.065,.065,.065,.069,.082] if WOMAN else [.018,.030,.037,.043,.057,.060,.070,.076,.092])   # the bar starts over the middle of the foot and slides along shins and thighs
_sl=curve([0,.25,.5,.75,1],[50,48,38.5,18,-2]); _sb=curve(_sq,_sbar); _sd=curve(_sq,curve([0,.4,1],[.074,.063,-.075])(_sq)-_sbar); _sr=curve([0,.25,.5,1],[0,.33,.68,1])
_slow=brentq(lambda q:floor_leg(_sb(0),_sd(0),_sl(0),q,SW_,SY)[2]-.225,.45,.82)
@add('sumo','sumo-deadlift','Stacco sumo',M([GL,QUAD,'adductors'],[HAM,ES,'trapezius',FA]),(-24,8,(0,0,.86),2.2),(-150,10,(0,0,.86),2.2),**UPW)
def sumo(t):
    """Feet wide, toes out, the hands inside the knees: the back stays more upright than in the usual deadlift and the knees follow the toes."""
    s=S(); by=float(_sb(t)); hip,R,bz=floor_leg(by,_sd(t),_sl(t),_slow+(.855-_slow)*_sr(t),SW_,SY); s.torso(hip,R); bar=A(0,by,bz); s.barbell(bar); o=np.radians(40)
    for m in(-1,1): toe=A(m*np.sin(o),np.cos(o),0); s.leg(m,A(m*SW_,SY,.09),toe,toe+Z*.02); s.arm(m,bar+X*m*SG,A(m*.4,-1,0),-Y)
    s.head(np.radians(max(_sl(t),0))*.35); s.folds(crunch=(1-t)*.5); return s,None

@add('dbfly','dumbbell-fly','Croci con manubri',M(['pectoralis'],['deltoid-ant']),(-40,20,(0,-.2,.6),2.0),(-150,28,(0,-.2,.6),2.0))
def dbfly(t):
    """The elbows keep the same slight bend: the arms open like a hug until the chest stretches, hands in line with the middle of the chest."""
    s=S(); top=.45; hip=A(0,0,top+.112); s.torso(hip,lying()); s.bench(top,-.80,.10); a=np.radians(mix(-7,91,t))
    for i,m in enumerate((-1,1)):
        d=unit(A(m*np.sin(a),mix(.06,.17,t),np.cos(a))); n=A(-m*np.cos(a),0,np.sin(a)); n=unit(n-d*(n@d)); h=s.sho(m)+d*.598; s.leg(m,A(m*.30,.40,.09),unit(A(m*.42,1,0)),A(m*.25,.6,1))
        s.arm(m,h,-n+Y*.12,n,bar=unit(np.cross(d,n))); s.dumbbell(110+5*i,h,unit(np.cross(d,n)))
    s.head(-.20,back=.004); s.folds(); return s,None

@add('frontraise','dumbbell-front-raise','Alzate frontali con manubri',M(['deltoid-ant'],['deltoid-lat','pectoralis','serratus','trapezius']),(-52,7,(0,.15,1.),2.1),(-128,9,(0,.15,1.),2.1),down=1.2,up=1.9,low=.35,high=.35)
def frontraise(t):
    """Trunk still, elbows a little bent: the arms rise in front up to the height of the shoulders."""
    s=S(); stand(s,.13,12,-.045,1); a=np.radians(mix(22,91,t)); d=A(0,np.sin(a),-np.cos(a)); n=A(0,-np.cos(a),-np.sin(a))
    for i,m in enumerate((-1,1)): h=s.sho(m)+unit(d+X*m*mix(.02,.025,t))*.614; s.arm(m,h,A(m*1,0,0)+n*.3,n); s.dumbbell(110+5*i,h,X)
    s.head(); s.folds(); return s,None

@add('arnold','arnold-press','Arnold press',M(['deltoid-ant','deltoid-lat'],['triceps','trapezius','serratus']),(-28,8,(0,.05,1.),2.0),(-140,10,(0,.05,1.),2.0),down=1.4,up=1.9,low=.35,high=.35)
def arnold(t):
    """From in front of the shoulders with the palms towards the face, the elbows open to the sides while the palms turn forward, then the arms go up."""
    s=S(); Rt=upright(-10); hip=A(0,0,.600); s.torso(hip,Rt); q=t; f=np.pi*np.clip(t/.72,0,1); f=f if t>=.72 else np.pi*(lambda u:u*u*(3-2*u))(t/.72)
    for i,m in enumerate((-1,1)):
        s.leg(m,A(m*.20,.46,.09),unit(A(m*.25,1,0)),A(m*.35,1,.4)); d0,d1,d2=unit(A(m*.12,.66,-.74)),unit(A(m*.86,.50,.05)),unit(A(m*.07,.04,1)); d=slerp(slerp(d0,d1,q),slerp(d1,d2,q),q); e=s.sho(m)+d*UPPER
        h=e+unit(A(-m*.12*np.sin(np.pi*q)+m*.02,mix(.10,.0,q),1))*(ARM_-UPPER); n=A(-m*np.sin(f),-np.cos(f),0); ax=A(np.cos(f),-m*np.sin(f),0); s.arm(m,h,A(m*.7,.4,-1),n,bar=ax,el=e); s.dumbbell(110+5*i,h,ax)
    b=Rt[:,2]; moves.adjustable_bench(s,hip-Rt[:,1]*.110+b*((.110*Rt[2,1]-.104)/b[2]),b,.36,.80); s.head(.06); s.folds(crunch=.2); return s,None

@add('inccurl','incline-dumbbell-curl','Curl su panca inclinata',M(['biceps'],['brachialis',FA]),(-58,9,(0,0,.8),2.0),(-122,12,(0,0,.8),2.0),down=1.2,up=2.0,low=.3,high=.35)
def inccurl(t):
    """Leaning back on the bench the arms hang straight down behind the trunk and stay there: only the forearms move. The palms face each other until the weights are past the thighs, then they turn up."""
    s=S(); Rt=upright(55-90); hip=A(0,0,.565); s.torso(hip,Rt); f=Rt[:,1]; b=Rt[:,2]; a=np.radians(mix(9,124 if WOMAN else 133,t)); d=A(0,np.sin(a),-np.cos(a)); n=A(0,np.cos(a),np.sin(a)); w=mix(-5,6,t); q=np.clip((t-.62)/.36,0,1); q=np.pi/2*(1-q*q*(3-2*q))
    for i,m in enumerate((-1,1)):
        s.leg(m,A(m*.17,.50,.09),unit(A(m*.18,1,0)),A(m*.1,.8,1)); e=s.sho(m)+unit(A(m*.285,.02,-1))*UPPER; d1=unit(d+X*m*.15); pn=n*np.cos(q)-X*m*np.sin(q); pn=unit(pn-d1*(pn@d1)); ax=unit(np.cross(pn,d1)); ax=ax*(1 if ax@(X*np.cos(q)+n*m*np.sin(q))>0 else -1)
        h=s.wrist(m,e,d1,pn,w,ax); s.arm(m,h,palm=pn,el=e,bend=w,bar=ax); s.dumbbell(110+5*i,h,ax)
    moves.adjustable_bench(s,hip-f*.110+b*((.110*Rt[2,1]-.104)/b[2]),b,.42,.80); s.head(-.04,back=.03); s.folds(crunch=.2); return s,None

CONC=(.345,.080 if not WOMAN else .056)   # where along the thigh, how far from its middle
@add('conccurl','concentration-curl','Curl concentrato',{'biceps:R':1,'brachialis:R':.5,'brachioradialis:R':.5,'forearm-flexors:R':.5},(-26,8,(0,.15,.65),1.7),(-78,14,(0,.15,.65),1.7),down=1.2,up=2.0,low=.3,high=.35)
def conccurl(t):
    """Seated, the back of the right arm rests on the inside of the thigh: the upper arm stays still, only the elbow bends."""
    s=S(); top=.45; hip=A(0,-.12,top+.077); R=rz(-4)@upright(53); s.torso(hip,rz(-2)@upright(36),R); s.box(40,A(0,-.16,top-.035),np.eye(3),A(.55,.150,.035),.012)
    for i,m in enumerate((-1,1)): s.tube(41+i,A(m*.40,-.16,top-.07),A(m*.40,-.16,.03),.026); s.tube(43+i,A(m*.40,-.36,.03),A(m*.40,.04,.03),.028,Z); toe=unit(A(m*.55,1,0)); s.leg(m,A(m*.36,.27,.09),toe,A(m*.55,.8,.5))
    s.tube(45,A(-.40,-.16,.16),A(.40,-.16,.16),.020,Z)
    sr=s.sho(1); h0,k=s.fr['leg1'][:2]; u=unit(k-h0); side=unit(np.cross(Z,u)); p=h0+u*CONC[0]+side*CONC[1]; r=np.hypot(*(p-sr)[:2]); e=A(p[0],p[1],sr[2]-np.sqrt(UPPER**2-r*r))   # the elbow leans on the inside of the thigh
    a=np.radians(mix(17,118,t)); d=unit(A(-.28,np.sin(a),-np.cos(a))); n=unit(np.cross(X,d)); w=mix(-5,6,t); h=s.wrist(1,e,d,n,w,X); s.arm(1,h,palm=n,el=e,bend=w); s.dumbbell(110,h,X)
    kl=s.fr['leg0'][1]; hl=s.fr['leg0'][0]; u=unit(kl-hl); up=unit(Z-u*(Z@u)); s.arm(-1,mix(hl,kl,.80)+up*.092,A(-1,-.3,-.1),-up,flat=u); s.head(.20); s.folds(crunch=.7); return s,None

@add('uprow','upright-row','Tirate al mento',M(['deltoid-lat','trapezius'],['deltoid-ant','deltoid-post',ARMF]),(-32,7,(0,0,1.),2.1),(-146,9,(0,0,1.),2.1),down=1.2,up=1.9,low=.35,high=.35)
def uprow(t):
    """Hands wider than the shoulders; the bar rises close to the body and stops when the elbows are as high as the shoulders."""
    s=S(); stand(s,.13,12,.0,1); s.lift=.018*t; g=.315; sh=s.sho(1); lo=A(0,.128,sh[2]-np.sqrt(ARM_**2-(g-.193)**2-(.128-sh[1])**2)); hi=A(0,.172,sh[2]-.312); bar=mix(lo,hi,t)+Y*.018*np.sin(np.pi*t); s.barbell(bar,r=.16,half=.022,inner=.60,sleeve=.24)
    for m in(-1,1): s.arm(m,bar+X*m*g,A(m*1,mix(-.5,.0,t),mix(.05,.9,t)),-Y)
    s.head(); s.folds(); return s,None

@add('decline','decline-bench-press','Panca declinata con bilanciere',M(['pectoralis'],['triceps','deltoid-ant']),(-52,16,(0,-.1,.6),2.3),(-126,20,(0,-.1,.6),2.3))
def decline(t):
    """Head lower than the hips by about 15 degrees, legs hooked under the rollers; the bar touches the lower chest and ends above the shoulders."""
    s=S(); R=upright(-105); hip=A(0,0,.665); s.torso(hip,R); b=R[:,2]; f=R[:,1]; sh=s.sho(1)*A(0,1,1); u=1-t; lo=sh+f*.1335-b*.172; hi=sh+A(0,.02,.604); bar=A(0,lo[1]+(hi[1]-lo[1])*u**.8,mix(hi[2],lo[2],t)); s.barbell(bar); g=.350
    for m in(-1,1):
        s.arm(m,bar+X*m*g,A(m*.60,.42*t+.35*u,-1.0*t-.25*u),Y); q=np.radians(-24); toe=A(0,np.cos(q),np.sin(q)); s.leg(m,A(m*.13,.560,.365),toe,A(m*.1,.5,1),up=A(0,-np.sin(q),np.cos(q)))
    c=hip-f*.112; s.box(40,c+b*.36-f*.035,np.stack([X,f,b],1),A(.145,.035,.44),.012); s.tube(41,c+b*.70-f*.08,c-b*.10-f*.08,.028); e=A(0,.30,0); k=s.fr['leg1'][1]; p=k-Y*.004-Z*.098
    s.tube(42,A(0,-.62,.03),A(0,.62,.03),.030,Z); lo_=c+b*.55-f*.08; s.tube(43,lo_,A(0,lo_[1],.03),.028); top_=c-b*.06-f*.08; s.tube(44,top_,A(0,top_[1],.03),.030)
    for i,y in enumerate((-.62,.62)): s.tube(45+i,A(-.27,y,.03),A(.27,y,.03),.030,Z)
    p=A(0,k[1]-.103,k[2]-.130); r=A(0,s.fr['leg1'][2][1]+.047,.455); s.cyl(47,p-X*.24,p+X*.24,.050,.012); s.cyl(48,r-X*.24,r+X*.24,.045,.012); s.tube(49,A(0,p[1],.03),A(0,p[1],p[2]),.026); s.tube(50,A(0,p[1],r[2]+.0),A(0,r[1],r[2]),.020,Z)
    s.head(-.20,back=.004); s.folds(); return s,None

_R=lambda p,h:{**{k+':R':1 for k in p},**{k+(':R' if k!='erector-spinae' else ''):.5 for k in h}}
@add('slrdl','single-leg-romanian-deadlift','Stacco rumeno a una gamba',_R(['gluteus-maximus','biceps-femoris','semitendinosus'],['gluteus-medius','adductors','erector-spinae']),(62,8,(0,-.15,.8),2.4),(-132,10,(0,-.15,.8),2.4))
def slrdl(t):
    """Standing on the right leg, knee soft: trunk and left leg tip together like a seesaw, hips level, the weight close to the leg that works."""
    s=S(); lean=mix(4,70,t); hy=mix(-.03,-.195,t); x0=-.060; ch=mix(.850,.822,t); ay=-.055; ax_=-.080; hz=.09+np.sqrt(ch**2-(hy-ay)**2-(.088+x0-ax_)**2); R=upright(lean); hip=A(x0,hy,hz); s.torso(hip,R); s.leg(1,A(ax_,ay,.09),unit(A(.10,1,0)),unit(A(.10,1,0)))
    h=hip+R@A(-.088,0,0); a=np.radians(mix(9,76,t)); L=mix(.815,.845,t); an=h+A(-.03*(1-t),-np.sin(a),-np.cos(a))*L; p=a+np.radians(mix(-2,14,t)); toe,up=A(0,np.cos(p),-np.sin(p)),A(0,np.sin(p),np.cos(p)); q=np.clip(t/.45,0,1); s.deck=(an-up*.09+toe*.13)[2]-.075+.03*(1-q*q*(3-2*q)); s.leg(-1,an,toe,A(-.05,np.cos(a),-np.sin(a)),up=up); s.deck=0.
    sl=s.sho(-1); hx=mix(sl[0]-(.102 if WOMAN else .084),-.225,np.clip((t-.2)/.8,0,1)**2*(3-2*np.clip((t-.2)/.8,0,1))); dy=mix(.02,-.13,t); h1=A(hx,sl[1]+dy,sl[2]-np.sqrt(ARM_**2-(hx-sl[0])**2-dy**2)); s.arm(-1,h1,A(-.3,-1,.0),X,bar=Y); s.dumbbell(110,h1,Y)
    s.relaxed=True; sr=s.sho(1); w=A(mix(.16,.34,t),mix(.08,.05,t),-1); s.arm(1,sr+unit(w)*.60,A(.5,-1,0),unit(A(-1,0,-.1)),flat=unit(w)); s.head(np.radians(lean)*.22); s.folds(); return s,None

BOX=.36
_px=curve([0,.2,.36,.46,.60,.76,.90,1,1.1],[-.475,-.487,-.490,-.430,-.270,-.120,-.065,-.055,-.055]); _pz=curve([0,.08,.16,.32,.46,.60,.76,.90,1,1.1],[0,.020,.062,.225,.410,.470,.430,.377,.36,.36]); _pp=curve([0,.15,.32,.60,.76,1],[-14,-26,-37,-13,-3,0])
@add('stepup','dumbbell-step-up','Salita sul gradino con manubri',_R(['vastus-lateralis','vastus-medialis','rectus-femoris','gluteus-maximus'],['biceps-femoris','semitendinosus','adductors','gluteus-medius','soleus']),(58,8,(0,-.15,1.),2.5),(128,10,(0,-.15,1.),2.5),down=1.4,up=1.9,low=.4,high=.35)
def stepup(t):
    """The whole right foot is on the box and does the work: the left one only follows and lands beside it."""
    s=S(); hy=float(curve([0,.15,.34,.6,1],[-.215,-.180,-.128,-.072,-.030])(t)); q=np.clip((t-.04)/.96,0,1); hz=mix(.905,BOX+.945,q*q*(3-2*q)*.5+q*.5); lean=float(curve([0,.2,.4,.7,1],[15,25,23,11,2])(t)); hx=.070*float(curve([0,.25,.45,.8,1],[0,.7,1,.75,0])(t)); s.torso(A(hx,hy,hz),upright(lean)); s.leg(1,A(.10,-.055,BOX+.09),unit(A(.12,1,0)),unit(A(.12,1,0)))
    y,z,p=float(_px(t)),float(_pz(t)),float(_pp(t)); toe,up,an=ground(p,y,z); q=np.clip(t/.34,0,1); s.deck=z-.075+.03*(1-q*q*(3-2*q)); s.leg(-1,an-X*.10,toe,A(-.10,1,.1),up=up); s.deck=0.   # the toes let go of the floor little by little
    for i,m in enumerate((-1,1)): h=s.sho(m)+A(m*(.114+(.022 if WOMAN and m<0 else 0)*np.sin(np.pi*t)**2),.015,-.609); s.arm(m,h,A(0,-1,0),-X*m,bar=Y); s.dumbbell(110+5*i,h,Y)
    s.box(42,A(0,.045,BOX-.02),np.eye(3),A(.30,.235,.020),.006); s.box(41,A(0,.045,(BOX-.04)/2),np.eye(3),A(.27,.205,(BOX-.04)/2),.004); s.head(np.radians(lean)*.4); s.folds(); return s,None

def kettlebell(s,h,u,ax,g=90,r=.098,neck=.050):
    """h: middle of the handle, u: from the handle to the ball, ax: along the handle."""
    c=h+u*(neck+r); s.ell(g,c,np.stack([ax,np.cross(u,ax),u],1),A(r,r,r*.97)); Q=[(-.066,.108),(-.086,.060),(-.088,.030),(-.080,.009),(-.062,0),(.062,0),(.080,.009),(.088,.030),(.086,.060),(.066,.108)]; P=[h+ax*x+u*y for x,y in Q]; [s.cone(g+1,a,b,.0155,.0155) for a,b in zip(P,P[1:])]; [s.ell(g+1,q,np.eye(3),(.0158,)*3) for q in P[1:-1]]
_kl=curve([0,.18,.45,.70,1],[66,58,31,5,-3]); _ka=curve([0,.18,.45,.70,1],[-38,-28,7,42,80]); _kh=curve([0,.18,.45,.70,1],[-.310,-.275,-.115,-.010,.010]); _kc=curve([0,.18,.45,.70,1],[.765,.777,.822,.850,.855])
@add('kbswing','kettlebell-swing','Swing con kettlebell',M([GL,HAM],[ES,QUAD,'deltoid-ant',FA]),(-60,7,(0,.1,.95),2.4),(-128,9,(0,.1,.95),2.4),timeline=[[0,0],[.90,1],[1.85,0]])
def kbswing(t):
    """A hinge, not a squat: the hips go back and snap forward, and that throws the weight up to the chest; the arms are only a rope."""
    s=S(); w=.276; ay=-.055; hy=float(_kh(t)); hz=.09+np.sqrt(float(_kc(t))**2-(hy-ay)**2-(w-.088)**2); lean=float(_kl(t)); R=upright(lean); s.torso(A(0,hy,hz),R); o=np.radians(20)
    for m in(-1,1): toe=A(m*np.sin(o),np.cos(o),0); s.leg(m,A(m*w,ay,.09),toe,toe+X*m*.32)
    a=np.radians(float(_ka(t))); d=A(0,np.sin(a),-np.cos(a)); n=A(0,-np.cos(a),-np.sin(a)); sh=s.sho(1)*A(0,1,1); h=sh+d*mix(.606,.603,t); lag=np.radians(float(curve([0,.45,1],[-10,-6,6])(t))); k=A(0,np.sin(a+lag),-np.cos(a+lag))
    for m in(-1,1): s.arm(m,h+X*m*.043,A(m*1,0,0)-n*.4,n)
    kettlebell(s,h,k,X); s.head(np.radians(max(lean,0))*.40); s.folds(crunch=(1-t)*.4); return s,None

FT=.62; F0,F1=.27,-.29; STEP=(F0-F1)/FT   # the foot is on the ground for FT of the cycle and goes back with it
_fp=[0,.08,.36,FT]; _fv=[14,0,0,-38]
@add('farmer','farmers-walk','Camminata del contadino',M(['trapezius',FA],['obliques',ES,'gluteus-medius',QUAD,'soleus','gastrocnemius']),(40,7,(0,0,.9),2.2),(140,9,(0,0,.9),2.2),cyclic=True,timeline=[[0,0],[1.02,1]])
def farmer(t):
    """Short steady steps with a heavy weight in each hand: tall trunk, shoulders level, the arms hang still."""
    s=S(); tw=np.radians(4)*np.cos(TAU_*t); rq=lambda w:np.array([[np.cos(w),-np.sin(w),0],[np.sin(w),np.cos(w),0],[0,0,1.]]); hz=.925-.012*np.cos(2*TAU_*(t-.06)); s.torso(A(.012*np.cos(TAU_*(t-.31)),0,hz),rq(tw)@upright(3),upright(3))
    for m,p in((1,t%1),(-1,(t+.5)%1)):
        if p<FT: y=mix(F0,F1,p/FT); pit=float(PIT(p)); lift=0
        else: v=(p-FT)/(1-FT); y=float(SWY(p)); pit=float(PIT(p)); lift=.040*np.sin(np.pi*v)**1.5
        toe,up,an=ground(pit,y,lift+.014*bump(p,.50,FT,.74)); s.leg(m,an+X*m*.085,toe,Y,up=up)
    for i,m in enumerate((-1,1)): h=s.sho(m)+A(m*(.085+.013*WOMAN),.012+.012*m*np.cos(TAU_*t),-.614); s.arm(m,h,A(0,-1,0),-X*m,bar=Y); s.dumbbell(110+5*i,h,Y,r=.110)
    s.box(60,A(0,0,-.012),np.eye(3),A(.36,.72,.010),.004); k=0
    for j in range(-3,4):
        y=j*STEP/3-STEP*t+0.; y=(y+STEP*7/6)%(STEP*7/3)-STEP*7/6; a,b=max(y-.020,-.70),min(y+.020,.70)
        if b-a>.004: s.cyl(61+j+3,A(-.33,(a+b)/2,-.004),A(.33,(a+b)/2,-.004),.0085)
    s.head(-.02); s.folds(); return s,None
from scipy.interpolate import CubicHermiteSpline
TAU_=2*np.pi; PIT=curve([a+n for n in(-1,0,1) for a in _fp+[.74,.90]],(_fv+[-22,12])*3); SWY=CubicHermiteSpline([FT,1.],[F1,F0],[-STEP,-STEP])

@add('chestdip','chest-dip','Dip per il petto',M(['pectoralis'],['deltoid-ant','triceps']),(-62,6,(0,.05,1.1),2.5),(-132,8,(0,.05,1.1),2.5),down=1.9,low=.35,up=1.2,high=.45)
def chestdip(t):
    """The trunk leans well forward from the first moment and the elbows go a little out to the sides: that is what makes it a dip for the chest and not for the triceps."""
    s=S(); zb=1.30; g=.285; dz=mix(.610,.345,t); lean=mix(16,38,t); R=upright(lean); sh=A(0,mix(.050,.235,t),zb+dz); s.torso(sh-R@A(0,0,.462),R); hip=s.fr['pelvis'][0]
    for m in(-1,1): s.leg(m,hip+A(m*.055,mix(-.24,-.30,t),mix(-.75,-.72,t)),A(0,.6,-.8),Y,up=A(0,.8,.6)); s.arm(m,A(m*g,.02,zb),A(m*mix(.30,.55,t),-1,-.05),-X*m,bar=Y)
    station(s,.66,-1,out=.31,gd=g); s.head(np.radians(lean)*.55); s.folds(); return s,None

_sy=curve([0,.10,.24,.42,.62,.82,1],[.077 if WOMAN else .091,.112,.132,.132,.100,.050,.014])
@add('seatbb','seated-barbell-press','Lento avanti da seduto con bilanciere',M(['deltoid-ant','deltoid-lat'],['triceps','trapezius','serratus']),(-34,8,(0,.1,1.),2.4),(-128,10,(0,.1,1.),2.4),down=1.3,low=.45,up=2.0,high=.4)
def seatbb(t):
    """Seated with a steep backrest: the bar starts on the front of the shoulders, goes round the chin and ends above the shoulders."""
    s=S(); lean=-10; Rt=upright(lean); hip=A(0,0,.600); s.torso(hip,Rt); sh=s.sho(1); bar=A(0,sh[1]+float(_sy(t)),sh[2]+mix(.045,.612 if WOMAN else .621,t)); s.barbell(bar); s.arm(1,bar+X*.29,A(mix(.20,.42,t),mix(.60,.42,t),-1+.5*t),Y); s.arm(-1,bar-X*.29,A(-mix(.20,.42,t),mix(.60,.42,t),-1+.5*t),Y)
    for m in(-1,1): s.leg(m,A(m*.20,.46,.09),unit(A(m*.25,1,0)),A(m*.35,1,.4))
    b=Rt[:,2]; moves.adjustable_bench(s,hip-Rt[:,1]*.110+b*((.110*Rt[2,1]-.104)/b[2]),b,.36,.80); s.head(.06,back=.024*np.sin(np.pi*min(1,t/.8))); s.folds(crunch=.2); return s,None
