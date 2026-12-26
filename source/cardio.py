# SPDX-License-Identifier: AGPL-3.0-or-later
"""Cardio machines. Every movement is a cycle: t runs from 0 to 1 and starts again. The right leg is at phase t, the left one half a cycle later."""
from machines import *
from scipy.interpolate import CubicSpline,PchipInterpolator
import fixes
TAU=2*np.pi; LEG=.43
def ground(pit,y,z=0.,ball=.13,heel=.045):
    """Foot rolling on the ground: pit is its pitch in degrees (negative: heel up), y where the ankle stands when it is flat. Returns toe, up, ankle."""
    p=np.radians(pit); toe=A(0,np.cos(p),np.sin(p)); up=A(0,-np.sin(p),np.cos(p))
    return toe,up,(A(0,y+ball,z)-toe*ball if pit<0 else A(0,y-heel,z)+toe*heel)+up*.09
def bump(p,a,b,c):
    """0 at a, 1 at b, 0 at c, soft: lifts the ankle a little where the bent toes would sink into the ground."""
    u=np.clip((p-a)/(b-a) if p<b else (c-p)/(c-b),0,1); return u*u*(3-2*u)
def swing(s,m,p,mid,amp,elbow,more,out=.10):
    """The arm swings with the opposite leg; p: phase of the leg on its side."""
    c=np.cos(TAU*(p+.5)); a=np.radians(mid+amp*c); e=s.sho(m)+unit(A(m*out,np.sin(a),-np.cos(a)))*UPPER; b=a+np.radians(elbow+more*c); f=unit(A(-m*.14,np.sin(b),-np.cos(b))); s.arm(m,e+f*FORE,palm=-X*m,bar=unit(np.cross(f,X)),el=e)
def treadmill(s):
    """Flat belt, its top 17 cm above the floor."""
    I=np.eye(3); s.box(40,A(0,.12,.158),I,A(.235,.92,.012),.004)
    for i,m in enumerate((-1,1)):
        s.box(41+i,A(m*.285,.12,.160),I,A(.045,.96,.032),.008); b1=A(m*.33,.900,1.245); s.tube(43+i,A(m*.33,1.03,.17),b1,.03,X); s.tube(45+i,b1-Z*.075,A(m*.33,.735,1.160),.022,X)
        s.tube(47+i,A(m*.26,-.78,.12),A(m*.26,-.78,.01),.03,X); s.tube(49+i,A(m*.30,1.05,.17),A(m*.30,1.05,0),.035,X)
    s.box(51,A(0,1.10,.205),I,A(.32,.13,.065),.03); s.box(52,A(0,.935,1.31),rotx(-.55),A(.376,.034,.13),.014); s.box(53,A(0,.907,1.335),rotx(-.55),A(.13,.008,.06),.004)

# Running: the foot follows the belt while it is down; in the air hip and knee follow a smooth curve through the known angles of a slow run.
DOWN,Y0,Y1=.35,.165,-.405
def hip_z(p): return .17+.920-.026*np.cos(2*TAU*(p-.14))
def _run():
    k=[0,.05,.14,.35,.45,.62,.80,.94]; v=[4,0,0,-46,-60,-40,-6,7]; pit=PchipInterpolator([a+n for n in(-1,0,1) for a in k],v*3)
    def angles(p):
        _,_,an=ground(float(pit(p)),mix(Y0,Y1,p/DOWN),.17); d=an-A(0,0,hip_z(p)); L=np.linalg.norm(d); K=np.arccos(np.clip(L/(2*LEG),-1,1)); return np.degrees(np.arctan2(d[1],-d[2])+K),np.degrees(2*K)
    P=list(np.linspace(0,DOWN,9)); H,K=map(list,zip(*map(angles,P))); P+=[.42,.50,.58,.66,.74,.82,.90,.955]; H+=[-9.4,1.1,14.9,28.1,36.7,37.6,29.9,22.9]; K+=[33.8,59.3,79.6,87.6,81.5,63.6,36.8,20.5]   # chosen for the smoothest way of knee and ankle
    return pit,CubicSpline(P+[1.],H+[H[0]],bc_type='periodic'),CubicSpline(P+[1.],K+[K[0]],bc_type='periodic')
RUN=_run()
def limb(h,p,m):
    a,k=(np.radians(float(c(p%1))) for c in RUN[1:]); kn=h+A(0,np.sin(a),-np.cos(a))*LEG; return kn,kn+A(0,np.sin(a-k),-np.cos(a-k))*LEG

