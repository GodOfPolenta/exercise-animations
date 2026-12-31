# SPDX-License-Identifier: AGPL-3.0-or-later
"""More machines of a commercial gym, plate loaded or with a weight stack. Written like machines.py: one function of t per exercise, 0 = start, 1 = end."""
from floor import *
from machines import pad,tower,chair,grips,rest,feet,lever

def pivot(p0,p1,L,side):
    """Middle of the circle of radius L through two points of the yz plane; side: a point on the side where it should be."""
    m=(p0+p1)/2; d=p1-p0; n=unit(A(0,-d[2],d[1])); n=n if n@(side-m)>0 else -n; return m+n*np.sqrt(L*L-(d@d)/4)
def swing(pv,p0,p1,t):
    """Point of a lever that turns about pv from p0 to p1, at the share t of the angle."""
    a0,a1=(np.arctan2(p[2]-pv[2],p[1]-pv[1]) for p in(p0,p1)); a1=a0+(a1-a0+np.pi)%(2*np.pi)-np.pi; a=mix(a0,a1,t); L=np.linalg.norm(p0-pv); return pv+A(0,np.cos(a),np.sin(a))*L
def plates(s,g,c,m,r=.20,n=2):
    """Plates on a short horn at c, on the outer side m."""
    s.cyl(g,c,c+X*m*(.05+.058*n+.03),.024)
    for i in range(n): s.disc(g+1+i,c+X*m*(.062+.058*i),X,.027,r)

@add('mincline','machine-incline-press','Chest press inclinata alla macchina',M(['pectoralis'],['deltoid-ant','triceps']),(-46,10,(0,.1,.95),2.5),(-118,10,(0,.1,.95),2.5),down=1.2,low=.4,up=1.9,high=.45)
def mincline(t):
    """The back lies on a pad that leans back 30 degrees from upright; the handles start beside the upper chest and go forward and up."""
    s=S(); hip=A(0,0,.545); lean=-30; R=upright(lean); s.torso(hip,R); f,b=R[:,1],R[:,2]; sh=s.sho(1)*A(0,1,1); chair(s,hip,lean,front=.16); feet(s,.44,.20); gx=mix(.340,.235,t)
    p0=sh+f*.205-b*.055; d=unit(f+b*.34); p1=sh+d*np.sqrt(.617**2-(.235-.193)**2); pv=pivot(p0,p1,1.02,A(0,-1,2.5)); h=swing(pv,p0,p1,t); yb=-.80
    for i,m in enumerate((-1,1)):
        s.arm(m,h+X*m*gx,R@A(m*.85,-.45,mix(-.55,-.60,t)),unit(d)); x=gx+.115; j=h+X*m*x; e=pv+X*m*.44
        s.cyl(80+i,h+X*m*(gx-.070),h+X*m*(x+.02),.0165,.004); s.tube(82+i,j,e,.024); s.cyl(84+i,pv+X*m*.38,pv+X*m*.50,.036); plates(s,100+4*i,mix(j,e,.34),m,.19)
        s.tube(86+i,A(m*.44,pv[1]+.03,pv[2]),A(m*.44,yb,pv[2]),.030,Z); s.tube(88+i,A(m*.44,yb,0),A(m*.44,yb,pv[2]+.03),.032); s.tube(92+i,A(m*.44,yb,.03),A(m*.44,.10,.03),.030,Z)
    s.tube(90,A(-.44,yb,pv[2]),A(.44,yb,pv[2]),.030); s.tube(91,A(-.44,yb,.03),A(.44,yb,.03),.030); s.tube(94,A(-.44,.08,.03),A(.44,.08,.03),.030); s.head(.06); s.folds(crunch=.2); return s,None

