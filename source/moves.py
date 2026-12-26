# SPDX-License-Identifier: AGPL-3.0-or-later
"""The two exercises. t: 0 = start (arms/legs straight), 1 = bottom. Technique rules are solved, not drawn."""
from figure import *
from scipy.optimize import brentq
from sculpt import WOMAN
ALL=[]; ARM=UPPER+FORE
def ex(id,down=1.9,low=.25,up=1.2,high=.5,frames=40,keys=(0,1),timeline=None,cyclic=False):
    def d(f):
        f.id=id; f.frames=frames; f.keys=keys; f.cyclic=cyclic
        a=high; b=a+down; c=b+low; f.timeline=timeline or [[0,0],[a,0],[b,1],[c,1],[round(c+up,3),0]]
        ALL.append(f.__name__); return f
    return d
@ex('back-squat')
def squat(t):
    s=Scene(); az=.09; stance=.185; out=np.radians(24); ay=-.055; mid=.0   # middle of the foot is y=0.0
    hz=.935+(.455-.935)*t; hy=.052-.312*t
    Lb,off=.485,-.118
    lean=brentq(lambda a:hy+Lb*np.sin(a)+off*np.cos(a)-mid,-.2,1.3); R=rotx(-lean); hip=A(0,hy,hz)
    s.torso(hip,R)
    bar=hip+R@A(0,off,Lb); s.barbell(bar)
    for m in(-1,1):
        toe=A(m*np.sin(out),np.cos(out),0); s.leg(m,A(m*stance,ay,az),toe,toe+A(0,0,.02))
        s.arm(m,bar+A(m*.40,0,0),A(m*.25,-.30,-1),R[:,1])
    s.head(lean*.62); s.folds(crunch=t)
    s.info=dict(lean=np.degrees(lean),bar_y=bar[1],hip_z=hip[2],knee=s.fr['leg1'][1],elbow=s.fr['arm1'][1],hand=bar+A(.4,0,0))
    a=np.radians(-36); T=A(0,.0,.93); cam=(T+A(np.sin(a)*5.2,np.cos(a)*5.2,.75),T,4.75); return s,cam
@ex('bench-press')
def bench(t):
    s=Scene(); top=.45; hz=top+.112; R=np.array([[1,0,0],[0,0,-1],[0,1,0]],float).T  # x stays, front -> up, head -> -y
    R=np.stack([A(1,0,0),A(0,0,1),A(0,-1,0)],1); hip=A(0,0,hz); sh=hip+R@SHO
    s.torso(hip,R); s.bench(top,-.80,.10)
    g=.352; zb=.1335; tuck=np.radians(58)
    bot=np.array([.162,zb]); topp=np.array([.0,.603]); u=1-t
    y=bot[0]+(topp[0]-bot[0])*u**.8; z=bot[1]+(topp[1]-bot[1])*u
    bar=A(0,sh[1]+y,sh[2]+z); s.barbell(bar)
    for m in(-1,1):
        s.arm(m,bar+A(m*g,0,0),A(m*.60,.62*t+.35*u,-1.0*t-.25*u),A(0,1,0))
        toe=unit(A(m*.42,1,0)); s.leg(m,A(m*.30,.40,.09),toe,A(m*.25,.6,1))
    s.head(-.20,back=.004); s.folds()
    s.info=dict(hand=bar+A(g,0,0),elbow=s.fr['arm1'][1],shoulder=s.fr['arm1'][0],knee=s.fr['leg1'][1])
    a=np.radians(35); T=A(.03,-.20,.66); cam=(T+A(np.sin(a)*4.4,np.cos(a)*4.4,2.9),T,4.6); return s,cam

def cam(az,el,T,size,dist=6.):
    """az: 0 = from the front (+y), 90 = from his right (+x), 180 = from behind. size: metres across the frame."""
    a,e=np.radians(az),np.radians(el); T=A(*T); return T+A(np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e))*dist,T,2*dist/size
X,Y,Z=A(1,0,0),A(0,1,0),A(0,0,1)
mix=lambda a,b,t:a+(b-a)*t
def upright(lean=0.): return rotx(-np.radians(lean))
def stand(s,w=.13,out=12,hy=.0,lean=2.,hz=.94,ay=-.055):
    s.torso(A(0,hy,hz),upright(lean)); o=np.radians(out)
    for m in(-1,1): toe=A(m*np.sin(o),np.cos(o),0); s.leg(m,A(m*w,ay,.09),toe,toe)

@ex('overhead-press',down=1.5,low=.45,up=1.7,high=.4)
def ohp(t):
    s=Scene(); stand(s,.13,12,.005,-3*(1-t)+1*t)
    sh=s.sho(1); z=sh[2]+mix(.055,.612,t); y=mix(.155,.0,np.clip((t-.45)/.55,0,1)**1.3); bar=A(0,y,z); s.barbell(bar)
    for m in(-1,1): s.arm(m,bar+X*m*.265,A(m*mix(.25,.55,min(1,2*t)),mix(.75,.25,t),-1+.6*t),Y)
    s.head(.02,back=.02*(1-t)); s.folds(); return s,cam(-34,6,(0,0,1.12),2.42)

@ex('romanian-deadlift')
def rdl(t):
    s=Scene(); lean=mix(3,68,t); by=mix(.115,-.015,t); a=np.radians(lean); hy=mix(.0,-.385,t); ch=mix(.852,.822,t); hz=.09+np.sqrt(ch**2-(hy+.055)**2)
    s.torso(A(0,hy,hz),upright(lean))
    for m in(-1,1): toe=A(m*.17,1,0); s.leg(m,A(m*.115,-.055,.09),toe,toe)
    sh=s.sho(1); g=.27; bar=A(0,by,sh[2]-np.sqrt(.619**2-(g-.193)**2-(sh[1]-by)**2)); s.barbell(bar)
    for m in(-1,1): s.arm(m,bar+X*m*g,A(m*.4,-1,0),-Y)
    s.head(np.radians(lean)*.30); s.folds(); s.info=dict(bar=bar,knee=s.fr['leg1'][1],sh=sh); return s,cam(-56,8,(0,-.06,.90),2.2)

