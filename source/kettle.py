# SPDX-License-Identifier: AGPL-3.0-or-later
"""Exercises with one kettlebell. Written like common.py: one function of t per exercise, 0 = start, 1 = end."""
from bodyweight import *
from free import _ka
from scipy.spatial.transform import Rotation,Slerp
def rolled(s,m,h,pole,n,f,ax=None,lie=1.,g=90,el=None):
    """One hand on the handle: the ball hangs along the fingers (lie=0) or lies on the back of the forearm (1), as after a clean."""
    n=unit(n-f*(n@f)); ax=unit(np.cross(n,f)) if ax is None else ax; a=np.radians(120*lie); u=f*np.cos(a)-n*np.sin(a); s.arm(m,h,pole,n,bar=ax,el=el); kettlebell(s,h,unit(u),ax,g,r=.092,neck=.056); return u
def hangs(s,m,out=.12,fwd=.06): s.relaxed=True; w=unit(A(m*out,fwd,-1)); s.arm(m,s.sho(m)+w*.595,A(m*.4,-1,0),unit(A(-m*1,.15,-.1)),flat=w)

_dl=curve([0,.25,.5,.75,1],[66,60,43,19,-1]); _dd=curve([0,.4,1],[.030,.010,-.150]); _db=curve([0,.45,1],[.005,.050,.215]); _dr=curve([0,.25,.5,1],[0,.36,.68,1])
def _kbz(t,q): R=upright(float(_dl(t))); c=R@A(0,0,.462); hy=float(_db(t)+_dd(t))-c[1]; hz=.09+np.sqrt(q*q-(hy+.055)**2-(.18-.088)**2); return A(0,hy,hz),R,hz+c[2]-np.sqrt(mix(ARM_,.612,t)**2-float(_dd(t))**2-.150**2)
_dlow=brentq(lambda q:_kbz(0,q)[2]-.244,.45,.82)
@add('kbdeadlift','kettlebell-deadlift','Stacco con kettlebell',M([GL,HAM],[QUAD,'adductors',ES,'trapezius',FA]),(-50,8,(0,0,.86),2.1),(-130,10,(0,0,.86),2.1),**UPW)
def kbdeadlift(t):
    """The kettlebell stands between the feet: hips back, long back, straight arms, then stand up."""
    s=S(); hip,R,bz=_kbz(t,_dlow+(.853-_dlow)*float(_dr(t))); s.torso(hip,R); h=A(0,float(_db(t)),bz); o=np.radians(18)
    for m in(-1,1): toe=A(m*np.sin(o),np.cos(o),0); s.leg(m,A(m*.18,-.055,.09),toe,toe+X*m*.08); g=h+X*m*.043; P=A(m*(.5+.9*t),-1+1.5*t,0); s.arm(m,g,P,-Y,el=ik(s.sho(m),g,UPPER,FORE,P))
    kettlebell(s,h,-Z,X); s.head(np.radians(max(float(_dl(t)),0))*.35); s.folds(crunch=(1-t)*.4); return s,None

@add('kbgoblet','kettlebell-goblet-squat','Goblet squat con kettlebell',M([QUAD,GL],['adductors',HAM,ES,'deltoid-ant']),(-38,8,(0,0,.8),1.9),(-142,8,(0,0,.8),1.9))
def kbgoblet(t):
    """The kettlebell is held by the sides of its handle, close to the chest; the elbows go down between the knees."""
    s=S(); lean=mix(2,21,t); hip=A(0,mix(.0,-.245,t),mix(.935,.40,t)); R=upright(lean); s.torso(hip,R); o=np.radians(27); u=-R[:,2]; h=hip+R@A(0,.228,.455)
    for m in(-1,1): toe=A(m*np.sin(o),np.cos(o),0); s.leg(m,A(m*.185,-.055,.09),toe,toe+Z*.02); g=h+X*m*.084+u*.045; s.arm(m,g,R@A(m*.3,.1,-1),unit(-X*m-R[:,1]*.25),bar=R@unit(A(m*.10,-.38,1)),el=ik(s.sho(m),g,UPPER,FORE,R@A(m*mix(.35,.05,t),-.05,-1)))
    kettlebell(s,h,u,X); s.head(np.radians(lean)*.5); s.folds(crunch=t); return s,None

