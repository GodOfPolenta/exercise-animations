# SPDX-License-Identifier: AGPL-3.0-or-later
"""Line-art lifter: joints -> body volumes -> ink. Units: metres. Local axes: x right, y front, z up."""
import numpy as np, subprocess, tempfile, os
from scipy import ndimage as nd
A=lambda *a:np.array(a,float)
def unit(v): return v/np.linalg.norm(v)
def rotx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def frame(z,yhint):
    z=unit(z); y=unit(yhint-z*np.dot(yhint,z)); return np.stack([np.cross(y,z),y,z],1)
def ik(a,c,l1,l2,pole):
    d=c-a; L=min(np.linalg.norm(d),(l1+l2)*.9995); u=unit(d); x=(l1*l1-l2*l2+L*L)/(2*L)
    return a+u*x+unit(pole-u*np.dot(pole,u))*np.sqrt(max(l1*l1-x*x,0))
SHIRT,SHORTS,HEAD,HAIR,BEARD,BAR=1,2,23,24,25,26
UPPER,FORE,THIGH,SHIN=.29,.335,.43,.43
SHO=A(.193,0,.462)

class Scene:
    lift=0.   # shoulders raised towards the ears, metres
    cables=[]; side=0; anat=False; widths=(3.7,2.6,1.9)
    def __init__(s): s.p=[]; s.strokes=[]; s.fr={}; s.discs=[]; s.warn=[]
    def add(s,g,t,k,vals,cut=None):
        r=np.zeros(25); r[:3]=g,t,k; r[3:3+len(vals)]=vals
        if cut is not None: r[20]=1; r[21:24]=cut[0]; r[24]=np.dot(cut[0],cut[1])
        s.p.append(r)
    def cone(s,g,a,b,r1,r2,k=0,cut=None): s.add(g,0,k,[*a,*b,r1,r2],cut)
    def ell(s,g,c,R,r,k=0,cut=None): s.add(g,1,k,[*c,*R[:,0],*R[:,1],*R[:,2],*r],cut)
    def box(s,g,c,R,h,e=.008,k=0): s.add(g,2,k,[*c,*R[:,0],*R[:,1],*R[:,2],*h,e])
    def cyl(s,g,a,b,r,e=.002,k=0): s.add(g,3,k,[*a,*b,r,e])
    def slab(s,g,a,b,r1,r2,h): s.add(g,4,0,[*a,*b,r1,r2,h])
    def stroke(s,g,pts,dirs,w=2.2,white=False,close=False):
        s.strokes.append((g,np.array(pts),np.broadcast_to(dirs,(len(pts),3)),w,white))

    def limbstroke(s,g,a,b,front,pts,w=2.,rad=.2):
        """pts: (fraction along bone, angle in degrees from front); smoothed, projected on the surface."""
        R=frame(b-a,front); q=smooth(np.array(pts,float)); P=[];D=[]
        for u,an in q:
            an=np.radians(an); d=R[:,1]*np.cos(an)+R[:,0]*np.sin(an); P.append(a+(b-a)*u+d*rad); D.append(-d)
        s.stroke(g,P,np.array(D),w)

    def torso(s,hip,R,Rc=None):
        """R: pelvis frame, Rc: chest frame (defaults to a straight spine)."""
        Rc=R if Rc is None else Rc; piv=hip+R@A(0,0,.16); ch=piv-Rc@A(0,0,.16); bent=Rc is not R
        T=lambda *p:hip+R@A(*p); C=lambda *p:ch+Rc@A(*p); s.fr['pelvis']=(hip,R); s.fr['torso']=(ch,Rc)
        hem=(-R[:,2],T(0,0,-.02))
        s.ell(SHIRT,C(0,-.005,.33),Rc,(.168,.112,.20))
        if bent:
            M=frame(R[:,2]+Rc[:,2],R[:,1]+Rc[:,1]); s.ell(SHIRT,piv-M[:,1]*.004,M,(.151,.107,.17),.08,hem); s.ell(SHIRT,T(0,0,.05),R,(.150,.106,.16),.08,hem)
        else: s.ell(SHIRT,T(0,0,.10),R,(.150,.106,.24),.08,hem)
        for m in(-1,1):
            s.ell(SHIRT,C(.075*m,.045,.375),Rc,(.092,.072,.075),.05)
            s.cone(SHIRT,C(.13*m,-.012,.455),C(.045*m,-.03,.535),.055,.048,.06)
            s.ell(SHIRT,C(.115*m,-.05,.30),Rc,(.075,.07,.15),.05)
        s.ell(SHORTS,T(0,-.012,.0),R,(.160,.118,.13)); s.ell(SHORTS,T(0,.0,-.07),R,(.075,.085,.085),.06)
    def sho(s,m): o,R=s.fr['torso']; return o+R@(SHO*A(m,1,1)+A(0,0,s.lift))
    def arm(s,m,hand,pole=None,palm=None,bar=A(1,0,0),el=None,flat=None):
        """hand: centre of the grip. bar: axis of what is gripped. palm: where the palm looks.
        The thumb side follows from anatomy (right hand: fingers x palm), never set by hand.
        flat=finger direction draws an open hand; `hand` is then the middle of the palm."""
        o,R=s.fr['torso']; i=0 if m<0 else 1; g=11+i
        sh=s.sho(m); d=np.linalg.norm(hand-sh)
        if el is None:
            if d>UPPER+FORE+.004: s.warn.append(f'arm{m} short by {d-UPPER-FORE:.3f}')
            el=ik(sh,hand,UPPER,FORE,pole)
        elif abs(np.linalg.norm(hand-el)-FORE)>.02 or abs(np.linalg.norm(el-sh)-UPPER)>.02: s.warn.append(f'arm{m} lengths {np.linalg.norm(el-sh):.3f} {np.linalg.norm(hand-el):.3f}')
        f=unit(hand-el); u=unit(el-sh)
        if flat is None:
            bar=unit(bar); fu=unit(f-bar*np.dot(f,bar)); n=np.cross(bar,fu); n=n*(1 if np.dot(n,palm)>0 else -1); pk=-np.cross(fu,n)*m
            wr=hand-(f*.6+fu*.4)*.078-n*.012
        else: fu=unit(flat); n=unit(palm-fu*np.dot(palm,fu)); pk=-np.cross(fu,n)*m; wr=hand-fu*.055-n*.004
        f=unit(wr-el); s.fr[f'arm{i}']=(sh,el,wr,n); s.arm_body(m,i,g,sh,el,wr,u,f,n,pk,pole)
        s.hand(m,i,g,hand,wr,n,fu,pk,flat); return el
    def arm_body(s,m,i,g,sh,el,wr,u,f,n,pk,pole):
        R=s.fr['torso'][1]; end=sh+u*.165; fr=frame(f,n)
        s.ell(SHIRT,sh+u*.012,frame(u,R[:,1] if abs(np.dot(u,R[:,1]))<.95 else R[:,2]),(.066,.068,.085),.05)
        s.cone(SHIRT,sh,sh+u*.20,.062,.069,.04,(u,end))
        s.cone(g,sh+u*.05,el,.050,.039)
        s.ell(g,sh+u*.165,frame(u,n if abs(np.dot(u,n))<.95 else R[:,0]),(.049,.050,.10),.03)
        s.cone(g,el,wr,.040,.027,.03)
        s.ell(g,el+f*.085,fr,(.047,.043,.095),.03)
        s.limbstroke(g,el,wr,n,[(.10,12),(.3,2),(.52,8)],2.4); s.limbstroke(g,el,wr,n,[(.28,48),(.5,38),(.72,32)],2.4); s.limbstroke(g,el,wr,n,[(.25,-50),(.45,-42),(.62,-36)],2.4)
        s.limbstroke(SHIRT,sh,el,R[:,1],[(.30,-28),(.36,0),(.33,26)],2.4,.085); s.limbstroke(SHIRT,sh,el,R[:,1],[(.50,-55),(.40,-30)],2.4,.085)
    def hand(s,m,i,g,hand,wr,n,fu,pk,flat):
        if flat is None:
            kn=hand-n*.034+fu*.012
            s.cone(g,wr,hand-n*.026-fu*.03,.027,.027,.02)
            for j in range(4):
                o_=pk*(j-1.5)*.0215
                s.cone(g,wr+o_*.6,kn+o_,.016,.0135,.018)
                rr=[.0125,.0135,.013,.0115][j]; ang=np.radians([165,115,65,15,-32]); P=[hand+o_+(n*np.cos(a)+fu*np.sin(a))*(.030-.0012*abs(j-1)) for a in ang]
                for a,b in zip(P,P[1:]): s.cone(13+4*i+j,a,b,rr,rr,.004)
            t0=wr-pk*.018+n*.012; t1=hand-pk*.044-fu*.028+n*.016; t2=hand-pk*.030+n*.040-fu*.012; t3=hand-pk*.004+n*.043-fu*.018
            t2=t2+n*.004; t3=hand+pk*.004+n*.046-fu*.012; s.cone(g,t0,t1,.0195,.0175,.02); s.cone(21+i,t1,t2,.0172,.0158,.006); s.cone(21+i,t2,t3,.0158,.0130,.006)
        else:
            for j in range(4):
                o_=pk*(j-1.5)*.021; L=[.068,.078,.073,.056][j]; b0=hand+o_+fu*.036
                s.cone(g,wr+o_*.7,b0,.017,.0135,.018); s.cone(13+4*i+j,b0-fu*.004,b0+fu*L*.55,.0115,.0105); s.cone(13+4*i+j,b0+fu*L*.55,b0+fu*L+n*.006,.0105,.009,.004)
            t0=wr-pk*.016; t1=hand-pk*.050+n*.010; s.cone(g,t0,t1,.018,.014,.02); s.cone(21+i,t1,t1+fu*.045-pk*.012+n*.004,.0135,.010)
    def leg(s,m,ankle,toe,pole=None,up=A(0,0,1),kn=None):
        """toe: where the foot points, up: from sole to ankle. The ankle joint is 9 cm above the sole."""
        hip,R=s.fr['pelvis']; i=0 if m<0 else 1; g=3+i
        h=hip+R@A(.088*m,0,0); d=np.linalg.norm(ankle-h)
        if kn is None:
            if d>THIGH+SHIN+.004: s.warn.append(f'leg{m} short by {d-THIGH-SHIN:.3f}')
            kn=ik(h,ankle,THIGH,SHIN,pole)
        elif abs(np.linalg.norm(h-kn)-THIGH)>.02 or abs(np.linalg.norm(ankle-kn)-SHIN)>.02: s.warn.append(f'leg{m} lengths {np.linalg.norm(h-kn):.3f} {np.linalg.norm(ankle-kn):.3f}')
        u=unit(kn-h); f=unit(ankle-kn); toe=unit(toe); up=unit(up-toe*np.dot(up,toe))
        # front of the leg: bisects the outer side of the knee; falls back on the foot direction
        bend=u-f; fr0=bend if np.linalg.norm(bend)>.12 else toe
        if pole is not None and np.linalg.norm(bend)<=.12: fr0=unit(pole)
        fw=unit(fr0-u*np.dot(fr0,u)); F=frame(u,fw); sf=unit(fr0-f*np.dot(fr0,f)); S=frame(f,sf)
        s.fr[f'leg{i}']=(h,kn,ankle,fw,sf); s.leg_body(m,i,g,h,kn,ankle,u,f,fw,sf,F,S); s.shoe(m,i,ankle,toe,up); return kn
    def leg_body(s,m,i,g,h,kn,ankle,u,f,fw,sf,F,S):
        end=h+u*.315
        s.cone(SHORTS,h+u*.02,h+u*.36,.098,.092,.07,(u,end))
        s.ell(SHORTS,h-F[:,1]*.03+u*.03,F,(.098,.105,.12),.06)
        s.cone(g,h+u*.1,kn-u*.03,.078,.055); s.ell(g,h+u*.30+fw*.018,F,(.066,.062,.13),.04)
        s.ell(g,kn+(fw+sf)*.006,frame(u+f if np.linalg.norm(u+f)>.3 else u,fw+sf),(.051,.053,.060),.03)
        s.cone(g,kn,ankle,.050,.034,.03); s.ell(g,kn+f*.135-sf*.026,S,(.052,.050,.115),.035)
        s.cone(5+i,ankle-f*.095,ankle+f*.02,.0425,.041)
        s.limbstroke(g,kn,ankle,sf,[(-.02,-38),(.075,-26),(.10,0),(.075,26),(-.02,38)],2.6)
        s.limbstroke(g,kn,ankle,sf,[(.22,m*52),(.38,m*44),(.56,m*34)],2.4); s.limbstroke(g,kn,ankle,sf,[(.20,-m*58),(.36,-m*52),(.48,-m*44)],2.4)
    def shoe(s,m,i,ankle,toe,up):
        side=np.cross(toe,up); gz=ankle-up*.09; K=np.stack([side,toe,up],1); Q=lambda x,y,z:gz+K@A(x*m,y,z)
        a=Q(0,-.045,0); d=Q(.004,.165,0)-a; L=np.linalg.norm(d); K2=np.stack([np.cross(d/L,up),d/L,up],1)
        s.add(9+i,5,0,[*a,*K2[:,0],*K2[:,1],*K2[:,2],L,.041,.051,.030])
        c=(-up,Q(0,0,.02)); u7=7+i
        s.cone(u7,Q(0,-.040,.055),Q(0,.05,.055),.040,.043,0,c); s.ell(u7,Q(.004,.135,.030),K,(.049,.079,.043),.05,c)
        s.cone(u7,Q(0,-.018,.085),Q(0,.01,.082),.045,.046,.03); s.cone(u7,Q(0,.03,.075),Q(0,.11,.050),.036,.034,.04)
        for y in(.060,.082,.104): s.stroke(u7,smooth([Q(-.026,y-.004,.2),Q(0,y+.004,.2),Q(.026,y-.004,.2)]),-up,2.4)
        s.stroke(u7,smooth([Q(-.044,.115,.2),Q(-.02,.137,.2),Q(.02,.137,.2),Q(.044,.115,.2)]),-up,1.8)
    def head(s,pitch=0.,neck=A(0,-.022,.50),back=0.):
        """pitch: head rotation relative to the torso; positive looks up."""
        hip,R=s.fr['torso']; H=R@rotx(pitch); nb=hip+R@neck; c=nb+R@A(0,.026-back,.088)+H@A(0,.0,.095); Q=lambda *p:c+H@A(*p); s.fr['head']=(c,H)
        s.cone(HEAD,nb-R[:,2]*.02+R[:,1]*.012,Q(0,-.026,-.055),.055,.053)
        s.ell(HEAD,Q(0,-.008,.025),H,(.074,.092,.092),.015); s.ell(HEAD,Q(0,.022,-.040),H,(.0555,.0655,.066),.03)
        s.cone(HEAD,Q(0,.084,.018),Q(0,.103,-.020),.008,.0125,.014)
        for m in(-1,1): s.ell(HEAD,Q(.0775*m,-.010,-.004),H@rotx(.15),(.012,.019,.031),.004)
        # hair and beard: thin shells, the hairline is painted on in ink()
        s.ell(HAIR,Q(0,-.012,.032),H,(.0785,.0965,.0935)); s.ell(HAIR,Q(0,.012,.092),H,(.060,.070,.040),.03)
        s.ell(BEARD,Q(0,.022,-.048),H,(.0635,.077,.070))
        yb=-H[:,1]
        for m in(-1,1):
            s.stroke(HEAD,smooth([Q(.012*m,.2,.040),Q(.030*m,.2,.0465),Q(.049*m,.2,.040)]),yb,4.2)
            s.stroke(HEAD,smooth([Q(.017*m,.2,.021),Q(.031*m,.2,.027),Q(.045*m,.2,.020)]),yb,2.6)
            s.stroke(HEAD,smooth([Q(.029*m,.2,.021),Q(.0315*m,.2,.017)]),yb,5.2)
            s.stroke(HEAD,smooth([Q(.2*m,-.004,.014),Q(.2*m,-.018,.006),Q(.2*m,-.012,-.012)]),-m*H[:,0],2.2)
        s.stroke(HEAD,smooth([Q(-.013,.2,-.020),Q(-.006,.2,-.028),Q(.006,.2,-.028),Q(.013,.2,-.020)]),yb,2.)
    def folds(s,hem=1.,crunch=0.):
        def f(p,w=2.5):
            hip,R=s.fr['torso' if p[0][1]>.16 else 'pelvis']; s.stroke(SHIRT,smooth([hip+R@A(x,.3,z) for x,z in p]),-R[:,1],w)
        f([(-.120,.335),(-.095,.318),(-.060,.312),(-.025,.322)],2.6); f([(.120,.335),(.095,.318),(.060,.312),(.025,.322)],2.6)
        f([(.125,.135),(.100,.095),(.060,.075)]); f([(-.125,.135),(-.100,.095),(-.060,.075)]); f([(-.02,.06),(.03,.045),(.08,.052)]); f([(.095,.22),(.080,.19),(.072,.16)]); f([(-.095,.22),(-.080,.19),(-.072,.16)])
        for m in(-1,1): f([(m*.150,.385),(m*.132,.372),(m*.118,.350)])
        def b(p,w=2.5):
            o,R=s.fr['torso' if p[0][1]>.16 else 'pelvis']; s.stroke(SHIRT,smooth([o+R@A(x,-.3,z) for x,z in p]),R[:,1],w)
        for m in(-1,1): b([(m*.055,.40),(m*.075,.35),(m*.105,.315)]); b([(m*.12,.14),(m*.09,.10),(m*.05,.085)]); b([(m*.145,.26),(m*.125,.22),(m*.115,.18)])
        b([(0,.36),(.004,.29),(0,.21)]); b([(-.03,.05),(.02,.035),(.06,.045)])
        if crunch>.05: f([(-.09,.02+.11*crunch),(0,.10*crunch),(.09,.02+.11*crunch)])
        for i,m in((0,-1),(1,1)):
            h,k,_,fw,_=s.fr[f'leg{i}']
            s.limbstroke(SHORTS,h,k,fw,[(.18,-m*48),(.24,-m*20),(.25,m*8)],2.5,.15); s.limbstroke(SHORTS,h,k,fw,[(.30,-m*58),(.36,-m*32)],2.5,.15)
            s.limbstroke(SHORTS,h,k,fw,[(.42,m*30),(.56,m*24),(.68,m*26)],2.5,.15); s.limbstroke(SHORTS,h,k,fw,[(.52,-m*30),(.64,-m*24)],2.5,.15)
    def disc(s,g,c,ax,half,r,rings=(.73,.28)):
        ax=unit(ax); s.cyl(g,c-ax*half,c+ax*half,r,min(.016,half*.45)); s.discs.append((g,c,ax,half,[r*q for q in rings]))
    def barbell(s,c,ax=A(1,0,0),r=.225,half=.0335,inner=.66,sleeve=.315):
        ax=unit(ax); s.cyl(BAR,c-ax*inner,c+ax*inner,.0145)
        for i,m in((0,-1),(1,1)):
            P=lambda x:c+ax*m*x; q=inner+.015
            s.cyl(27+i,P(inner-.005),P(q),.040,.006); s.disc(29+i,P(q+half),ax,half,r); s.cyl(31+i,P(q+2*half),P(inner+sleeve+.015),.026,.004)
    def dumbbell(s,g,c,ax,r=.088):
        """g: base id, uses g..g+4"""
        ax=unit(ax); s.cyl(g,c-ax*.17,c+ax*.17,.0145,.003)
        for i,m in((0,-1),(1,1)): s.disc(g+1+2*i,c+ax*m*.093,ax,.016,r,(.35,)); s.disc(g+2+2*i,c+ax*m*.122,ax,.012,r*.8,(.38,))
    def tube(s,g,a,b,w=.03,hint=A(0,1,0),w2=None):
        z=unit(b-a); hint=hint if abs(np.dot(z,hint))<.95 else A(1,0,0); s.box(g,(a+b)/2,frame(z,hint),A(w,w2 or w,np.linalg.norm(b-a)/2),.004)
    def rod(s,g,a,b,r=.0125): s.cyl(g,a,b,r,.002)
    def line(s,g,a,b,r=.0045): s.cone(g,a,b,r,r); s.cables=s.cables+[g]
    def pad(s,g,c,R,h): s.box(g,c,R,h,.014)
    def bench(s,top,y0,y1):
        g=40; I=np.eye(3); m=(y0+y1)/2
        s.box(g,A(0,m,top-.035),I,A(.145,(y1-y0)/2,.035),.012)
        s.box(g+1,A(0,m,top-.085),I,A(.03,(y1-y0)/2-.1,.018),.004); s.box(g+2,A(0,m,.075),I,A(.03,(y1-y0)/2-.06,.028),.004)
        for j,y in enumerate((y0+.09,y1-.09)): s.box(g+3+j,A(0,y,.035),I,A(.25,.032,.032),.005)
        for j,(a,b) in enumerate(((y0+.22,y0+.30),(y1-.30,y1-.22))):
            z=A(0,b-a,top-.18); R=frame(z,A(0,1,0)); s.box(g+5+j,A(0,(a+b)/2,(top)/2),R,A(.027,.03,(top-.15)/2),.004)