@add('mlatraise','machine-lateral-raise','Alzate laterali alla macchina',M(['deltoid-lat'],['deltoid-ant','deltoid-post','trapezius']),(-28,10,(0,0,.95),2.3),(-150,12,(0,0,.95),2.3),down=1.2,low=.4,up=1.9,high=.4)
def mlatraise(t):
    """Elbows bent at a right angle against the pads: they push the pads outwards and up to the height of the shoulders; the hands only rest on the handles."""
    s=S(); hip=A(0,0,.550); lean=-4; s.torso(hip,upright(lean)); chair(s,hip,lean); feet(s,.44,.19); a=np.radians(mix(13,86,t)); yp=-.300
    for i,m in enumerate((-1,1)):
        sh=s.sho(m); d=A(m*np.sin(a),0,-np.cos(a)); n=A(m*np.cos(a),0,np.sin(a)); e=sh+unit(d+Y*.10)*UPPER; h=e+unit(Y-d*.06)*FORE; s.arm(m,h,palm=-n,bar=d,el=e)
        c=e+Y*.050+n*.082; pad(s,c,np.stack([n,Y,d],1),(.030,.085,.060)); pv=A(sh[0],yp,sh[2]); r=pv+d*((c-sh)@d); o=r+n*.140; s.tube(80+i,A(c[0],yp,c[2])+n*.048,c+n*.048+Y*.06,.020,d)
        s.tube(82+i,pv,pv+d*((c-sh)@d),.026,Y); s.tube(84+i,pv+d*((c-sh)@d),A(c[0],yp,c[2])+n*.075,.026,Y); s.cyl(86+i,pv-Y*.06,pv+Y*.05,.045)
        s.cyl(88+i,h-d*.055,h+d*.055,.0155,.004); q=h+n*.140; s.tube(90+i,h+d*.05,q+d*.05,.012,Y); s.tube(92+i,q+d*.05,c+n*.048+d*.022+Y*.05,.014,d)
        s.tube(94+i,pv-Y*.03,A(m*.10,yp-.03,sh[2]),.028,Z)
    zs=s.sho(1)[2]; s.tube(96,A(-.12,yp-.03,zs),A(.12,yp-.03,zs),.030); s.tube(97,A(0,yp-.03,zs),A(0,-.74,zs),.030,Z); tower(s,A(0,-.86,0),Y,.02+.30*t); s.head(.02); s.folds(crunch=.2); return s,None

@add('highrow','machine-high-row','High row alla macchina',M(['latissimus'],['teres-major','trapezius','deltoid-post','infraspinatus',ARMF]),(48,8,(0,.3,1.),2.5),(132,8,(0,.3,1.),2.5),down=1.2,low=.35,up=1.9,high=.35)
def highrow(t):
    """The handles are above and in front: the elbows come down and back until they are beside the ribs, the trunk stays still and the rollers hold the thighs."""
    s=S(); hip=A(0,0,.555); lean=-10; s.torso(hip,upright(lean)); sh=s.sho(1)*A(0,1,1)
    for m in(-1,1): s.leg(m,A(m*.150,.44,.09),A(m*.15,1,0),Z)
    g0,g1=.255,.300; q=np.radians(45); p0=sh+A(0,np.cos(q),np.sin(q))*np.sqrt(.619**2-(g0-.193)**2); p1=sh+A(0,.170,-.030); pv=pivot(p0,p1,1.00,A(0,2,0)); h=swing(pv,p0,p1,t); g=mix(g0,g1,t); u=unit(h-pv)
    for i,m in enumerate((-1,1)):
        ax=unit(X*m+A(0,0,-.30)); c=h+X*m*g; s.arm(m,c,A(m*mix(.45,.40,t),-.55,-1),unit(mix(A(0,.80,-.60),A(0,.70,-.71),t)),bar=ax); s.cyl(80+i,c-ax*.075,c+ax*.105,.0165,.004); j=c+ax*.10; e=pv+X*m*.40; s.tube(82+i,j,A(j[0],h[1],h[2]),.018); s.tube(84+i,j,e,.024); s.cyl(86+i,pv+X*m*.34,pv+X*m*.46,.036)
        s.tube(88+i,A(m*.34,pv[1],.03),A(m*.34,pv[1],pv[2]+.04),.030); s.tube(90+i,A(m*.34,-.02,.03),A(m*.34,pv[1]+.03,.03),.030,Z)
    s.tube(92,A(-.36,pv[1],pv[2]),A(.36,pv[1],pv[2]),.028); s.tube(93,A(-.34,pv[1],.03),A(.34,pv[1],.03),.030); zr=hip[2]+W(.115,.106)
    for i,y in enumerate((.245,.345)): s.cyl(94+i,A(-.24,y,zr),A(.24,y,zr),.045,.012)
    zt=zr+.135; s.tube(96,A(0,pv[1],zt),A(0,.295,zt),.022,Z); s.tube(97,A(0,.295,zt),A(0,.295,zr),.020); s.tube(98,A(0,pv[1],pv[2]-.02),A(0,pv[1],zt),.022)
    pad(s,A(0,.0,hip[2]-.117),np.eye(3),(.17,.19,.034)); s.tube(41,A(0,.0,.04),A(0,.0,hip[2]-.140),.034); s.tube(42,A(0,-.12,.035),A(0,pv[1],.035),.032,Z); s.tube(43,A(-.30,-.12,.03),A(.30,-.12,.03),.03)
    tower(s,A(0,pv[1]+.16,0),-Y,.02+.38*t); s.head(mix(.12,.04,t)); s.folds(); return s,None

