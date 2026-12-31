# SPDX-License-Identifier: AGPL-3.0-or-later
"""More exercises for legs and glutes, most of them without equipment. Written like floor.py: one function of t per exercise, 0 = start, 1 = end."""
from dumb2 import *
from bands import elastic,inked
from cardio import ground
from scipy.interpolate import CubicSpline,PchipInterpolator
TAU_=2*np.pi

def left(*prime,helpers=()): return {**{f'{k}:L':1 for k in prime},**{f'{k}:L':.5 for k in helpers}}
def hips(s):
    for m in(-1,1): onhip(s,m)
def clasped(s,y=.30,z=.33):
    """Hands together in front of the chest."""
    q,R=s.fr['torso']
    for m in(-1,1): s.arm(m,q+R@A(m*.026,y,z),R@A(m*.9,-.2,-1),R@A(-m*1,0,0),flat=R@unit(A(-m*.06,.75,.60)))
def loop(s,side,at=.80,g=122):
    """A short band round both thighs, just above the knees. side: from the left knee to the right one."""
    C=[]; ax=[]; r=lambda a:inked(s)*np.interp(np.degrees(a),[-90,0,60,90],[.024,.020,.006,0])+.008+.003*inked(s)+np.interp(np.degrees(a),[-90,-67.5,-45,-22.5,0,22.5,45,67.5,90],[.050,.046,.046,.050,.055,.062,.074,.083,.092] if inked(s) else W([.093,.089,.077,.063,.054,.051,.047,.047,.054],[.086,.073,.060,.056,.057,.057,.058,.060,.064]))
    for i in(0,1): h,k=s.fr[f'leg{i}'][:2]; C.append(mix(h,k,at)); ax.append(unit(k-h))
    dn=unit(ax[0]+ax[1]); X_=unit(side-dn*(side@dn)); fw=unit(np.cross(dn,X_)); ring=[C[0]+r(a)*(-X_*np.cos(a)+fw*np.sin(a)) for a in np.linspace(-np.pi/2,np.pi/2,9)]+[C[1]+r(a)*(X_*np.cos(a)+fw*np.sin(a)) for a in np.linspace(np.pi/2,-np.pi/2,9)]
    for j in range(4): elastic(s,g,[p+dn*(j-1.5)*.008 for p in ring+ring[:1]],1.,.0066)

# --- walking lunge: s = 0 the lowest point with foot A in front, 1 the same with foot B; A stands at y = 0 all the time
LD=.775; _per=lambda P,V:CubicSpline(P,V,bc_type='periodic')
_wz=_per([0,.20,.42,.56,.74,1],[.525,.720,.938,.914,.745,.525]); _wy=_per([0,.20,.42,.56,.74,1],[-.275,-.305,-.310,-.315,-.300,-.275])
_ap=PchipInterpolator([0,.50,.74,1],[0,0,-22,-50]); _by=PchipInterpolator([0,.12,.30,.50,.60,.70,.81,1],[-LD,-LD,-.50,.10,.43,.69,LD,LD]); _bz=PchipInterpolator([0,.12,.30,.50,.66,.81,1],[.012,.014,.12,.14,.070,0,0]); _bp=PchipInterpolator([0,.12,.30,.50,.66,.81,.90,1],[-50,-58,-46,-12,10,9,0,0])
@add('walklunge','walking-lunge','Affondi camminati a corpo libero',M([QUAD,GL],[HAM,'adductors','soleus','gastrocnemius']),(62,7,(0,-.28,.88),2.2),(125,9,(0,-.28,.88),2.2),cyclic=True,timeline=[[0,0],[4.4,1]])
def walklunge(t):
    """One long step after the other: down, up on the front leg, and the back foot goes straight to the next step. The floor moves back under the body."""
    s=S(); t=t%1; q=(2*t)%1; a=1 if 2*t<1 else -1; s.torso(A(a*.030*np.sin(np.pi*q)**2,float(_wy(q)),float(_wz(q))),upright(5+3*np.cos(TAU_*q)))
    for m in(-1,1):
        if m==a: toe,up,an=ground(float(_ap(q)),-LD*q,.012*float(_ap(q))/-50)
        else: toe,up,an=ground(float(_bp(q)),float(_by(q))-LD*q,float(_bz(q))); s.deck=float(_bz(q))
        s.leg(m,an+X*m*.10,toe,Y,up=up); s.deck=0.
    y0,y1=-1.10,.62; s.box(60,A(0,(y0+y1)/2,-.012),np.eye(3),A(.36,(y1-y0)/2,.010),.004); d=LD/2
    for j in range(5):
        y=y1+d/2-((j*d+2*LD*t)%(5*d)); lo,hi=max(y-.020,y0+.02),min(y+.020,y1-.02)
        if hi-lo>.004: s.cyl(61+j,A(-.33,(lo+hi)/2,-.004),A(.33,(lo+hi)/2,-.004),.0085)
    hips(s); s.head(np.radians(3)); s.folds(); return s,None

