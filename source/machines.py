# SPDX-License-Identifier: AGPL-3.0-or-later
"""The machines found in most commercial gyms: weight stacks, plate loaded sleds, seats with pads. Written like common.py: one function of t per exercise, 0 = start, 1 = end."""
from assisted import *
from sculpt import WOMAN

def pad(s,c,R,h,g=40): s.box(g,c,R,A(*h),.014)
def tower(s,o,d,pull,g=60,h=1.70,w=.17):
    """Weight stack in its frame. o: middle of the base, d: towards the lifter, pull: how far the chosen plates are lifted."""
    l=np.cross(d,Z); B=lambda a,b,c:o+l*a+d*b+Z*c; K=np.stack([l,d,Z],1)
    for i,m in enumerate((-1,1)): s.tube(g+i,B(m*w,0,0),B(m*w,0,h),.030); s.cyl(g+2+i,B(m*.06,0,.05),B(m*.06,0,h-.03),.009)
    s.tube(g+4,B(-w,0,h-.03),B(w,0,h-.03),.030); s.tube(g+5,B(-w,0,.03),B(w,0,.03),.030)
    n=16; top=7
    for i in range(n): s.box(g+6+i%3,B(0,0,.10+.034*i+(pull if i>=n-top else 0)),K,A(.115,.050,.0145),.003)
    s.cyl(g+9,B(0,0,.10+.034*n+pull-.02),B(0,0,h-.05),.005)
def chair(s,hip,lean,back=.78,deep=.36,wide=.155,yb=None,front=.20,seat=.106):
    """Seat and back pad of a machine under the lifter, on one post, with a foot at each end."""
    R=upright(lean); f,b=R[:,1],R[:,2]; o=hip-f*.140-b*.060
    pad(s,o+b*(back/2+.03),np.stack([X,f,b],1),(wide,.034,back/2)); pad(s,A(0,hip[1]-.10+deep/2,hip[2]-seat),np.eye(3),(wide+.02,deep/2,.034))
    y0=hip[1]+front; y1=o[1]+b[1]*back*.6-.09 if yb is None else yb; z=hip[2]-.184
    s.tube(41,A(0,y0,.04),A(0,y0,z),.032); s.tube(42,A(0,y1,z),A(0,y0+.02,z),.032,Z); q=o+b*back*.62-f*.03; s.tube(43,A(0,y1,.04),A(0,y1,q[2]),.032); s.tube(44,A(0,y1,q[2]-.03),q,.026,Z)
    s.tube(45,A(0,y1,.035),A(0,y0,.035),.032,Z)
    for i,y in enumerate((y0,y1)): s.tube(46+i,A(-.30,y,.03),A(.30,y,.03),.03)
    return y1
def grips(s,hip,m,g=100,x=.225,y=.06,z=-.105):
    """Handle beside the seat; returns the middle of the grip."""
    c=hip+A(m*x,y,z); i=(m>0); s.cyl(g+i,c-Y*.065,c+Y*.065,.0155,.004); s.tube(g+2+i,c-Y*.055,A(0,c[1]-.055,c[2]-.06),.014); return c
def rest(s,m,h): s.arm(m,h,A(m*.45,-1,.0),A(-m*.2,0,-1),bar=Y)
def feet(s,y,w=.15,out=.15,z=.09):
    for m in(-1,1): s.leg(m,A(m*w,y,z),unit(A(m*out,1,0)),unit(A(m*out,1,.1)))