@add('tbarcs','chest-supported-t-bar-row','T-bar row con petto appoggiato',M(['latissimus','trapezius'],['deltoid-post','teres-major','infraspinatus',ARMF]),(56,10,(0,.1,.8),2.5),(128,14,(0,.1,.8),2.5),down=1.2,low=.35,up=1.9,high=.35)
def tbarcs(t):
    """The chest stays on the pad and the feet on the plates; the elbows travel up and back beside the trunk."""
    s=S(); i_=np.radians(45); zc=A(0,np.cos(i_),np.sin(i_)); fr=A(0,np.sin(i_),-np.cos(i_)); hip=A(0,-.05,.975); R=np.stack([X,fr,zc],1); s.torso(hip,R); sh=s.sho(1)*A(0,1,1); g=.245; zf=.15; ly=-.365
    s.deck=zf
    for m in(-1,1): toe=unit(A(m*.25,1,0)); an=A(m*.235,ly,zf+.09); s.leg(m,an,toe,unit(A(m*.35,1,0))); s.box(94+(m>0),A(m*.245,ly+.05,zf-.012),np.eye(3),A(.085,.17,.012),.004); s.tube(96+(m>0),A(m*.245,ly+.05,.03),A(m*.245,ly+.05,zf-.02),.028)
    s.deck=0.; p0=sh+A(0,-.02,-np.sqrt(W(.617,.612)**2-(g-.193)**2)); p1=hip+zc*.215+fr*.150; pv=pivot(p0,p1,1.25,A(0,-3,.6)); h=swing(pv,p0,p1,t); u=unit(h-pv); n=np.cross(X,u); n=n if n[2]>0 else -n; k=h-n*.170
    for i,m in enumerate((-1,1)):
        c=h+X*m*g; s.arm(m,c,A(m*mix(.35,.45,t),-.75,.35),A(0,-1,-.15),bar=X); s.cyl(80+i,h+X*m*.165,h+X*m*.335,.0165,.004); s.tube(82+i,h+X*m*.325,k+X*m*.325,.017,u); s.tube(84+i,k+X*m*.070,k+X*m*.070+u*.40,.020,n)
    s.tube(86,k-X*.342,k+X*.342,.022,n); s.tube(87,pv,k,.030,n); e=k+u*.36; s.cyl(88,e-X*.20,e+X*.20,.024)
    for i,m in enumerate((-1,1)): s.disc(89+i,e+X*m*.125,X,.027,.20); s.disc(100+i,e+X*m*.183,X,.027,.20)
    s.cyl(92,pv-X*.10,pv+X*.10,.036); s.tube(93,A(0,pv[1],.03),pv-Z*.02,.034); c=hip+zc*.345+fr*.176; pad(s,c,np.stack([X,fr,zc],1),(.125,.032,.150)); q=c+fr*.045; yp=.530
    s.tube(41,q,A(0,yp,q[2]-.02),.028,Z); s.tube(42,A(0,yp,.03),A(0,yp,q[2]+.01),.030); s.tube(43,A(0,pv[1],.03),A(0,1.0,.03),.032,Z); s.tube(44,A(-.32,pv[1],.03),A(.32,pv[1],.03),.03); s.tube(45,A(-.32,1.0,.03),A(.32,1.0,.03),.03); s.tube(46,A(-.33,ly+.05,.03),A(.33,ly+.05,.03),.028)
    s.head(.28); s.folds(); return s,None