@add('kbrow','kettlebell-row','Rematore con kettlebell a un braccio',{'latissimus:R':1,'trapezius:R':1,'teres-major:R':.5,'deltoid-post:R':.5,'infraspinatus:R':.5,'biceps:R':.5,'brachialis:R':.5},(46,10,(0,0,.75),2.1),(118,16,(0,0,.75),2.1),down=1.1,up=1.8,low=.35,high=.35)
def kbrow(t):
    """Split stance, the left hand leans on the front thigh; back long and still, the right elbow travels towards the hip."""
    s=S(); R=upright(57); hip=A(.02,-.235,.800); s.torso(hip,R); toe=unit(A(.05,1,0)); s.leg(-1,A(-.09,.150,.09),unit(A(-.08,1,0)),A(-.10,1,0)); p=np.radians(24); s.leg(1,A(.19,-.520,.138),A(.10,np.cos(p),-np.sin(p)),A(.12,1,0),up=A(0,np.sin(p),np.cos(p)))
    h0,k=s.fr['leg0'][:2]; u=unit(k-h0); up=unit(Z-u*(Z@u)); s.arm(-1,mix(h0,k,.60)+up*W(.117,.103),A(-1,-.5,.1),-up,flat=unit(u+X*.18)); sr=s.sho(1); h=mix(sr+A(.010,.0,-ARM_),hip+R@A(.245,.150,.175),t)+Y*.025*np.sin(np.pi*t)
    P=R@A(.16,-1,-.25); s.arm(1,h,P,-X,bar=Y,el=ik(sr,h,UPPER,FORE,P)); kettlebell(s,h,-Z,Y); s.head(.30); s.folds(); return s,None

RACK=A(-.035,.190,.030); UPP=A(.035,.030,.622)
@add('kbpress','kettlebell-press','Lento avanti con kettlebell a un braccio',{'deltoid-ant:R':1,'deltoid-lat:R':1,'triceps:R':.5,'trapezius:R':.5,'serratus:R':.5,'obliques:L':.5},(24,7,(0,0,1.1),2.4),(-158,9,(0,0,1.1),2.4),down=1.3,low=.4,up=2.0,high=.4)
def kbpress(t):
    """From the rack, elbow against the ribs, straight up; the ball stays on the back of the forearm and the trunk does not lean away."""
    s=S(); stand(s,.14,12,.0,1); sh=s.sho(1); h=sh+mix(RACK,UPP,t)+A(.075,.015,0)*np.sin(np.pi*t); pole=slerp(A(.22,.25,-1),A(1,.35,-.2),t); el=ik(sh,h,UPPER,FORE,unit(pole)); f=unit(h-el); f=unit(mix(f,f*A(.3,.3,1),.5))
    rolled(s,1,h,pole,slerp(unit(A(-1,.10,0)),unit(A(-.45,1,0)),t),f); hangs(s,-1); s.head(.02,back=.012*np.sin(np.pi*t)); s.folds(); return s,None

_cl=curve([0,.2,.45,.68,1],[66,54,21,3,0]); _ch=curve([0,.2,.45,.68,1],[-.320,-.268,-.105,-.018,.0]); _cc=curve([0,.2,.45,.68,1],[.768,.785,.830,.851,.852])
def _body(s,t,w=.240,o=22):
    hy=float(_ch(t)); hz=.09+np.sqrt(float(_cc(t))**2-(hy+.055)**2-(w-.088)**2); s.torso(A(0,hy,hz),upright(float(_cl(t)))); o=np.radians(o)
    for m in(-1,1): toe=A(m*np.sin(o),np.cos(o),0); s.leg(m,A(m*w,-.055,.09),toe,toe+X*m*.24)
    l=float(_cl(t)); w=unit(A(-.38,mix(.10,-.45,soft(np.clip(l/50,0,1))),-1)); s.arm(-1,s.sho(-1)+w*.590,A(-.4,-1,0),unit(A(1,.15,-.2)),flat=w); return l
