# SPDX-License-Identifier: AGPL-3.0-or-later
"""Exercises with an elastic band. Written like common.py: one function of t per exercise, 0 = start, 1 = end."""
from kettle import *

def inked(s): return bool(getattr(s,"thinnest",0))   # the drawn figure has thicker muscles: a band that lies on them passes a little further out
def elastic(s,g,P,rest,r=None):
    """A band through the points P, thinner the more it is stretched. rest: its free length in metres. All of it has one id."""
    P=[np.array(p,float) for p in P]; L=sum(np.linalg.norm(b-a) for a,b in zip(P,P[1:])); r=max(.0115*min(1.,(rest/L)**.5),getattr(s,"thinnest",0.)) if r is None else r*min(1.,(rest/L)**.5)
    for a,b in zip(P,P[1:]): s.cone(g,a,b,r,r)
    for p in P[1:-1]: s.ell(g,p,np.eye(3),(r*1.01,)*3)
def held(s,g,h,out,side=.052,tail=.055,r=.0125):
    """The end of a band wound round the palm of a closed hand. h: grip centre, out: along the fist, towards the side where the band leaves. Returns that point."""
    out=unit(out); s.cyl(g,h-out*tail,h+out*side,r,.004); return h+out*side
def post(s,g,x,y,z,h=1.55):
    """A plain upright with a foot, or whatever is fixed enough at home; a loop holds the band at height z."""
    s.tube(g,A(x,y,.03),A(x,y,h),.030); s.tube(g+1,A(x,y-.26,.03),A(x,y+.26,.03),.030,Z); s.tube(g+2,A(x-.20,y,.03),A(x+.20,y,.03),.028); s.box(g+3,A(x,y,z),np.eye(3),A(.037,.037,.016),.004)
FOOT=.182   # where the band comes out from under the outer side of the foot, feet 26 cm apart
def under(lo,hi,y=.02,x=FOOT): return [lo,A(-x,y,.010),A(x,y,.010),hi]

@add('bandrow','seated-band-row','Rematore seduto con elastico',M(['latissimus','trapezius'],['deltoid-post','teres-major',ARMF,ES]),(56,10,(0,.45,.45),1.7),(128,14,(0,.45,.45),1.7),down=1.2,low=.45,up=1.9,high=.35)
def bandrow(t):
    """Seated on the floor, knees soft, the band round the soles: the elbows go back along the ribs, the trunk stays upright."""
    s=S(); s.torso(A(0,0,W(.068,.083)),upright(mix(7,-4,t))); o,R=s.fr['torso']; ends=[]
    for i,m in enumerate((-1,1)):
        s.leg(m,A(m*.092,.832,.088),A(0,.16,1),Z,up=A(0,-1,.16)); h=mix(A(m*.150,.655,.385),A(m*.180,.185,.335),t); n=-X*m; f=unit(A(0,1,-.12)); ax=unit(A(0,.30,1)); s.arm(m,h,None,n,bar=ax,el=ik(s.sho(m),h,UPPER,FORE,A(m*.12,-1,-.80))); ends.append(held(s,120+i,h,-ax))
    a,b=ends; q=lambda m:[A(m*.152,.880,.150),A(m*.140,.928,.150)]; elastic(s,122,[a,*q(-1),*q(1)[::-1],b],1.05)
    mat(s,-.45,1.10,.42); s.head(.02); s.folds(crunch=.4); return s,None

@add('pullapart','band-pull-apart','Aperture con elastico',M(['deltoid-post','trapezius'],['infraspinatus','teres-major','deltoid-lat']),(-28,9,(0,.1,1.),2.0),(-150,10,(0,.1,1.),2.0),down=1.2,low=.45,up=1.9,high=.35)
def pullapart(t):
    """Arms almost straight at shoulder height: they open until the band is in front of the chest, the shoulders stay low."""
    s=S(); stand(s,.13,12,-.01,1); a=np.radians(mix(9,W(80.7,83.6),t)); E=[]
    for i,m in enumerate((-1,1)): d=unit(A(m*np.sin(a),np.cos(a),mix(-.03,-.06,t))); h=s.sho(m)+d*.610; ax=unit(np.cross(Z,d))*m; ax=unit(ax); s.arm(m,h,A(m*.3,-.3,-1),-Z,bar=ax); E.append(held(s,120+i,h,ax))
    elastic(s,122,E,.30); s.head(.0); s.folds(); return s,None