@add('sledpress','leg-press-45','Leg press a 45 gradi',M(QUAD+[GL],['adductors',HAM]),(60,10,(0,.4,.8),2.6),(118,14,(0,.4,.8),2.6),down=2.0,low=.3,up=1.4,high=.4)
def sledpress(t):
    """Back and hips stay on the pad; the sled slides on rails at 45 degrees until the knees are at about a right angle."""
    s=S(); hip=A(0,0,.44); R=upright(-60); s.torso(hip,R); f,b=R[:,1],R[:,2]; c_=np.sqrt(.5); u=A(0,c_,c_); n=A(0,-c_,c_); hj=s.fr['pelvis'][0]; off=.075
    d=np.sqrt(mix(.838,.595,t)**2-off**2-.052**2); an=hj+u*d+n*off
    for m in(-1,1): s.leg(m,an+X*m*.14,unit(n+X*m*.14),A(m*.20,-c_,c_),up=-u); s.arm(m,grips(s,hip,m,x=.255,y=.10,z=-.02),A(m,-.3,.7) if WOMAN else A(m*.6,-1,.0),A(-m*.3,0,-1),bar=Y)
    c=an+u*.105+n*.03; K=np.stack([X,n,u],1); s.box(80,c,K,A(.27,.20,.012),.004); s.box(81,c+u*.045-n*.10,K,A(.33,.035,.035),.004)
    for i,m in enumerate((-1,1)):
        a=c+u*.10-n*.02; s.tube(82+i,c+u*.03+X*m*.24-n*.22,c+u*.03+X*m*.24+n*.12,.022); s.cyl(84+i,a+X*m*.22,a+X*m*.58,.024); s.disc(86+i,a+X*m*.40,X,.028,.21); s.disc(88+i,a+X*m*.462,X,.028,.21)
        r0=hj-n*.20+u*.30; r1=hj-n*.20+u*1.30; s.tube(90+i,r0+X*m*.30,r1+X*m*.30,.028); s.tube(92+i,A(m*.30,r1[1],0),r1+X*m*.30,.030); s.tube(94+i,A(m*.30,-.30,.03),A(m*.30,r1[1],.03),.030,Z); s.tube(104+i,A(m*.30,r0[1],.03),r0+X*m*.30,.028)
    s.tube(96,A(-.30,r1[1],r1[2]-.04),A(.30,r1[1],r1[2]-.04),.028); s.tube(97,A(-.30,-.30,.03),A(.30,-.30,.03),.03)
    o=hip-f*.140; pad(s,o+b*.36,np.stack([X,f,b],1),(.20,.036,.46)); q=o+b*.62-f*.04; s.tube(98,A(0,q[1],.03),q,.032); sd=unit(A(0,.93,.36)); sn=A(0,-sd[2],sd[1]); pad(s,hip+sd*.06-sn*.084,np.stack([X,sd,sn],1),(.19,.17,.034)); s.tube(99,A(0,.02,.03),A(0,.02,hip[2]-.17),.032); s.tube(106,A(0,q[1],.03),A(0,.10,.03),.03,Z); s.tube(107,A(-.30,.02,.05),A(.30,.02,.05),.026)
    s.head(.10); s.folds(crunch=.3); return s,None

@add('mchest','machine-chest-press','Chest press alla macchina',M(['pectoralis'],['deltoid-ant','triceps']),(-46,10,(0,.1,.9),2.4),(-118,10,(0,.1,.9),2.4),down=1.2,low=.4,up=1.9,high=.45)
def mchest(t):
    """Handles at the height of the middle of the chest, shoulder blades on the pad; the arms of the machine come together a little."""
    s=S(); hip=A(0,0,.550); lean=-12; R=upright(lean); s.torso(hip,R); f,b=R[:,1],R[:,2]; sh=s.sho(1); yb=chair(s,hip,lean); feet(s,.44,.19)
    p0=sh*A(0,1,1)+f*.185-b*.115; pv=A(0,p0[1]+.02,1.86); L=np.linalg.norm(p0-pv); a0=np.arctan2(p0[1]-pv[1],pv[2]-p0[2]); at=lambda a:pv+A(0,np.sin(a),-np.cos(a))*L; gx=lambda q:mix(.315,.225,q)
    a1=brentq(lambda a:np.linalg.norm(at(a)+X*.225-sh)-.621,a0+.1,a0+1.2); h=at(mix(a0,a1,t)); u=unit(h-pv)
    for i,m in enumerate((-1,1)):
        s.arm(m,h+X*m*gx(t),R@A(m*.85,-.45,mix(-.45,-.62,t)),unit(f-b*.15)); x=gx(t)+.115; w=A(m*.46,h[1],h[2])
        s.cyl(80+i,h+X*m*(gx(t)-.070),h+X*m*(x+.02),.0165,.004); s.tube(82+i,h+X*m*x-Z*.0,pv+X*m*mix(.44,.40,0),.024); s.cyl(84+i,pv+X*m*.38,pv+X*m*.50,.034)
        s.tube(86+i,A(m*.44,pv[1]-.10,1.86),A(m*.44,-.72,1.86),.030,Z); s.tube(88+i,A(m*.44,-.72,0),A(m*.44,-.72,1.89),.032); s.tube(92+i,A(m*.44,-.72,.03),A(m*.44,.10,.03),.030,Z)
    s.tube(90,A(-.44,-.72,1.86),A(.44,-.72,1.86),.030); s.tube(91,A(-.44,-.72,.03),A(.44,-.72,.03),.030); s.tube(94,A(-.44,pv[1],1.86),A(.44,pv[1],1.86),.022)
    tower(s,A(0,-.86,0),Y,.02+.30*t); s.head(.04); s.folds(crunch=.2); return s,None

