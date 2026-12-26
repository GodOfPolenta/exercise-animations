# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Smith machine, the adjustable cable station and two more machines of a commercial gym. Written like machines.py: one function of t per exercise, 0 = start, 1 = end."""
from machines import *

def rz(w): c,k=np.cos(np.radians(w)),np.sin(np.radians(w)); return np.array([[c,-k,0],[k,c,0],[0,0,1.]])   # positive: turned to his left
def smith(s,y,z,back,low,g=60,x=.62,h=2.20,r=.225,inner=.70):
    """Bar on two upright rods, at depth y and height z. back=+-1: the side where the frame stands; low: height of the safety stops."""
    s.barbell(A(0,y,z),r=r,half=.030,inner=inner,sleeve=.26); e=y+back*.62; f=y-back*.62
    for i,m in enumerate((-1,1)):
        s.cyl(g+i,A(m*x,y,.06),A(m*x,y,h-.05),.0155); s.cyl(g+2+i,A(m*x,y,z-.065),A(m*x,y,z+.065),.031,.005); s.cyl(g+4+i,A(m*x,y,low-.03),A(m*x,y,low+.02),.030,.005)
        s.tube(g+6+i,A(m*x,e,0),A(m*x,e,h),.032); s.tube(g+8+i,A(m*x,f,.032),A(m*x,e,.032),.032,Z); s.tube(g+10+i,A(m*x,y-back*.05,h-.03),A(m*x,e,h-.03),.030,Z)
        s.tube(g+12+i,A(m*(x-.045),y,z),A(m*(x-.045),y+back*.055,z+.012),.009,Z)
    s.tube(g+14,A(-x,e,h-.03),A(x,e,h-.03),.030); s.tube(g+15,A(-x,e,.20),A(x,e,.20),.030)
def cable(s,o,d,z,grab,rest_,g=60,h=2.16):
    """Weight stack with a pulley that slides on a post in front of it. o: middle of the base, d: towards the lifter, z: height of the pulley.
    grab, rest_: where the cable is held now and at the start; the plates rise by what is pulled out. Returns the point where the cable leaves the pulley."""
    l=np.cross(d,Z); f=o+d*.17; p=f+d*.105+Z*z; q=unit(grab-p); out=np.linalg.norm(grab-p)-np.linalg.norm(rest_-p); s.pulled=out
    tower(s,o,d,.03+max(out,0),g,h); s.tube(g+10,f,f+Z*h,.026); s.tube(g+11,o+Z*(h-.03),f+Z*(h-.03),.026,Z); s.tube(g+12,o+Z*.03,f+d*.12+Z*.03,.028,Z)
    s.box(g+13,f+Z*z,np.stack([l,d,Z],1),A(.038,.038,.075),.006); w=p-d*.045; s.tube(g+14,f+Z*z,w,.012,Z); s.disc(g+15,w,l,.012,.048,(.4,)); s.line(g+16,w-d*.046+Z*(.0 if z>1.5 else .0),A(*(w-d*.046)[:2],h-.05 if z<1.9 else z+.02)); return w+q*.05
def stirrup(s,h,ax,to,g=90,wide=.055,L=.115):
    """Single handle: grip along ax with two straps to the cable, which runs to the pulley."""
    u=unit(to-h); u=unit(u-ax*(u@ax)*.6); k=h+u*L; s.cyl(g,h-ax*wide,h+ax*wide,.0145); s.cone(g+1,h-ax*wide,k,.006,.006); s.cone(g+2,h+ax*wide,k,.006,.006); s.line(g+3,k,to)
def hang(s,c,ax,to,g=90):
    """Short rope held with one hand above the other: the cable leaves from its upper end, a knob closes the lower one."""
    e=c+ax*.105; s.cyl(g,c-ax*.092,e,.0145); s.cyl(g+1,c-ax*.108,c-ax*.088,.021,.004); s.cyl(g+2,e-ax*.004,e+ax*.020,.018,.004); s.line(g+3,e+ax*.012,to)