@add('dipm','machine-dip','Dip alla macchina',M(['triceps'],['pectoralis','deltoid-ant']),(-58,8,(0,-.1,.9),2.4),(-126,10,(0,-.1,.9),2.4),down=1.2,low=.4,up=1.9,high=.45)
def dipm(t):
    """Seated, back on the pad: the hands push the handles down beside the hips until the arms are almost straight, shoulders kept low."""
    s=S(); hip=A(0,0,.550); lean=-4; s.torso(hip,upright(lean)); sh=s.sho(1)*A(0,1,1); chair(s,hip,lean,wide=.135); feet(s,.44,.16); g=.300
    p0=sh+A(0,.0,-.385); p1=sh+A(0,.070,-.609); pv=pivot(p0,p1,.98,A(0,-3,.6)); h=swing(pv,p0,p1,t); u=unit(h-pv); ax=A(0,.951,.309)
    for i,m in enumerate((-1,1)):
        c=h+X*m*g; s.arm(m,c,A(m*.15,-1,.05),-X*m,bar=ax,el=ik(s.sho(m),c,UPPER,FORE,A(m*.15,-1,.05))); s.cyl(80+i,c-ax*.070,c+ax*.075,.0165,.004); e=pv+X*m*.42; j=A(m*.42,h[1]-.075,(pv+u*(h[1]-.075-pv[1])/u[1])[2]); s.tube(82+i,c-ax*.062,j,.017,Z); s.tube(84+i,j+u*.02,e,.026,Z); s.cyl(86+i,pv+X*m*.36,pv+X*m*.48,.036)
        s.tube(88+i,A(m*.36,pv[1],0),A(m*.36,pv[1],pv[2]+.05),.030); s.tube(92+i,A(m*.36,pv[1],.03),A(m*.36,.02,.03),.030,Z)
    s.tube(90,A(-.38,pv[1],pv[2]),A(.38,pv[1],pv[2]),.028); s.tube(91,A(-.36,pv[1],.03),A(.36,pv[1],.03),.030); s.tube(98,A(-.36,.0,.03),A(.36,.0,.03),.028); tower(s,A(0,pv[1]-.14,0),Y,.02+.26*t); s.head(.02); s.folds(crunch=.2); return s,None

