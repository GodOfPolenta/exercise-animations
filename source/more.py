# SPDX-License-Identifier: AGPL-3.0-or-later
"""Exercises added after the first 32, in the same way: joints solved from technique rules, on home gym gear. Each has its id, timeline, muscles and two cameras."""
from figure import *
import moves,fixes
from moves import mix,upright,slerp,stand,column,FORE,UPPER
from views import V as VW,M,QUAD,HAM,DELT,FORE as FA,ARMF,CALF,GL,ES
X,Y,Z=A(1,0,0),A(0,1,0),A(0,0,1)
NAMES={}
def add(name,id,it,muscles,cam0,cam1,down=1.9,low=.25,up=1.2,high=.5,cyclic=False,timeline=None):
    def d(f):
        a=high; b=a+down; c=b+low; f.id=id; f.cyclic=cyclic; f.timeline=timeline or [[0,0],[a,0],[b,1],[c,1],[round(c+up,3),0]]; NAMES[id]=it
        setattr(moves,name,f); VW[name]=(muscles,cam0,cam1); return f
    return d
S=lambda:moves.Scene()
def station(s,y0,k,zb=1.30,top=2.10,out=.40,gd=.300,bar=None):
    """Pull-up and dip tower: two uprights, dip arms with upright grips at the ends, back pad, and on top a wide bar joined to the frame by two short arms (the neutral grips); bar: distance of the wide bar from the frame, where the head must pass between the grips. k=+1: the arms come towards +y."""
    P=lambda x,a,z:A(x,y0+k*a,z); g=.255
    for i,m in enumerate((-1,1)):
        s.tube(60+i,P(m*gd,0,.03),P(m*gd,0,top+.03),.028); s.cyl(62+i,P(m*gd,0,zb),P(m*gd,.56,zb),.0165,.006); s.cyl(64+i,P(m*gd,.545,zb-.01),P(m*gd,.545,zb+.13),.0165,.006)
        s.box(66+i,P(m*gd,.17,zb+.050),np.eye(3),A(.05,.13,.022),.012); s.tube(68+i,P(m*gd,-.30,.03),P(m*gd,.78,.03),.03,Z); s.cyl(76+i,P(m*g,0,top),P(m*g,out,top),.0165,.004)
    for i,z in enumerate((zb-.16,1.78,top)): s.tube((70,71,82)[i],P(-gd,0,z),P(gd,0,z),.026)
    s.tube(72,P(-.50,-.30,.03),P(.50,-.30,.03),.03); s.tube(73,P(-.50,.78,.03),P(.50,.78,.03),.03); s.box(74,P(0,.055,1.56),np.eye(3),A(.12,.030,.23),.014)
    bar=out if bar is None else bar; s.cyl(78,P(-.42,bar,top),P(.42,bar,top),.0165,.004); [s.cone(79+i,P(m*.42,bar,top),P(m*.55,bar-.04,top-.07),.0165,.0165) for i,m in enumerate((-1,1))]
@add("dip","triceps-dip","Dip",VW["dip"][0],(-82,6,(0,.05,1.1),2.5),(-132,8,(0,.05,1.1),2.5))
def dip(t):
    s=S(); zb=1.30; dz=mix(.620,.365,t); lean=mix(3,20,t); R=upright(lean); sh=A(0,mix(.02,.125,t),zb+dz); s.torso(sh-R@A(0,0,.462),R); hip=s.fr['pelvis'][0]
    for m in(-1,1): s.leg(m,hip+A(m*.055,-.20,-.77),A(0,.75,-.7),Y,up=A(0,.7,.75)); s.arm(m,A(m*.300,.02,zb),A(m*.06,-1,-.05),-X*m,bar=Y)
    station(s,.50,-1,out=.15); s.head(np.radians(lean)*.6); s.folds(); return s,None