@add('smithsquat','smith-machine-squat','Squat al multipower',M(QUAD+[GL],['adductors',ES]),(-46,8,(0,.05,1.),2.7),(-160,10,(0,.05,1.),2.7),down=2.0,low=.3,up=1.4,high=.4)
def smithsquat(t):
    """The bar goes straight up and down on its rods, the feet stand a little in front of it; thighs down to level."""
    s=S(); hy=mix(.050,-.195,t); hz=mix(.938,.500,t); Lb,off=.485,-.118; ln=brentq(lambda a:hy+Lb*np.sin(a)+off*np.cos(a),-.2,1.3); R=rotx(-ln); hip=A(0,hy,hz); s.torso(hip,R); bar=hip+R@A(0,off,Lb); bar[1]=0
    for m in(-1,1): toe=A(m*np.sin(.38),np.cos(.38),0); s.leg(m,A(m*.185,.085,.09),toe,toe+A(0,0,.02)); s.arm(m,bar+X*m*.40,A(m*.25,-.30,-1),R[:,1])
    smith(s,0,bar[2],-1,.85); s.head(ln*.6); s.folds(crunch=t); return s,None

@add('smithbench','smith-machine-bench-press','Panca piana al multipower',VW['bench'][0],(-46,20,(0,-.2,.9),2.8),(160,26,(0,-.2,.9),2.8),down=1.9,low=.3,up=1.3,high=.4)
def smithbench(t):
    """The bench stands so that the bar comes down on the lower half of the chest; it goes up straight, so it ends over the chest and not over the face."""
    s=S(); top=.45; hz=top+.112; R=np.stack([X,Z,-Y],1); hip=A(0,0,hz); sh=hip+R@SHO; s.torso(hip,R); s.bench(top,-.80,.10); g=.340; y=sh[1]+.125
    bar=A(0,y,mix(sh[2]+.592,sh[2]+.150,t))
    for m in(-1,1): s.arm(m,bar+X*m*g,A(m*.62,.50*t+.35*(1-t),-1.0*t-.25*(1-t)),Y); s.leg(m,A(m*.30,.40,.09),unit(A(m*.42,1,0)),A(m*.25,.6,1))
    smith(s,y,bar[2],-1,.60); s.head(-.20,back=.004); s.folds(); return s,None

@add('smithincline','smith-machine-incline-press','Panca inclinata al multipower',VW['incbb'][0],(-46,14,(0,-.1,1.),2.8),(161,20,(0,-.1,1.),2.8),down=1.9,low=.3,up=1.3,high=.4)
def smithincline(t):
    """Backrest at 35 degrees; the bar comes down straight on the upper chest."""
    s=S(); Rt=upright(35-90); hip=A(0,0,.565); s.torso(hip,Rt); b=Rt[:,2]; f=Rt[:,1]; g=.330; sh=s.sho(1)*A(0,1,1); lo=hip+Rt@A(0,.142 if WOMAN else .152,.415); y=lo[1]; hi=sh[2]+np.sqrt(.612**2-(y-sh[1])**2-(g-.193)**2)
    bar=A(0,y,mix(hi,lo[2],t))
    for m in(-1,1): s.leg(m,A(m*.24,.50,.09),unit(A(m*.3,1,0)),A(m*.25,.8,1)); s.arm(m,bar+X*m*g,A(m*.62,.45*t+.35*(1-t),-t-.3*(1-t)),unit(Y+Z*.25))
    moves.adjustable_bench(s,hip-f*.110+b*((.110*Rt[2,1]-.104)/b[2]),b,.42,.80); smith(s,y,bar[2],-1,.82); s.head(-.04,back=.03); s.folds(crunch=.2); return s,None