@add('mshoulder','machine-shoulder-press','Shoulder press alla macchina',M(['deltoid-ant','deltoid-lat'],['triceps','trapezius','serratus']),(-40,8,(0,0,1.),2.4),(-138,12,(0,0,1.),2.4),down=1.3,low=.4,up=1.9,high=.45)
def mshoulder(t):
    """Handles start at the height of the ears, just in front of the shoulders; the back stays on the pad."""
    s=S(); hip=A(0,0,.560); lean=-8; R=upright(lean); s.torso(hip,R); sh=s.sho(1); yb=chair(s,hip,lean); feet(s,.44,.19); gx=.285
    p0=A(0,sh[1]+.125,sh[2]+.115); pv=A(0,-.72,1.22); L=np.linalg.norm(p0-pv); a0=np.arctan2(p0[2]-pv[2],p0[1]-pv[1]); at=lambda a:pv+A(0,np.cos(a),np.sin(a))*L; g1=.25
    a1=brentq(lambda a:np.linalg.norm(at(a)+X*g1-sh)-.621,a0+.15,a0+1.1); a=mix(a0,a1,t); h=at(a); g=mix(gx,g1,t)
    for i,m in enumerate((-1,1)):
        s.arm(m,h+X*m*g,A(m*mix(.55,.8,t),mix(.55,.15,t),-1),Y); s.cyl(80+i,h+X*m*(g-.070),h+X*m*(g+.13),.0165,.004); k=h+X*m*(g+.12); e=pv+X*m*.40; s.tube(82+i,k,e,.024,Z); s.cyl(84+i,pv+X*m*.34,pv+X*m*.46,.034)
        s.tube(86+i,A(m*.34,-.72,0),A(m*.34,-.72,1.26),.030); s.tube(88+i,A(m*.34,-.72,.03),A(m*.34,-.05,.03),.030,Z)
    s.tube(90,A(-.36,-.72,1.22),A(.36,-.72,1.22),.028); s.tube(91,A(-.34,-.72,.03),A(.34,-.72,.03),.030); tower(s,A(0,-.90,0),Y,.02+.30*t); s.head(.05); s.folds(crunch=.2); return s,None

@add('benchrow','cable-row-bench','Pulley basso sulla panca',VW['cablerow'][0],*VW['cablerow'][1:],down=1.2,low=.35,up=1.9,high=.35)
def benchrow(t):
    """The seated cable row of every gym: sitting on the bench, feet on the plates, knees a little bent, the trunk almost still."""
    s=S(); zt=.44; s.torso(A(0,0,zt+.060),upright(mix(8,-4,t)))
    for i,m in enumerate((-1,1)): s.leg(m,A(m*.16,.760,.40),unit(A(0,.42,1)),unit(A(m*.15,.2,1)),up=unit(A(0,-1,.42))); s.box(94+i,A(m*.16,.858,.400),np.stack([X,unit(A(0,.42,1)),unit(A(0,1,-.42))],1),A(.075,.17,.010),.005)
    p=A(0,1.10,.70); hc=mix(A(0,.632,zt+.340),A(0,.178,zt+.300),t); d=unit(p-hc); q=np.cross(d,X); q=q if q[2]>0 else -q
    for i,m in enumerate((-1,1)): s.arm(m,hc+X*m*.062,A(m*mix(.22,.75,t),-1,-.55),-X*m,bar=q); s.cyl(90+i,hc+X*m*.062-q*.055,hc+X*m*.062+q*.055,.0145); s.cone(92,hc+X*m*.058+d*.012,hc+d*.13,.010,.010)
    s.line(99,hc+d*.13,p); s.disc(98,p+Y*.05-Z*.045,X,.012,.05,(.4,)); s.tube(97,A(0,1.15,.655),A(0,1.29,.655),.02,Z)
    pad(s,A(0,.09,zt-.034),np.eye(3),(.17,.36,.034)); s.tube(41,A(0,-.16,.03),A(0,-.16,zt-.07),.032); s.tube(42,A(0,-.24,zt-.095),A(0,1.29,.30),.032,Z); s.tube(43,A(-.26,-.16,.03),A(.26,-.16,.03),.03); s.tube(96,A(-.20,.885,.33),A(.20,.885,.33),.022); s.tube(44,A(0,.80,.03),A(0,.80,.31),.03); s.tube(45,A(-.26,.80,.03),A(.26,.80,.03),.03)
    tower(s,A(0,1.32,0),-Y,.02+.42*t); s.head(.03); s.folds(crunch=.4); return s,None

