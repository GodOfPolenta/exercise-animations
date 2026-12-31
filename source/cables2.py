# SPDX-License-Identifier: AGPL-3.0-or-later
"""More exercises at the cable station. Written like cables.py: one function of t per exercise, 0 = start, 1 = end."""
from gym2 import *
from cables import cable,stirrup,rz
from more import rope

def right(*prime,helpers=()): return {**{f'{k}:R':1 for k in prime},**{f'{k}:R':.5 for k in helpers}}
def onhip(s,m): o,R=s.fr['pelvis']; s.arm(m,o+R@A(m*W(.190,.182),.030,.115),A(m,-.35,.0),R@A(-m,-.1,0),flat=R@A(-m*.25,.75,-.62))   # a hand resting on the hip

@add('underpull','underhand-pulldown','Lat machine a presa supina',M(['latissimus'],['teres-major','trapezius','deltoid-post',ARMF]),(52,8,(0,.17,1.1),2.8),(140,8,(0,.17,1.1),2.8),down=1.2,low=.35,up=1.9,high=.35)
def underpull(t):
    """Palms towards the face, hands shoulder-width apart: the elbows come down in front of the body and end beside the ribs."""
    s=S(); s.torso(A(0,0,.555),upright(mix(-3,-14,t)))
    for m in(-1,1): s.leg(m,A(m*.14,.44,.09),A(m*.15,1,0),Z)
    o,R=s.fr['torso']; sh=s.sho(1)*A(0,1,1); g=.215; q=np.radians(76); r=np.sqrt(W(.612,.618)**2-(g-.193)**2); s0=A(0,0,.555)+upright(-3)@A(0,0,.462)+A(0,np.cos(q),np.sin(q))*r; ch=o+R@A(0,W(.166,.153),.400); bar=mix(s0,ch,t)+A(0,.055,0)*np.sin(np.pi*t)
    for m in(-1,1): s.arm(m,bar+X*m*g,slerp(A(m*.30,.6,-1),A(m*.30,-1,-.55),t),slerp(unit(A(0,-1,.25)),unit(A(0,-.75,.65)),t),bar=X)
    s.cyl(90,bar-X*.33,bar+X*.33,.0145); s.cyl(91,bar-X*.022,bar+X*.022,.022,.004); hh=2.42; e=A(0,.215,hh-.09); u=unit(e-bar); s.tube(92,bar+u*.015,bar+u*.07,.008,X); s.line(93,bar+u*.065,e)
    tower(s,A(0,.90,0),-Y,.03+np.linalg.norm(e-bar)-np.linalg.norm(e-s0),h=hh); s.tube(70,A(0,.90,hh-.03),A(0,.17,hh-.03),.030,Z); s.disc(71,e+Y*.05,X,.012,.05,(.4,)); s.tube(72,A(0,.265,hh-.03),A(0,.265,hh-.09),.012,X); zr=W(.674,.665)
    for i,y in enumerate((.245,.345)): s.cyl(94+i,A(-.24,y,zr),A(.24,y,zr),.045,.012)
    s.tube(96,A(0,.61,.80),A(0,.295,.80),.022,Z); s.tube(97,A(0,.295,.80),A(0,.295,zr),.02); s.tube(98,A(0,.61,.82),A(0,.61,.03),.026,X); s.tube(99,A(0,.59,.03),A(0,.90,.03),.026,Z)
    s.box(40,A(0,-.03,.438),np.eye(3),A(.17,.19,.034),.012); s.tube(41,A(0,-.03,.04),A(0,-.03,.40),.034); s.tube(42,A(0,-.14,.035),A(0,.61,.035),.03,Z); s.tube(43,A(-.28,-.14,.03),A(.28,-.14,.03),.03); s.head(mix(.14,.06,t)); s.folds(); return s,None

@add('onerow','single-arm-cable-row','Pulley basso a un braccio',right('latissimus','trapezius',helpers=('teres-major','deltoid-post','infraspinatus','biceps','brachialis')),(56,10,(0,.47,.80),2.3),(128,12,(0,.47,.80),2.3),down=1.2,low=.35,up=1.9,high=.35)
def onerow(t):
    """Seated, one handle: the elbow travels back close to the side, hips and shoulders keep facing the machine."""
    s=S(); s.torso(A(0,0,.118),upright(mix(6,-4,t)))
    for m in(-1,1): s.leg(m,A(m*.17,.775,.20),A(0,.30,1),Z,up=A(0,-1,.30))
    z0=.440; f=lambda q:mix(A(.130,.645,z0),A(.215,.180,.392),q); h=f(t); p=cable(s,A(0,1.30,0),-Y,.40,h,f(0),h=1.45); e=ik(s.sho(1),h,UPPER,FORE,A(.12,-1,-.30)); fa=unit(h-e); ax=unit(Z-fa*fa[2]); s.arm(1,h,A(.12,-1,-.30),-X,bar=ax,el=e); stirrup(s,h,ax,p,90,.058,.15)
    a,k=s.fr['leg0'][:2]; d=unit(k-a); n=unit(np.cross(X,d)); n=n if n[2]>0 else -n; s.arm(-1,a+d*.250+n*W(.115,.104)-X*.01,A(-1,-.6,.05),-n,flat=unit(d+X*.15))
    for i,m in enumerate((-1,1)): s.box(94+i,A(m*.17,.885,.2125),frame(A(0,.30,1),A(0,1,-.3)),A(.075,.010,.17),.006); s.tube(96+i,A(m*.17,.92,.03),A(m*.17,.92,.20),.018)
    s.tube(98,A(-.2,.92,.03),A(.2,.92,.03),.025); s.tube(99,A(0,.92,.03),A(0,1.20,.03),.025,Z); s.box(40,A(0,-.01,.0275),np.eye(3),A(.19,.19,.0275),.014); s.head(.03); s.folds(crunch=.4); return s,None