@add('asspull','assisted-pull-up-machine','Trazioni assistite alla macchina',VW['pullup'][0],(70,8,(0,.1,1.3),2.9),(148,10,(0,.1,1.3),2.9),down=1.3,low=.35,up=1.9,high=.35)
def asspull(t):
    """Kneeling on the pad, facing the machine. The plates pull the pad up: while the body rises they come down."""
    s=S(); zb=2.22; g=.30; lean=mix(-2,-12,t); R=upright(lean); sy=mix(-.090,-.190,t); s.torso(A(0,sy,zb-mix(.600 if WOMAN else .605,.100,t))-R@A(0,0,.462),R); hip=s.fr['pelvis'][0]; th=np.radians(mix(10,12,t)); q=np.radians(-3); sd=A(0,-np.cos(q),np.sin(q))
    for m in(-1,1): kn=hip+X*m*.088+A(m*.02,np.sin(th),-np.cos(th))*THIGH; an=kn+sd*SHIN; s.leg(m,an,unit(A(0,-.90,-.30)),Y,up=unit(A(0,.30,-.90)),kn=kn); s.arm(m,A(m*g,0,zb),A(m*.75,-.12,-1),Y)
    k=(s.fr['leg0'][1]+s.fr['leg1'][1])/2; top=k[2]-.046; yk=.02; pad(s,A(0,yk-.06,top-.034),np.eye(3),(.20,.17,.034)); z=top-.095; yr=.40
    s.box(80,A(0,yk-.06,top-.076),np.eye(3),A(.17,.14,.008),.004); s.tube(81,A(0,yk-.15,z),A(0,yr,z),.026,Z); s.tube(82,A(0,yr-.04,z-.02),A(0,yr-.04,z+.22),.028)
    for i,m in enumerate((-1,1)):
        s.cyl(83+i,A(m*.11,yr,.05),A(m*.11,yr,2.20),.0145); s.cyl(85+i,A(m*.11,yr,z+.03),A(m*.11,yr,z+.20),.027,.005); s.tube(100+i,A(m*.56,.52,0),A(m*.56,.52,zb+.03),.032); s.tube(102+i,A(m*.56,.52,zb),A(m*.56,-.03,zb),.028,Z); s.tube(104+i,A(m*.56,-.42,.03),A(m*.56,.55,.03),.032,Z)
        s.box(106+i,A(m*.42,.06,.40),np.eye(3),A(.12,.13,.012),.004); s.tube(108+i,A(m*.56,.06,.03),A(m*.56,.06,.40),.026); s.tube(110+i,A(m*.56,.06,.385),A(m*.56,.52,.385),.022,Z)
    s.tube(87,A(-.12,yr,z+.115),A(.12,yr,z+.115),.022); s.cyl(88,A(-.56,0,zb),A(.56,0,zb),.0165); s.tube(89,A(-.56,.52,zb),A(.56,.52,zb),.030); s.tube(112,A(-.56,.52,.03),A(.56,.52,.03),.030); s.tube(113,A(-.13,yr,2.19),A(.13,yr,2.19),.024); s.tube(114,A(0,yr,2.19),A(0,.52,zb),.024)
    s.disc(115,A(0,yr+.045,2.10),X,.012,.045,(.4,)); s.line(116,A(0,yr,z+.12),A(0,yr,2.10)); s.disc(117,A(0,.62,2.10),X,.012,.045,(.4,)); s.line(118,A(0,yr+.045,2.146),A(0,.62,2.146)); s.tube(119,A(0,.52,zb),A(0,.62,2.10),.014,X)
    rise=.500; tower(s,A(0,.66,0),-Y,.03+rise*(1-t),h=2.16); s.head(mix(.02,.18,t)); s.folds(); return s,None

@add('cablecurl','cable-curl','Curl al cavo',VW['bbcurl'][0],(52,8,(0,.3,1.),2.6),(-66,9,(0,.3,1.),2.6),down=1.2,low=.35,up=1.9,high=.35)
def cablecurl(t):
    """Straight bar on the low pulley, elbows still at the sides; the pull of the cable leans the bar forward a little, the trunk does not follow."""
    s=S(); stand(s,.13,12,.0,0); n_=lambda q:(np.radians(mix(17,132,q)),mix(-5,8,q)); a,w=n_(t); d=A(0,np.sin(a),-np.cos(a)); n=A(0,np.cos(a),np.sin(a)); H=[]
    for m in(-1,1): e=s.sho(m)+unit(A(m*.05,.17,-1))*UPPER; H.append((e,s.wrist(m,e,d,n,w,X)))
    for m,(e,h) in zip((-1,1),H): s.arm(m,h,palm=n,el=e,bend=w)
    c=(H[0][1]+H[1][1])/2; c[0]=0; a0=np.radians(17); r0=s.sho(1)*A(0,1,1)+unit(A(0,.17,-1))*UPPER+A(0,np.sin(a0),-np.cos(a0))*FORE
    p=cable(s,A(0,.76,0),-Y,.14,c,r0); u=unit(p-c); s.cyl(90,c-X*.29,c+X*.29,.0145); s.cyl(91,c-X*.022,c+X*.022,.022,.004); s.tube(92,c+u*.015,c+u*.07,.008,X); s.line(93,c+u*.065,p)
    for i,m in enumerate((-1,1)): s.cyl(94+i,c+X*m*.285,c+X*m*.300,.021,.003)
    s.head(.02); s.folds(); return s,None