@add('mrow','machine-row','Rematore alla macchina con petto appoggiato',M(['latissimus','trapezius'],['deltoid-post','teres-major','infraspinatus',ARMF]),(52,8,(0,.2,.95),2.4),(128,10,(0,.2,.95),2.4),down=1.2,low=.35,up=1.9,high=.35)
def mrow(t):
    """The chest stays on the pad, so only arms and shoulder blades move; elbows travel back beside the trunk."""
    s=S(); hip=A(0,0,.550); lean=6; R=upright(lean); s.torso(hip,R); f,b=R[:,1],R[:,2]; sh=s.sho(1); feet(s,.36,.21,.25); g=.225
    pv=A(0,.44,.16); L=sh[2]-.135-pv[2]; at=lambda a:pv+A(0,np.sin(a),np.cos(a))*L; a0=brentq(lambda a:np.linalg.norm(at(a)+X*g-sh)-.619,-.2,.6); e1=sh[1]+.12; a1=-np.arcsin((pv[1]-e1)/L); h=at(mix(a0,a1,t)); c0=hip+b*.335+f*.176
    for i,m in enumerate((-1,1)):
        s.arm(m,h+X*m*g,A(m*.32,-1,-.45),-X*m,bar=unit(b+f*.10)); c=h+X*m*g; s.cyl(80+i,c-Z*.068,c+Z*.068,.0165,.004); s.cyl(82+i,c-Z*.060,c-Z*.060+X*m*.145,.014,.004); s.tube(84+i,c-Z*.045+X*m*.145,pv+X*m*.37,.024); s.cyl(86+i,pv+X*m*.33,pv+X*m*.43,.034)
        s.tube(88+i,A(m*.37,pv[1]-.06,.03),A(m*.37,1.02,.03),.030,Z); s.tube(92+i,A(m*.37,pv[1],.03),A(m*.37,pv[1],.13),.030)
    s.tube(90,A(0,1.02,.03),A(0,1.02,c0[2]+.01),.032); s.tube(91,A(-.37,1.02,.03),A(.37,1.02,.03),.03)
    c=hip+b*.335+f*.176; pad(s,c,np.stack([X,f,b],1),(.125,.032,.145)); s.tube(95,c+f*.04,A(0,1.0,c[2]-.02),.028,Z);
    pad(s,A(0,.03,hip[2]-.117),np.eye(3),(.17,.19,.034)); s.tube(41,A(0,.03,.04),A(0,.03,hip[2]-.16),.034); s.tube(42,A(0,-.10,.035),A(0,1.02,.035),.032,Z); s.tube(43,A(-.28,-.10,.03),A(.28,-.10,.03),.03)
    tower(s,A(0,1.16,0),-Y,.02+.36*t); s.head(.06); s.folds(); return s,None

def lever(s,k0,d,fr,side,g=80):
    """Lever of the leg machines: pivot at the knee, padded roller at the ankle. side: +1 roller in front of the shin, -1 behind it."""
    c=k0+d*.385+fr*side*.092; s.cyl(g,c-X*.21,c+X*.21,.045,.012); e=k0+X*.27; s.cyl(g+1,e-X*.03,e+X*.09,.050); s.tube(g+2,e,c+X*.27,.022,X); s.cyl(g+3,c+X*.19,c+X*.28,.015)

@add('mlegext','machine-leg-extension','Leg extension alla macchina',M(QUAD),(56,8,(0,.1,.75),2.1),(-52,14,(0,.1,.75),2.1),down=1.2,low=.45,up=1.9,high=.35)
def mlegext(t):
    """The knees line up with the pivot of the machine; the legs go up until they are straight, without lifting the hips."""
    s=S(); hip=A(0,0,.680); lean=-14; s.torso(hip,upright(lean)); chair(s,hip,lean,deep=.40,front=.18); ph=np.radians(mix(-4,85,t)); k0=hip+unit(A(0,.43,-.012))*.43; f=A(0,np.sin(ph),-np.cos(ph)); fr=A(0,np.cos(ph),np.sin(ph))
    for m in(-1,1): k=k0+X*m*.088; s.leg(m,k+f*.43,unit(fr-f*.12),None,up=-f,kn=k); rest(s,m,grips(s,hip,m,y=.02))
    lever(s,k0,f,fr,1); s.tube(90,A(.335,k0[1],.03),k0+X*.335,.030); s.tube(91,A(.335,k0[1],.03),A(.335,-.62,.03),.03,Z); s.tube(92,A(0,k0[1]-.27,hip[2]-.215),A(.335,k0[1]-.0,hip[2]-.15),.022,Z); tower(s,A(.02,-.80,0),Y,.02+.34*t); s.head(.10); s.folds(crunch=.3); return s,None