def curl_arm(s,m,ang,x=.215,y=.07):
    sh=s.sho(m); e=sh+unit(A(m*(x-.193)/.29,y,-1))*UPPER; a=np.radians(ang); d=A(0,np.sin(a),-np.cos(a)); return e,e+d*FORE,A(0,np.cos(a),np.sin(a))
@ex('curl-21',keys=(0,.5,1),timeline=[[0,0],[.4,0],[1.3,.5],[1.5,.5],[2.6,0],[2.8,0],[3.6,.5],[3.8,.5],[4.7,1],[4.9,1],[5.9,.5],[6.1,.5],[7.0,1],[7.2,1],[8.9,0]],frames=48)
def curl21(t):
    s=Scene(); stand(s,.13,12,.0,1)
    ang=mix(16,90,t*2) if t<.5 else mix(90,142,t*2-1)
    for m in(-1,1): e,h,n=curl_arm(s,m,ang,.225); s.arm(m,h,palm=n,el=e)
    s.barbell(A(0,h[1],h[2]),r=.125,half=.018,inner=.60,sleeve=.24); s.head(.0); s.folds(); return s,cam(-34,6,(0,.05,.93),2.05)
@ex('hammer-curl')
def hammer(t):
    s=Scene(); stand(s,.12,12,.0,1); ang=mix(8,138,t)
    for i,m in enumerate((-1,1)):
        e,h,n=curl_arm(s,m,ang,.235); h=h+X*m*.0; s.arm(m,h,palm=-X*m,bar=n,el=e); s.dumbbell(110+5*i,h,n)
    s.head(); s.folds(); return s,cam(-36,6,(0,.03,.93),2.0)
@ex('lateral-raise')
def latraise(t):
    s=Scene(); stand(s,.12,12,.0,3); a=np.radians(mix(9,86,t))
    for i,m in enumerate((-1,1)):
        d=A(m*np.sin(a),.10,-np.cos(a)); e=s.sho(m)+unit(d)*UPPER; b=a-np.radians(mix(0,4,t)); d2=unit(A(m*np.sin(b),mix(.16,.32,t),-np.cos(b))); h=e+d2*FORE; n=A(-m*np.cos(a),0,-np.sin(a))
        ax=unit(np.cross(d2,n)); s.arm(m,h,palm=n,bar=ax,el=e); s.dumbbell(110+5*i,h,ax)
    s.head(); s.folds(); return s,cam(-27,10,(0,0,.93),2.08)
@ex('dumbbell-reverse-lunge')
def lunge(t):
    s=Scene(); hy=mix(0,-.33,t); hz=mix(.94,.545,t**1.1); s.torso(A(0,hy,hz),upright(mix(1,7,t)))
    # front (left) foot stays flat; the right one travels back and lands on the ball of the foot
    s.leg(-1,A(-.10,-.055,.09),Y,Y)
    lift=.10*np.sin(np.pi*min(t/.75,1)); q=np.clip(t/.75,0,1); p=np.radians(mix(0,50,q)); toe=A(.05,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p))
    ball=A(.10,mix(.075,-.70,q),lift+.015*q); s.leg(1,ball-toe*.13+up*.09,toe,Y,up=up)
    for i,m in enumerate((-1,1)): sh=s.sho(m); h=sh+A(m*.05,.02,-.615); s.arm(m,h,A(0,-1,0),-X*m,bar=Y); s.dumbbell(110+5*i,h,Y)
    s.head(np.radians(3)); s.folds(); return s,cam(66,6,(0,-.2,.90),1.95)

from gear import *
def rod3(s,ids,pts,r=.0125):
    for g,a,b in zip(ids,pts,pts[1:]): s.cone(g,a,b,r,r)
def slerp(a,b,t):
    a,b=unit(a),unit(b); w=np.arccos(np.clip(a@b,-1,1)); return a if w<1e-6 else (np.sin((1-t)*w)*a+np.sin(t*w)*b)/np.sin(w)
UPW=dict(down=1.2,low=.35,up=1.9,high=.35)   # first move is the effort, return is slower

@ex('lat-pulldown',**UPW)
def pulldown(t):
    s=Scene(); s.torso(A(0,0,.555),upright(mix(-2,-15,t)))
    for m in(-1,1): s.leg(m,A(m*.14,.44,.09),A(m*.15,1,0),Z)
    sh=s.sho(1); o,R=s.fr['torso']; ch=o+R@A(0,.135,.415); g=.40; top=A(0,.13,sh[2]+.590); bar=mix(top,ch,t); bar[1]+=.05*np.sin(np.pi*t)
    p=column(s,A(0,.80,0),-Y,top[2]-bar[2],1,True,out=.55); rod3(s,(90,90,90),[bar-X*.52-Z*.07,bar-X*.36,bar+X*.36,bar+X*.52-Z*.07],.0145); s.line(91,p,bar+Z*.05); s.cyl(92,bar+Z*.012,bar+Z*.06,.014)
    for m in(-1,1): s.arm(m,bar+X*m*.345,A(m*.55,-.35,-1),Y)
    for i,y in enumerate((.245,.345)): s.cyl(93+i,A(-.24,y,.665),A(.24,y,.665),.045,.012)
    s.tube(95,A(0,.80,.80),A(0,.295,.80),.022,Z); s.tube(96,A(0,.295,.80),A(0,.295,.665),.02)
    s.box(40,A(0,-.16,.415),np.eye(3),A(.145,.40,.035),.012); s.tube(41,A(0,-.40,.38),A(0,-.40,.04),.028); s.tube(42,A(0,.08,.38),A(0,.08,.04),.028); s.tube(43,A(-.24,-.40,.03),A(.24,-.40,.03),.03); s.tube(44,A(-.24,.08,.03),A(.24,.08,.03),.03)
    s.head(.12); s.folds(); return s,cam(140,8,(0,.17,1.03),2.62)