_bar=moves.pullup
@add('pullupbar','pull-up-bar','Trazioni alla sbarra',VW['pullup'][0],*VW['pullup'][1:],down=1.2,up=1.9)
def pullupbar(t): return _bar(t)
@add('pullup','pull-up','Trazioni a presa neutra',VW['pullup'][0],(160,6,(0,.1,1.1),2.5),(72,4,(0,.1,1.1),2.5),down=1.2,up=1.9)
def pullup(t):
    """Neutral grip on the two short arms at the top of the tower, facing the frame."""
    s=S(); zb=2.10; g=.255; lean=mix(-2,-14,t); R=upright(lean); drop=mix(.619,.060,t); sy=mix(-.01,-.150,t); sh=A(0,sy,zb-drop); s.torso(sh-R@A(0,0,.462),R); hip=s.fr['pelvis'][0]
    for m in(-1,1): s.leg(m,hip+A(m*.065,-.34,-.70),A(0,.25,-1),Y,up=A(0,.9,.4)); s.arm(m,A(m*g,0,zb),A(m*.45,-.30,-1),-X*m,bar=Y)
    station(s,.26,-1,bar=.10); s.head(mix(.02,.22,t)); s.folds(); return s,None
def lying(): return np.stack([X,Z,-Y],1)
def mat(s,y0,y1,w=.32): s.box(97,A(0,(y0+y1)/2,-.002),np.eye(3),A(w,(y1-y0)/2,.008),.004)
@add('deadbug','dead-bug','Dead bug',M(['rectus-abdominis'],['obliques','tensor-fasciae','rectus-femoris:L']),(62,14,(0,0,.35),2.3),(122,30,(0,0,.35),2.3))
def deadbug(t):
    """On the back, low back pressed down: right arm and left leg go away together, just above the floor."""
    s=S(); R=lying(); hip=A(0,0,.108); s.torso(hip,R)
    for m in(-1,1):
        q=t if m<0 else 0.; th=np.radians(mix(0,81,q)); ph=np.radians(mix(90,85,q)); u=A(0,np.sin(th),np.cos(th)); f=A(0,np.sin(ph),np.cos(ph)); fr=A(0,-np.cos(ph),np.sin(ph)); k=hip+X*m*.088+u*.43; s.leg(m,k+f*.43,unit(fr+f*.25*q),None,up=unit(-f+fr*.25*q),kn=k)
        a=np.radians(mix(2,80,t if m>0 else 0.)); d=A(m*.02,-np.sin(a),np.cos(a)); s.arm(m,s.sho(m)+unit(d)*(.615+(.050*t if m>0 else 0)),A(m*.6,.4,-.2),-X*m,flat=unit(d))
    mat(s,-.90,1.0); s.head(.0,back=.0); s.folds(); return s,None
@add('dbpress','seated-dumbbell-press','Lento con manubri da seduto',VW['ohp'][0],(-34,8,(0,0,.95),2.0),(-146,8,(0,0,.95),2.0))
def dbpress(t):
    """Backrest at 80 degrees; the upper arms go up about 30 degrees in front of the shoulders, forearms upright under the weights."""
    s=S(); lean=-10; Rt=upright(lean); hip=A(0,0,.600); s.torso(hip,Rt)
    for m in(-1,1):
        s.leg(m,A(m*.20,.46,.09),unit(A(m*.25,1,0)),A(m*.35,1,.4)); sh=s.sho(m); q=t*t*(3-2*t)*.5+t*.5
        s.arm(m,sh+A(m*mix(.235,.035,q**1.2),mix(.135,.02,q),mix(.135,.617,q)),A(m*mix(.9,.7,q),mix(.5,.3,q),-1),Y); h=s.fr[f'arm{1 if m>0 else 0}'][2]
        c=sh+A(m*mix(.235,.035,q**1.2),mix(.135,.02,q),mix(.135,.617,q)); s.dumbbell(110+5*(m>0),c,X)
    b=Rt[:,2]; moves.adjustable_bench(s,hip-Rt[:,1]*.110+b*((.110*Rt[2,1]-.104)/b[2]),b,.36,.80); s.head(.06); s.folds(crunch=.2); return s,None
