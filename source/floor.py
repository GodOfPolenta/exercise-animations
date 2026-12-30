# SPDX-License-Identifier: AGPL-3.0-or-later
"""More exercises without equipment, or with what every home has: a bench, a step, a wall, a bar. Written like common.py: one function of t per exercise, 0 = start, 1 = end."""
from bands import *
HOLD_=.62   # shoulder to palm with arms almost straight in a push-up
LINE=.462+.8595   # ankle to shoulder with the body in one line
def along(i): return A(0,np.cos(i),np.sin(i)),A(0,np.sin(i),-np.cos(i))   # face down, head towards +y, raised by i: direction of the head, direction of the chest
def straight(s,an,i,toe,up,legs=.8595):
    """Head, trunk and legs in one line from the ankles; the feet do not move."""
    zc,fr=along(i); s.torso(an+zc*legs,np.stack([X,fr,zc],1))
    for m in(-1,1): s.leg(m,an+X*m*.088,toe,fr,up=up)
def tiptoe(p,y,z=0.):
    """Foot on its ball, heel up by p degrees, ball at depth y on a floor at height z. Returns toe, up, ankle."""
    p=np.radians(p); toe=A(0,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); return toe,up,A(0,y,z+W(.015,.004))-toe*.13+up*.09
def pressed(s,H,x=.262,pole=None):
    for m in(-1,1): h=H+X*m*x; s.arm(m,h,A(m*.75,-1,.25),-Z,flat=unit(A(m*.05,1,0)),el=None if pole is None else ik(s.sho(m),h-unit(A(m*.05,1,0))*.055+Z*.004,UPPER,FORE-.013,A(m*pole[0],*pole[1:])))   # the side of the elbow is measured from the wrist
def kneel(s,m,k,dz=.036): s.leg(m,k+A(0,-.4285,dz),unit(A(0,-.927,-.375)),A(0,.6,-1),up=A(0,.375,-.927),kn=k)
def ledge(s,y,top,g=40,w=.55,d=.150):
    """A low bench seen across."""
    s.box(g,A(0,y,top-.035),np.eye(3),A(w,d,.035),.012); s.tube(g+1,A(-w+.1,y,top-.10),A(w-.1,y,top-.10),.026)
    for i,m in enumerate((-1,1)): s.tube(g+2+i,A(m*(w-.15),y,top-.10),A(m*(w-.15),y,.03),.028); s.tube(g+4+i,A(m*(w-.15),y-.21,.03),A(m*(w-.15),y+.21,.03),.03,Z)

_IH=.45
def _inc():
    """Angle of the body at the top and at the bottom: the arms are square to it, the hands under the lower chest."""
    toe,up,an=tiptoe(46,0); f=lambda i,r:(lambda zc,fr:an+zc*LINE+fr*r-zc*.300)(*along(i)); i0=brentq(lambda i:f(i,W(.472,.484))[2]-_IH-.026,.3,1.2); h=f(i0,W(.472,.484)); i1=brentq(lambda i:(h-(an+along(i)[0]*LINE))@along(i)[1]-W(.140,.135),.1,i0); return toe,up,an,i0,i1,h
_inc_=_inc()
@add('incpush','incline-push-up','Piegamenti con le mani rialzate',M(['pectoralis'],['triceps','deltoid-ant','serratus','rectus-abdominis']),(-62,8,(0,.7,.6),2.1),(-120,16,(0,.7,.6),2.1),down=1.8,low=.35,up=1.3,high=.4)
def incpush(t):
    """The hands on the edge of a bench: easier than on the floor. One line from head to heels, the lower chest comes to the edge."""
    s=S(); toe,up,an,i0,i1,h=_inc_; straight(s,an,mix(i0,i1,t),toe,up); pressed(s,h,.255,slerp(A(.78,-.63,-.02),A(.54,-.60,.59),t)); ledge(s,h[1]+.085,_IH); s.head(.14); s.folds(); return s,None