@ex('seated-cable-row',**UPW)
def cablerow(t):
    s=Scene(); s.torso(A(0,0,.118),upright(mix(7,-5,t)))
    for m in(-1,1): s.leg(m,A(m*.17,.775,.20),A(0,.30,1),Z,up=A(0,-1,.30))
    p=column(s,A(0,1.10,0),-Y,.02+.36*t,1,False); hc=mix(A(0,.637,.41),A(0,.185,.335),t); d=unit(p-hc); q=np.cross(d,X); q=q if q[2]>0 else -q
    for i,m in enumerate((-1,1)):
        s.arm(m,hc+X*m*.062,A(m*.22,-1,-.55),-X*m,bar=q); s.cyl(90+i,hc+X*m*.062-q*.055,hc+X*m*.062+q*.055,.0145)
        s.cone(92,hc+X*m*.058+d*.012,hc+d*.13,.010,.010)
        s.box(94+i,A(m*.17,.895,.215),frame(A(0,.30,1),A(0,1,-.3)),A(.075,.010,.17),.006); s.tube(96+i,A(m*.17,.92,.03),A(m*.17,.92,.20),.018)
    s.tube(98,A(-.2,.92,.03),A(.2,.92,.03),.025); s.line(99,hc+d*.13,p)
    s.head(.03); s.folds(crunch=.4); return s,cam(56,10,(0,.47,.80),2.3)

@ex('overhead-cable-triceps',**UPW)
def ohtri(t):
    s=Scene(); lean=24; s.torso(A(0,.0,.915),upright(lean)); s.leg(-1,A(-.11,.24,.09),Y,Y); toe=unit(A(.1,1,-.42)); s.leg(1,A(.11,-.365,.138),toe,Y,up=A(0,.42,1))
    p=column(s,A(0,-.98,0),Y,.05+.42*t,1,False); be=np.radians(18); fl=np.radians(mix(118,6,t)); a=be-fl; H=[]
    for i,m in enumerate((-1,1)):
        sh=s.sho(m); e=sh+unit(A(-m*.12,np.sin(be),np.cos(be)))*UPPER; d=unit(A(-m*.16,np.sin(a),np.cos(a))); h=e+d*FORE; n=-X*m; ax=unit(np.cross(d,n)); th=np.cross(d,n)*m; th=unit(th)
        s.arm(m,h,palm=n,bar=ax,el=e); s.cyl(90+i,h-th*.062,h+th*.05,.0135); s.cyl(92+i,h-th*.078,h-th*.056,.021); H.append(h+th*.05)
    c=(H[0]+H[1])/2; j=c+unit(p-c)*.20; [s.cone(94+i,h,j,.011,.011) for i,h in enumerate(H)]; s.line(96,j,p); s.head(.10); s.folds(); return s,cam(60,6,(0,-.24,1.06),2.42)

@ex('chest-supported-reverse-fly',**UPW)
def revfly(t):
    s=Scene(); i_=np.radians(38); zc=A(0,np.cos(i_),np.sin(i_)); fr=A(0,np.sin(i_),-np.cos(i_)); R=np.stack([X,fr,zc],1); hip=A(0,-.16,.72); s.torso(hip,R)
    for m in(-1,1): toe=unit(A(m*.1,1,-.35)); s.leg(m,A(m*.30,-.62,.131),toe,A(m*.55,.6,-.7),up=A(0,.35,1))
    a=np.radians(mix(4,84,t)); up=-fr
    for i,m in enumerate((-1,1)):
        base=slerp(-Z,unit(X*m*1.0+zc*.02),mix(0,.93,t)); sh=s.sho(m); e=sh+unit(base+A(m*.05,0,0))*UPPER; d=unit(base+(fr*.5-Z*.2)*mix(.12,.30,t)+zc*.05); h=e+d*FORE
        n=unit(np.cross(d,Y)); n=n*(1 if (n@(-X*m)+n@(-Z)*t)>0 else -1); ax=unit(np.cross(d,n)); s.arm(m,h,palm=n,bar=ax,el=e); s.dumbbell(110+5*i,h,ax)
    hinge=hip+fr*.118-zc*.02; adjustable_bench(s,hinge-Z*.085,zc,.15,.70,top_w=.12)
    s.head(.12); s.folds(); return s,cam(38,14,(0,-.03,.68),2.1)

@ex('pull-up',**UPW)
def pullup(t):
    s=Scene(); zb=2.20; g=.29; lean=mix(-2,-13,t); R=upright(lean); drop=mix(.608,.050,t); sy=mix(-.01,-.165,t); sh=A(0,sy,zb-drop); s.torso(sh-R@A(0,0,.462),R)
    hip=s.fr['pelvis'][0]
    for m in(-1,1): s.leg(m,hip+A(m*.07,-.16,-.80),A(0,.55,-1),Y,up=A(0,.6,.8))
    for m in(-1,1): s.arm(m,A(m*g,0,zb),A(m*.75,-.12,-1),Y)
    rack(s,0,1.05,2.25,.60,zbar=zb); s.head(mix(.02,.22,t)); s.folds(); return s,cam(146,3,(0,.25,1.24),3.0)
@ex('hanging-leg-raise',**UPW)
def legraise(t):
    s=Scene(); zb=2.20; g=.27; k=t; Rc=upright(mix(2,-9,k)); Rp=upright(mix(2,-30,k)); sh=A(0,mix(-.0,-.05,k),zb-.612); ch=sh-Rc@A(0,0,.462); hip=ch+Rc@A(0,0,.16)-Rp@A(0,0,.16); s.torso(hip,Rp,Rc)
    a=np.radians(mix(3,90,k))
    for m in(-1,1): d=A(0,np.sin(a),-np.cos(a)); q=hip+Rp@A(m*.088,0,0); s.leg(m,q+d*.853+X*m*-.03,unit(d*.75+A(0,np.cos(a),np.sin(a))),A(0,np.cos(a),np.sin(a)),up=A(0,np.cos(a),np.sin(a))-d)
    for m in(-1,1): s.arm(m,A(m*g,0,zb),A(m*.6,-.5,-.3),Y)
    rack(s,0,-1.0,2.25,.60,zbar=zb); s.head(-.02); s.folds(crunch=t); return s,cam(58,3,(0,-.06,1.12),2.75)