@add('run','treadmill-run','Corsa sul tapis roulant',M([*QUAD,GL,*CALF],[*HAM,'gluteus-medius']),(68,6,(0,.16,1.06),2.5),(122,9,(0,.16,1.0),2.5),cyclic=True,timeline=[[0,0],[.72,1]])
def run(t):
    """A slow run: the foot lands under a bent knee, both feet leave the belt for a moment, the elbows stay at a right angle."""
    s=S(); s.deck=.17; tw=np.radians(8)*np.cos(TAU*t); rz=lambda w:np.array([[np.cos(w),-np.sin(w),0],[np.sin(w),np.cos(w),0],[0,0,1.]])
    s.torso(A(0,0,hip_z(t)),rz(tw)@upright(7),rz(-tw)@upright(9))
    for m,p in((1,t%1),(-1,(t+.5)%1)):
        h=s.fr['pelvis'][0]+s.fr['pelvis'][1]@A(.088*m,0,0)
        if p<=DOWN: toe,up,an=ground(float(RUN[0](p)),mix(Y0,Y1,p/DOWN),.17); an=an+X*m*.07
        else: kn,an=limb(A(m*.07,0,hip_z(t)),p,m); q=np.radians(float(RUN[0](p))); toe=A(0,np.cos(q),np.sin(q)); up=A(0,-np.sin(q),np.cos(q))
        s.leg(m,an+Z*.012*bump(p,.20,.33,.44),toe,Y,up=up); swing(s,m,p,-14,29,86,12)
    treadmill(s); s.head(-.03); s.folds(); return s,None

@add('bike','stationary-bike','Cyclette',M(QUAD,[GL,*HAM,*CALF]),(66,7,(0,.2,.85),2.4),(120,10,(0,.2,.85),2.4),cyclic=True,timeline=[[0,0],[.8,1]])
def bike(t):
    """Saddle at the height that leaves the knee slightly bent (about 28 degrees) with the pedal at its lowest; the ball of the foot is over the pedal."""
    s=S(); B=A(0,.235,.335); r=.170; hy=0.; W=lambda p:B+A(0,np.sin(TAU*p),np.cos(TAU*p))*r
    def foot(p): q=np.radians(-17-10*np.cos(TAU*(p-.83))); toe=A(0,np.cos(q),np.sin(q)); up=A(0,-np.sin(q),np.cos(q)); return toe,up,W(p)+up*.022-toe*.13+up*.09
    hz=BIKE_HZ.get(0) or BIKE_HZ.setdefault(0,brentq(lambda z:max(np.linalg.norm(foot(p)[2]-A(0,hy,z)) for p in np.linspace(.35,.7,40))-2*LEG*np.cos(np.radians(14)),.8,1.4))
    s.torso(A(0,hy,hz),upright(17),upright(27)); g=A(0,.665,hz+.150)
    for i,(m,p) in enumerate(((-1,t+.5),(1,t))):
        toe,up,an=foot(p); s.leg(m,an+X*m*.105,toe,Y,up=up); w=W(p); K=np.stack([X,toe,up],1); s.box(60+i,w+up*.009+X*m*.115,K,A(.048,.050,.012),.005); s.cone(62+i,B+X*m*.055,w+X*m*.055,.016,.012); s.cyl(64+i,w+X*m*.05,w+X*m*.12,.008)
        h=g+A(m*.215,.0,.0); s.arm(m,h,A(m*.30,-.30,-1),A(-m*.35,.1,-1),bar=unit(A(-m*.25,1,.35))); u=unit(A(-m*.25,1,.35)); s.cyl(66+i,h-u*.075,h+u*.075,.0155,.004); s.tube(68+i,h+u*.07,A(0,.800,hz+.165),.015)
    s.cyl(50,B-X*.06,B+X*.06,.038); s.disc(51,B+A(0,.36,.03),X,.045,.235); s.box(52,B+A(0,.18,.0),np.eye(3),A(.032,.21,.075),.03)
    sp=A(0,hy-.045,hz-.118); s.box(53,sp,rotx(.03),A(.085,.125,.022),.02); s.box(54,sp+A(0,.13,.0),rotx(.03),A(.030,.075,.018),.015); s.tube(55,sp-Z*.02,A(0,.150,.045),.029,X)
    s.tube(56,A(0,-.36,.045),A(0,1.0,.045),.034,Z); s.tube(58,B,A(0,.235,.045),.030,X); s.tube(59,A(0,.90,.045),A(0,.80,hz+.25),.032,X)
    for i,y in enumerate((-.36,1.0)): s.tube(70+i,A(-.27,y,.035),A(.27,y,.035),.034)
    s.box(72,A(0,.800,hz+.31),rotx(-.5),A(.13,.02,.085),.012); s.head(.12); s.folds(crunch=.2); return s,None