@add('seatcurl','seated-leg-curl','Leg curl da seduto',M(HAM,['gastrocnemius']),(60,8,(0,.1,.75),2.1),(122,10,(0,.1,.75),2.1),down=1.2,low=.45,up=2.0,high=.35)
def seatcurl(t):
    """A pad holds the thighs down; the heels pull the roller under the seat."""
    s=S(); hip=A(0,0,.680); lean=-18; s.torso(hip,upright(lean)); chair(s,hip,lean,deep=.35,front=.10); ph=np.radians(mix(78,-18,t)); k0=hip+unit(A(0,.43,-.005))*.43; f=A(0,np.sin(ph),-np.cos(ph)); fr=A(0,np.cos(ph),np.sin(ph))
    for m in(-1,1): k=k0+X*m*.088; s.leg(m,k+f*.43,unit(fr-f*.25),None,up=-f,kn=k); h=A(m*.16,.300,hip[2]+.235); s.arm(m,h,A(m*.8,-.6,-.5),-Z,bar=X)
    lever(s,k0,f,fr,-1); c=A(0,k0[1]-.075,hip[2]+.118); s.cyl(93,c-X*.20,c+X*.20,.045,.012); s.tube(94,c+X*.20,k0+X*.27,.020,X); s.tube(95,c+X*.0+Z*.02,A(0,.300,hip[2]+.235),.016,X); s.cyl(96,A(-.21,.300,hip[2]+.235),A(.21,.300,hip[2]+.235),.0155,.004)
    s.tube(90,A(.335,k0[1],.03),k0+X*.335,.030); s.tube(91,A(.335,k0[1],.03),A(.335,-.72,.03),.03,Z); s.tube(92,A(0,k0[1]-.31,hip[2]-.215),A(.335,k0[1]-.0,hip[2]-.15),.022,Z); tower(s,A(.02,-.90,0),Y,.02+.36*t); s.head(.12); s.folds(crunch=.3); return s,None

@add('proncurl','machine-lying-leg-curl','Leg curl sdraiato alla macchina',M(HAM,['gastrocnemius']),(58,16,(0,0,.6),2.4),(118,14,(0,0,.6),2.4),down=1.2,low=.45,up=2.0,high=.35)
def proncurl(t):
    """Face down, hips on the pad, knees just off its edge in line with the pivot."""
    s=S(); top=.60; hip=A(0,0,top+.130); Rp=np.stack([X,-Z,Y],1); s.torso(hip,Rp); th=np.radians(mix(5,112,t)); kv=unit(A(0,-.43,-.030))*.43; k0=hip+kv; f=A(0,-np.cos(th),np.sin(th)); fr=A(0,-np.sin(th),-np.cos(th))
    for i,m in enumerate((-1,1)): h=hip+X*m*.088; k=h+kv; s.leg(m,k+f*.43,unit(fr+f*.25),None,up=-f,kn=k); g=A(m*.215,.640,top-.115); s.arm(m,g,A(m*1,-.25,-.45),A(-m,0,.1),bar=Y); s.cyl(100+i,g-Y*.065,g+Y*.065,.0155,.004); s.tube(102+i,g-Y*.05,A(0,.59,top-.10),.014)
    lever(s,k0,f,fr,-1); pad(s,A(0,.26,top-.036),np.eye(3),(.17,.56,.036)); s.tube(41,A(0,-.24,top-.10),A(0,.78,top-.10),.032,Z)
    for i,y in enumerate((-.16,.68)): s.tube(42+i,A(0,y,.03),A(0,y,top-.10),.032); s.tube(44+i,A(-.28,y,.03),A(.28,y,.03),.03)
    s.tube(46,A(0,-.16,.035),A(0,1.0,.035),.03,Z); s.tube(90,A(0,-.22,top-.10),A(.27,k0[1],k0[2]),.022,Z); s.tube(91,A(.27,k0[1],.03),k0+X*.27,.028); s.tube(92,A(.27,k0[1],.03),A(0,-.16,.03),.026,Z)
    tower(s,A(0,1.05,0),-Y,.02+.36*t,h=1.45); s.head(.30); s.folds(); return s,None

def thighs(s,hip,q,side,g=80):
    """Hip abduction and adduction: the thighs turn about the hips by q degrees, knees bent; pads and foot rests move with them. side: +1 pads outside, -1 inside."""
    a=np.radians(q)
    for i,m in enumerate((-1,1)):
        u=unit(A(m*np.sin(a),np.cos(a),.03)); hj=s.fr['pelvis'][0]+X*m*.088; k=hj+u*.43; o=unit(A(m*np.cos(a),-np.sin(a),0)); fw=unit(A(m*np.sin(a),np.cos(a),0)); an=k+unit(fw*.20-Z)*.43; s.leg(m,an,fw,None,up=Z,kn=k)
        c=k-u*.050+o*side*.104+Z*.0; s.box(40,c,np.stack([o,fw,Z],1),A(.028,.088,.066),.014); sole=an-Z*.098+fw*.045; w=.155 if side>0 else .110; s.box(g+i,sole+o*side*(w-.045)/2,np.stack([o,fw,Z],1),A((w+.065)/2,.13,.008),.003)
        pv=A(m*.088,hip[1],hip[2]-.24); e=pv+fw*.30; j=pv+fw*.43+o*side*w; s.tube(g+2+i,c+o*side*.03,j,.020,fw); s.tube(g+4+i,pv,e,.024,Z); s.tube(g+6+i,e,e+o*side*w,.022,Z); s.tube(g+8+i,e+o*side*w,j,.022,Z); s.tube(g+12+i,j,sole+fw*((j-sole)@fw)+o*side*w,.018,o)
        s.cyl(g+10+i,pv-Z*.04,pv+Z*.05,.034)