@ex('landmine-row',**UPW)
def lmrow(t):
    s=Scene(); s.torso(A(0,-.30,.80),upright(47)); piv=A(0,-1.42,.12)
    for m in(-1,1): toe=A(m*.2,1,0); s.leg(m,A(m*.21,-.08,.09),toe,toe)
    lo=np.arctan2(.36,1.50); hi=np.arctan2(.625,1.50); a=mix(lo,hi,t); d=A(0,np.cos(a),np.sin(a)); up=A(0,-np.sin(a),np.cos(a)); B=lambda x:piv+d*x
    s.cyl(BAR,B(.05),B(1.66),.0145); s.cyl(27,B(1.655),B(1.69),.04,.006); s.cyl(28,B(1.69),B(2.05),.025); s.disc(29,B(1.75),d,.03,.17); s.disc(30,B(1.805),d,.024,.17)
    s.cyl(60,B(-.04),B(.24),.034,.008); s.box(61,piv-Y*.03,np.eye(3),A(.045,.05,.05)); s.tube(62,A(0,-1.53,0),A(0,-1.53,1.0),.035); s.tube(63,A(-.0,-1.53,.03),A(0,-2.0,.03),.03,Z)
    c=B(1.50)+up*.045
    for i,m in enumerate((-1,1)):
        h=c+X*m*.085; s.cyl(64+i,h-d*.075,h+d*.075,.0145); s.arm(m,h,A(m*.25,-1,.45),-X*m,bar=d); s.cone(66+i,h+d*.07,B(1.57),.011,.011)
    s.head(np.radians(24)); s.folds(); return s,cam(62,8,(0,-.42,.72),2.35)

@ex('triceps-dip')
def dip(t):
    s=Scene(); zb=1.30; dz=mix(.618,.415,t); lean=mix(3,14,t); R=upright(lean); sh=A(0,mix(.02,.10,t),zb+dz); s.torso(sh-R@A(0,0,.462),R); hip=s.fr['pelvis'][0]
    for m in(-1,1): s.leg(m,hip+A(m*.055,-.20,-.77),A(0,.75,-.7),Y,up=A(0,.7,.75))
    for i,m in enumerate((-1,1)):
        s.arm(m,A(m*.255,.02,zb),A(m*.06,-1,-.05),-X*m,bar=Y); s.cyl(60+i,A(m*.255,-.42,zb),A(m*.255,.13,zb),.0165,.006); s.tube(62+i,A(m*.255,-.42,0),A(m*.255,-.42,zb+.05),.028)
        s.tube(64+i,A(m*.255,-.62,.03),A(m*.255,.30,.03),.03,Z); s.box(66+i,A(m*.255,-.28,zb+.055),np.eye(3),A(.05,.13,.025),.012)
    s.tube(68,A(-.255,-.42,.03),A(.255,-.42,.03),.03); s.tube(69,A(-.255,-.42,1.12),A(.255,-.42,1.12),.028); s.box(70,A(0,-.36,1.56),np.eye(3),A(.12,.03,.24),.014); s.tube(71,A(0,-.42,1.12),A(0,-.42,1.72),.026)
    s.head(np.radians(lean)*.6); s.folds(); return s,cam(-42,5,(0,-.08,1.08),2.42)

@ex('cable-lateral-raise',**UPW)
def cablelat(t):
    s=Scene(); stand(s,.12,12,.0,2); a0=A(-.30,.30,-.86); a1=A(.985,.16,-.03); sh=s.sho(1); mid=A(.42,.50,-.76)
    d=slerp(slerp(a0,mid,t),slerp(mid,a1,t),t); h=sh+d*mix(.585,.612,t); pal=slerp(A(.25,-1,-.05),A(0,.02,-1),t)
    ax=unit(np.cross(d,pal)); s.arm(1,h,A(.35,-.55,.25),pal,bar=ax); s.arm(-1,s.sho(-1)+A(-.045+WOMAN*.036,.10,-.50),A(-1,-.75,-.1),A(1,-.1,-.1),flat=A(.35,.75,-.55))
    p=column(s,A(-.98,.16,0),X,.05+.55*t,1,False); g=unit(p-h); s.cyl(90,h-ax*.055,h+ax*.055,.0145); q=h+g*.115; s.cone(91,h-ax*.055,q,.006,.006); s.cone(92,h+ax*.055,q,.006,.006); s.line(93,q,p)
    s.side=1; s.head(); s.folds(); return s,cam(12,6,(-.18,0,1.04),2.38)

def machine(s,ky,kz,ang,front_side,yb):
    """Bench with a lever hinged at the knee line. ang: shank angle from hanging; front_side: roller in front (+1) or behind (-1) the ankle."""
    d=A(0,np.sin(ang),-np.cos(ang)); fr=A(0,np.cos(ang),np.sin(ang)); c=A(0,ky,kz)+d*.385+fr*front_side*.088; s.cyl(60,c-X*.23,c+X*.23,.042,.012)
    for i,m in enumerate((-1,1)): s.tube(61+i,A(m*.25,ky,kz),c+X*m*.25,.018,X)
    [s.cyl(63,A(q*.175,ky,kz),A(q*.275,ky,kz),.022) for q in(-1,1)]; e=A(0,ky,kz)+d*.20-fr*front_side*.0; s.cyl(64,e+X*.25,e+X*.40,.02); s.disc(65,e+X*.30,X,.022,.125)
@ex('lying-leg-curl',**UPW)
def legcurl(t):
    s=Scene(); R=np.stack([X,-Z,Y],1); top=.52; hip=A(0,0,top+.118); s.torso(hip,R); th=np.radians(mix(6,118,t)); kn0=hip+A(0,-.43,-.03)
    for m in(-1,1):
        f=A(0,-np.cos(th),np.sin(th)); fr=A(0,-np.sin(th),-np.cos(th)); h=hip+X*m*.088; k=h+unit(A(0,-.43,-.03))*.43; s.leg(m,k+f*.43,unit(fr+f*.25),None,up=-f,kn=k)
        s.arm(m,A(m*.156,.70,top-.050),A(m*1,.1,-.75),A(-m*.4,0,1),bar=Y)
    a=np.pi/2+th; c=kn0-Z*.0; d=A(0,-np.cos(th),np.sin(th)); fr=A(0,-np.sin(th),-np.cos(th)); q=c+d*.385-fr*.088; s.cyl(60,q-X*.23,q+X*.23,.042,.012)
    for i,m in enumerate((-1,1)): s.tube(61+i,c+X*m*.25,q+X*m*.25,.018,X)
    [s.cyl(63,c+X*q*.175,c+X*q*.275,.022) for q in(-1,1)]; e=c+d*.2; s.cyl(64,e+X*.25,e+X*.40,.02); s.disc(65,e+X*.30,X,.022,.125)
    s.box(40,A(0,.24,top-.035),np.eye(3),A(.15,.60,.035),.012); s.tube(41,A(0,-.36,top-.09),A(0,.80,top-.09),.028,Z)
    for i,y in enumerate((-.22,.68)): s.tube(42+i,A(0,y,top-.09),A(0,y,.03),.028); s.tube(44+i,A(-.24,y,.03),A(.24,y,.03),.03)
    s.tube(46,A(0,-.22,.05),A(0,.68,.05),.026,Z); [s.tube(47+i,A(0,-.36,top-.09),A(m*.25,kn0[1],kn0[2]),.018,X) for i,m in enumerate((-1,1))]
    s.head(.35,back=.0); s.folds(); return s,cam(58,14,(0,-.02,.50),2.15)
