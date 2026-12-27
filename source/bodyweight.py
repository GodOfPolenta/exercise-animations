# SPDX-License-Identifier: AGPL-3.0-or-later
"""Exercises with the weight of the body: floor, bench, wheel, box. Written like common.py: one function of t per exercise, 0 = start, 1 = end, or one full turn where it is cyclic."""
from free import *
def lie(a): c,q=np.cos(np.radians(a)),np.sin(np.radians(a)); return np.stack([X,A(0,q,c),A(0,-c,q)],1)   # on the back, head towards -y, shoulders lifted by a degrees
def turn(a): c,q=np.cos(np.radians(a)),np.sin(np.radians(a)); return np.array([[c,-q,0],[q,c,0],[0,0,1.]])
W=lambda man,woman: woman if WOMAN else man   # the two bodies do not have the same thickness on the floor
def temples(s,fwd=.30,turned=0.):
    """Fingertips beside the ears, elbows open: the hands do not pull on the head. turned: how much the right (>0) or left (<0) elbow comes in."""
    c,H=s.fr['head']; R=s.fr['torso'][1]
    for m in(-1,1): q=max(0,m*turned); s.arm(m,c+H@A(m*.112,-.012,.012),R@A(m*(1-.7*q),fwd+.45*q,.10-.9*q),H@A(-m*1,.05,0),flat=H@A(-m*.18,-.42,.75))
soft=lambda u:u*u*(3-2*u)
def keys(T,V): return curve(T,V)

@add('crunch','crunch','Crunch',M(['rectus-abdominis'],['obliques']),(58,12,(0,-.1,.3),2.0),(118,30,(0,-.1,.3),2.0),down=1.2,low=.5,up=1.9,high=.35)
def crunch(t):
    """Only the shoulder blades leave the floor: the ribs come towards the hips, the low back stays down."""
    s=S(); s.torso(A(0,0,W(.084,.108)),lie(0),lie(W(3,0)+mix(0,28,t))); s.head(mix(.02,-.10,t)); temples(s,.35)
    for m in(-1,1): s.leg(m,A(m*.12,.42,.09),unit(A(m*.08,1,0)),A(m*.10,.1,1))
    mat(s,-1.0,.60,.42); s.folds(crunch=t); return s,None

@add('revcrunch','reverse-crunch','Crunch inverso',M(['rectus-abdominis'],['obliques','rectus-femoris','tensor-fasciae']),(62,10,(0,-.1,.35),2.0),(118,26,(0,-.1,.35),2.0),down=1.2,low=.4,up=2.1,high=.35)
def revcrunch(t):
    """The knees keep their bend and come over the chest while the pelvis rolls off the floor; shoulders and arms stay down."""
    s=S(); a=38*t; Rp=lie(-a); ch=A(0,0,W(.108,.099)); piv=ch+lie(0)@A(0,0,.16); hip=piv-Rp@A(0,0,.16); s.torso(hip,Rp,lie(0))
    for m in(-1,1):
        h=hip+Rp@A(m*.075,0,0); th=np.radians(mix(4,-58,t)); ph=th+np.radians(mix(88,100,t)); u=A(0,np.sin(th),np.cos(th)); f=A(0,np.sin(ph),np.cos(ph)); fr=A(0,-np.cos(ph),np.sin(ph)); k=h+u*.43; s.leg(m,k+f*.43,unit(fr*.6+f*.5),None,up=unit(-f*.6+fr*.5),kn=k)
        q=s.sho(m); s.arm(m,A(m*.33,q[1]+.555,W(.034,.026)),A(m*1,-.1,.2),-Z,flat=unit(A(m*.05,1,0)))
    mat(s,-1.0,.70,.42); s.head(.0,back=W(.026,.030)); s.folds(crunch=t); return s,None