@add('cablerear','cable-rear-delt-fly','Croci inverse ai cavi',M(['deltoid-post'],['trapezius','infraspinatus','teres-major']),(30,8,(0,.2,1.05),3.1),(150,8,(0,.2,1.05),3.1),down=1.2,low=.35,up=2.0,high=.35)
def cablerear(t):
    """Each hand holds the cable of the other side: from in front of the face the arms open wide, elbows always bent the same little."""
    s=S(); stand(s,.14,12,.0,2); r=W(.592,.592)
    def hand(m,q): sh=s.sho(m); d0=unit(A(-m*.34,.94,.02+.10*m)); mid=unit(A(m*.58,.86,.02)); d1=unit(A(m*.99,.05,-.02)); return sh,slerp(slerp(d0,mid,q),slerp(mid,d1,q),q)
    for i,m in enumerate((-1,1)):
        sh,d=hand(m,t); h=sh+d*r; s0,e0=hand(m,0); p=cable(s,A(-m*1.42,.80,0),X*m,1.60+.05*m,h,s0+e0*r,g=60 if m<0 else 124); n=unit(p-h); n=unit(n-d*(n@d)); ax=unit(np.cross(d,n)); ax=ax if ax[2]>0 else -ax; s.arm(m,h,slerp(A(m*.6,-.3,-.8),A(m*.2,-1,-.35),t),n,bar=ax); stirrup(s,h,ax,p,90+5*i,.055,.13)
    s.head(.0); s.folds(); return s,None

@add('highcurl','high-cable-curl','Curl ai cavi alti',M(['biceps'],['brachialis','brachioradialis']),(-24,6,(0,.1,1.1),3.1),(24,8,(0,.1,1.1),3.1),down=1.2,low=.35,up=1.9,high=.4)
def highcurl(t):
    """Upper arms level and still, out to the sides; only the forearms bend and bring the hands beside the ears."""
    s=S(); stand(s,.14,12,.0,1)
    for i,m in enumerate((-1,1)):
        sh=s.sho(m); w=unit(A(m,.12,.02)); e=sh+w*UPPER; fd=lambda q:w*np.cos(q)+Z*np.sin(q); a=np.radians(mix(17,128,t)); d=fd(a); n=-w*np.sin(a)+Z*np.cos(a); h=e+d*FORE; h0=e+fd(np.radians(17))*FORE; ax=unit(np.cross(d,n)); s.arm(m,h,palm=n,bar=ax,el=e)
        p=cable(s,A(m*1.50,h0[1],0),-X*m,1.52,h,h0,g=60 if m<0 else 124); stirrup(s,h,ax,p,90+5*i,.068,.13)
    s.head(.0); s.folds(); return s,None

def _down(s,t,arms,n_,g,bend=6,a0=106,a1=8):
    """Elbows at the sides, forearms from bent to almost straight; n_: +1 palms up, -1 palms down. Returns the hands and where they start."""
    out=[]
    for q in(t,0):
        a=np.radians(mix(a0,a1,q)); d=A(0,np.sin(a),-np.cos(a)); n=n_*A(0,np.cos(a),np.sin(a))
        for m in arms: e=s.sho(m)+unit(A(m*g,.09,-1))*UPPER; out.append((m,e,e+d*FORE,n))
    k=len(arms)
    for m,e,h,n in out[:k]: s.arm(m,h,palm=n,bar=X,el=e)
    return [o[2] for o in out[:k]],[o[2] for o in out[k:]]