BIKE_HZ={}

def rod(a,b,ra,rb):
    """Where a rod of length ra from a meets a lever of length rb hanging from b: both keep their length."""
    d=np.linalg.norm(b-a); u=(b-a)/d; x=(d*d+ra*ra-rb*rb)/(2*d); h=np.sqrt(ra*ra-x*x); n=np.cross(X,u); n=n if n[2]<0 else -n; return a+u*x+n*h

@add('elliptical','elliptical-trainer','Ellittica',M([*QUAD,GL],[*HAM,*CALF,'latissimus','pectoralis','triceps','biceps']),(66,7,(0,.0,1.0),2.6),(120,9,(0,.0,1.0),2.6),cyclic=True,timeline=[[0,0],[1.25,1]])
def elliptical(t):
    """The feet stay on the pedals, the trunk upright; each hand moves forward while the foot of its side goes back."""
    s=S(); r=.200; C=A(0,-.74,.36); fy,fz=.475,.29; pz=1.02; hip=A(0,-.03,1.203+.008*np.cos(2*TAU*t)); tw=np.radians(4)*np.sin(TAU*t); rz=lambda w:np.array([[np.cos(w),-np.sin(w),0],[np.sin(w),np.cos(w),0],[0,0,1.]])
    s.torso(hip,rz(tw)@upright(4),rz(-tw)@upright(6))
    for i,(m,p) in enumerate(((-1,t+.5),(1,t))):
        x=X*m*.125; pin=C+A(0,np.sin(TAU*p),np.cos(TAU*p))*r; lo=pz-fz; low=rod(pin,A(0,fy,pz),1.235,lo*1.04); d=unit(low-pin); w=pin+(low-pin)*.56; up=unit(np.cross(X,d)); q=np.radians(-11+11*np.sin(TAU*p)); toe=d*np.cos(q)+up*np.sin(q); u=unit(np.cross(X,toe))
        sole=w+up*.062; s.leg(m,sole+toe*.09-toe*.13+u*.09+x,toe,Y,up=u); K=np.stack([X,toe,u],1); s.box(60+i,sole+toe*.035-u*.014+x,K,A(.070,.185,.013),.010); s.box(62+i,sole+toe*.21+u*.012+x,K,A(.070,.010,.035),.006)
        s.tube(64+i,pin+x,low+x,.024,X); s.tube(66+i,sole-u*.02+x,w+x,.022,X); s.cyl(68+i,pin+X*m*.035,pin+X*m*.155,.022); a=unit(low-A(0,fy,pz)); top=A(0,fy,pz)-a*.47; h=top+X*m*.255
        s.tube(70+i,low+x,A(0,fy,pz)+X*m*.18,.020,X); s.tube(72+i,A(0,fy,pz)+X*m*.18,A(0,fy,pz)-a*.30+X*m*.255,.018,X); s.cyl(74+i,A(0,fy,pz)-a*.30+X*m*.255,A(0,fy,pz)-a*.56+X*m*.255,.0165,.004); s.arm(m,h,A(m*.75,-.25,-1),-X*m,bar=-a)
    s.disc(50,C,X,.040,.255); s.box(51,A(0,-.74,.09),np.eye(3),A(.10,.26,.045),.03); s.tube(52,A(0,-.74,.36),A(0,-.74,.08),.028); s.tube(53,A(0,-.95,.05),A(0,.66,.05),.036,Z); s.tube(54,A(0,.60,.05),A(0,fy,pz+.02),.040,X); s.cyl(55,A(-.20,fy,pz),A(.20,fy,pz),.022); s.tube(56,A(0,fy,pz),A(0,.52,1.42),.028,X); s.box(57,A(0,.51,1.50),rotx(-.45),A(.14,.02,.095),.012)
    for i,y in enumerate((-.95,.66)): s.tube(58+i,A(-.29,y,.035),A(.29,y,.035),.034)
    s.head(); s.folds(); return s,None