@add('bandchest','band-chest-press','Chest press con elastico',M(['pectoralis'],['deltoid-ant','triceps','serratus']),(-46,8,(0,.1,1.),2.1),(-132,10,(0,.1,1.),2.1),down=1.2,low=.35,up=1.9,high=.35)
def bandchest(t):
    """The band goes round the upper back, under the armpits: the hands start beside the chest and meet the line of the shoulders in front."""
    s=S(); lean=6; s.torso(A(0,-.02,.905),upright(lean)); s.leg(-1,A(-.11,.20,.09),unit(A(-.08,1,0)),Y); toe=unit(A(.12,1,-.42)); s.leg(1,A(.11,-.37,.138),toe,Y,up=A(0,.42,1)); o,R=s.fr['torso']; E=[]; q=t*t*(3-2*t)*.5+t*.5
    for i,m in enumerate((-1,1)):
        d=slerp(slerp(A(m*.62,-.50,-.62),A(m*.62,.40,-.55),q),slerp(A(m*.62,.40,-.55),A(-m*.03,1,-.09),q),q); e=s.sho(m)+d*UPPER; f=unit(A(-m*mix(.16,.05,t),1,mix(.10,-.04,t))); h=e+f*(.606-UPPER); h=h*A(1,1,0)+Z*mix(1.215,1.262,t); s.arm(m,h,A(m*.7,-.3,-1),-Z,bar=X,el=ik(s.sho(m),h,UPPER,FORE,d-f*(d@f))); E.append(held(s,120+i,h,-X*m,.062))
    w=lambda m:[o+R@A(m*x,y,z) for x,y,z in((W(.196,.157)-.030*inked(s),.050,.315),(W(.188,.148)-.030*inked(s),-.030,.305),(W(.155,.118),W(-.093,-.058),.305),(W(.085,.076),W(-.130,-.076),.310))]
    elastic(s,122,[E[0],*w(-1),*w(1)[::-1],E[1]],1.05); s.head(.05); s.folds(); return s,None

@add('bandpress','band-shoulder-press','Shoulder press con elastico',M(['deltoid-ant','deltoid-lat'],['triceps','trapezius','serratus']),(-34,6,(0,0,1.1),2.3),(-146,8,(0,0,1.1),2.3),down=1.3,low=.4,up=2.0,high=.4)
def bandpress(t):
    """The band runs from under the feet, behind the elbows, to the hands: they start at the shoulders and end above them."""
    s=S(); stand(s,.13,12,.0,mix(-1,1,t)); E=[]; B=[]
    for i,m in enumerate((-1,1)): sh=s.sho(m); d=slerp(A(m*.50,.50,-.80),slerp(A(m*.85,.36,.10),A(m*.14,.05,1),t),t); e=sh+d*UPPER; h=e+unit(A(-m*.16*np.sin(np.pi*t)+m*mix(-.09,.0,t),mix(-.16,-.02,t),1))*(W(.626,.612)-UPPER); s.arm(m,h,A(m*.6,.6,-1),Y,el=e); B.append(e-Y*.070+X*m*.030); E.append(held(s,120+i,h,X*m))
    a,p,q,b=under(*E,y=-.045,x=.205); elastic(s,122,[a,B[0],p,q,B[1],b],2.6); s.head(.04); s.folds(); return s,None

@add('bandlat','band-lateral-raise','Alzate laterali con elastico',M(['deltoid-lat'],['deltoid-ant','deltoid-post','trapezius']),(-22,9,(0,0,.9),2.0),(-158,10,(0,0,.9),2.0),down=1.2,low=.35,up=1.9,high=.35)
def bandlat(t):
    """Standing on the band: the arms rise a little in front of the body, up to the height of the shoulders."""
    s=S(); stand(s,.13,12,.0,2); a=np.radians(mix(13,87,t)); E=[]
    for i,m in enumerate((-1,1)): d=unit(A(m*np.sin(a),mix(.10,.26,t),-np.cos(a))); n=unit(np.cross(Y,d))*m; n=unit(-A(m*np.cos(a),0,np.sin(a))); n=unit(n-d*(n@d)); ax=unit(np.cross(d,n)); ax=ax*np.sign(ax@-Y); h=s.sho(m)+d*W(.616,.602); s.arm(m,h,A(m*.3,-1,-.1),n,bar=ax); E.append(held(s,120+i,h,ax))
    elastic(s,122,under(*E),1.75); s.head(); s.folds(); return s,None