@add('lowfly','low-to-high-cable-fly','Croci ai cavi dal basso',M(['pectoralis'],['deltoid-ant','serratus']),(-24,6,(0,.1,1.05),3.1),(64,8,(0,.1,1.05),3.1),down=1.3,low=.4,up=1.9,high=.4)
def lowfly(t):
    """From beside the hips the arms swing up and together in an arc, elbows always bent the same little; the hands meet in front of the upper chest."""
    s=S(); lean=8; s.torso(A(0,-.02,.915),upright(lean)); s.leg(-1,A(-.10,.22,.09),Y,Y); toe=unit(A(.1,1,-.42)); s.leg(1,A(.10,-.36,.138),toe,Y,up=A(0,.42,1)); o,R=s.fr['torso']; r=.585 if WOMAN else .596
    def hand(m,q):
        sh=s.sho(m); d0=unit(A(m*.72,-.10,-.70)); d1=unit(o+R@A(m*.050,.55,.54)-sh); mid=unit(A(m*.52,.76,-.42)); return sh,slerp(slerp(d0,mid,q),slerp(mid,d1,q),q)
    for i,m in enumerate((-1,1)):
        sh,d=hand(m,t); h=sh+d*r; pal=slerp(unit(A(-m*.35,1,.25)),unit(A(-m*.75,-.05,.65)),t); n=unit(pal-d*(pal@d)); ax=unit(np.cross(d,n)); s.arm(m,h,slerp(A(m*.55,-1,-.10),A(m*1,-.1,-.45),t),n,bar=ax)
        s0,e0=hand(m,0); p=cable(s,A(m*1.42,-.12,0),-X*m,.22,h,s0+e0*r,g=60 if m<0 else 124); stirrup(s,h,ax,p,90+5*i,.08,.18)
    s.head(.0); s.folds(); return s,None

@add('kickback','cable-glute-kickback','Slanci indietro per i glutei al cavo',{'gluteus-maximus:R':1,'biceps-femoris:R':.5,'semitendinosus:R':.5,'gluteus-medius:L':.5},(112,8,(0,.15,.95),2.6),(152,8,(0,.15,.95),2.6),down=1.2,low=.45,up=1.9,high=.35)
def kickback(t):
    """Hands on the machine, trunk leaning forward and still; only the hip of the moving leg opens, until the lower back would have to arch."""
    s=S(); lean=24; hip=A(0,-.02,.938); R=upright(lean); s.torso(hip,R); s.leg(-1,A(-.085,-.045,.09),unit(A(-.12,1,0)),Y); o=s.fr['pelvis'][0]+R@A(.088,0,0)
    def ank(q): a=np.radians(mix(24,-36,q)); k=np.radians(mix(34,14,q)+20*np.sin(np.pi*q)**2); kn=o+A(.012,np.sin(a),-np.cos(a))*THIGH; b=a-k; return kn,kn+A(.012,np.sin(b),-np.cos(b))*SHIN,b
    kn,an,b=ank(t); f=A(0,np.sin(b),-np.cos(b)); e=b+.26*(1-np.exp(b/.26)); toe=A(0,np.cos(e),np.sin(e)); up=A(0,-np.sin(e),np.cos(e)); s.deck=-1.; s.leg(1,an,toe,Y,up=up,kn=kn); s.deck=0.; c=an-f*.045; a0=ank(0); c0=a0[1]-A(0,np.sin(a0[2]),-np.cos(a0[2]))*.045
    p=cable(s,A(0,1.10,0),-Y,.16,c,c0,h=1.95); u=unit(p-c); s.cyl(94,c-f*.030,c+f*.030,.052,.008); e=c+u*.062; s.cyl(95,e-X*.014,e+X*.014,.012,.003); s.line(93,e,p); zh=1.13; yh=.70
    s.cyl(96,A(-.26,yh,zh),A(.26,yh,zh),.0155,.004)
    for i,m in enumerate((-1,1)): s.arm(m,A(m*.185,yh,zh),A(m*.6,-.4,-1),unit(Y*.5-Z),bar=X); s.tube(97+i,A(m*.22,yh,zh),A(m*.17,1.08,zh),.014,Z)
    s.head(lean*np.pi/180*.45); s.folds(crunch=.2); return s,None