STEP=A(0,.250,.200)
@add('stairs','stair-climber','Scala a gradini (stair climber)',M([GL,*QUAD],[*HAM,*CALF,'gluteus-medius']),(68,7,(0,.1,1.15),2.8),(122,10,(0,.1,1.1),2.8),cyclic=True,timeline=[[0,0],[1.9,1]])
def stairs(t):
    """The steps come down and the body stays where it is: the whole foot lands on a step, the hip and the knee straighten over it. The hands only touch the rails."""
    s=S(); land=A(0,.235,.640); on=.57; E=lambda u:u*u*(3-2*u); H0=land[2]+.742
    hip=A(0,.015,H0+.012*np.cos(2*TAU*(t-.05))); s.torso(hip,upright(9),upright(12))
    for i,(m,p) in enumerate(((-1,(t+.5)%1),(1,t%1))):
        a=land-STEP*2*p; v=max(0,(p-on)/(1-on)); q=float(np.interp(p,[0,.33,.57],[0,0,1])); pit=-24*q*q*(3-2*q) if p<=on else (-24*(1-E(min(1,v/.55))) if v<.55 else 0.)+7*np.sin(np.pi*v)**2
        toe,up,an=ground(pit,0.); o=a+A(0,STEP[1]*2*E(max(0,(v-.12)/.88))-.075*np.sin(np.pi*min(1,v*1.1))**2,STEP[2]*2*E(min(1,v*1.45))+.075*np.sin(np.pi*v)**2); s.deck=(a+STEP*2*(v>.5))[2]; s.leg(m,o+an+X*m*.095+Z*.014*bump(p,.36,.55,.66),toe,Y,up=up)
        h=A(m*.335,.300,H0+.075); s.arm(m,h,A(m*.5,-1,-.3),A(0,-.1,-1),bar=unit(A(0,1,.30)))
    I=np.eye(3)
    for k in range(-3,4):
        c=land+STEP*(k-2*(t%.5))+A(0,.075,0)
        lo=max(.02,c[2]-.200)
        if .10<c[2]<1.09: s.box(60+k%6,A(0,c[1]+.012,(c[2]+lo)/2),I,A(.235,.137,(c[2]-lo)/2),.008)
    for i,m in enumerate((-1,1)):
        u=unit(STEP); n=unit(np.cross(X,u)); a=land+A(m*.285,.075,-.195); s.box(50+i,a+u*.06,np.stack([X,u,n],1),A(.030,.65,.105),.02); f=unit(A(0,1,.30)); h=A(m*.335,.300,H0+.075); s.cyl(52+i,h-f*.30,h+f*.50,.0165); s.tube(56+i,h+f*.50,A(m*.335,.86,.03),.028,X); s.tube(58+i,A(m*.335,-.42,.03),A(m*.335,.92,.03),.030,X)
    s.box(70,A(0,-.36,.10),I,A(.30,.15,.10),.03); s.box(71,A(0,.89,.99),I,A(.262,.17,.135),.03); s.box(72,A(0,.80,H0+.30),rotx(-.5),A(.17,.025,.11),.014); s.tube(73,A(0,.86,1.08),A(0,.82,H0+.28),.03,X); s.head(-.04); s.folds(); return s,None

WALK=PchipInterpolator([p+k for k in(-1,0,1) for p in(0,.08,.15,.38,.50,.62,.66,.84,.95)],[22,8,0,0,-8,-47,-64,-5,16]*3)   # pitch of the foot of the flat walk
def install():
    """The flat walk is the one on the slope (moves.py, with its corrections) on a level belt, a little faster and more upright. After fixes4.py."""
    src=fixes.SRC['walk']
    for a,b in(('def walk(','def flatwalk('),('np.radians(8); ca','0.; ca'),('upright(9)','upright(3)'),('upright(10)','upright(4)'),('mix(.32,-.36','mix(.312,-.428'),('g=-.68/','g=-.74/'),('*-.36+','*-.428+'),(')*.32+',')*.312+'),('(v**3-2*v*v+v)*g','(v**3-2*v*v+v)*g*.39'),('(v**3-v*v)*g','(v**3-v*v)*g*.40'),('.055*np.sin(np.pi*((p-.62)/.38)**.85)','.045*np.sin(np.pi*((p-.62)/.38)**.60)'),('.17+.922+bob','.17+.925+bob'),('.004*np.cos(4','.012*np.cos(4'),('-.02-.17*ca','.03-.17*ca'),('s=Scene();','s=Scene(); s.deck=.17;'),('+up*.09+X*m*.085','+up*.09+X*m*.085+Z*.010*bump(p,.46,.59,.72)'),('60+8*','42+10*')): assert a in src,a; src=src.replace(a,b)
    i=src.index('    Rr=np.stack'); src=src[:i]+'    treadmill(s); s.head(-.02); s.folds(); return s,None\n'
    ns={**vars(moves),**moves.walk.__globals__,'treadmill':treadmill,'bump':bump,'WALK':WALK}; exec(src,ns)
    add('flatwalk','treadmill-walk','Camminata sul tapis roulant',M([*CALF],[GL,*QUAD,*HAM,'tibialis-anterior','gluteus-medius']),(68,7,(0,.16,1.06),2.5),(120,9,(0,.16,1.0),2.5),cyclic=True,timeline=[[0,0],[1.08,1]])(ns['flatwalk'])