@add('bicycle','bicycle-crunch','Crunch bicicletta',M(['rectus-abdominis','obliques'],['rectus-femoris','tensor-fasciae']),(58,16,(0,0,.35),2.2),(120,32,(0,0,.35),2.2),cyclic=True,timeline=[[0,0],[3.4,1]])
def bicycle(t):
    """One elbow goes towards the opposite knee while the other leg stretches: the trunk turns, the elbows stay open."""
    s=S(); c=np.sin(np.pi/2*np.cos(TAU_*t)); s.torso(A(0,0,W(.084,.108)),lie(0)@turn(4*c),lie(30)@turn(41*c)); hip,Rp=s.fr['pelvis']
    s.head(-.06); temples(s,.55,c)
    for m in(-1,1):
        q=(1-m*c)/2; th=np.radians(mix(70,-42,q)); ph=np.radians(mix(79,76,q)); u=unit(A(m*.03,np.sin(th),np.cos(th))); f=A(0,np.sin(ph),np.cos(ph)); fr=A(0,-np.cos(ph),np.sin(ph)); k=hip+Rp@A(m*.080,0,0)+u*.43; s.leg(m,k+f*.43,unit(fr*mix(.35,.9,q)+f*.6),None,up=unit(-f*mix(.35,.9,q)+fr*.6),kn=k)
    mat(s,-1.0,.95,.42); s.folds(crunch=.6); return s,None

@add('rustwist','russian-twist','Russian twist',M(['obliques'],['rectus-abdominis','rectus-femoris',ES]),(-38,12,(0,.1,.4),1.9),(-132,16,(0,.1,.4),1.9),cyclic=True,timeline=[[0,0],[3.4,1]])
def rustwist(t):
    """Leaning back with a long back, the whole chest turns with the arms from side to side; hips and knees stay still."""
    s=S(); c=np.sin(np.pi/2*np.cos(TAU_*t)); hip=A(0,0,W(.066,.091)); s.torso(hip,upright(-38),upright(-38)@turn(42*c)); o,R=s.fr['torso']
    for m in(-1,1): s.leg(m,A(m*.10,.60,.09),unit(A(m*.10,1,0)),A(m*.05,.4,1)); s.arm(m,o+R@A(m*.026,.46,.27),R@A(m*.8,-.2,-1),R@A(-m*1,0,0),flat=R@unit(A(-m*.06,1,-.05)))
    mat(s,-.55,.80,.42); s.head(-.18); s.folds(crunch=.4); return s,None

@add('climber','mountain-climber','Mountain climber',M(['rectus-abdominis','obliques'],['rectus-femoris','tensor-fasciae','deltoid-ant','serratus','triceps']),(62,10,(0,-.5,.4),2.1),(118,24,(0,-.5,.4),2.1),cyclic=True,timeline=[[0,0],[2.4,1]])
def climber(t):
    """Push-up position with still shoulders over the hands: one knee at a time comes under the chest, the hips stay low."""
    s=S(); hu=W(.010,0); shz=.590+hu; hz=.500; a=np.arcsin((shz-hz)/.462); zc=A(0,np.cos(a),np.sin(a)); R=np.stack([X,A(0,np.sin(a),-np.cos(a)),zc],1); sh=A(0,.0,shz); hip=sh-zc*.462; s.torso(hip,R)
    p=np.radians(66); toe=A(0,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); az=W(.030,.015)+.13*np.sin(p)+.09*np.cos(p); back=A(0,hip[1]-np.sqrt(.853**2-(hz-az)**2),az)
    for m in(-1,1):
        v=(t+(0 if m>0 else .5))%1; q=np.sin(np.pi*np.clip(v/.5,0,1))**2 if v<.5 else 0.; d0=back-hip; r0=np.linalg.norm(d0); g0=np.arctan2(d0[1],-d0[2]); r=mix(r0,.42,q**.75); g=mix(g0,np.radians(-12),soft(q)); an=hip+A(m*(.088+.015*np.sin(np.pi*q)),np.sin(g)*r,-np.cos(g)*r); an[2]=max(an[2],az+.060*soft(min(1,q*4)))
        s.leg(m,an,toe,A(m*.10,1,-.1),up=up); s.arm(m,A(m*.215,.03,.026+hu),A(m*.75,-1,.25),-Z,flat=unit(A(m*.05,1,0)))
    mat(s,-1.45,.30); s.head(.16); s.folds(); return s,None