@add('pullthrough','cable-pull-through','Pull-through al cavo',M([GL,HAM],['adductors',ES]),(-62,8,(0,-.35,.9),2.7),(-128,10,(0,-.35,.9),2.7),down=1.9,low=.3,up=1.3,high=.4)
def pullthrough(t):
    """A hip hinge with the pulley behind: the rope passes between the legs, arms straight, knees soft, back flat; the hips push forward to stand up."""
    s=S(); lean=mix(5,66,t); hy=mix(.055,-.225,t); ch=mix(.853,.800,t); ax_=.270; dx=ax_-.088; hz=.09+np.sqrt(ch**2-(hy+.055)**2-dx**2); s.torso(A(0,hy,hz),upright(lean))
    for m in(-1,1): toe=unit(A(m*.36,1,0)); s.leg(m,A(m*ax_,-.055,.09),toe,toe)
    def hold(q):
        l=np.radians(mix(5,66,q)); y=mix(.055,-.225,q); c=mix(.853,.800,q); z=.09+np.sqrt(c**2-(y+.055)**2-dx**2); sy=y+.462*np.sin(l); sz=z+.462*np.cos(l); a=np.radians(mix(22,-38,q)); return A(0,sy+np.sin(a)*(.606 if WOMAN else .612),sz-np.cos(a)*(.606 if WOMAN else .612))
    c=hold(t); p=cable(s,A(0,-1.62,0),Y,.24,c+unit(A(0,-1.62,.24)-c)*.2,hold(1)+unit(A(0,-1.62,.24)-hold(1))*.2); u=unit(p-c); H=[]
    for i,m in enumerate((-1,1)):
        h=c+X*m*.044; th=unit(-u+Z*.0); s.arm(m,h,A(m*.5,-.6,0),-X*m,bar=th); s.cyl(90+i,h-th*.050,h+th*.058,.0135); s.cyl(92+i,h+th*.054,h+th*.076,.021); H.append(h-th*.05)
    rope(s,H,p,.15); s.head(np.radians(lean)*.30); s.folds(crunch=.2*t); return s,None

@add('pallof','pallof-press','Pallof press',M(['obliques'],['rectus-abdominis','gluteus-medius','serratus']),(18,7,(-.35,.1,1.05),2.7),(-150,9,(-.35,.1,1.05),2.7),down=1.3,low=.9,up=1.7,high=.4)
def pallof(t):
    """The cable pulls from the side at the height of the chest and wants to turn the trunk; hips and shoulders keep looking straight ahead while the hands go out and back."""
    s=S(); hip=A(0,-.045,.926); s.torso(hip,upright(3)); o,R=s.fr['torso']
    for m in(-1,1): toe=unit(A(m*.18,1,0)); s.leg(m,A(m*.185,-.050,.09),toe,toe)
    f=lambda q:o+R@A(0,mix(.265,.572,q),.350); c=f(t); p=cable(s,A(-1.42,.30,0),X,o[2]+.350,c,f(0)); ax=unit(Z+Y*.50*t)
    for m in(-1,1): s.arm(m,c+ax*.041*m,A(m*.8,-.2,-1),A(-m,-.5,0),bar=ax)
    hang(s,c,ax,p); s.head(); s.folds(); return s,None