@add('csrow','chest-supported-row','Rematore con petto appoggiato',M(['latissimus','trapezius'],['deltoid-post','teres-major','infraspinatus',ARMF]),(42,14,(0,0,.62),1.9),(140,22,(0,0,.62),1.9),down=1.1,up=1.9)
def csrow(t):
    """Chest on the bench at about 40 degrees, elbows travel back close to the body, hands end beside the lower ribs."""
    s=S(); i_=np.radians(40); zc=A(0,np.cos(i_),np.sin(i_)); fr=A(0,np.sin(i_),-np.cos(i_)); R=np.stack([X,fr,zc],1); hip=A(0,-.16,.74); s.torso(hip,R)
    for m in(-1,1): toe=unit(A(m*.1,1,-.35)); s.leg(m,A(m*.30,-.62,.131),toe,A(m*.55,.6,-.7),up=A(0,.35,1))
    for i,m in enumerate((-1,1)):
        sh=s.sho(m); h0=sh+A(m*.03,.0,-.619); h1=hip+R@A(m*.265,.095,.165); h=mix(h0,h1,t)+Y*.02*np.sin(np.pi*t); s.arm(m,h,R@A(m*.35,-1,-.15),-X*m,bar=Y); s.dumbbell(110+5*i,h,Y)
    hinge=hip+fr*.118-zc*.02; moves.adjustable_bench(s,hinge-Z*.085,zc,.15,.70,top_w=.12); s.head(.10); s.folds(); return s,None
@add('preacher','preacher-curl','Curl alla panca Scott',M(['biceps'],['brachialis',FA]),(-48,10,(0,.15,.75),1.8),(-132,12,(0,.15,.75),1.8),down=1.3,up=2.1)
def preacher(t):
    """t=0 arms almost straight on the pad, 1 forearms nearly upright: past that the biceps would rest."""
    s=S(); Rt=upright(9); hip=A(0,0,.655); s.torso(hip,Rt); fa=np.radians(48); ua=A(0,np.sin(fa),-np.cos(fa)); n=A(0,np.cos(fa),np.sin(fa)); H={}
    for m in(-1,1): s.leg(m,A(m*.23,.40,.09),unit(A(m*.25,1,0)),A(m*.5,1,.4))
    ang=mix(56,166,t); a=np.radians(ang); d=A(0,np.sin(a),-np.cos(a)); N=A(0,np.cos(a),np.sin(a)); w=mix(-6,12,t); wa=np.radians(w); Nb=N*np.cos(wa)-d*np.sin(wa); gx=.205
    for m in(-1,1):
        e=s.sho(m)+unit(ua+X*m*.02)*UPPER; bar=unit(X*m*np.cos(np.radians(22))+Nb*np.sin(np.radians(22))); h=s.wrist(m,e,d,N,w,bar); d1=unit(A(m*gx-e[0],h[1]-e[1],h[2]-e[2])); n1=unit(N-d1*(N@d1)); h=s.wrist(m,e,d1,n1,w,bar); H[m]=(e,h,n1,bar)
    c=(H[1][1]+H[-1][1])/2; c[0]=0
    for m in(-1,1): e,h,n1,bar=H[m]; s.arm(m,h,palm=n1,el=e,bar=bar,bend=w)
    s.ezbar(c,Nb); sh=s.sho(1)*A(0,1,1); mid=sh+ua*.20-n*.088; s.box(50,mid,np.stack([X,-n,ua],1),A(.27,.030,.145),.013)
    q=mid-n*.03+ua*.02; s.tube(51,q,A(0,q[1],.47),.022); s.tube(52,A(0,.24,.46),A(0,q[1]+.02,.46),.022,Z); moves.adjustable_bench(s,A(0,-.10,.545),upright(-18)@Z,.40,.74,top_w=.15); s.head(-.25); s.folds(crunch=.2); return s,None
def rope(s,H,p,L=.24):
    c=(H[0]+H[1])/2; j=c+unit(p-c)*L; [s.cone(94+i,h,j,.011,.011) for i,h in enumerate(H)]; s.line(96,j,p)