_cx=curve([0,.35,.55,.75,1],[-.190,-.172,-.080,-.030,RACK[0]]); _cy=curve([0,.12,.25,.5,.72,.88,1],[-.345,-.225,-.035,.175,.200,.200,RACK[1]]); _cz=curve([0,.12,.25,.5,.72,.88,1],[-.465,-.532,-.576,-.440,-.180,-.030,RACK[2]])
@add('kbclean','kettlebell-clean','Girata con kettlebell',{**M([GL,HAM],[QUAD,ES]),'trapezius:R':.5,'deltoid-ant:R':.5,'biceps:R':.5,'forearm-flexors:R':.5,'brachioradialis:R':.5,'obliques:L':.5},(-46,7,(0,.05,.95),2.1),(-132,9,(0,.05,.95),2.1),timeline=[[0,0],[1.05,1],[1.55,1],[2.75,0]])
def kbclean(t):
    """The hips throw the kettlebell up close to the body; the hand goes round it, and it lands softly on the forearm, elbow at the ribs."""
    s=S(); l=_body(s,t); sh=s.sho(1); h=sh+A(float(_cx(t)),float(_cy(t)),float(_cz(t))); q=soft(np.clip((t-.42)/.58,0,1)); pole=slerp(unit(A(.45,-.9,-.3)),unit(A(.35,.12,-1)),q); el=ik(sh,h,UPPER,FORE,pole); d=unit(h-el)
    n=slerp(unit(A(0,-1,-.05)),unit(A(-1,.10,0)),soft(np.clip((t-.40)/.5,0,1))); ar=unit(h-sh); f=unit(mix(ar,d,soft(np.clip(t/.5,0,1)))); n=unit(n-f*(n@f)); ax=unit(np.cross(n,f)); e=np.radians(120); u=slerp(slerp(ar,unit(A(.45,.35,-1)),soft(np.clip((t-.3)/.35,0,1))),unit(f*np.cos(e)-n*np.sin(e)),soft(np.clip((t-.60)/.36,0,1))); u=unit(u-ax*(u@ax)); s.arm(1,h,pole,n,bar=ax); kettlebell(s,h,u,ax,r=.092,neck=.056);   # the ball hangs, then goes round the outside of the hand onto the forearm
    s.head(np.radians(max(l,0))*.4); s.folds(crunch=(1-t)*.4); return s,None

_nx=curve([0,.35,.55,.75,1],[-.193,-.186,-.080,-.010,UPP[0]]); _ny=curve([0,.12,.25,.45,.62,.80,.92,1],[-.345,-.225,-.025,.200,.300,.235,.110,UPP[1]]); _nz=curve([0,.12,.25,.45,.62,.80,.92,1],[-.465,-.532,-.576,-.500,-.140,.360,.590,.650])
@add('kbsnatch','kettlebell-snatch','Strappo con kettlebell',{**M([GL,HAM],[QUAD,ES]),'deltoid-ant:R':.5,'deltoid-lat:R':.5,'trapezius:R':.5,'triceps:R':.5,'forearm-flexors:R':.5,'brachioradialis:R':.5,'obliques:L':.5},(-52,7,(0,.05,1.1),2.6),(-128,9,(0,.05,1.1),2.6),timeline=[[0,0],[1.2,1],[1.75,1],[3.1,0]])
def kbsnatch(t):
    """One pull from between the legs to overhead: the hips do the work, the hand slips through at the top so that the ball rolls over it and lands softly."""
    s=S(); l=_body(s,t); sh=s.sho(1); h=sh+A(float(_nx(t)),float(_ny(t)),float(_nz(t))); q=soft(np.clip((t-.35)/.6,0,1)); pole=slerp(unit(A(1,-.45,.0)),unit(A(1,.40,-.1)),q); el=ik(sh,h,UPPER,FORE,pole); d=unit(h-el); a=np.arctan2(d[1],-d[2])%TAU_
    ar=unit(h-sh); a0=np.arctan2(ar[1],-ar[2]); a=a if a<4 else a-TAU_; a=mix(a0,a,soft(np.clip(t/.45,0,1))); f=A(0,np.sin(a),-np.cos(a)); n=A(0,-np.cos(a),-np.sin(a)); rolled(s,1,h,pole,n,f,ax=X,lie=soft(np.clip((t-.55)/.45,0,1))); s.head(np.radians(max(l,0))*.4); s.folds(crunch=(1-t)*.4); return s,None