@ex('leg-extension',**UPW)
def legext(t):
    s=Scene(); lean=-18; hip=A(0,0,.655); s.torso(hip,upright(lean)); ph=np.radians(mix(4,84,t)); k0=hip+unit(A(0,.43,-.005))*.43
    for m in(-1,1):
        f=A(0,np.sin(ph),-np.cos(ph)); fr=A(0,np.cos(ph),np.sin(ph)); k=k0+X*m*.088; s.leg(m,k+f*.43,unit(fr-f*.12),None,up=-f,kn=k); s.arm(m,A(m*.175,-.02,.525),A(m*.35,-1,.0),A(-m,0,.1),bar=Y)
    machine(s,k0[1],k0[2],ph,1,0); b=upright(lean)@Z; hinge=A(0,-.10,.545); adjustable_bench(s,hinge+Y*.0,b,.46,.74,top_w=.15,feet=False); s.discs=s.discs
    s.tube(42,A(0,.22,.46),A(0,.22,.03),.028); s.tube(43,A(0,-.42,.03),A(0,-.42,.5),.028); s.tube(44,A(-.24,.22,.03),A(.24,.22,.03),.03); s.tube(45,A(-.24,-.42,.03),A(.24,-.42,.03),.03); s.tube(46,A(0,-.42,.05),A(0,.22,.05),.026,Z)
    s.tube(47,A(0,-.42,.46),A(0,.34,.46),.028,Z); s.tube(48,A(0,-.42,.46),hinge+b*.45-A(0,.075,.02),.022); [s.tube(56+i,A(m*.03,.34,.46),A(m*.25,k0[1],k0[2]),.018,X) for i,m in enumerate((-1,1))]
    s.head(np.radians(-lean)*-.7); s.folds(crunch=.3); return s,cam(60,10,(0,.12,.70),2.05)

@ex('dumbbell-calf-raise',down=1.0,low=.5,up=1.6,high=.45)
def calf(t):
    s=Scene(); s.floor=Z; p=np.radians(mix(-20,38,t)); toe=A(0,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); hs=.13; ball=A(0,.0,hs+.002+.007*max(0,np.sin(p))); an=ball-toe*.13+up*.09
    hy=mix(-.045,-.02,t); hz=an[2]+np.sqrt(.853**2-(hy-an[1])**2); s.torso(A(0,hy,hz),upright(1))
    for i,m in enumerate((-1,1)): s.leg(m,an+X*m*.095,toe,Y,up=up); h=s.sho(m)+A(m*.05,.03,-.612); s.arm(m,h,A(0,-1,0),-X*m,bar=Y); s.dumbbell(110+5*i,h,Y)
    s.box(60,A(0,.125,hs/2),np.eye(3),A(.34,.17,hs/2),.006); s.head(); s.folds(); return s,cam(60,8,(0,.02,1.02),2.2)

@ex('cable-crunch',**UPW)
def cablecrunch(t):
    s=Scene(); hip=A(0,mix(-.10,-.13,t),.475); Rp=upright(mix(8,26,t)); Rc=upright(mix(14,84,t)); s.torso(hip,Rp,Rc)
    for m in(-1,1): s.leg(m,A(m*.11,-.44,.052),unit(A(0,-.927,-.375)),A(0,1,-.3),up=A(0,.375,-.927))
    o,R=s.fr['torso']; H=[]; p=column(s,A(0,.86,0),-Y,.06+.36*t,1,True,out=.52); s.head(-.12); c,Hh=s.fr['head']
    j=c+Hh@A(0,.05,.0)+unit(p-c)*.30; 
    for i,m in enumerate((-1,1)):
        h=c+Hh@A(m*.150,.075,-.02); d=unit(j-h); s.arm(m,h,R@A(m*.35,.8,-.9),-X*m,bar=d); s.cyl(90+i,h-d*.06,h+d*.05,.0135); s.cyl(92+i,h-d*.078,h-d*.056,.021); s.cone(94+i,h+d*.05,j,.011,.011)
    s.line(96,j,p); s.folds(crunch=t); s.box(97,A(0,-.18,.008),np.eye(3),A(.32,.48,.008),.004); return s,cam(58,7,(0,.18,1.02),2.45)