def abdadd(t,q0,q1,side):
    s=S(); hip=A(0,0,.640); lean=-14; s.torso(hip,upright(lean)); chair(s,hip,lean,deep=.30,front=.06,wide=.15); thighs(s,hip,mix(q0,q1,t),side)
    for m in(-1,1): rest(s,m,grips(s,hip,m,x=.235,y=.0,z=-.075))
    s.tube(98,A(0,.06,hip[2]-.24),A(0,.06,hip[2]-.18),.03); s.tube(99,A(-.09,0,hip[2]-.24),A(.09,0,hip[2]-.24),.028,Z); tower(s,A(0,-.86,0),Y,.02+.24*t); s.head(-.10); s.folds(crunch=.3); return s,None
@add('abductor','hip-abduction-machine','Abductor',M(['gluteus-medius','tensor-fasciae'],['gluteus-maximus']),(64,14,(0,.1,.8),2.1),(8,14,(0,.1,.8),2.1),down=1.2,low=.45,up=1.9,high=.35)
def abductor(t):
    """The knees push the pads outwards; the trunk stays on the back rest."""
    return abdadd(t,6,42,1)
@add('adductor','hip-adduction-machine','Adductor',M(['adductors']),(14,-3,(0,.1,.8),2.1),(-40,24,(0,.1,.8),2.1),down=1.2,low=.45,up=1.9,high=.35)
def adductor(t):
    """The knees bring the pads together, then let them open slowly."""
    return abdadd(t,45,12,-1)

def flymachine(s,q,hz,yt,k):
    """Arms of the fly machine: they turn about vertical axes above the shoulders and end in upright handles. q: degrees, 0 = arms out to the sides, 90 = straight ahead."""
    a=np.radians(q); r=.580
    for i,m in enumerate((-1,1)):
        sh=s.sho(m); dz=hz-sh[2]; w=np.sqrt(r*r-dz*dz); d=A(m*np.cos(a),np.sin(a),0); h=A(sh[0],sh[1],hz)+d*w; n=A(-m*np.sin(a),np.cos(a),0); s.arm(m,h,-n*k-Z*.45+d*.0,n,bar=Z)
        pv=A(sh[0],sh[1],1.80); e=A(h[0],h[1],1.80)+d*.0; s.cyl(80+i,h-Z*.075,h+Z*.085,.0165,.004); o=d*.075; s.tube(82+i,h+Z*.10+o,e+o,.020); s.cyl(84+i,h+Z*.08,h+Z*.08+o,.013,.003); s.cyl(100+i,h-Z*.07,h-Z*.07+o,.013,.003); s.tube(102+i,h-Z*.085+o,h+Z*.12+o,.020)
        s.tube(86+i,pv,e+d*.09,.026,Z); s.cyl(88+i,pv-Z*.05,pv+Z*.10,.045)
        s.tube(92+i,pv+Z*.07,A(m*.17,yt,1.87),.028,Z)
    s.tube(94,A(-.193,s.sho(1)[1],1.87),A(.193,s.sho(1)[1],1.87),.028)
@add('pecdeck','pec-deck-fly','Pec deck',M(['pectoralis'],['deltoid-ant']),(-28,10,(0,.1,1.),2.3),(28,30,(0,.1,1.),2.3),down=1.3,low=.45,up=2.1,high=.35)
def pecdeck(t):
    """Elbows always a little bent, hands at chest height: the arms close in front like a hug."""
    s=S(); hip=A(0,0,.550); lean=-5; s.torso(hip,upright(lean)); chair(s,hip,lean); feet(s,.44,.19); flymachine(s,mix(2,101,t),s.sho(1)[2]-.06,-.62,1); tower(s,A(0,-.66,0),Y,.02+.34*t,h=1.90); s.head(.04); s.folds(crunch=.2); return s,None