@add('bandcurl','band-biceps-curl','Curl con elastico',M(['biceps'],['brachialis',FA]),(-38,6,(0,.05,.9),1.95),(-142,8,(0,.05,.9),1.95),down=1.2,low=.35,up=2.0,high=.35)
def bandcurl(t):
    """Standing on the band, palms up: the elbows stay at the sides, only the forearms move."""
    s=S(); stand(s,.13,12,.0,1); a=np.radians(mix(20,132,t)); d=A(0,np.sin(a),-np.cos(a)); n=A(0,np.cos(a),np.sin(a)); w=mix(-5,8,t); E=[]
    for i,m in enumerate((-1,1)): e=s.sho(m)+unit(A(m*.15,.12,-1))*UPPER; h=s.wrist(m,e,d,n,w,X); s.arm(m,h,palm=n,el=e,bend=w); E.append(held(s,120+i,h,X*m,W(.065,.052)))
    elastic(s,122,under(*E,y=.04),2.0); s.head(); s.folds(); return s,None

@add('bandtri','band-overhead-triceps','Estensioni tricipiti sopra la testa con elastico',M(['triceps']),(52,6,(0,-.24,1.06),2.42),(132,8,(0,-.24,1.06),2.42),down=1.2,low=.35,up=1.9,high=.35)
def bandtri(t):
    """The band is fixed low behind the back: the elbows stay beside the head and point forward and up, only the forearms move."""
    s=S(); lean=22; s.torso(A(0,.0,.905),upright(lean)); s.leg(-1,A(-.11,.24,.09),Y,Y); toe=unit(A(.1,1,-.42)); s.leg(1,A(.11,-.365,.138),toe,Y,up=A(0,.42,1)); be=np.radians(30); fl=np.radians(mix(118,8,t)); a=be-fl; E=[]
    for i,m in enumerate((-1,1)): e=s.sho(m)+unit(A(-m*.12,np.sin(be),np.cos(be)))*UPPER; d=unit(A(-m*.16,np.sin(a),np.cos(a))); h=e+d*FORE; n=-X*m; ax=unit(np.cross(d,n)); th=ax*m; s.arm(m,h,palm=n,bar=ax,el=e); E.append(held(s,120+i,h,th))
    post(s,60,0,-1.02,.16,h=.62); p=A(0,-.975,.16); elastic(s,122,[E[0],p-X*.018,p+X*.018,E[1]],2.6); s.head(.10); s.folds(); return s,None

@add('bandsquat','band-squat','Squat con elastico',M([QUAD,GL],['adductors',HAM,ES]),(-42,8,(0,0,.85),2.0),(-138,8,(0,0,.85),2.0),down=2.0,low=.3,up=1.4,high=.4)
def bandsquat(t):
    """The band runs from under the feet, outside the knees, to the hands at the shoulders: hardest at the top, like standing up with a weight."""
    s=S(); lean=mix(3,36,t); s.torso(A(0,mix(.005,-.207,t),mix(.935,.46,t)),upright(lean)); R=s.fr['torso'][1]; o=np.radians(20); E=[]
    for m in(-1,1): toe=A(m*np.sin(o),np.cos(o),0); s.leg(m,A(m*.190,-.055,.09),toe,toe+Z*.02)
    for i,m in enumerate((-1,1)): h=s.sho(m)+R@A(m*(.115+.012*inked(s)),.105+.015*inked(s),.030); s.arm(m,h,R@A(m*.35,.28,-1),R@A(-m*.35,1,0),bar=R@A(1,m*.35,0)); E.append(held(s,120+i,h,R@A(m*1,.35,0)))
    elastic(s,122,under(*E,y=.0,x=W(.262,.285)),2.1); s.head(np.radians(lean)*.55); s.folds(crunch=t); return s,None