def smooth(p,n=9):
    p=np.array(p,float)
    if len(p)==2: return np.linspace(p[0],p[1],n)
    q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); o=[]
    for i in range(1,len(q)-2):
        for t in np.linspace(0,1,n,endpoint=False):
            a,b,c,d=q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[p[-1]])

def close_specks(I,D,S):
    """Tiny openings between two muscles would fill with ink: give them to the nearest neighbour."""
    bad=np.zeros(I.shape,bool)
    for g in np.unique(I):
        if not(g<=1 or g>=200): continue
        lab,n=nd.label(I==g)
        if n: cnt=np.bincount(lab.ravel()); lim=(330 if g==1 else 90)*S*S; small=cnt<lim; small[0]=False; bad|=small[lab]
    if bad.any(): j=nd.distance_transform_edt(bad,return_distances=False,return_indices=True); I=I[tuple(j)]; D=D[tuple(j)]
    for lo,hi,palm in((13,16,11),(17,20,12)):   # the same for a sliver of a far finger
        bad[:]=False
        for g in range(lo,hi+1):
            lab,n=nd.label(I==g)
            if n: d=nd.maximum(nd.distance_transform_edt(lab>0),lab,np.arange(n+1)); small=d<2.4*S; small[0]=False; bad|=small[lab]
        ok=((I>=lo)&(I<=hi)|(I==palm))&~bad
        if bad.any() and ok.any(): j=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); I=np.where(bad,I[tuple(j)],I)
    toe=(I>=150)&(I<160); bad[:]=False   # a sliver of a far toe would be only outline: it joins the toe or foot beside it
    for g in np.unique(I[toe]):
        lab,n=nd.label(I==g)
        if n: d=nd.maximum(nd.distance_transform_edt(lab>0),lab,np.arange(n+1)); small=d<3.1*S; small[0]=False; bad|=small[lab]
    if bad.any():
        ok=((I>=150)&(I<160)|(I==7)|(I==8))&~bad
        if ok.any(): j=nd.distance_transform_edt(~ok,return_distances=False,return_indices=True); I=np.where(bad,I[tuple(j)],I)
    return I,D