@ex('weighted-back-extension',**UPW)
def backext(t):
    s=Scene(); q=np.radians(45); ld=A(0,-np.sin(q),-np.cos(q)); fr=A(0,np.cos(q),-np.sin(q)); hip=A(0,.10,.98); s.torso(hip,upright(mix(128,45,t)),None)
    for m in(-1,1): h=s.fr['pelvis'][0]+s.fr['pelvis'][1]@A(m*.088,0,0); s.leg(m,h+ld*.855+X*m*.01,fr,fr,up=-ld)
    o,R=s.fr['torso']; c=o+R@A(0,.150,.315); s.disc(90,c,R[:,1],.017,.165)
    for i,m in enumerate((1,-1)): s.arm(m,c+R@A(-m*.075,.042+.040*i,.035-.05*i),R@A(m*.8,.25,-.9),-R[:,1],flat=R@A(-m*.95,0,.25))
    an=hip+ld*.855; s.box(40,hip+ld*.20+fr*.135,np.stack([X,fr,-ld],1),A(.20,.035,.13),.014); s.tube(41,hip+ld*.20+fr*.17,hip+ld*.86+fr*.17,.028,X); s.cyl(42,an-ld*.05-fr*.09-X*.24,an-ld*.05-fr*.09+X*.24,.040,.012)
    s.box(43,an+ld*.108+fr*.05,np.stack([X,fr,-ld],1),A(.22,.15,.010),.004); b=hip+ld*.35+fr*.17; s.tube(44,b,A(0,b[1]+.12,.03),.028,X); s.tube(45,A(0,an[1]-.05,.03),A(0,b[1]+.42,.03),.03,Z); s.tube(46,A(-.28,b[1]+.42,.03),A(.28,b[1]+.42,.03),.03); s.tube(47,A(-.28,an[1]-.05,.03),A(.28,an[1]-.05,.03),.03)
    s.tube(48,an+ld*.02+fr*.17,A(0,an[1]-.0,.03),.028,X); s.head(.05); s.folds(); return s,cam(68,8,(0,.12,.86),2.3)

@ex('hip-thrust',**UPW)
def hipthrust(t):
    s=Scene(); th=np.radians(mix(36,0,t)); c,q=np.cos(th),np.sin(th); R=np.stack([X,A(0,q,c),A(0,-c,q)],1); piv=A(0,0,.43); hip=piv-R@A(0,-.118,.37); s.torso(hip,R)
    for m in(-1,1): toe=A(m*.18,1,0); s.leg(m,A(m*.17,.80,.09),toe,A(m*.12,.1,1))
    bar=hip+R@A(0,.158,.015); s.barbell(bar,r=.20); s.cyl(90,bar-X*.20,bar+X*.20,.042,.012)
    for m in(-1,1): s.arm(m,bar+X*m*.47,A(m*.5,-.3,.5),-Z)
    s.box(40,A(0,-.145,.395),np.eye(3),A(.60,.145,.035),.012); s.tube(41,A(-.5,-.145,.33),A(.5,-.145,.33),.026)
    for i,m in enumerate((-1,1)): s.tube(42+i,A(m*.42,-.145,.33),A(m*.42,-.145,.03),.028); s.tube(44+i,A(m*.42,-.36,.03),A(m*.42,.07,.03),.03,Z)
    s.head(-.45); s.folds(crunch=.6*(1-t)); return s,cam(38,17,(0,.18,.45),2.2)

@ex('side-plank',timeline=[[0,0],[1.6,1],[3.2,0]],frames=12,keys=(0,))
def sideplank(t):
    s=Scene(); a=np.radians(15.5+.5*t); zc=A(np.cos(a),0,np.sin(a)); xr=A(np.sin(a),0,-np.cos(a)); R=np.stack([xr,Y,zc],1); elz=.045; sh=A(.0,0,elz+UPPER+.003); o=sh-R@SHO; s.torso(o,R)
    for m in(1,-1): h=o+R@A(.088*m+WOMAN*(m<0)*.014,0,0); s.leg(m,o+R@A(.088*m,0,0)-zc*.852+xr*(.034-m*.044+WOMAN*(m<0)*.006),Y,Y,up=zc)
    s.arm(1,sh+A(-.150,.294,-UPPER-.012),-Y-Z,-Z,flat=A(-.35,.94,0),el=sh-Z*UPPER+Y*.0); q=o+R@A(-.155,.045,.10); s.arm(-1,q,R@A(-1,-.35,.1),R@A(1,-.2,0),flat=R@A(.35,.55,-.75))
    s.box(40,A(-.55,.12,.007),np.eye(3),A(1.0,.36,.007),.004); s.head(.0); s.folds(); return s,cam(8,13,(-.53,.05,.45),2.45)

@ex('bird-dog',down=1.6,low=.9,up=1.6,high=.4)
def birddog(t):
    s=Scene(); a=np.radians(12); z=A(0,np.cos(a),np.sin(a)); R=np.stack([X,np.cross(z,X),z],1); hip=A(0,0,.495); s.torso(hip,R)
    s.leg(1,A(.088,-.425,.052),unit(A(0,-.927,-.375)),A(0,.6,-1),up=A(0,.375,-.927)); sh=s.sho(-1); s.arm(-1,A(-.193,sh[1]+.055,.026),A(-.35,-1,0),-Z,flat=Y)
    h=hip-X*.088; b=np.radians(mix(0,88,t)); kb=np.radians(mix(88,2,t**.8)); u=A(0,-np.sin(b),-np.cos(b)); k=h+u*.43; f=A(0,-np.sin(b+kb),-np.cos(b+kb)) if t<1 else A(0,-np.sin(b),-np.cos(b)); f=A(0,-np.sin(min(b+kb,np.radians(90))),-np.cos(min(b+kb,np.radians(90))))
    fr=np.cross(X,f); fr=fr if fr[2]<0 or fr[1]>0 else -fr; toe=unit(mix(f,fr,mix(.05,.85,t))); s.leg(-1,k+f*.43+Z*0,toe,None,up=unit(-f*.9*t+fr*(-0)-(1-t)*fr*-1),kn=k)
    sr=s.sho(1); an=np.radians(mix(6,97,t)); d=A(0,np.sin(an),-np.cos(an)); r=min(ARM-.004,(sr[2]-.026-.02*min(1,8*t))/max(np.cos(an),.01)) if an<1.5 else ARM-.004; fl=slerp(Y,unit(d+Y*.4),t); s.arm(1,sr+d*r,A(.35,-.8*(1-t)-.1,-.9*t),slerp(-Z,-X,t),flat=fl)
    s.box(40,A(0,.02,.007),np.eye(3),A(.34,.92,.007),.004); s.head(.25); s.folds(); return s,cam(62,10,(0,-.05,.42),2.3)