@add('onepush','single-arm-reverse-pushdown','Pushdown a un braccio a presa supina',{'triceps:R':1},(48,8,(0,.25,1.05),2.4),(118,8,(0,.25,1.05),2.4),down=1.2,low=.35,up=1.9,high=.35)
def onepush(t):
    """One handle, palm up: the elbow stays at the side, only the forearm goes down."""
    s=S(); stand(s,.13,12,.0,8); H,H0=_down(s,t,(1,),1,.10); x=H[0][0]; p=cable(s,A(x,.98,0),-Y,1.92,H[0],H0[0]); stirrup(s,H[0],X,p,90,.055,.14); onhip(s,-1); s.head(.0); s.folds(); return s,None
@add('revpush','reverse-grip-pushdown','Pushdown a presa supina',M(['triceps']),(48,8,(0,.25,1.05),2.4),(118,8,(0,.25,1.05),2.4),down=1.2,low=.35,up=1.9,high=.35)
def revpush(t):
    """Straight bar held with the palms up: elbows at the sides, only the forearms go down."""
    s=S(); stand(s,.13,12,-.01,W(11,8)); H,H0=_down(s,t,(-1,1),1,.08,a1=10); c=(H[0]+H[1])/2; c0=(H0[0]+H0[1])/2; p=cable(s,A(0,.98,0),-Y,1.92,c,c0); u=unit(p-c); s.cyl(90,c-X*.31,c+X*.31,.0145); s.cyl(91,c-X*.022,c+X*.022,.022,.004); s.tube(92,c+u*.015,c+u*.07,.008,X); s.line(93,c+u*.065,p)
    for i,m in enumerate((-1,1)): s.cyl(94+i,c+X*m*.305,c+X*m*.320,.021,.003)
    s.head(.0); s.folds(); return s,None

@add('cableintrot','cable-internal-rotation','Rotazione interna al cavo',right(helpers=('pectoralis','latissimus','teres-major')),(-14,10,(.25,.1,1.05),2.6),(150,10,(.25,.1,1.05),2.6),down=1.2,low=.4,up=1.9,high=.35)
def cableintrot(t):
    """The elbow stays at the side, bent to a right angle; the forearm turns from outside to in front of the belly, level with the floor."""
    s=S(); stand(s,.13,12,.0,1); e=s.sho(1)+unit(A(.19,.06,-1))*UPPER; dw=lambda q:np.radians(mix(48,-52,q)); w=dw(t); d=A(np.sin(w),np.cos(w),0); h=e+d*FORE; h0=e+A(np.sin(dw(0)),np.cos(dw(0)),0)*FORE; n=A(-np.cos(w),np.sin(w),0); s.arm(1,h,palm=n,bar=Z,el=e)
    p=cable(s,A(1.52,.34,0),-X,h[2],h,h0); stirrup(s,h,Z,p,90,.068,.13); onhip(s,-1); s.head(.0); s.folds(); return s,None

@add('cablehipadd','cable-hip-adduction','Adduzioni dell\'anca al cavo',{'adductors:R':1,'gluteus-medius:L':.5},(-16,7,(.3,.1,.95),2.6),(-158,8,(.3,.1,.95),2.6),down=1.3,low=.4,up=1.9,high=.35)
def cablehipadd(t):
    """Side-on to the pulley: the leg next to it is pulled out by the cable, then crosses in front of the standing leg; hips and trunk stay still."""
    s=S(); zf=.04; hip=A(-.015,-.02,.936+zf); s.torso(hip,upright(3)); s.deck=zf; s.leg(-1,A(-.075,-.055,zf+.09),unit(A(-.10,1,0)),Y); s.box(99,A(-.105,-.005,zf/2),np.eye(3),A(.085,.17,zf/2),.006); o=s.fr['pelvis'][0]+s.fr['pelvis'][1]@A(.088,0,0)
    def ank(q): a=np.radians(mix(27,-17,q)); y=mix(.06,.48,q); dr=unit(A(np.sin(a),y,-np.cos(a))); kn=o+dr*THIGH; sd=unit(dr+A(0,-.17,0)); return kn,kn+sd*SHIN,sd
    kn,an,f=ank(t); fr=unit(Y-f*f[1]); s.deck=-1.; s.leg(1,an,unit(fr-f*.12),Y,up=-f,kn=kn); s.deck=0.; c=an-f*.045; a0=ank(0); c0=a0[1]-a0[2]*.045
    p=cable(s,A(1.36,.10,0),-X,.16,c,c0,h=1.95); u=unit(p-c); s.cyl(94,c-f*.030,c+f*.030,.052,.008); e=c+u*.062; s.cyl(95,e-Y*.014,e+Y*.014,.012,.003); s.line(93,e,p); zh=1.17; x=.600
    s.cyl(96,A(x,-.05,zh),A(x,.27,zh),.0155,.004); s.arm(1,A(x,.10,zh),A(.3,-.8,-1),unit(X*.5-Z),bar=Y); [s.tube(97+i,A(x,y,zh),A(1.16,y*.3+.07,zh),.014,Z) for i,y in enumerate((-.03,.25))]
    onhip(s,-1); s.head(.0); s.folds(); return s,None