@add('pushdown','rope-pushdown','Pushdown con corda',M(['triceps']),(48,8,(0,.25,1.05),2.4),(128,8,(0,.25,1.05),2.4),down=1.2,up=1.9)
def pushdown(t):
    """Elbows stay at the sides, only the forearms move; at the bottom the rope opens."""
    s=S(); stand(s,.13,12,.0,14); p=column(s,A(0,.92,0),-Y,.06+.42*t,1,True,out=.50); fl=np.radians(mix(104,5,t)); H=[]
    for i,m in enumerate((-1,1)):
        e=s.sho(m)+unit(A(m*.10,.02,-1))*UPPER; a=fl; d=unit(A(m*mix(-.38,.10,t),np.sin(a),-np.cos(a))); h=e+d*FORE; n=unit(-X*m-d*(d@(-X*m))); ax=unit(np.cross(d,n)); th=unit(np.cross(d,n)*m)
        th=unit(th+Z*.5*t); th=unit(th-n*(th@n)); s.arm(m,h,palm=n,bar=th,el=e); s.cyl(90+i,h-th*.062,h+th*.05,.0135); s.cyl(92+i,h-th*.078,h-th*.056,.021); H.append(h+th*.05)
    rope(s,H,p,mix(.20,.30,t)); s.head(.0); s.folds(); return s,None
def closepulldown():
    src=fixes.SRC['pulldown'].replace('def pulldown','def closepulldown'); i=src.index("rod3("); j=src.index("s.line(91"); src=src[:i]+"[(s.cyl(97+j,bar+X*u*.062-Y*.065,bar+X*u*.062+Y*.065,.0155,.004),s.cone(100+j,bar+X*u*.062-Y*.062,bar+Z*.095,.010,.010),s.cone(102+j,bar+X*u*.062+Y*.062,bar+Z*.095,.010,.010)) for j,u in enumerate((-1,1))]; "+src[j:]
    for a,b in(('bar+Z*.05)','bar+Z*.12)'),('s.cyl(92,bar+Z*.012,bar+Z*.06,.014)','s.cyl(92,bar+Z*.09,bar+Z*.13,.014)'),('X*m*.385,A(m*.55,-.35,-1)','X*m*.062,A(m*.40,-.45,-1)'),('sh[2]+.590','sh[2]+.600')): assert a in src,a; src=src.replace(a,b)
    ns=vars(moves); exec(src,ns); f=ns['closepulldown']; fixes.SRC['closepulldown']=src; add('closepulldown','close-grip-pulldown','Lat machine presa stretta neutra',VW['pulldown'][0],*VW['pulldown'][1:],down=1.2,up=1.9)(f)
closepulldown()
@add('plank','front-plank','Plank frontale',M(['rectus-abdominis'],['obliques','serratus','rectus-femoris',GL]),(72,12,(0,-.35,.25),2.2),(118,26,(0,-.35,.25),2.2),down=1.8,up=1.8,low=.2,high=.2)
def plank(t):
    """Elbows under the shoulders, straight line from head to heels; only the breath moves."""
    s=S(); i_=np.radians(mix(7.2,6.9,t)); zc=A(0,np.cos(i_),np.sin(i_)); fr=A(0,np.sin(i_),-np.cos(i_)); R=np.stack([X,fr,zc],1); sh=A(0,0,.045+UPPER); hip=sh-zc*.462; s.torso(hip,R)
    p=np.radians(66); toe=A(0,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); ball=A(0,(hip-zc*.862)[1]-.02,.015)
    for m in(-1,1): an=ball-toe*.13+up*.09+X*m*.10; s.leg(m,an,toe,fr,up=up); q=s.sho(m); s.arm(m,A(m*.17,q[1]+.32,.030),-Y,-Z,flat=unit(A(-m*.05,1,0)),el=A(m*.20,q[1],.045))
    mat(s,-1.45,.55); s.head(.12); s.folds(); return s,None