@add('bwsquat','bodyweight-squat','Squat a corpo libero',M([QUAD,GL],['adductors',HAM,ES]),(-42,8,(0,0,.85),2.0),(-138,8,(0,0,.85),2.0))
def bwsquat(t):
    """The hips go back and down between the feet, knees in line with the toes; the arms come forward to keep the balance."""
    s=S(); lean=mix(2,36,t); s.torso(A(0,mix(-.005,-.262,t),mix(.929,.435,t)),upright(lean)); o=np.radians(22); a=np.radians(mix(6,84,t))
    for m in(-1,1):
        toe=A(m*np.sin(o),np.cos(o),0); s.leg(m,A(m*.17,-.055,.09),toe,toe+Z*.02); d=unit(A(m*mix(.16,.03,t),np.sin(a),-np.cos(a))); s.arm(m,s.sho(m)+d*.606,A(m*.8,-.6,-.4),unit(A(-m*1,0,-.25*t)),flat=d)
    s.head(np.radians(lean)*.55); s.folds(crunch=t); return s,None

@add('benchdip','bench-dip','Dip su panca',M(['triceps'],['deltoid-ant','pectoralis']),(62,8,(0,.25,.6),1.8),(132,12,(0,.25,.6),1.8),down=1.9,low=.3,up=1.2,high=.4)
def benchdip(t):
    """The hips pass close to the bench; the elbows point straight back and stop when the upper arms are almost level with the floor."""
    s=S(); top=.45; shy=mix(.045,.150,t); shz=top+mix(.566,.352,t); lean=mix(-4,3,t); R=upright(lean); hip=A(0,shy,shz)-R@A(0,0,.462); hip[1]+=mix(.045,.0,t); lean=np.degrees(np.arctan2(shy-hip[1],shz-hip[2])); R=upright(lean); s.torso(A(0,shy,shz)-R@A(0,0,.462),R)
    for m in(-1,1): s.leg(m,A(m*.11,.63,.09),unit(A(m*.10,1,0)),A(m*.06,.4,1)); s.arm(m,A(m*.215,-.028,top+.022),A(m*.06,-1,.05),-Z,flat=unit(A(m*.06,1,-.10)))
    y=-.135; s.box(40,A(0,y,top-.035),np.eye(3),A(.55,.150,.035),.012); s.tube(41,A(-.45,y,top-.10),A(.45,y,top-.10),.026)
    for i,m in enumerate((-1,1)): s.tube(42+i,A(m*.40,y,top-.10),A(m*.40,y,.03),.028); s.tube(44+i,A(m*.40,y-.21,.03),A(m*.40,y+.21,.03),.03,Z)
    s.head(.02); s.folds(crunch=.3*t); return s,None

ABR=lambda t:mix(.606,.642,t)   # shoulder to grip: the shoulders glide with the raised arms
@add('abwheel','ab-wheel-rollout','Rollout con ruota',M(['rectus-abdominis','obliques'],['latissimus','serratus','triceps','deltoid-post']),(64,10,(0,.4,.35),2.2),(120,18,(0,.4,.35),2.2),down=2.0,low=.3,up=1.5,high=.4)
def abwheel(t):
    """On the knees: hips and arms open together until the body is one long line just above the floor; the low back does not sag."""
    s=S(); r=.095; th=np.radians(mix(3,68,t)); kz=mix(.041,.050,t); hip=A(0,.43*np.sin(th),kz+.43*np.cos(th)); lean=mix(63,84,t); R=upright(lean); Rp=upright(lean-mix(4,6,t)); s.torso(hip,Rp,R); g=.105; sh=s.sho(1); dz=sh[2]-r; y=sh[1]+np.sqrt(ABR(t)**2-dz*dz-(g-sh[0])**2); w=A(0,y,r)
    for m in(-1,1):
        h=s.fr['pelvis'][0]+Rp@A(m*.088,0,0); k=A(m*.088,0,0)+A(0,h[1]-.43*np.sin(th),h[2]-.43*np.cos(th)); s.leg(m,k+A(0,-.4285,.036),unit(A(0,-.927,-.375)),A(0,.6,-1),up=A(0,.375,-.927),kn=k); s.arm(m,w+X*m*g,A(m*.9,-.3,.35),A(0,-.35,-1),bar=X)
    s.cyl(50,w-X*.018,w+X*.018,r,.010); s.cyl(51,w-X*.165,w+X*.165,.0125,.003); s.cyl(52,w-X*.026,w+X*.026,.030,.004)
    for i,m in enumerate((-1,1)): s.cyl(53+i,w+X*m*.045,w+X*m*.165,.0165,.005)
    for i in range(3): q=-y/r+i*TAU_/3; s.cyl(55+i,w-X*.021+A(0,np.sin(q),np.cos(q))*.058,w+X*.021+A(0,np.sin(q),np.cos(q))*.058,.017,.003)   # holes: the wheel can be seen turning
    mat(s,-.55,.26,.42); s.head(.30-.12*t); s.folds(); return s,None