@add('mtriext','machine-triceps-extension','Estensioni tricipiti alla macchina',M(['triceps']),(54,10,(0,.1,.9),2.3),(100,1,(0,.1,.9),2.3),down=1.2,low=.4,up=1.9,high=.35)
def mtriext(t):
    """The upper arms lie on the pad with the elbows in line with the pivot: only the forearms move, down to almost straight arms."""
    s=S(); hip=A(0,0,.555); lean=-3; s.torso(hip,upright(lean)); chair(s,hip,lean,seat=.112); feet(s,.44,.24); qa=np.radians(56); ua=A(0,np.sin(qa),-np.cos(qa)); nu=A(0,np.cos(qa),np.sin(qa)); b=qa+np.radians(mix(112,10,t)); d=A(0,np.sin(b),-np.cos(b)); N=A(0,-np.cos(b),-np.sin(b)); sh=s.sho(1)*A(0,1,1); k=sh+ua*UPPER
    for i,m in enumerate((-1,1)):
        e=s.sho(m)+ua*UPPER; h=e+d*FORE; s.arm(m,h,palm=-X*m,bar=N,el=e); s.cyl(80+i,h-N*.062,h+N*.062,.0155,.004); w=.335; p=k+X*m*w; q=k+d*FORE+N*.060; s.tube(82+i,h+N*.055,q+X*m*w,.014,d); s.tube(84+i,p,q+X*m*w,.022,X); s.cyl(86+i,k+X*m*(w-.05),k+X*m*(w+.05),.042)
        s.tube(88+i,A(m*.40,k[1],.03),A(m*.40,k[1],k[2]+.02),.030); s.tube(92+i,A(m*.40,k[1],.03),A(m*.40,-.62,.03),.030,Z)
    c=sh+ua*.254-nu*.078; pad(s,c,np.stack([X,nu,ua],1),(.275,.032,.052)); s.tube(94,A(-.40,k[1],.40),A(.40,k[1],.40),.026); s.tube(95,A(0,k[1],.40),A(0,k[1],(c-nu*.05)[2]-.03),.020); s.tube(96,A(0,k[1]+.02,(c-nu*.05)[2]-.05),c-nu*.04,.022,X)
    s.tube(97,A(-.40,-.62,.03),A(.40,-.62,.03),.030); tower(s,A(0,-.86,0),Y,.02+.34*t); s.head(-.12); s.folds(crunch=.2); return s,None

@add('calfpress','leg-press-calf-raise','Calf alla leg press',M(CALF),(60,10,(0,.4,.8),2.6),(118,14,(0,.4,.8),2.6),down=1.1,low=.5,up=1.7,high=.45)
def calfpress(t):
    """Balls of the feet on the lower edge of the plate, knees almost straight and still: only the ankles move the sled."""
    s=S(); hip=A(0,0,.44); R=upright(-60); s.torso(hip,R); f,b=R[:,1],R[:,2]; c_=np.sqrt(.5); s.floor=-A(0,c_,c_); u=A(0,c_,c_); n=A(0,-c_,c_); hj=s.fr['pelvis'][0]; p=np.radians(mix(-14,42,t)); toe=n*np.cos(p)+u*np.sin(p); up=n*np.sin(p)-u*np.cos(p); w=n*.055-toe*.13+up*.09; L=np.sqrt(.8555**2-.052**2); a=w@n; dd=np.sqrt(L*L-a*a); an=hj+u*dd+n*a; c=an+toe*.13-up*.09+u*(.014+W(.017,.003)*max(0,np.sin(p)))
    for m in(-1,1): s.leg(m,an+X*m*.14,toe,A(m*.10,-c_,c_),up=up); s.arm(m,grips(s,hip,m,x=W(.255,.284),y=.10,z=-.02),A(m,-.3,.7),A(-m,0,-.3),bar=Y)
    c=c*A(0,1,1)+n*.170; K=np.stack([X,n,u],1); s.box(80,c,K,A(.27,.20,.012),.004); s.box(81,c+u*.045-n*.05,K,A(.32,.035,.035),.004)
    for i,m in enumerate((-1,1)):
        q=c+u*.13+n*.27; g0=c+u*.03+X*m*.30; g1=g0-n*((g0-hj+n*.20)@n-.055); s.tube(82+i,g1-n*.015,g0+n*.30,.022); s.box(110+i,g1,K,A(.036,.030,.085),.006); s.tube(108+i,g0+n*.27,q+X*m*.30,.024); s.cyl(84+i,q+X*m*.27,q+X*m*.60,.024); s.disc(86+i,q+X*m*.42,X,.028,.21); s.disc(88+i,q+X*m*.482,X,.028,.21)
        r0=hj-n*.20+u*.30; r1=hj-n*.20+u*1.30; s.tube(90+i,r0+X*m*.30,r1+X*m*.30,.028); s.tube(92+i,A(m*.30,r1[1],0),r1+X*m*.30,.030); s.tube(94+i,A(m*.30,-.30,.03),A(m*.30,r1[1],.03),.030,Z); s.tube(104+i,A(m*.30,r0[1],.03),r0+X*m*.30,.028)
    s.tube(96,A(-.30,r1[1],r1[2]-.04),A(.30,r1[1],r1[2]-.04),.028); s.tube(97,A(-.30,-.30,.03),A(.30,-.30,.03),.03)
    o=hip-f*.140; pad(s,o+b*.36,np.stack([X,f,b],1),(.20,.036,.46)); q=o+b*.62-f*.04; s.tube(98,A(0,q[1],.03),q,.032); sd=unit(A(0,.93,.36)); sn=A(0,-sd[2],sd[1]); pad(s,hip+sd*.06-sn*.084,np.stack([X,sd,sn],1),(.19,.17,.034)); s.tube(99,A(0,.02,.03),A(0,.02,hip[2]-.17),.032); s.tube(106,A(0,q[1],.03),A(0,.10,.03),.03,Z); s.tube(107,A(-.30,.02,.05),A(.30,.02,.05),.026)
    s.head(.10); s.folds(crunch=.3); return s,None