def ink(s,cam,W=768):
    return trace(s,cam,W)[0]
def trace(s,cam,W=768):
    """Returns a boolean ink mask of W x W pixels. cam: (position, target, focal length)."""
    o,tg,foc=cam; F=unit(tg-o); Rt=unit(np.cross(F,A(0,0,1))); U=np.cross(Rt,F); S=W/1024
    st=[(g,*p,*d) for g,P,D,_,_ in s.strokes for p,d in zip(P,D)]
    a,b=tempfile.mktemp(),tempfile.mktemp()
    with open(a,'wb') as f:
        np.array([len(s.p),W,len(st)],np.int32).tofile(f); np.array([*o,*Rt,*U,*F,foc],np.float32).tofile(f)
        np.array(s.p,np.float32).tofile(f); np.array(st,np.float32).tofile(f)
    subprocess.run([os.path.dirname(os.path.abspath(__file__))+('/march.exe' if os.name=='nt' else '/march'),a,b],check=True)
    raw=np.fromfile(b,np.float32); I=raw[:W*W].view(np.int32).reshape(W,W); D=raw[W*W:2*W*W].reshape(W,W); H=raw[2*W*W:].reshape(-1,3); os.remove(a);os.remove(b)
    if s.anat: I,D=close_specks(I.copy(),D.copy(),S)
    g=(np.arange(W)+.5)/W*2-1; X,Y=np.meshgrid(g,-g); d=F*foc+X[...,None]*Rt+Y[...,None]*U; d/=np.linalg.norm(d,axis=-1,keepdims=True); P=o+d*D[...,None]
    sub=np.zeros((W,W),int)
    for i,c,ax,half,rings in s.discs:
        m=I==i; q=P[m]-c; h=q@ax; r=np.linalg.norm(q-h[:,None]*ax,axis=1); face=abs(h)>half-.003; sub[m]=np.where(~face,0,1+sum((r<z).astype(int) for z in rings))
    hip,R=s.fr['torso']; m=(I==SHIRT)&(not s.anat); q=(P[m]-hip)@R; e=np.sqrt((q[:,0]/.086)**2+((q[:,1]-.004)/.088)**2+((q[:,2]-.553)/.066)**2); sub[m]=(e<1)*1+(e<.82)*1
    c,Hh=s.fr['head']; m=I==BEARD; q=(P[m]-c)@Hh
    # beard outline: sideburns up to the ears, moustache, bare cheeks and lips
    x=abs(q[:,0]); y=q[:,1]; z=q[:,2]; jag=.0012*np.sin(q[:,1]*900+q[:,0]*700)
    cheek=np.where(y>.012,-.052+.0*y+.45*np.clip(x-.030,0,1),-.052+.45*np.clip(x-.030,0,1)+(.012-y)*2.6)+jag
    mou=(z<-.0275-.55*np.clip(x-.006,0,1))&(z>-.047-.28*x)&(x<.034)&(y>.03)
    mouth=((x/.025)**2+((z+.0565)/.0105)**2<1)&(y>.05)
    sub[m]=np.where(((z<cheek)&(z>-.080-.40*np.clip(y,0,1))&(y>-.030)&~mouth)|mou,9,0); beard=(I==BEARD)&(sub==9)
    I2=I.copy(); mh=I==HAIR; q=(P[mh]-c)@Hh; x=abs(q[:,0]); y=q[:,1]; z=q[:,2]
    front=.071+.0035*np.sin(q[:,0]*260+1)-.10*np.clip(x-.03,0,1)
    hair=((z>front)&(z>.045))|((y<.040-.25*(.07-z))&(z>.030))|((y<.022)&(y>-.004)&(z>-.045))|((y<-.004)&(z>.012))|((y<-.024)&(z>-.050))
    sub[mh]=np.where(hair,9,0); I2[mh&(sub==0)]=HEAD
    I2[(I==BEARD)&(sub==0)]=HEAD; key=I2*16+np.where(np.isin(I2,[HEAD]),0,sub)
    hv=np.zeros((W,W),bool)
    def mark(M,bad,ax_):
        if ax_: M[:,1:]|=bad; M[:,:-1]|=bad
        else: M[1:]|=bad; M[:-1]|=bad
    thick=np.zeros((W,W),bool); mid=thick.copy(); thin=thick.copy(); DD=np.minimum(D,50)
    for ax_ in(0,1):
        i0,i1=(I2[:-1],I2[1:]) if ax_==0 else (I2[:,:-1],I2[:,1:]); k0,k1=(key[:-1],key[1:]) if ax_==0 else (key[:,:-1],key[:,1:])
        dd=abs(np.diff(DD,axis=ax_)); ch=i0!=i1
        sl=np.zeros_like(dd); r=dd
        nb=np.minimum(np.roll(r,1,ax_),np.roll(r,-1,ax_)); jump=(dd>.012/S*.75)&(dd>4*nb+.004)&~(s.anat&(i0==i1)&(i0>=23)&(i0<150)&(dd<.15))   # flat faces of the gear seen edge-on are not folds
        dg=lambda i:((i>=13)&(i<=20))|((i>=150)&(i<160)); fa=dg(i0); fb=dg(i1); ff=fa&fb
        mark(thick,(ch&(dd>.05))|(ch&((i0==0)|(i1==0)))|(jump&(dd>.05)),ax_); mark(mid,(ch|jump)&~(ff|((i0>=150)&(i0<160)&(i1>0))|((i1>=150)&(i1<160)&(i0>0))),ax_); mark(thin,(k0!=k1),ax_)
    fing=((I2>=13)&(I2<=22))|((I2>=150)&(I2<160)); wt=s.widths
    mask=np.zeros((W,W),bool); out=nd.binary_dilation(I2==0,iterations=2)
    for M,w in((thick&~fing|(thick&out),wt[0]),(mid,wt[1]),(thin,wt[2])):
        if M.any(): mask|=nd.gaussian_filter(nd.distance_transform_edt(~M),.8*S)<w*S/2+.35
    s.sil=nd.gaussian_filter(nd.distance_transform_edt(~thick),.8*S)<wt[0]*S/2+.35 if thick.any() else mask*False
    mask|=(mh&(sub==9))|beard
    white=np.zeros((W,W),bool); yy,xx=np.mgrid[:W,:W]; j=0
    for gid,Pp,_,w,wh in s.strokes:
        h=H[j:j+len(Pp)]; j+=len(Pp); v=h-o; z=v@F; px=((v@Rt)/z*foc+1)/2*W; py=(1-(v@U)/z*foc)/2*W; L=np.linalg.norm(v,axis=1)
        pl=[]
        for a in range(len(h)-1):
            n=max(2,int(np.hypot(px[a+1]-px[a],py[a+1]-py[a])*1.5)+1)
            pl+=[(px[a]+(px[a+1]-px[a])*t,py[a]+(py[a+1]-py[a])*t,L[a]+(L[a+1]-L[a])*t) for t in np.arange(n)/n]
        pl=np.array(pl); ix=pl[:,0].astype(int).clip(4,W-5); iy=pl[:,1].astype(int).clip(4,W-5)
        ok=np.r_[False,((I2[iy,ix]==gid)|((gid==BEARD)&(I[iy,ix]==BEARD)))&(abs(D[iy,ix]-pl[:,2])<.012),False].astype(int); e=np.diff(ok); 
        for u0,u1 in zip(np.where(e==1)[0],np.where(e==-1)[0]):
            seg=pl[u0:u1]; ln=np.hypot(*(seg[-1,:2]-seg[0,:2]))
            if ln<min(9*S,.5*np.hypot(*(pl[-1,:2]-pl[0,:2]))) or (ln<2*S and w<5): continue
            for q_,(X0,Y0,_) in enumerate(seg):
                if not(8<X0<W-8 and 8<Y0<W-8): continue
                rr=w*S/2*(.45+.55*np.sin(np.pi*(q_+.5)/len(seg))**.6); k=int(rr)+2; ax0,ay0=int(X0),int(Y0); sl=np.s_[ay0-k:ay0+k+1,ax0-k:ax0+k+1]
                mask[sl]|=(xx[sl]+.5-X0)**2+(yy[sl]+.5-Y0)**2<rr*rr
    return mask,I2,D,P,key,(Rt,U,F)