@add('woodchop','cable-wood-chop','Rotazioni al cavo dall\'alto in basso',{'obliques':1,**dict.fromkeys(('rectus-abdominis','gluteus-medius','latissimus:R','deltoid-post:R','pectoralis:L','deltoid-ant:L'),.5)},(16,7,(-.3,.1,1.1),2.9),(-140,10,(-.3,.1,1.1),2.9),down=1.3,low=.35,up=1.9,high=.35)
def woodchop(t):
    """Arms almost straight, from above one shoulder down to the outside of the opposite knee: trunk and hips turn together, the back foot turns on its ball."""
    s=S(); wp=mix(24,-34,t); wc=mix(46,-56,t); Rp=rz(wp)@upright(mix(2,16,t)); Rc=rz(wc)@upright(mix(-1,24,t)); hip=A(mix(-.050,.060,t),-.02,mix(.890,.822,t)); s.torso(hip,Rp,Rc)
    s.leg(1,A(.235,-.05,.09),unit(A(.34,1,0)),unit(A(.45,1,0))); v=t*t*(3-2*t); from cardio import ground
    ya=mix(20,-32,v); toe,up,an=ground(-30*v,0.); G=rz(ya); ball=A(-.235,-.05,0)+rz(20)@A(0,.13,0); s.leg(-1,ball+Z*.010*v+G@(an-A(0,.13,0)),G@toe,G@unit(A(-.1,1,0)),up=G@up)
    def hold(q):
        w=np.radians(mix(50,-45,q)); e=np.radians(mix(34,-50,q)); rc=rz(mix(46,-56,q))@upright(mix(-1,24,q)); hp=A(mix(-.050,.060,q),-.02,mix(.890,.822,q)); rp=rz(mix(24,-34,q))@upright(mix(2,16,q)); ch=hp+rp@A(0,0,.16)-rc@A(0,0,.16); return ch+rc@A(0,.02,.45)+A(-np.sin(w)*np.cos(e),np.cos(w)*np.cos(e),np.sin(e))*(.578 if WOMAN else .557)
    c=hold(t); p=cable(s,A(-1.50,.72,0),X,1.98,c,hold(0)); d=unit(c-(s.sho(1)+s.sho(-1))/2); u=unit(p-c); ax=np.cross(d,u); ref=slerp(Rc@Z,Rc@unit(Y+Z*.6),t); ax=unit(ref-d*(ref@d)); ax=unit(ax-u*(ax@u)*.6)
    for m in(-1,1): s.arm(m,c+ax*.041*m,Rc@A(m*.8,-.1,-1),Rc@A(-m,.10,.05),bar=ax)
    hang(s,c,ax,p); s.head(.0); s.folds(crunch=.4*t); return s,None

@add('onepull','single-arm-pulldown','Lat machine a un braccio',{'latissimus:R':1,'teres-major:R':.5,'biceps:R':.5,'brachialis:R':.5,'deltoid-post:R':.5,'trapezius:R':.5},(52,8,(0,.17,1.1),2.8),(140,8,(0,.17,1.1),2.8),down=1.2,low=.35,up=1.9,high=.35)
def onepull(t):
    """One handle, palm looking inwards: the elbow comes down to the side, towards the hip; the trunk does not turn."""
    s=S(); x0=-.10; hip=A(x0,0,.555); s.torso(hip,upright(mix(-3,-12,t))); s.lift=.030*(1-t)
    for m in(-1,1): s.leg(m,A(x0+m*.14,.44,.09),A(m*.15,1,0),Z)
    o,R=s.fr['torso']; f=lambda q:mix(A(.060,.165,hip[2]+.462+(.616 if WOMAN else .607)),A(.150,.150,hip[2]+.385),q)+A(.0,.05,0)*np.sin(np.pi*q); h=f(t); p=cable(s,A(0,.80+.0,0),-Y,2.24,h,f(0),h=2.40) if False else None
    s.arm(1,h,A(.55,-.55,-1),-X,bar=unit(A(0,1,mix(.15,.30,t)))); ax=unit(A(0,1,mix(.15,.30,t))); s.arm(-1,A(x0-.150,.300,.740 if WOMAN else .727),A(-1,-.5,-.1),A(0,-.05,-1),flat=unit(A(.10,1,-.05)))
    hh=2.42; o_=A(0,.86,0); tower(s,o_,-Y,.03+np.linalg.norm(f(0)-h),h=hh); e=A(.03,.215,hh-.09); s.tube(70,A(0,.86,hh-.03),A(0,.17,hh-.03),.030,Z); s.disc(71,e+Y*.05,X,.012,.05,(.4,)); s.tube(72,A(0,.265,hh-.03),A(0,.265,hh-.09),.012,X); stirrup(s,h,ax,e,90)
    zr=.665 if WOMAN else .674
    for i,y in enumerate((.245,.345)): s.cyl(94+i,A(x0-.24,y,zr),A(x0+.24,y,zr),.045,.012)
    s.tube(96,A(x0,.80,.80),A(x0,.295,.80),.022,Z); s.tube(97,A(x0,.295,.80),A(x0,.295,zr),.02); s.tube(98,A(x0,.80,.80),A(0,.84,.80),.022,Z)
    pad(s,A(x0,-.10,.434),np.eye(3),(.155,.30,.034)); s.tube(41,A(x0,-.30,.38),A(x0,-.30,.04),.028); s.tube(42,A(x0,.12,.38),A(x0,.12,.04),.028); s.tube(43,A(x0-.24,-.30,.03),A(x0+.24,-.30,.03),.03); s.tube(44,A(x0,-.30,.035),A(x0,.86,.035),.03,Z)
    s.head(.10); s.folds(); return s,None