def tilt(a,to,tw):
    """Frame of a trunk tipped by a degrees towards the direction `to` on the floor and turned by tw degrees about itself."""
    ax=np.cross(Z,unit(to)); return Rotation.from_rotvec(ax*np.radians(a)).as_matrix()@turn(tw)
@add('kbwindmill','kettlebell-windmill','Windmill con kettlebell',{'obliques':1,'gluteus-maximus':.5,'biceps-femoris':.5,'semitendinosus':.5,'gluteus-medius:R':.5,'deltoid-lat:R':.5,'deltoid-ant:R':.5,'triceps:R':.5,'serratus:R':.5},(-14,7,(0,0,1.0),2.5),(172,9,(0,0,1.0),2.5),down=2.2,low=.4,up=1.7,high=.5)
def kbwindmill(t):
    """Feet turned away from the raised arm; the hip slides out under the kettlebell while the free hand goes down inside the front leg. The raised arm stays vertical, the eyes stay on the ball."""
    s=S(); to=A(-.86,.51,0); q=t; Rp=tilt(58*q,to,4*q); Rc=tilt(67*q,to,-34*q); hip=A(mix(.0,.155,q),mix(-.01,-.125,q),mix(.908,.862,q)); s.torso(hip,Rp,Rc); toe=unit(A(-.60,.80,0))
    s.leg(-1,A(-.33,.02,.09),toe,unit(toe+A(0,0,.1))); s.leg(1,A(.27,-.09,.09),toe,toe); sh=s.sho(1); h=sh+A(.0,.0,mix(.650,.628,t)); n=unit(A(-.35,1,0)); rolled(s,1,h,A(.6,.5,-.1),n,Z)
    sl=s.sho(-1); w=slerp(unit(A(-.25,.10,-1)),unit(A(-.02,.03,-1)),q); s.arm(-1,sl+w*.60,A(-.5,-.6,.2),slerp(unit(A(1,.1,0)),unit(A(.2,-1,0)),q),flat=w); o,R=s.fr['torso']; s.fr['torso']=(o,R@turn(-28-36*q)); s.head(mix(.62,.32,q)); s.fr['torso']=(o,R); s.folds(crunch=.3*t); return s,None

SWR=.628
@add('kbswing1','one-arm-kettlebell-swing','Swing a un braccio con kettlebell',{**M([GL,HAM],[ES,QUAD]),'deltoid-ant:R':.5,'obliques:L':.5,'forearm-flexors:R':.5,'brachioradialis:R':.5},(-60,7,(0,.1,.95),2.4),(-128,9,(0,.1,.95),2.4),timeline=[[0,0],[.90,1],[1.85,0]])
def kbswing1(t):
    """Like the swing with two hands, but one arm holds the weight and the trunk must not turn with it."""
    s=S(); l=_body(s,t); a=np.radians(float(_ka(t))); x=float(curve([0,.48,.7,1],[-.190,-.184,-.150,-.120])(t)); sh=s.sho(1); r=np.sqrt(SWR**2-x*x); d=A(0,np.sin(a),-np.cos(a)); n=A(0,-np.cos(a),-np.sin(a)); h=sh+d*r+X*x; lag=np.radians(float(curve([0,.45,1],[-10,-6,6])(t))); s.arm(1,h,A(1,0,0)-n*.4,n)
    kettlebell(s,h,A(0,np.sin(a+lag),-np.cos(a+lag)),X); s.head(np.radians(max(l,0))*.40); s.folds(crunch=(1-t)*.4); return s,None