@add('revpec','reverse-pec-deck','Croci inverse alla pec deck',M(['deltoid-post'],['trapezius','infraspinatus']),(50,12,(0,.1,1.),2.3),(152,12,(0,.1,1.),2.3),down=1.2,low=.35,up=2.0,high=.35)
def revpec(t):
    """Chest on the pad; the arms open until they are in line with the shoulders, without shrugging."""
    s=S(); hip=A(0,0,.550); lean=5; R=upright(lean); s.torso(hip,R); f,b=R[:,1],R[:,2]; feet(s,.30,.24,.35); flymachine(s,mix(92,4,t),s.sho(1)[2]-.02,.96,1); tower(s,A(0,1.00,0),-Y,.02+.34*t,h=1.90)
    c=hip+b*.30+f*.176; pad(s,c,np.stack([X,f,b],1),(.125,.032,.19)); s.tube(95,c+f*.04,A(0,.96,c[2]-.02),.028,Z); pad(s,A(0,.0,hip[2]-.117),np.eye(3),(.17,.19,.034)); s.tube(41,A(0,.0,.04),A(0,.0,hip[2]-.16),.034); s.tube(42,A(0,-.12,.035),A(0,.98,.035),.032,Z); s.tube(43,A(-.28,-.12,.03),A(.28,-.12,.03),.03)
    s.head(.06); s.folds(); return s,None

@add('hack','hack-squat','Hack squat',M(QUAD,[GL,'adductors']),(56,8,(0,.1,.9),2.7),(-48,10,(0,.1,.9),2.7),down=2.0,low=.3,up=1.4,high=.4)
def hack(t):
    """Back and hips on the pad, feet flat on the platform; the sled goes down until the thighs are about parallel to the platform."""
    s=S(); lean=-40; R=upright(lean); f,b=R[:,1],R[:,2]; h0=A(0,0,1.14); hip=h0-b*.40*t; s.torso(hip,R); hj0=h0; dn=np.sqrt(.838**2-.24**2-.05**2); an=hj0-b*dn+f*.24; up=unit(b*.88+f*-.0+Z*.35); toe=unit(np.cross(up,X)); toe=toe*(1 if toe[1]>0 else -1)
    for m in(-1,1): s.leg(m,an+X*m*.14,unit(toe+X*m*.20),A(m*.28,1,.6),up=up)
    K=np.stack([X,toe,up],1); s.box(80,an-up*.104+toe*.04,K,A(.30,.24,.012),.004); o=hip-f*.140; pad(s,o+b*.34,np.stack([X,f,b],1),(.17,.034,.46)); w=o-f*.055
    for i,m in enumerate((-1,1)):
        sh=s.sho(m); pad(s,A(m*.150,0,0)+hip*A(0,1,1)+b*.573+f*.015,np.stack([X,f,b],1),(.055,.115,.032)); g=sh+f*.200+b*.030+X*m*.035; s.arm(m,g,A(m*.5,-.2,-1),-b,bar=f); s.cyl(82+i,g-f*.075,g+f*.065,.0155,.004); s.tube(84+i,A(m*.190,0,0)+hip*A(0,1,1)+b*.573+f*.115,g-f*.065,.018,X)
        r0=h0-f*.21-b*.86; r1=h0-f*.21+b*.80; s.tube(86+i,r0+X*m*.26,r1+X*m*.26,.028); s.tube(88+i,A(m*.26,r1[1],0),r1+X*m*.26,.030); s.tube(90+i,A(m*.26,r1[1],.03),A(m*.26,an[1]+.15,.03),.030,Z); s.box(92+i,w+b*.36+X*m*.22,np.stack([X,f,b],1),A(.05,.025,.10),.004)
        a=w+b*.10; s.cyl(94+i,a+X*m*.20,a+X*m*.52,.024); s.disc(96+i,a+X*m*.37,X,.028,.20); s.tube(104+i,A(m*.26,an[1]+.05,.03),A(m*.26,an[1]+.05,(an-up*.12)[2]),.026)
    for i,m in enumerate((-1,1)): s.tube(108+i,h0-f*.21-b*.86+X*m*.26,A(m*.26,an[1]+.05,(h0-f*.21-b*.86)[2]),.026,Z)
    s.tube(98,w+b*.36-X*.26,w+b*.36+X*.26,.026); s.tube(99,A(-.26,r1[1],r1[2]-.04),A(.26,r1[1],r1[2]-.04),.028); s.tube(106,A(-.30,r1[1],.03),A(.30,r1[1],.03),.03); s.tube(107,A(-.30,an[1]+.12,.03),A(.30,an[1]+.12,.03),.03)
    s.head(.22); s.folds(crunch=.3*t); return s,None