_lx=PchipInterpolator([0,.25,.5,.62,.75,1],[0,.200,.420,.530,.585,.670])
@add('latlunge','lateral-lunge','Affondo laterale',{**right(QUAD[0],QUAD[1],QUAD[2],GL,helpers=('gluteus-medius',*HAM)),'adductors':.5},(24,7,(.30,0,.85),2.1),(156,9,(.30,0,.85),2.1),down=2.1,low=.3,up=1.6,high=.4)
def latlunge(t):
    """A long step to the side, then the hips go back and down over that foot; the other leg stays straight, both feet flat."""
    s=S(); q=np.clip(t/.62,0,1); q=q*q*(3-2*q); x=float(_lx(t)); y=-.235*np.clip((t-.12)/.88,0,1)**1.2; z=.09+min(mix(.850,.480,np.clip(t,0,1)**1.35),np.sqrt(.8545**2-(x-.088+.10)**2-(y+.055)**2)); lean=mix(1,36,t**1.2); s.torso(A(x,y,z),upright(lean))
    s.leg(-1,A(-.10,-.055,.09),Y,Y); o=np.radians(12*q); toe=A(np.sin(o),np.cos(o),0); r=.060*np.sin(np.pi*q**1.35)**2; s.deck=r; s.leg(1,A(mix(.10,.800,q),-.055,.09+r),toe,toe+Z*.02); s.deck=0.; clasped(s); s.head(np.radians(lean)*.5); s.folds(crunch=.5*t); return s,None

def twohanded(s,g,c,r=.095):
    """A dumbbell held level by both hands side by side: the handle is long enough for two."""
    s.cyl(g,c-X*.195,c+X*.195,.0145,.003)
    for i,m in((0,-1),(1,1)): s.disc(g+1+2*i,c+X*m*.118,X,.016,r,(.35,)); s.disc(g+2+2*i,c+X*m*.147,X,.012,r*.8,(.38,))
@add('plie','plie-dumbbell-squat','Squat sumo con manubrio',M([QUAD,GL,'adductors'],[HAM,ES,'soleus']),(-28,7,(0,0,.85),2.0),(-150,9,(0,0,.85),2.0))
def plie(t):
    """Feet wide, toes turned out: the trunk stays almost upright and goes straight down, the knees follow the toes; the dumbbell hangs between the legs."""
    s=S(); lean=mix(2,12,t); hip=A(0,mix(-.010,-.105,t),mix(.898,.475,t)); s.torso(hip,upright(lean)); o=np.radians(40); sh=s.sho(1); hy=mix(.205,.140,t); hz=sh[2]-np.sqrt(ARM_**2-(sh[0]-.051)**2-(sh[1]-hy)**2)
    for m in(-1,1): toe=A(m*np.sin(o),np.cos(o),0); s.leg(m,A(m*.345,-.055,.09),toe,A(m*1,.6,.02)); s.arm(m,A(m*.051,hy,hz),A(m*1,-.25,0),-Y)
    twohanded(s,110,A(0,hy,hz)); s.head(np.radians(lean)*.4); s.folds(crunch=.4*t); return s,None

@add('curtsy','curtsy-lunge','Affondo incrociato',{**left(GL,'gluteus-medius',*QUAD,helpers=(*HAM,'soleus')),'adductors:L':.5},(-34,7,(0,-.15,.9),2.0),(-142,9,(0,-.15,.9),2.0),down=2.1,low=.3,up=1.6,high=.45)
def curtsy(t):
    """The right foot goes behind and across, as in a curtsy; the front foot stays flat, hips and chest keep looking forward."""
    s=S(); q=np.clip(t/.80,0,1); q=q*q*(3-2*q); lean=mix(1,15,t); s.torso(A(-.045*t,mix(0,-.225,t),mix(.94,.515,t**1.15)),upright(lean)); s.leg(-1,A(-.10,-.055,.09),unit(A(-.27,1,0)),A(-.32,1,0))
    p=np.radians(mix(0,50,q)); d=unit(A(mix(.05,.30,q),1,0)); toe=d*np.cos(p)-Z*np.sin(p); up=d*np.sin(p)+Z*np.cos(p); ball=A(mix(.10,-.310,q*q*(3-2*q)),mix(.075,-.480,min(1,q*1.12)*.5+.5*q),.085*np.sin(np.pi*q)**2+.015*q); s.deck=max(0.,ball[2]-.0); s.leg(1,ball-toe*.13+up*.09,toe,unit(A(mix(.05,.55,q),1,0)),up=up); s.deck=0.; clasped(s); s.head(np.radians(lean)*.5); s.folds(crunch=.3*t); return s,None