@add('kneepush','knee-push-up','Piegamenti sulle ginocchia',M(['pectoralis'],['triceps','deltoid-ant','serratus','rectus-abdominis']),(-62,10,(0,-.4,.3),1.8),(-118,24,(0,-.4,.3),1.8),down=1.8,low=.35,up=1.3,high=.4)
def kneepush(t):
    """One line from the head to the knees: the hips do not stay behind and do not sag."""
    s=S(); L=.462+.4285; kz=mix(.045,W(.090,.078),t); z=mix(.566,.180,t); k=A(0,-L*np.cos(np.arcsin((.566-.045)/L)),kz); i=np.arcsin((z-kz)/L); zc,fr=along(i); sh=k+zc*L; hip=k+zc*.4285-fr*.022; zc=unit(sh-hip); fr=A(0,zc[2],-zc[1]); s.torso(hip,np.stack([X,fr,zc],1))
    for m in(-1,1): kneel(s,m,k+X*m*.088,.052-kz)
    pressed(s,A(0,-.045,.026)); mat(s,-1.32,.54); s.head(.16); s.folds(); return s,None

@add('decpush','decline-push-up','Piegamenti con i piedi rialzati',M(['pectoralis'],['deltoid-ant','triceps','serratus','rectus-abdominis']),(-62,4,(0,-.5,.4),2.1),(-118,22,(0,-.5,.4),2.1),down=1.8,low=.35,up=1.3,high=.4)
def decpush(t):
    """The feet on a bench: more weight on the arms and on the upper chest. The body stays one line, the hips do not drop."""
    s=S(); T=.42; toe,up,q=tiptoe(62,0,T+.004); f=lambda z:np.arcsin((z-q[2])/LINE); z0=W(.550,.560); an=q-Y*(LINE*np.cos(f(z0))+q[1]); s.deck=T; straight(s,an,f(mix(z0,.200,t)),toe,up); pressed(s,A(0,-.130,.026)); s.deck=0.; ledge(s,(an+toe*.13)[1]+.0,T); mat(s,-.75,.42,.42); s.head(mix(.16,.32,t)); s.folds(); return s,None

_PF=tiptoe(48,-.875,.006)
_ps=curve([0,.5,1],[-.217,-.075,.060]); _pz=curve([0,.5,1],[.579,W(.495,.495),W(.362,.378)])
@add('pikepush','pike-push-up','Piegamenti a V rovesciata (pike push-up)',M(['deltoid-ant','deltoid-lat'],['triceps','pectoralis','serratus','trapezius']),(-68,8,(0,-.3,.5),1.7),(-112,14,(0,-.3,.5),1.7),down=1.9,low=.35,up=1.4,high=.4)
def pikepush(t):
    """The hips stay high: the head comes down in front of the hands, almost to the floor, and goes back the same way."""
    s=S(); toe,up,an=_PF; sh=A(0,float(_ps(t)),float(_pz(t))); L1,L2=.462,.852; d=an-sh; D=np.linalg.norm(d); u=d/D; a=(L1*L1-L2*L2+D*D)/(2*D); n=A(0,u[2],-u[1]); n=n if n[2]>0 else -n; hip=sh+u*a+n*np.sqrt(L1*L1-a*a); zc=unit(sh-hip); fr=A(0,zc[2],-zc[1]); s.torso(hip,np.stack([X,fr,zc],1))
    for m in(-1,1): s.leg(m,an+X*m*.10,toe,unit(A(0,.9,-.5)),up=up); s.arm(m,A(m*.255,0,.026),A(m*.75,-1,.20),-Z,flat=unit(A(m*.05,1,0)))
    mat(s,-1.0,.45,.42); s.head(mix(-.10,.12,t)); s.folds(crunch=.5); return s,None