@add('standcalf','standing-calf-machine','Calf in piedi alla macchina',M(CALF),(58,8,(0,.05,1.),2.4),(128,8,(0,.05,1.),2.4),down=1.1,low=.5,up=1.7,high=.45)
def standcalf(t):
    """Pads on the shoulders, balls of the feet on the step, knees straight; the heels go below the step and then as high as possible."""
    s=S(); s.floor=Z; p=np.radians(mix(-12,38,t)); toe=A(0,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); hs=.16; ball=A(0,0,hs+.002+.007*max(0,np.sin(p))); an=ball-toe*.13+up*.09
    hy=mix(-.045,-.02,t); hz=an[2]+np.sqrt(.858**2-(hy-an[1])**2); s.torso(A(0,hy,hz),upright(1)); zt=s.sho(1)[2]; pv=A(0,.78,1.50)
    for i,m in enumerate((-1,1)):
        s.leg(m,an+X*m*.095,toe,Y,up=up); c=A(m*.160,hy+.015,zt+.118); pad(s,c,np.eye(3),(.055,.13,.034)); g=A(m*.205,hy+.255,zt+.02); s.arm(m,g,A(m*.5,-.2,-1),Y,bar=X); s.cyl(82+i,g-X*m*.06,g+X*m*.075,.0155,.004); s.tube(84+i,g+X*m*.07,A(m*.275,hy+.20,mix(zt+.17,pv[2]+.02,.26/(pv[1]-hy+.06))),.016); s.tube(86+i,A(m*.275,hy-.06,zt+.17),A(m*.275,pv[1],pv[2]+.02),.026,Z); s.tube(88+i,c+Z*.035,A(m*.275,c[1],zt+.17),.020,Y)
        s.tube(90+i,A(m*.275,.78,0),A(m*.275,.78,1.72),.030); s.tube(92+i,A(m*.275,-.28,.03),A(m*.275,.80,.03),.030,Z)
    s.box(94,A(0,.125,hs/2),np.eye(3),A(.30,.13,hs/2),.006); s.cyl(95,A(-.30,.78,1.50),A(.30,.78,1.50),.030); s.tube(96,A(-.275,.78,1.70),A(.275,.78,1.70),.028); s.tube(97,A(-.275,-.28,.03),A(.275,-.28,.03),.03); tower(s,A(0,.92,0),-Y,.02+.16*t); s.head(); s.folds(); return s,None

@add('seatcalf','seated-calf-raise','Calf da seduto',M(['soleus'],['gastrocnemius']),(56,8,(0,.2,.6),1.9),(132,10,(0,.2,.6),1.9),down=1.1,low=.5,up=1.7,high=.45)
def seatcalf(t):
    """Pads just above the knees, balls of the feet on the step; only the ankles move."""
    s=S(); hip=A(0,0,.600); p=np.radians(mix(-16,34,t)); toe=A(0,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); hs=.13; ball=A(0,.530,hs+.002+.007*max(0,np.sin(p))); an=ball-toe*.13+up*.09; s.torso(hip,upright(4))
    for m in(-1,1): s.leg(m,an+X*m*.088,toe,A(0,.6,1),up=up)
    k=(s.fr['leg0'][1]+s.fr['leg1'][1])/2; u=unit(k-s.fr['pelvis'][0]); n=np.cross(X,u); n=n if n[2]>0 else -n; c=k-u*.085+n*.126; pv=A(0,.98,.62); pad(s,c,np.stack([X,u,n],1),(.21,.060,.034)); q=c+n*.055
    for i,m in enumerate((-1,1)): s.tube(80+i,q+X*m*.13,pv+X*m*.13,.022,Z); g=A(m*.13,q[1]-.02,q[2]+.13); s.arm(m,g+Z*.0,A(m*.6,-1,-.6),Y*.6-Z,bar=X); s.tube(84+i,A(m*.13,q[1]+.03,q[2]),A(m*.13,g[1]+.02,g[2]-.02),.014)
    s.cyl(86,A(-.20,g[1],g[2]),A(.20,g[1],g[2]),.0155,.004); s.cyl(87,pv-X*.17,pv+X*.17,.030); w=mix(q,pv,.42)+Z*.02
    for i,m in enumerate((-1,1)): s.cyl(88+i,w+X*m*.13,w+X*m*.36,.024); s.disc(90+i,w+X*m*.22,X,.024,.15); s.tube(92+i,A(m*.13,.98,0),pv+X*m*.13,.028)
    s.tube(94,q-X*.13,q+X*.13,.020); s.box(95,A(0,.530+.105,hs-.016),np.eye(3),A(.24,.11,.016),.005); s.tube(96,A(0,.64,.03),A(0,.64,hs-.03),.03); s.tube(97,A(0,-.10,.035),A(0,.98,.035),.03,Z); s.tube(98,A(-.24,-.10,.03),A(.24,-.10,.03),.03); s.tube(99,A(-.24,.98,.03),A(.24,.98,.03),.03)
    pad(s,A(0,.02,hip[2]-.104),np.eye(3),(.18,.17,.034)); s.tube(41,A(0,.0,.04),A(0,.0,hip[2]-.16),.034); s.head(.05); s.folds(crunch=.2); return s,None