@ex('landmine-180',keys=(0,.5,1),timeline=[[0,0],[.3,0],[1.5,.5],[2.7,1],[3.1,1],[4.3,.5],[5.5,0]],frames=48)
def landmine(t,LB=.138):
    s=Scene(); q=2*t-1; w=np.radians(-40*q-7*(1-q*q)); c,k=np.cos(w),np.sin(w); Rz=np.array([[c,-k,0],[k,c,0],[0,0,1.]]); Rp=upright(5); s.torso(A(0,-.02-LB+.03*q*q,.90),np.array([[np.cos(w*.35),-np.sin(w*.35),0],[np.sin(w*.35),np.cos(w*.35),0],[0,0,1.]])@Rp,Rz@Rp)
    for m in(-1,1): toe=A(m*.35,1,0); s.leg(m,A(m*.30,-.055-LB,.09),toe,toe)
    piv=A(0,1.60,.12); x=.36*np.sin(q*np.pi/2); z=mix(1.44,1.04,q*q); L=1.77; y=1.60-np.sqrt(L*L-x*x-(z-.12)**2); e=A(x,y,z); d=unit(e-piv); B=lambda r:piv+d*r
    s.cyl(BAR,B(.05),B(L-.34),.0145); s.cyl(27,B(L-.36),B(L-.33),.038,.006); s.cyl(28,B(L-.33),B(L+.05),.025); s.disc(29,B(L-.295),d,.018,.115); s.cyl(60,B(-.04),B(.24),.034,.008)
    s.box(61,piv+Y*.03,np.eye(3),A(.045,.05,.05)); s.tube(62,A(0,1.71,0),A(0,1.71,.55),.035); s.box(63,A(0,1.71,.008),np.eye(3),A(.16,.16,.008),.003)
    o,R=s.fr['torso']
    for m in(-1,1): s.arm(m,B(L-.075+.040*m),A(m*.8,-.1,-1),R@A(-m,.10,.25),bar=d)
    s.head(); s.folds(); return s,cam(-36,8,(0,.48,.95),2.45)

@ex('incline-treadmill-walk',cyclic=True,timeline=[[0,0],[1.15,1]],frames=32,keys=(0,.5))
def walk(t):
    s=Scene(); al=np.radians(8); ca,sa=np.cos(al),np.sin(al); s.floor=A(0,-sa,ca); D=lambda y,z:A(0,y*ca-z*sa,.17+y*sa+z*ca); bob=.012*np.cos(4*np.pi*(t-.08)); hip=A(0,-.02-.17*ca,.17+.895+bob-.17*sa); tw=np.radians(7)*np.cos(2*np.pi*t)
    rz=lambda w:np.array([[np.cos(w),-np.sin(w),0],[np.sin(w),np.cos(w),0],[0,0,1.]]); s.torso(hip,rz(tw)@upright(5),rz(-tw)@upright(5))
    for m,p in((1,t%1),(-1,(t+.5)%1)):
        if p<.62:
            y=mix(.32,-.36,p/.62); pit=np.interp(p,[0,.08,.36,.62],[16,0,0,-42])
        else: v=(p-.62)/.38; e=v*v*(3-2*v); y=mix(-.36,.32,e); pit=np.interp(v,[0,.45,.8,1],[-42,-14,10,16])
        lift=0 if p<.62 else .055*np.sin(np.pi*(p-.62)/.38); pt=np.radians(pit)+al; toe=A(0,np.cos(pt),np.sin(pt)); up=A(0,-np.sin(pt),np.cos(pt))
        y-=.17; piv=D(y+.13,lift) if pit<0 else D(y-.045,lift); an=(piv-toe*.13 if pit<0 else piv+toe*.045)+up*.09+X*m*.085; s.leg(m,an,toe,Y,up=up)
        sw=np.radians(21*np.cos(2*np.pi*(p+.5))+2); s_=s.sho(m); el=s_+unit(A(m*.10,np.sin(sw),-np.cos(sw)))*UPPER; b=sw+np.radians(38+8*np.cos(2*np.pi*(p+.5))); f=A(-m*.06,np.sin(b),-np.cos(b)); f=unit(f); s.arm(m,el+f*FORE,palm=-X*m,bar=unit(np.cross(f,X)),el=el)
    Rr=np.stack([X,A(0,ca,sa),A(0,-sa,ca)],1); s.box(40,D(.12,-.012),Rr,A(.235,.92,.012),.004)
    for i,m in enumerate((-1,1)):
        s.box(41+i,D(.12,-.010)+X*m*.285,Rr,A(.045,.96,.032),.008); b0=D(1.03,.0)+X*m*.33; b1=A(m*.33,.86,1.30); s.tube(43+i,b0,b1,.03,X); s.tube(45+i,b1-Z*.10,A(m*.33,.70,1.19),.022,X); s.tube(47+i,D(-.78,-.05)+X*m*.26,A(m*.26,D(-.78,0)[1],.01),.03,X); s.tube(49+i,A(m*.30,1.08,.27),A(m*.30,1.08,.0),.035,X)
    s.box(51,D(1.12,.045),Rr,A(.32,.13,.065),.03); s.box(52,A(0,.90,1.34),rotx(-.55),A(.36,.03,.13),.014); s.box(53,A(0,.872,1.365),rotx(-.55),A(.13,.008,.06),.004); s.head(-.05); s.folds(); return s,cam(68,7,(0,.16,1.06),2.5)

JL=.885   # lever arm, pivot to grip, handle included
@ex('jammer-chest-press',down=1.5,low=.45,up=1.8,high=.5)
def jchest(t,back=40,pz=1.65,off=.165,eh=-.62):
    """Seated outside the rack, back to it. back: backrest angle from the floor. off: how far the handles start from the chest, eh: height of the elbows at the start. The angle matches the mean direction of the arc, so the push stays square to the chest."""
    s=Scene(); lean=back-90; hip=A(0,0,.565); Rt=upright(lean); s.torso(hip,Rt); sh=s.sho(1); f=Rt[:,1]; g=.33
    p0=sh*A(0,1,1)+f*off-Rt[:,2]*.075; a0=np.arccos((pz-p0[2])/JL); py=p0[1]-JL*np.sin(a0)
    at=lambda a:A(0,py+JL*np.sin(a),pz-JL*np.cos(a))
    a1=brentq(lambda a:np.linalg.norm(at(a)+X*g-sh)-.605,a0+.1,a0+1.2); a=a0+(a1-a0)*t; h=at(a)
    jammer(s,py,pz,a,JL,1,x=.56,grip=.33); rack(s,py-1.1,py)
    d=unit(A(0,np.cos(a),np.sin(a)))
    for m in(-1,1):
        s.arm(m,h+X*m*g,Rt@A(m*.85,-.55+.2*t,mix(eh,-.62,t)),d)
        toe=unit(A(m*.25,1,0)); s.leg(m,A(m*.22,.50,.09),toe,A(m*.2,.8,1))
    b=Rt[:,2]; adjustable_bench(s,hip-f*.125-b*.10,b,.42,.80); s.head(.30); s.folds(crunch=.2)
    s.info=dict(a0=np.degrees(a0),a1=np.degrees(a1),pivot_y=py,h0=at(a0),h1=at(a1),sh=sh,dir=np.degrees((a0+a1)/2)); return s,cam(-40,12,(0,.1,.95),2.6)