def plank_(z,ax=0.):
    """Push-up position with the shoulders at height z over the hands (y=0): hip, trunk, ankle, toe, up. The feet do not move."""
    L=.462+.8595; p=np.radians(66); toe=A(0,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); q=.015*Z-toe*.13+up*.09
    an=A(0,-np.sqrt(L*L-(.576-q[2])**2),q[2]); i_=np.arcsin((z-an[2])/L); zc=A(0,np.cos(i_),np.sin(i_)); return an+zc*.8595,90-np.degrees(i_),an
BY=.37   # the hands on the floor, in front of the feet
_bt=[0,.09,.19,.24,.72,.77,.84,.895,.94,1]
_bhy=curve(_bt,[-.005,-.200,-.215,-.150,-.150,-.215,-.110,.0,-.030,-.005]); _bhz=curve(_bt[:7]+[.862]+_bt[7:],[.930,.580,.475,.510,.510,.475,.800,.985,1.150,.900,.930]); _bl=curve(_bt,[2,42,73,78,78,73,24,-2,12,2])
_bw=curve([0,.24,.34,.62,.72,1],[0,0,1,1,0,0]); _bs=curve([0,.34,.36,.47,.50,.61,1],[.576,.576,.570,.215,.215,.576,.576])
_bj=curve([0,.855,.895,.925,1],[0,0,.150,.0,0]); _bp=curve([0,.09,.19,.24,.72,.77,.83,.862,.895,.925,.95,1],[0,0,12,30,30,12,8,36,34,22,0,0])
_ba=curve([0,.09,.19,.77,.80,.84,.87,.895,.915,.95,1],[8,32,40,40,50,86,132,164,160,104,8])
_bq=curve([0,.40,.80,1],[0,.43,.86,1])   # after the landing there is time to stand up again
@add('burpee','burpee','Burpee',M([QUAD,'pectoralis'],[GL,'deltoid-ant','triceps','rectus-abdominis',CALF,HAM]),(62,8,(0,-.2,.9),2.7),(122,10,(0,-.2,.9),2.7),cyclic=True,timeline=[[0,0],[5.0,1]])
def burpee(t):
    """Squat, hands on the floor, feet back into a push-up, feet in again, jump with the arms up, land softly."""
    s=S(); t=float(_bq(t%1)); w=float(_bw(t)); on=soft(np.clip((t-.125)/.075,0,1))*(1-soft(np.clip((t-.752)/.07,0,1))); hp,lp,an=plank_(float(_bs(t))); hp=hp+Y*BY; an=an+Y*BY; hip=mix(A(0,float(_bhy(t)),float(_bhz(t))),hp,w); lean=mix(float(_bl(t)),lp,w); hip[2]+=.10*np.sin(np.pi*w)*.5; Rc=upright(lean); Rp=upright(lean-26*on*(1-w)); hip=hip+Rc@A(0,0,.16)-Rp@A(0,0,.16); s.torso(hip,Rp,Rc)   # the back rounds a little so that the hips do not close too much
    p=mix(-float(_bp(t)),-66,w); toe,up,a0=ground(p,-.055,float(_bj(t))); y=mix(a0[1],an[1],w); z=mix(a0[2],an[2],w)+.07*np.sin(np.pi*w)**2+W(.013,.0)*w
    for m in(-1,1):
        o=np.radians(16*(1-w)); r=turn(-m*np.degrees(o)); s.deck=float(_bj(t))+.07*np.sin(np.pi*w)**2; s.leg(m,A(m*mix(.165,.10,w),y,z),r@toe,r@toe+Z*.3,up=r@up); s.deck=0.
        a=np.radians(float(_ba(t))); d=unit(A(m*.10,np.sin(a),-np.cos(a))); h=mix(s.sho(m)+d*.600,A(m*.235,BY+.03,.029),on); n=slerp(unit(A(-m*1,.05,-.15)),A(m*.02,-.02,-1),on); s.arm(m,h,unit(A(m*.8,-1,.2)),n,flat=slerp(d,unit(A(m*.05,1,0)),on))
    s.head(np.radians(max(lean,0))*mix(.45,.11,w)); s.folds(crunch=.5*on*(1-w)); return s,None