_sp=curve([0,.3,.7,1],[0,3,38,62]); _sc=curve([0,.3,.7,1],[W(3,0),28,60,74])
@add('situp','sit-up','Sit-up',M(['rectus-abdominis'],['obliques','rectus-femoris','tensor-fasciae']),(58,10,(0,-.1,.4),2.0),(118,18,(0,-.1,.4),2.0),down=1.4,low=.35,up=2.0,high=.35)
def situp(t):
    """The trunk rolls up from the shoulders and then rises until it is almost upright; on the way back the lower back touches first."""
    s=S(); s.low=mix(-.022,.062,min(1,max(0,t-.5)*4)); s.torso(A(0,0,mix(W(.084,.108),W(.057,.080),t)),lie(float(_sp(t))),lie(float(_sc(t)))); s.head(float(curve([0,.3,1],[.02,-.12,-.04])(t)),back=(0. if inked(s) else .021)*max(0,1-t/.3)**2); temples(s,.40)
    for m in(-1,1): s.leg(m,A(m*.12,.42,.09),unit(A(m*.08,1,0)),A(m*.10,.1,1))
    mat(s,-1.0,.62,.42); s.folds(crunch=.2+.8*t); return s,None

@add('legraisefloor','lying-leg-raise','Leg raise da sdraiato',M(['rectus-abdominis'],['obliques','rectus-femoris','tensor-fasciae']),(62,10,(0,0,.45),2.3),(118,22,(0,0,.45),2.3),down=1.5,low=.35,up=2.2,high=.35)
def legraisefloor(t):
    """Legs together, knees almost straight: from just above the floor until they are nearly upright. The lower back stays on the floor."""
    s=S(); a=mix(4,10,t); Rp=lie(-a); ch=A(0,0,W(.108,.099)); piv=ch+lie(0)@A(0,0,.16); hip=piv-Rp@A(0,0,.16)-Z*W(mix(.022,.036,t),.010*t); s.torso(hip,Rp,lie(W(mix(4.5,8,t),1.8*t))); th=np.radians(mix(80.5,6,t)); ph=th+np.radians(mix(9,12,t)); u=A(0,np.sin(th),np.cos(th)); f=A(0,np.sin(ph),np.cos(ph)); fr=A(0,-np.cos(ph),np.sin(ph))
    for m in(-1,1): k=hip+Rp@A(m*.070,0,0)+u*.43; s.leg(m,k+f*.43,unit(fr*.75+f*.6),None,up=unit(-f*.75+fr*.6),kn=k); q=s.sho(m); s.arm(m,A(m*.33,q[1]+.555,W(.034,.026)+.010*inked(s)),A(m*1,-.1,.2),-Z,flat=unit(A(m*(.7 if inked(s) else .05),1,0)))
    mat(s,-1.0,1.02,.42); s.head(.0,back=W(mix(.041,.061,t),.030)); s.folds(crunch=.5*t); return s,None

@add('wallsit','wall-sit','Sedia al muro (wall sit)',M([QUAD],[GL,'adductors']),(62,6,(0,.1,.75),1.8),(84,8,(0,.1,.75),1.8),down=1.8,up=1.8,low=.2,high=.2)
def wallsit(t):
    """Held still: back on the wall, thighs level, knees above the ankles. Only the breath moves."""
    s=S(); s.lift=.007*t; dy=W(-.036,0); s.torso(A(0,dy,.525),upright(W(4.5,0))); b=W(-.108,-.097)
    for m in(-1,1): s.leg(m,A(m*.125,.430+dy,.09),unit(A(m*.08,1,0)),A(m*.06,1,.6)); s.arm(m,s.sho(m)+A(m*.085,.045,-.600),A(m*.3,-1,0),-X*m,flat=unit(A(m*.05,.10,-1)))
    s.box(60,A(0,b-.03,.85),np.eye(3),A(.55,.03,.85),.004); s.head(.0); s.folds(crunch=.7); return s,None