_ky=PchipInterpolator([0,.2,.36,.5,.65,.82,1],[-.475,-.487,-.470,-.370,-.120,.170,.325]); _kz=CubicSpline([0,.08,.16,.32,.5,.65,.82,1],[0,.020,.062,.225,.430,.590,.730,.775],bc_type=((1,0.),(1,0.))); _kp=PchipInterpolator([0,.15,.32,.60,.80,1],[-14,-26,-37,-24,-14,-10])
@add('stepknee','step-up-with-knee-raise','Salita sul gradino con ginocchio alto',right(QUAD[0],QUAD[1],QUAD[2],GL,helpers=(*HAM,'gluteus-medius','adductors','soleus')),(58,8,(0,-.10,1.05),2.5),(-128,10,(0,-.10,1.05),2.5),down=1.5,up=2.0,low=.4,high=.45)
def stepknee(t):
    """The right leg does all the work on the box; the left knee goes on up to the height of the hip, and the body stands tall on one leg."""
    s=S(); hy=float(curve([0,.15,.34,.6,1],[-.215,-.180,-.128,-.072,-.035])(t)); q=np.clip((t-.04)/.96,0,1); hz=mix(.905,BOX+.943,q*q*(3-2*q)*.7+q*.3); lean=float(curve([0,.2,.4,.7,1],[17,23,23,10,0])(t)); hx=mix(.0,.078,t)+.045*np.sin(np.pi*t)**2; s.torso(A(hx,hy,hz),upright(lean)); s.leg(1,A(.10,-.055,BOX+.09),unit(A(.12,1,0)),unit(A(.12,1,0)))
    y,z,p=float(_ky(t)),float(_kz(t)),float(_kp(t)); toe,up,an=ground(p,y,z); q=np.clip(t/.34,0,1); s.deck=z-.075+.03*(1-q*q*(3-2*q)); s.leg(-1,an+X*mix(-.10,-.045,t),toe,A(-.06,1,.1),up=up); s.deck=0.
    hips(s); s.box(42,A(0,.045,BOX-.02),np.eye(3),A(.30,.235,.020),.006); s.box(41,A(0,.045,(BOX-.04)/2),np.eye(3),A(.27,.205,(BOX-.04)/2),.004); s.head(np.radians(lean)*.4); s.folds(); return s,None

@add('pistol','kettlebell-pistol-squat','Pistol squat con kettlebell',right(QUAD[0],QUAD[1],QUAD[2],GL,helpers=(*HAM,'adductors','gluteus-medius','soleus')),(54,7,(0,.12,.78),2.0),(128,9,(0,.12,.78),2.0),down=2.2,low=.3,up=1.7,high=.4)
def pistol(t):
    """On the right leg only: the hips go back and down as far as they can, the left leg stretches forward just above the floor, the kettlebell in front of the chest keeps the balance."""
    s=S(); lean=mix(3,41,t); hip=A(mix(.015,.005,t),mix(-.010,-.235,t)-.028*np.sin(np.pi*t),mix(.940,.375,t)); R=upright(lean); s.torso(hip,R); toe=unit(A(.10,1,0)); s.leg(1,A(.030,-.055,.09),toe,unit(A(.10,1,.02)))
    a=np.radians(mix(24,79,t)); d=unit(A(-.03,np.sin(a),-np.cos(a))); h0=s.fr['pelvis'][0]+s.fr['pelvis'][1]@A(-.088,0,0); an=h0+d*.846; p=np.radians(mix(38,82,t)); s.leg(-1,an,unit(A(0,np.cos(p),np.sin(p))),unit(A(0,1,.6)),up=unit(A(0,-np.sin(p),np.cos(p))))
    u=unit(A(0,.20,-1)); u=-R[:,2]; h=hip+R@A(0,mix(.270,.325,t),mix(.455,W(.530,.540),t))
    for m in(-1,1): g=h+X*m*.084+u*.045; s.arm(m,g,R@A(m*.3,.1,-1),unit(-X*m-R[:,1]*.25),bar=R@unit(A(m*.10,-.38,1)),el=ik(s.sho(m),g,UPPER,FORE,R@A(m*.35,-.05,-1)))
    kettlebell(s,h,u,X); s.head(np.radians(lean)*.6); s.folds(crunch=t); return s,None