@add('bandgm','band-good-morning','Good morning con elastico',M([HAM,GL],[ES,'adductors']),(-58,8,(0,-.05,.86),2.0),(-124,10,(0,-.05,.86),2.0),down=2.0,low=.3,up=1.4,high=.4)
def bandgm(t):
    """The band goes from under the feet round the back of the neck: the hips travel back, knees soft and still, the back keeps its shape."""
    s=S(); lean=mix(3,66,t); hy=mix(.0,-.292,t); ch=mix(.850,.822,t); hz=.09+np.sqrt(ch**2-(hy+.055)**2); s.torso(A(0,hy,hz),upright(lean)); o,R=s.fr['torso']; P=[]
    for m in(-1,1): toe=A(m*.17,1,0); s.leg(m,A(m*.115,-.055,.09),toe,toe)
    f=lambda m:A(m*.115,.085,.012); dr=A(0,-.024,.013) if inked(s) else 0.   # the drawn neck is thicker
    for i,m in enumerate((-1,1)):
        n=o+R@A(m*.098,.030,W(.528,.540)); c=o+R@A(m*W(.118,.112),W(.185,.178),.375); F=f(m); g=c; line=F+(n-F)*((c-F)@unit(n-F)/np.linalg.norm(n-F)); out=(line-c)@R[:,1]; h=c+R[:,1]*max(0,out)
        ax=unit(n-F); s.arm(m,h,R@A(m*.60,-.10,-1),R@A(0,-1,0),bar=ax); P.append([F,h,o+R@A(m*.112,.140,.455),n] if inked(s) else [F,h,n])
    nk=((.091,-.008,W(.558,.566)),(.075,W(-.036,-.040),W(.567,.574)),(.056,-.052,W(.562,.569)),(.030,W(-.060,-.057),W(.562,.566))); back=[o+R@(A(m*x,y,z)+dr) for m,q in((-1,nk),(1,nk[::-1])) for x,y,z in q]; elastic(s,122,[*P[0],*back,*P[1][::-1],P[0][0]],2.7); s.head(np.radians(lean)*.30); s.folds(); return s,None

@add('bandpulldown','band-lat-pulldown','Lat pulldown in ginocchio con elastico',M(['latissimus'],['teres-major',ARMF,'deltoid-post','trapezius']),(18,4,(0,.1,1.1),2.5),(146,6,(0,.1,1.1),2.5),down=1.2,low=.4,up=1.9,high=.35)
def bandpulldown(t):
    """Kneeling in front of a band hung high: the elbows come down beside the ribs, the trunk leans back only a little and stays still."""
    s=S(); s.thinnest=getattr(s,'thinnest',0.)*1.4; zb=2.12; yb=.40; lean=-6; hip=A(0,-.04,W(.037,.039)+.4285); s.torso(hip,upright(lean)); E=[]
    for i,m in enumerate((-1,1)):
        k=hip+A(m*.088,.030,-.4285); s.leg(m,k+A(0,-.4285,.036),unit(A(0,-.927,-.375)),A(0,.6,-1),up=A(0,.375,-.927),kn=k); sh=s.sho(m); d0=unit(A(m*.14,.42,1)); lo=sh+A(m*.130,.095,-.045); h=mix(sh+d0*.624,lo,t)+Y*.03*np.sin(np.pi*t); s.arm(m,h,None,unit(A(0,1,mix(-.25,.05,t))),bar=X,el=ik(sh,h,UPPER,FORE,slerp(A(m*.80,.25,-.55),A(m*.32,.02,-1),t))); E.append(held(s,120+i,h,-X*m))
    top=A(0,yb,zb); elastic(s,122,[E[0],top+A(-.055,-.026,0),top+A(-.05,0,.027),top+A(.05,0,.027),top+A(.055,-.026,0),E[1]],1.35)
    for i,m in enumerate((-1,1)): s.tube(60+i,A(m*.56,yb,0),A(m*.56,yb,zb+.04),.030); s.tube(62+i,A(m*.56,yb-.40,.03),A(m*.56,yb+.40,.03),.030,Z)
    s.cyl(64,A(-.56,yb,zb),A(.56,yb,zb),.0165); s.tube(65,A(-.56,yb+.38,.03),A(.56,yb+.38,.03),.030); mat(s,-.62,.22,.36); s.head(.14*(1-t)+.04); s.folds(); return s,None