@add('bwlunge','bodyweight-reverse-lunge','Affondo inverso a corpo libero',VW['lunge'][0],(62,6,(0,-.2,.9),1.95),(-128,8,(0,-.2,.9),1.95),down=2.2,low=.25,up=1.6,high=.5)
def bwlunge(t):
    """One foot stays flat in front, the other goes a long step back; the knee comes down close to the floor, hands on the hips."""
    s=S(); s.torso(A(0,mix(0,-.33,t),mix(.94,.485,t**1.1)),upright(mix(1,7,t))); o,R=s.fr['pelvis']; s.leg(-1,A(-.10,-.055,.09),Y,Y); q=np.clip(t/.86,0,1); q=q*q*(3-2*q); lift=.085*np.sin(np.pi*q)**2; p=np.radians(mix(0,50,q)); toe=A(.05,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p))
    ball=A(.10,mix(.075,-.70,q),lift+.015*q); s.leg(1,ball-toe*.13+up*.09,toe,Y,up=up); s.head(np.radians(3)); s.folds()
    for m in(-1,1): s.arm(m,o+R@A(m*W(.180,.178),.030,.115),A(m*1,-.35,.0),R@A(-m*1,-.1,0),flat=R@A(-m*.25,.75,-.62))
    return s,None

@add('invrow','inverted-row','Trazioni orizzontali',M(['latissimus','trapezius'],['deltoid-post','teres-major','infraspinatus',ARMF]),(45,8,(0,-.6,.8),2.4),(128,12,(0,-.6,.8),2.4),down=1.2,low=.4,up=1.9,high=.35)
def invrow(t):
    """Under a fixed bar, heels on the floor: the body stays one line while the lower chest comes to the bar."""
    s=S(); L=.8595; H=.80; g=.285
    def body(i): zc=A(0,-np.cos(i),np.sin(i)); fr=A(0,np.sin(i),np.cos(i)); return A(0,0,.09*np.sin(i)+.045*np.cos(i)+W(.004,-.003)+np.interp(np.degrees(i),[8,15,30],[.021,.015,.002])),zc,fr
    top=lambda i:(lambda b:b[0]+b[1]*(L+.362)+b[2]*W(.156,.155))(body(i)); i1=brentq(lambda i:top(i)[2]-H,.2,1.3); y1=top(i1)[1]
    i0=brentq(lambda i:(lambda b:np.linalg.norm(b[0]+b[1]*(L+.462)-A(0,y1,H)))(body(i))-np.sqrt(W(.624,.612)**2-(g-.193)**2),.02,i1-.1); an,zc,fr=body(mix(i0,i1,t)); R=np.stack([X,fr,zc],1); s.torso(an+zc*L,R); bar=A(0,y1,H)
    for m in(-1,1): s.leg(m,an+X*m*.088,unit(fr+A(0,.25,0)),fr,up=zc); s.arm(m,bar+X*m*g,R@A(m*.62,-1,-.45),Y,bar=X)
    s.cyl(90,bar-X*.66,bar+X*.66,.0145)
    for i,m in enumerate((-1,1)): s.tube(60+i,A(m*.60,y1+.045,0),A(m*.60,y1+.045,1.30),.030); s.tube(62+i,A(m*.60,y1-.32,.03),A(m*.60,y1+.40,.03),.030,Z); s.box(64+i,A(m*.60,y1-.005,H-.034),np.eye(3),A(.032,.045,.018),.004)
    s.tube(66,A(-.60,y1-.30,.03),A(.60,y1-.30,.03),.028); s.head(.04); s.folds(); return s,None

@add('nordic','nordic-curl','Nordic curl',M([HAM],[GL,'gastrocnemius',ES]),(60,8,(0,.2,.6),1.9),(122,10,(0,.2,.6),1.9),down=2.6,low=.25,up=1.6,high=.45)
def nordic(t):
    """The heels are held down: from the knees up the body is one line that leans forward as slowly as possible; the hands are ready to land."""
    s=S(); th=np.radians(mix(2,58,t)); zc=A(0,np.sin(th),np.cos(th)); fr=A(0,np.cos(th),-np.sin(th)); k=A(0,0,.090); R=np.stack([X,fr,zc],1); s.torso(k+zc*.4285,R)
    for m in(-1,1): kneel(s,m,k+X*m*.088); s.arm(m,s.sho(m)+R@A(m*.045,mix(.235,.285,t),mix(-.10,-.04,t)),R@A(m*.55,-.35,-1),unit(R@A(0,1,0)),flat=unit(R@A(-m*.10,.10,1)))
    s.box(40,A(0,-.10,.028),np.eye(3),A(.24,.22,.028),.013); y=-.385; s.cyl(47,A(-.27,y,.243),A(.27,y,.243),.045,.012); s.box(41,A(0,-.38,.012),np.eye(3),A(.34,.10,.012),.004)
    for i,m in enumerate((-1,1)): s.tube(42+i,A(m*.30,y,.02),A(m*.30,y,.27),.024)
    s.head(.0); s.folds(); return s,None