@add('clam','clamshell','Clamshell con elastico',left('gluteus-medius',helpers=(GL,)),(-14,16,(-.05,.12,.25),1.75),(152,26,(-.05,.12,.25),1.75),down=1.3,low=.4,up=1.9,high=.35)
def clam(t):
    """Lying on the side, hips and knees bent, feet together: the upper knee opens like a shell, the pelvis does not roll back."""
    s=S(); a=np.radians(8); zc=A(np.cos(a),0,np.sin(a)); xr=A(np.sin(a),0,-np.cos(a)); R=np.stack([xr,Y,zc],1); o=A(0,0,W(.184,.186)); s.torso(o,R); hr,hl=(o+R@A(m*.088,0,0) for m in(1,-1)); f=np.radians(48); th=A(-np.cos(f),np.sin(f),0); sn=A(-np.sin(f)*.98,-np.cos(f),0)
    kr=hr+unit(th-Z*.055)*.43; ar=kr+unit(sn-Z*.01)*.43; s.leg(1,ar,unit(th-X*.55),None,up=-unit(sn),kn=kr)
    al=ar+Z*W(.088,.080)+Y*.012; ax=unit(al-hl); L=np.linalg.norm(al-hl); m_=(hl+al)/2; r=np.sqrt(.43**2-L*L/4); u=unit(th-ax*(th@ax)); v=np.cross(u,ax); v=v if v[2]>0 else -v; q=np.radians(mix(-9,44,t)); kl=m_+r*(u*np.cos(q)+v*np.sin(q)); sl=unit(al-kl); toe=unit(u*np.cos(q)+v*np.sin(q)-X*.45); toe=unit(toe-sl*(toe@sl)); s.leg(-1,al,toe,None,up=-sl,kn=kl)
    loop(s,kr-kl); sr,sl_=s.sho(1),s.sho(-1); e=sr+unit(A(.55,.80,W(-.04,-.135)))*UPPER; s.arm(1,e+unit(A(.97,.08,W(-.035,-.040)))*FORE,None,-Z,flat=unit(A(1,.0,0)),el=e); h=A(sl_[0]-.10,.330,.026); s.arm(-1,h,unit(A(.30,.5,.9)),-Z,flat=unit(A(.35,.94,0)))
    s.box(41,A(sr[0]+.285,.02,.100),np.eye(3),A(.10,.15,.100),.03); s.box(40,A(.04,.12,.0),np.eye(3),A(1.06,.46,.008),.004); s.head(.05); s.folds(); return s,None

@add('monster','monster-walk','Monster walk con elastico',M(['gluteus-medius'],[GL,'tensor-fasciae',QUAD]),(34,8,(0,.12,.8),2.1),(146,10,(0,.12,.8),2.1),cyclic=True,timeline=[[0,0],[4.4,1]])
def monster(t):
    """Half a squat that never rises, feet always wide: two short steps forward and two back, the knees push out against the band."""
    s=S(); t=t%1; u5=lambda q:q**3*(10-15*q+6*q*q); st=lambda a:u5(np.clip((t-a)/.20,0,1)); D=.30; w=lambda a:np.sin(np.pi*np.clip((t-a)/.20,0,1))**2; yr=D*(st(.02)-st(.52)); yl=D*(st(.27)-st(.77)); lr=w(.02)+w(.52); ll=w(.27)+w(.77)
    b=lambda a:np.sin(np.pi*np.clip((t-a)/.25,0,1))**2; sh=.045*(-b(.0)+b(.25)-b(.50)+b(.75)); lean=24; hip=A(sh,-.140+(yr+yl)/2,.835); R=upright(lean); s.torso(hip,R); o=np.radians(8)
    for m,y,l in((-1,yl,ll),(1,yr,lr)): toe=A(m*np.sin(o),np.cos(o),0); s.deck=.050*l; s.leg(m,A(m*(.195+.020*l),-.055+y,.09+.050*l),toe,toe+X*m*.22+Z*.02); s.deck=0.
    clasped(s); loop(s,X); s.head(np.radians(lean)*.5); s.folds(crunch=.4); return s,None