@add('bandrot','band-external-rotation','Rotazione esterna con elastico',{'infraspinatus:R':1,'deltoid-post:R':.5},(-24,10,(-.1,0,1.),2.2),(-152,12,(-.1,0,1.),2.2),down=1.4,low=.4,up=2.0,high=.35)
def bandrot(t):
    """The elbow stays at the side, bent to a right angle; only the forearm turns outwards, level with the floor."""
    s=S(); stand(s,.13,12,.0,1); w=np.radians(mix(-48,44,t)); e=s.sho(1)+unit(A(.19,.06,-1))*UPPER; d=A(np.sin(w),np.cos(w),0); h=e+d*FORE; n=A(-np.cos(w),np.sin(w),0); s.arm(1,h,palm=n,bar=Z,el=e); a=held(s,120,h,-Z,side=.0,tail=.050); s.cyl(121,h-Z*.052,h+Z*.052,.0125,.004)
    post(s,60,-1.00,.24,h[2]); p=A(-.963,.24,h[2]); g=h+n*.012; elastic(s,122,[h-Z*.050,g-Z*.050+n*.05,p-Z*.016,p+Z*.016,g+Z*.050+n*.05,h+Z*.050],1.6)
    o,R=s.fr['pelvis']; s.arm(-1,o+R@A(-W(.180,.178),.030,.115),A(-1,-.35,.0),R@A(1,-.1,0),flat=R@A(.25,.75,-.62)); s.head(.0); s.folds(); return s,None

_wx=curve([0,.25,.5,.75,1],[0,1,2,1,0]); DX=.20
@add('bandwalk','lateral-band-walk','Camminata laterale con elastico',M(['gluteus-medius'],[GL,'tensor-fasciae',QUAD]),(-20,8,(.13,0,.8),2.1),(-160,10,(.13,0,.8),2.1),cyclic=True,timeline=[[0,0],[4.4,1]])
def bandwalk(t):
    """Half a squat that never rises: a step to the side, the other foot follows, never closer than the hips; then back the other way."""
    s=S(); t=t%1; u5=lambda q:q**3*(10-15*q+6*q*q); st=lambda a:u5(np.clip((t-a)/.20,0,1)); xr=.13+DX*(st(.02)-st(.77)); xl=-.13+DX*(st(.27)-st(.52)); up=lambda a,b:.050*np.sin(np.pi*np.clip((t-a)/.20,0,1))**2+.050*np.sin(np.pi*np.clip((t-b)/.20,0,1))**2
    c=(xr+xl)/2; shift=.035*(-np.sin(np.pi*np.clip((t-.0)/.24,0,1))**2+np.sin(np.pi*np.clip((t-.25)/.24,0,1))**2+np.sin(np.pi*np.clip((t-.50)/.24,0,1))**2-np.sin(np.pi*np.clip((t-.75)/.24,0,1))**2)
    lean=26; hip=A(c+shift,-.150,.795); R=upright(lean); s.torso(hip,R); o=np.radians(6)
    for m,x,z in((-1,xl,up(.27,.52)),(1,xr,up(.02,.77))): toe=A(m*np.sin(o),np.cos(o),0); s.leg(m,A(x,-.055,.09+z),toe,toe+X*m*(.16+2.1*max(0,xr-xl-.26))+Z*.02)
    q=s.fr['torso'][0]
    for m in(-1,1): s.arm(m,q+R@A(m*.026,.30,.33),R@A(m*.9,-.2,-1),R@A(-m*1,0,0),flat=R@unit(A(-m*.06,.75,.60)))
    C=[]; ax=[]; r=lambda a:inked(s)*np.interp(np.degrees(a),[-90,0,60,90],[.024,.020,.006,0])+np.interp(np.degrees(a),[-90,-67.5,-45,-22.5,0,22.5,45,67.5,90],W([.050,.046,.046,.050,.055,.062,.074,.083,.092],[.068,.062,.059,.058,.059,.060,.064,.074,.084]))   # the skin of the thigh, all round
    for i in(0,1): h,k=s.fr[f'leg{i}'][:2]; C.append(mix(h,k,.80)); ax.append(unit(k-h))
    fw=unit(np.cross(unit(ax[0]+ax[1]),X)); fw=fw if fw[1]>0 else -fw; dn=unit(ax[0]+ax[1]); ring=[C[0]+r(a)*(-X*np.cos(a)+fw*np.sin(a)) for a in np.linspace(-np.pi/2,np.pi/2,9)]+[C[1]+r(a)*(X*np.cos(a)+fw*np.sin(a)) for a in np.linspace(np.pi/2,-np.pi/2,9)]
    for j in range(4): elastic(s,122,[p+dn*(j-1.5)*.008 for p in ring+ring[:1]],1.,.0066)
    s.head(np.radians(lean)*.5); s.folds(crunch=.4); return s,None