@add('kickfloor','glute-kickback','Slanci indietro per i glutei a terra',{'gluteus-maximus:R':1,'biceps-femoris:R':.5,'semitendinosus:R':.5,'erector-spinae':.5},(108,10,(0,-.1,.5),1.9),(150,14,(0,-.1,.5),1.9),down=1.2,low=.45,up=1.9,high=.35)
def kickfloor(t):
    """On hands and knees, the knee stays bent: the sole goes towards the ceiling until the thigh is in line with the trunk; the back does not arch."""
    s=S(); a=np.radians(14.5); z=A(0,np.cos(a),np.sin(a)); R=np.stack([X,np.cross(z,X),z],1); hip=A(-.012*np.sin(np.pi*min(1,t*1.2)/2),0,.475); s.torso(hip,R); kneel(s,-1,A(-.088,.003,.043),.006)
    for m in(-1,1): q=s.sho(m); s.arm(m,A(m*.193,q[1]+.040,.026),A(m*.35,-1,0),-Z,flat=Y)
    b=np.radians(mix(-1,80,t)); u=A(0,-np.sin(b),-np.cos(b)); c=b+np.radians(mix(91,84,t)); f=A(0,-np.sin(c),-np.cos(c)); k=hip+R@A(.088,0,0)+u*.43; toe=slerp(A(0,-.927,-.375),A(0,-1,.05),t); s.leg(1,k+f*.43,toe,None,up=slerp(A(0,.375,-.927),A(0,-.05,-1),t),kn=k)
    mat(s,-.66,.72,.42); s.head(.20); s.folds(); return s,None

@add('bwcalf','bodyweight-calf-raise','Calf raise in piedi a corpo libero',M(['gastrocnemius','soleus'],['peroneus']),(66,8,(0,.1,1.),2.2),(118,14,(0,.1,1.),2.2),down=1.1,low=.5,up=1.7,high=.45)
def bwcalf(t):
    """The balls of the feet on a step, hands on a rail for balance: heels below the step, then as high as they go."""
    s=S(); s.floor=Z; p=np.radians(mix(-13,38,t)); toe=A(0,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); hs=.13; ball=A(0,.0,hs+.002+W(.009,.003)*max(0,np.sin(p))); an=ball-toe*.13+up*.09; hy=mix(-.045,-.015,t); hz=an[2]+np.sqrt(.856**2-(hy-an[1])**2); s.torso(A(0,hy,hz),upright(2))
    for m in(-1,1): s.leg(m,an+X*m*.095,toe,Y,up=up); s.arm(m,A(m*.235,.42,1.20),A(m*.45,-.3,-1),-Z,bar=X)
    s.box(60,A(0,.125,hs/2),np.eye(3),A(.34,.17,hs/2),.006); s.cyl(61,A(-.42,.42,1.20),A(.42,.42,1.20),.0165); [(s.tube(62+i,A(m*.40,.42,.03),A(m*.40,.42,1.185),.022),s.tube(64+i,A(m*.40,.18,.025),A(m*.40,.66,.025),.025,Z)) for i,m in enumerate((-1,1))]; s.head(); s.folds(); return s,None