BH=.45; Y0_=-.66   # height of the box; where he stands in front of it, on the box the ankles are at y=-.045
_jt=[0,.075,.115,.165,.215,.265,.33,.42,.52,1]
_jy=curve([0,.075,.115,.165,.215,.265,.33,.42,.50,.60,.68,.76,.84,.92,1],[Y0_+.05,Y0_-.14,Y0_-.13,Y0_+.12,-.36,-.20,-.150,-.02,-.02,-.13,-.33,-.50,Y0_+.06,Y0_+.05,Y0_+.05])
_jz=curve([0,.075,.115,.165,.215,.265,.33,.42,.50,.60,.68,.76,.84,.92,1],[.930,.700,.700,1.020,1.235,1.225,.985,BH+.930,BH+.930,BH+.740,.985,.890,.925,.930,.930])
_jl=curve([0,.075,.115,.165,.215,.265,.33,.42,.50,.60,.68,.76,.84,1],[2,46,44,10,16,30,38,3,3,20,20,8,3,2]); _ja=curve([0,.08,.115,.165,.225,.28,.34,.43,.55,1],[6,-48,-46,60,118,100,78,6,6,6])
_jx=curve([0,.46,.53,.67,.75,.865,.93,1],[0,0,.105,.105,-.105,-.105,0,0])   # on the step down the weight goes over the foot that stands
def _jfoot(t,m):
    """Ankle track of one foot: both jump together, then the left one steps down first."""
    y=curve([0,.155,.20,.25,.285,1],[Y0_-.055,Y0_-.055,-.50,-.15,-.045,-.045]); z=curve([0,.158,.19,.225,.262,.285,1],[0,0,.29,.65,.57,BH,BH]); p=curve([0,.12,.162,.20,.25,.285,1],[0,0,-42,-34,2,0,0])
    d=.0 if m<0 else .17; e=t-d; Y1=Y0_-.055
    if e<.52: return float(y(min(t,.5))),float(z(min(t,.5))),float(p(min(t,.5)))
    q=curve([.52,.56,.60,.65,.70,.72,1],[-.045,-.10,-.29,-.56,Y1-.005,Y1,Y1]); r=curve([.52,.56,.60,.65,.70,.735,1],[BH,BH+.080,BH+.090,.34,.022,0,0]); u=curve([.52,.56,.62,.69,.735,1],[0,-20,-16,-26,0,0]); return float(q(e)),float(r(e)),float(u(e))
_jq=curve([0,.10,.40,1],[0,.075,.33,1])
@add('boxjump','box-jump','Salto sul box',M([QUAD,GL],[HAM,CALF,'adductors']),(56,8,(0,-.3,1.1),3.0),(124,10,(0,-.3,1.1),3.0),cyclic=True,timeline=[[0,0],[5.2,1]])
def boxjump(t):
    """The arms swing back and forward, he lands softly on the whole foot with bent knees, stands up and steps down one foot at a time."""
    s=S(); t=float(_jq(t%1)); s.torso(A(float(_jx(t)),float(_jy(t)),float(_jz(t))),upright(float(_jl(t))))
    for m in(-1,1):
        y,z,p=_jfoot(t,m); toe,up,an=ground(p,y,z); r=turn(-m*10); s.deck=z; s.leg(m,an+X*m*.125,r@toe,r@toe+Z*.3,up=r@up); s.deck=0.; a=np.radians(float(_ja(t))); d=unit(A(m*.16,np.sin(a),-np.cos(a))); b=.5*np.sin(np.pi*np.clip((t-.13)/.28,0,1)); s.arm(m,s.sho(m)+d*mix(.590,.52,b),A(m*.5,-1,-.3),unit(A(-m*1,.1,-.1)),flat=d)
    I=np.eye(3); yb=.03; s.box(42,A(0,yb,BH-.02),I,A(.33,.255,.020),.006); s.box(41,A(0,yb,(BH-.04)/2),I,A(.30,.225,(BH-.04)/2),.004); s.head(np.radians(max(float(_jl(t)),0))*.45); s.folds(); return s,None