@ex('jammer-shoulder-press',down=1.4,low=.4,up=1.8,high=.5)
def jshoulder(t,pz=1.65):
    """Standing, facing the rack. The arms pass the horizontal half way up, so the handles rise almost straight."""
    s=Scene(); lean=mix(2,9,t); hy=mix(.02,.05,t); s.torso(A(0,hy,.905),upright(lean)); sh=s.sho(1); g=.33
    for m,y,o in((1,.17,6),(-1,-.335,10)):
        a=np.radians(o); toe=A(m*np.sin(a),np.cos(a),0)
        if y>0: s.leg(m,A(m*.13,y-.03,.09),toe,toe)
        else: p=np.radians(-38); tt=A(m*np.sin(a),np.cos(p),np.sin(p)); up=A(0,-np.sin(p),np.cos(p)); s.leg(m,A(m*.13,y,.030)+up*.09-unit(tt)*.13-A(0,.0,.017),unit(tt),toe,up=up)
    z0=1.43; a0=np.arccos((pz-z0)/JL); py=.055+.155+JL*np.sin(a0)
    at=lambda a:A(0,py-JL*np.sin(a),pz-JL*np.cos(a)); F=Scene(); F.torso(A(0,.05,.905),upright(9)); s1=F.sho(1)
    a1=brentq(lambda a:np.linalg.norm(at(a)+X*g-s1)-.607,a0+.25,a0+1.3); a=a0+(a1-a0)*t; h=at(a)
    jammer(s,py,pz,a,JL,-1,x=.56,grip=.33); rack(s,py+1.1,py); n=unit(A(0,1,.25*(1-t)))
    for m in(-1,1): s.arm(m,h+X*m*g,A(m*mix(.45,.6,t),mix(.5,.2,t),-1+.5*t),n)
    s.head(.04); s.folds(); s.info=dict(a0=np.degrees(a0),a1=np.degrees(a1),h0=at(a0),h1=at(a1),sh=s1); return s,cam(140,8,(0,.3,1.1),2.5)

@ex('jammer-row',**UPW)
def jrow(t,pz=1.50):
    """Bent over, facing the rack: the arms swing from hanging towards the belly, square to the torso."""
    s=Scene(); lean=47; hip=A(0,-.21,.845); Rt=upright(lean); s.torso(hip,Rt); sh=s.sho(1); g=.33
    for m in(-1,1): toe=unit(A(m*.18,1,0)); s.leg(m,A(m*.14,-.055,.09),toe,toe)
    end=hip+Rt@A(0,.150,.205); a1=np.arccos((pz-end[2])/JL); py=end[1]+JL*np.sin(a1); at=lambda a:A(0,py-JL*np.sin(a),pz-JL*np.cos(a))
    a0=brentq(lambda a:np.linalg.norm(at(a)+X*g-sh)-.607,a1-1.1,a1-.15); a=a0+(a1-a0)*t; h=at(a)
    jammer(s,py,pz,a,JL,-1,x=.56,grip=.33); rack(s,py+1.1,py); el=Rt@A(0,-1,0)
    for m in(-1,1): fd=unit(h+X*m*g-sh*A(m,1,1)); n=unit(mix(-Y*.9-Z*.2,-A(0,.35,1),t)); s.arm(m,h+X*m*g,el+X*m*.45,n)
    s.head(np.radians(lean)*.45); s.folds(); s.info=dict(a0=np.degrees(a0),a1=np.degrees(a1),h0=at(a0),h1=at(a1),sh=sh,py=py); return s,cam(60,8,(0,.2,.95),2.5)

@ex('jammer-leg-press',down=1.8,low=.3,up=1.3,high=.4)
def jleg(t,back=70,pz=1.50):
    """Seated inside the rack facing out, foot plate pinned across the two arms. t=0 legs almost straight, 1 knees bent."""
    s=Scene(); hip=A(0,0,.565); Rt=upright(back-90); s.torso(hip,Rt); py=.60; R_=JL-.02
    def foot(a):
        d=A(0,np.sin(a),-np.cos(a)); tg=A(0,np.cos(a),np.sin(a)); c=A(0,py,pz)+d*R_; return c,-d,tg
    def ank(a): c,u,tg=foot(a); return c-tg*.012-tg*.09-u*.045
    hj=s.fr['pelvis'][0]; D_=lambda a:np.linalg.norm(ank(a)-hj); a0=brentq(lambda a:D_(a)-.825,.0,1.2); a1=brentq(lambda a:D_(a)-.60,-.5,a0); a=a0+(a1-a0)*t; c,u,tg=foot(a)
    jammer(s,py,pz,a,JL,1,x=.56,handle=False); rack(s,py-1.25,py); s.box(140,c+tg*.004+u*.03,np.stack([X,tg,u],1),A(.555,.012,.13),.004)
    for m in(-1,1):
        s.leg(m,ank(a)+X*m*.13,unit(u+X*m*.12),A(m*.25,.3,1),up=-tg); s.arm(m,A(m*.168,.06,.445),A(m*.35,-1,.0),A(-m,0,.1),bar=Y)
    b=Rt[:,2]; adjustable_bench(s,hip-Rt[:,1]*.125-b*.10,b,.36,.80); s.head(.12); s.folds(crunch=.3)
    s.info=dict(a0=np.degrees(a0),a1=np.degrees(a1),c0=foot(a0)[0],c1=foot(a1)[0]); return s,cam(50,10,(0,.2,.9),2.5)