_jf=curve([0,.06,.40,.50,.56,.90,1],[0,0,1,1,1,0,0]); _ja2=curve([0,.05,.42,.50,.55,.92,1],[7,7,158,163,163,7,7]); _jh=lambda t:max(0,np.sin(np.pi*np.clip((t-.10)/.28,0,1)))**1.5+max(0,np.sin(np.pi*np.clip((t-.60)/.28,0,1)))**1.5
_jd=curve([0,.10,.24,.43,.50,.60,.74,.93,1,1.10],[.022,.004,0,.022,.018,.004,0,.022,.022,.004])
@add('jumpjack','jumping-jack','Jumping jack',M([CALF,'deltoid-lat'],['gluteus-medius','adductors',QUAD,'deltoid-ant','trapezius']),(-18,6,(0,0,1.05),2.4),(-162,7,(0,0,1.05),2.4),cyclic=True,timeline=[[0,0],[1.7,1]])
def jumpjack(t):
    """A small hop: feet apart while the arms go up, feet together while they come down; soft landings on the balls of the feet."""
    s=S(); t=t%1; q=float(_jf(t)); x=mix(.075,.345,q); hop=float(_jh(t)); z=.050*hop; a=np.radians(float(_ja2(t))); pit=-14-16*hop; toe,up,an=ground(pit,-.055,z); r=.853-float(_jd(t)); hz=an[2]+np.sqrt(r*r-(x-.088)**2-.02**2); s.torso(A(0,-.02,hz),upright(3)); o=np.radians(8+8*q)
    for m in(-1,1):
        k=rz(-m*np.degrees(o)); s.deck=z; s.leg(m,A(m*x,an[1],an[2]),k@toe,k@toe+Z*.3,up=k@up); s.deck=0.; d=unit(A(m*np.sin(a),.10,-np.cos(a))); w=np.radians(90*np.clip((np.degrees(a)-20)/110,0,1)); n=A(-m*np.cos(a),0,-np.sin(a))*np.cos(w)+Y*np.sin(w); s.arm(m,s.sho(m)+d*mix(.590,.622,np.clip((np.degrees(a)-80)/70,0,1)),A(m*.3,-1,-.2),n,flat=d)
    s.head(.0); s.folds(); return s,None

_J=lambda x,y:curve([a/2.9 for a in x],y)   # seconds: down, a short moment below, off the floor at 1.06, down again at 1.54
_qz=_J([0,.72,.82,1.00,1.06,1.30,1.54,1.62,1.86,2.40,2.9],[.930,.520,.520,.905,  .985,1.205,.975,.880,.640,.915,.930]); _ql=_J([0,.72,.82,1.02,1.30,1.56,1.86,2.40,2.9],[2,36,36,8,1,6,28,5,2]); _qy=_J([0,.72,.82,1.02,1.30,1.56,1.86,2.40,2.9],[0,-.240,-.240,-.045,-.030,-.045,-.180,-.015,0])
_qf=_J([0,1.05,1.12,1.30,1.48,1.55,2.9],[0,0,.060,.200,.060,0,0]); _qp=_J([0,.90,1.06,1.18,1.42,1.54,1.68,2.9],[0,0,-36,-44,-34,-24,0,0]); _qa=_J([0,.66,.82,1.10,1.32,1.62,1.92,2.45,2.9],[10,-42,-38,40,74,52,40,14,10])
@add('jumpsquat','jump-squat','Squat jump',M([QUAD,GL],[HAM,CALF,'adductors']),(-44,7,(0,0,1.),2.4),(-138,8,(0,0,1.),2.4),cyclic=True,timeline=[[0,0],[2.9,1]])
def jumpsquat(t):
    """Down into a squat, then straight up off the floor; the landing is soft, on the balls of the feet first, with bent knees."""
    s=S(); t=t%1; lean=float(_ql(t)); s.torso(A(0,float(_qy(t)),float(_qz(t))),upright(lean)); toe,up,an=ground(float(_qp(t)),-.055,float(_qf(t)))
    for m in(-1,1): r=rz(-m*18); s.deck=float(_qf(t)); s.leg(m,an+X*m*.165,r@toe,r@toe+Z*.3,up=r@up); s.deck=0.; a=np.radians(float(_qa(t))); d=unit(A(m*.20,np.sin(a),-np.cos(a))); s.arm(m,s.sho(m)+d*.580,A(m*.5,-1,-.3),unit(A(-m*1,.1,-.1)),flat=d)
    s.head(np.radians(max(lean,0))*.5); s.folds(crunch=.4); return s,None