@add('standcurl','standing-leg-curl','Leg curl in piedi',{'biceps-femoris:R':1,'semitendinosus:R':1,'gastrocnemius:R':.5},(62,10,(0,.2,.85),2.3),(122,10,(0,.2,.85),2.3),down=1.2,low=.45,up=2.0,high=.35)
def standcurl(t):
    """One leg at a time: the thigh stays against the pad, the knee in line with the pivot, the heel pulls the roller towards the buttock."""
    s=S(); lean=16; hip=A(0,-.035,1.012); zf=.075; R=upright(lean); s.torso(hip,R); s.deck=zf; s.leg(-1,A(-.105,-.055,zf+.09),unit(A(-.12,1,0)),Y); s.deck=-1.; o=s.fr['pelvis'][0]+R@A(.088,0,0); q=np.radians(2); kn=o+A(.010,np.sin(q),-np.cos(q))*THIGH; b=np.radians(mix(-6,-104,t)); f=A(0,np.sin(b),-np.cos(b)); fr=A(0,np.cos(b),np.sin(b)); s.leg(1,kn+f*SHIN,unit(fr-f*.10),Y,up=-f,kn=kn); s.deck=0.
    c=kn+f*.375-fr*.083; s.cyl(80,c-X*.085,c+X*.150,.045,.012); e=kn+X*.215; s.cyl(81,e-X*.03,e+X*.09,.045); s.tube(82,e,c+X*.215,.022,X); s.cyl(83,c+X*.13,c+X*.23,.015); x=e[0]+.075; s.tube(84,A(x,kn[1],.03),A(x,kn[1],kn[2]+.05),.030); s.tube(85,A(x,kn[1],.03),A(x,.72,.03),.03,Z)
    pt=kn+Z*.105+Y*.118; pad(s,pt,np.eye(3),(.080,.032,.075)); s.tube(86,pt+Y*.03,A(pt[0],.62,pt[2]),.024,Z); s.box(87,A(-.105,-.0,zf-.014),np.eye(3),A(.115,.20,.014),.004); s.tube(88,A(-.105,-.0,.03),A(-.105,-.0,zf-.02),.035); s.tube(89,A(-.105,-.10,.03),A(-.105,.72,.03),.03,Z)
    zh=1.12; yh=.600
    for i,m in enumerate((-1,1)): s.arm(m,A(m*.200,yh,zh),A(m*.6,-.4,-1),unit(Y*.5-Z),bar=X); s.tube(90+i,A(m*.27,yh,zh),A(m*.17,.72,zh),.014,Z); s.tube(92+i,A(m*.17,.72,.03),A(m*.17,.72,zh+.02),.028)
    s.cyl(94,A(-.28,yh,zh),A(.28,yh,zh),.0155,.004); s.tube(95,A(-.30,.72,.03),A(x+.03,.72,.03),.03); s.tube(96,A(-.17,.72,pt[2]),A(.17,.72,pt[2]),.026); s.tube(97,A(pt[0],.60,pt[2]),A(pt[0],.72,pt[2]),.024,Z); tower(s,A(0,.88,0),-Y,.02+.36*t); s.head(np.radians(lean)*.45); s.folds(); return s,None