@add('crunchmachine','ab-crunch-machine','Crunch alla macchina',M(['rectus-abdominis'],['obliques']),(44,6,(0,.05,.9),2.4),(-42,16,(0,.05,.9),2.4),down=1.3,low=.5,up=1.9,high=.35)
def crunchmachine(t):
    """The ribs come towards the hips: only the trunk bends, hips and feet stay. The hands only hold the lever, which turns about the waist."""
    s=S(); hip=A(0,0,.600); Rp=upright(mix(-6,-3,t)); Rc=upright(mix(-6,44,t)); s.torso(hip,Rp,Rc); pv=hip+Rp@A(0,0,.16)
    for m in(-1,1): s.leg(m,A(m*.115,.40,.135),unit(A(m*.10,1,.12)),unit(A(m*.05,1,.3)),up=unit(A(0,-.12,1)))
    B=lambda x,y,z:pv+Rc@A(x,y,z-.16); f=Rc[:,1]; b=Rc[:,2]
    for i,m in enumerate((-1,1)):
        h=B(m*.205,.200,.640); s.arm(m,h,Rc@A(m*.55,1,-.45),-X*m,bar=unit(b+f*.15)); ax=unit(b+f*.15); s.cyl(80+i,h-ax*.06,h+ax*.10,.0155,.004); s.tube(82+i,h+ax*.095,B(m*.42,.12,.735),.016); s.tube(84+i,pv+X*m*.42,B(m*.42,.10,.745),.024,f); s.cyl(86+i,pv+X*m*.37,pv+X*m*.46,.036)
        s.tube(88+i,A(m*.47,pv[1],.03),A(m*.47,pv[1],pv[2]+.04),.030); s.tube(90+i,A(m*.47,-.62,.03),A(m*.47,.50,.03),.030,Z)
    s.tube(92,B(-.42,-.215,.44),B(.42,-.215,.44),.020)
    for i,m in enumerate((-1,1)): s.tube(98+i,B(m*.42,-.215,.44),B(m*.42,.052,.44),.020,b)
    s.cyl(93,A(-.21,.485,.215),A(.21,.485,.215),.045,.012); s.tube(94,A(0,.485,.215),A(0,.52,.03),.022,X); s.tube(95,A(-.47,.50,.03),A(.47,.50,.03),.030); s.tube(96,A(-.47,-.62,.03),A(.47,-.62,.03),.030)
    pad(s,A(0,.05,hip[2]-.123),np.eye(3),(.185,.19,.034)); s.tube(41,A(0,.05,.03),A(0,.05,hip[2]-.15),.034); s.tube(42,A(0,-.62,.05),A(0,.50,.05),.03,Z); Rb=upright(-6); fb,bb=Rb[:,1],Rb[:,2]; q=hip-fb*.112+bb*.10; pad(s,q,np.stack([X,fb,bb],1),(.16,.034,.13)); s.tube(43,A(0,q[1]-.06,.03),A(0,q[1]-.06,q[2]),.030)
    tie=lambda R:pv+R@A(0,-.235,.44-.16); p=cable(s,A(0,-.90,0),Y,1.04,tie(Rc),tie(upright(-6)),h=1.62); s.line(100,tie(Rc),p); s.head(.02+.10*t); s.folds(crunch=t); return s,None
