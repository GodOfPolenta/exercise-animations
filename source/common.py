# SPDX-License-Identifier: AGPL-3.0-or-later
"""Popular exercises that any gym or home can do: barbell, dumbbells, a bench, the floor. Written like more.py: one function of t per exercise, 0 = start, 1 = end."""
from scipy.interpolate import PchipInterpolator as curve
from scipy.optimize import brentq
from more import *
from sculpt import WOMAN
UPW=dict(down=1.2,low=.35,up=1.9,high=.35)   # the effort comes first, the way back is slower
ARM_=.6225   # shoulder to grip with a straight, not locked, arm

def hinge(by,dy,lean,legs,g):
    """Hips and bar height of a pull with straight arms. by: bar in front of the ankle line, dy: shoulder relative to the bar, legs: hip to ankle distance."""
    R=upright(lean); c=(R@A(0,0,.462)); hy=by+dy-c[1]; hz=.09+np.sqrt(legs**2-(hy+.055)**2); return A(0,hy,hz),R,hz+c[2]-np.sqrt(ARM_**2-dy**2-(g-.193)**2)
_lean=curve([0,.22,.45,.75,1],[68,65,51,20,-1]); _dy=curve([0,.4,1],[.035,.02,-.150]); _by=curve([0,.45,1],[.078,.080,.122]); _rise=curve([0,.25,.5,1],[0,.13,.232,.293]); G=.275
_low=brentq(lambda q:hinge(_by(0),_dy(0),_lean(0),q,G)[2]-.225,.40,.80)
@add('deadlift','deadlift','Stacco da terra',M([GL,HAM,ES],[QUAD,'trapezius','adductors',FA]),(-52,8,(0,0,.86),2.1),(-128,10,(0,0,.86),2.1),**UPW)
def deadlift(t):
    """From the floor: the back keeps its angle until the bar passes the knee, then the hips come through. The bar stays against the legs."""
    s=S(); hip,R,bz=hinge(_by(t),_dy(t),_lean(t),_low+(.853-_low)*_rise(t)/.293,G); s.torso(hip,R); bar=A(0,_by(t),bz); s.barbell(bar)
    for m in(-1,1): toe=unit(A(m*.2,1,0)); s.leg(m,A(m*.115,-.055,.09),toe,unit(A(m*.28,1,0))); s.arm(m,bar+X*m*G,A(m*.4,-1,0),-Y)
    s.head(np.radians(max(_lean(t),0))*.35); s.folds(); s.info=dict(bar=bar,hip=hip,knee=s.fr['leg1'][1]); return s,None

@add('bbrow','barbell-row','Rematore con bilanciere',M(['latissimus','trapezius'],['deltoid-post','teres-major','infraspinatus',ARMF,ES]),(-52,8,(0,0,.8),2.1),(-132,16,(0,0,.8),2.1),down=1.1,up=1.8,low=.35,high=.35)
def bbrow(t):
    """The trunk stays still at about 55 degrees; the bar goes from under the shoulders to the lower ribs."""
    s=S(); R=upright(56); hip=A(0,-.335,.09+np.sqrt(.795**2-.28**2)); s.torso(hip,R); g=.30; sh=s.sho(1)
    for m in(-1,1): toe=unit(A(m*.2,1,0)); s.leg(m,A(m*.125,-.055,.09),toe,unit(A(m*.25,1,0)))
    b0=A(0,sh[1]-.02,sh[2]-np.sqrt(ARM_**2-(g-.193)**2-.02**2)); b1=(hip+R@A(0,.172,.205))*A(0,1,1); bar=mix(b0,b1,t); s.barbell(bar)
    for m in(-1,1): s.arm(m,bar+X*m*g,R@A(m*.55,-1,-.25),unit(mix(-Y,-R[:,1]*.5-Y,t)))
    s.head(np.radians(56)*.35); s.folds(); return s,None

@add('dbrow','one-arm-dumbbell-row','Rematore con manubrio a un braccio',{'latissimus:R':1,'trapezius:R':1,'teres-major:R':.5,'deltoid-post:R':.5,'infraspinatus:R':.5,'biceps:R':.5,'brachialis:R':.5},(48,10,(0,.1,.7),2.0),(118,22,(0,.1,.7),2.0),down=1.1,up=1.8,low=.35,high=.35)
def dbrow(t):
    """Left knee and left hand on the bench, back flat; the right elbow travels towards the hip."""
    s=S(); top=.415; R=upright(75); hip=A(.10,-.02,.905); s.torso(hip,R); s.bench(top,-.42,.72)
    s.leg(-1,A(.012,-.44,top+.052),unit(A(0,-.927,-.375)),A(0,.6,-1),up=A(0,.375,-.927)); s.leg(1,A(.27,-.12,.09),unit(A(.18,1,0)),A(.2,1,0))
    sl,sr=s.sho(-1),s.sho(1); s.arm(-1,A(sl[0]-.005,sl[1]+.045,top+.023),A(-.35,-1,0),-Z-Y*.12,flat=unit(Y-Z*.12))
    h=mix(sr+A(.012,.0,-ARM_),hip+R@A(.262,.075,.165),t)+Y*.025*np.sin(np.pi*t); s.arm(1,h,R@A(.16,-1,-.25),-X,bar=Y); s.dumbbell(110,h,Y); s.head(.28); s.folds(); return s,None

@add('pushup','push-up','Piegamenti sulle braccia',M(['pectoralis'],['triceps','deltoid-ant','serratus','rectus-abdominis']),(-62,10,(0,-.5,.3),2.1),(-118,26,(0,-.5,.3),2.1),down=1.6,low=.25,up=1.2,high=.35)
def pushup(t):
    """One straight line from head to heels; hands under the shoulders, elbows about 45 degrees from the trunk."""
    s=S(); L=.462+.8595; p=np.radians(66); toe=A(0,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); q=.015*Z-toe*.13+up*.09; z=mix(.576,.215,t)   # the feet do not move: the body turns about the ankles
    an=A(0,-np.sqrt(L*L-(.576-q[2])**2),q[2]); i_=np.arcsin((z-an[2])/L); zc=A(0,np.cos(i_),np.sin(i_)); fr=A(0,np.sin(i_),-np.cos(i_)); R=np.stack([X,fr,zc],1); s.torso(an+zc*.8595,R)
    for m in(-1,1): s.leg(m,an+X*m*.088,toe,fr,up=up); s.arm(m,A(m*.262,.035,.026),A(m*.75,-1,.25),-Z,flat=unit(A(m*.05,1,0)))
    mat(s,-1.50,.30); s.head(.16); s.folds(); return s,None

@add('incdb','incline-dumbbell-press','Panca inclinata con manubri',M(['pectoralis'],['deltoid-ant','triceps']),(-54,14,(0,0,.8),2.0),(-118,12,(0,0,.8),2.0))
def incdb(t):
    """Backrest at 30 degrees; elbows about 50 degrees from the trunk, forearms upright under the weights all the way."""
    s=S(); Rt=upright(30-90); hip=A(0,0,.565); s.torso(hip,Rt); f=Rt[:,1]; b=Rt[:,2]; q=t*t*(3-2*t)*.5+t*.5; q=1-q
    for m in(-1,1):
        s.leg(m,A(m*.22,.50,.09),unit(A(m*.25,1,0)),A(m*.2,.8,1)); d=slerp(A(m*.10,.02,1),slerp(A(m*.6,.30,.45),A(m*.68,.42,-.52),q),q)
        e=s.sho(m)+unit(d)*UPPER; w=unit(A(-m*.10*np.sin(np.pi*q)-m*.03,.0,1)); h=e+w*(ARM_-UPPER); s.arm(m,h,A(m*.7,.4,-1),Y,el=e); s.dumbbell(110+5*(m>0),h,X)
    moves.adjustable_bench(s,hip-f*.110+b*((.110*Rt[2,1]-.104)/b[2]),b,.42,.80); s.head(-.04,back=.03); s.folds(crunch=.2); return s,None

@add('goblet','goblet-squat','Goblet squat',M([QUAD,GL],['adductors',HAM,ES,'deltoid-ant']),(-38,8,(0,0,.8),1.9),(-142,8,(0,0,.8),1.9))
def goblet(t):
    """The dumbbell stays upright against the chest, the trunk more upright than with a bar; the knees follow the toes."""
    s=S(); s.relaxed=True; lean=mix(2,21,t); hip=A(0,mix(.0,-.235,t),mix(.935,.43,t)); R=upright(lean); s.torso(hip,R); o=np.radians(27); c=hip+R@A(0,.232,.330)
    for m in(-1,1): toe=A(m*np.sin(o),np.cos(o),0); s.leg(m,A(m*.185,-.055,.09),toe,toe+Z*.02)
    ax=R[:,2]; s.dumbbell(110,c,ax,r=.078)
    for m in(-1,1): s.arm(m,c+ax*.056+R@A(m*.066,-.030,0),R@A(m*1.45,-.40,-1),ax,flat=unit(R[:,1]*.9-X*m*.18))   # palms up under the upper head, fingers round its rim
    s.head(np.radians(lean)*.5); s.folds(crunch=t); return s,None

@add('bbcurl','barbell-curl','Curl con bilanciere',M(['biceps'],['brachialis',FA]),(-34,6,(0,.05,.9),1.95),(-146,8,(0,.05,.9),1.95),down=1.2,up=2.0,low=.3,high=.35)
def bbcurl(t):
    """Elbows still at the sides, palms up; the forearms stop before they are upright."""
    s=S(); stand(s,.13,12,.0,1); a=np.radians(mix(16,136,t)); d=A(0,np.sin(a),-np.cos(a)); n=A(0,np.cos(a),np.sin(a)); w=mix(-6,8,t); H=[]
    for m in(-1,1): e=s.sho(m)+unit(A(m*.05,.12,-1))*UPPER; h=s.wrist(m,e,d,n,w,X); H.append((e,h))
    for m,(e,h) in zip((-1,1),H): s.arm(m,h,palm=n,el=e,bend=w)
    c=(H[0][1]+H[1][1])/2; s.barbell(A(0,c[1],c[2]),r=.16,half=.022,inner=.60,sleeve=.24); s.head(.0); s.folds(); return s,None

@add('dbcurl','dumbbell-curl','Curl con manubri',M(['biceps'],['brachialis',FA]),(-36,6,(0,.05,.9),1.95),(-140,8,(0,.05,.9),1.95),down=1.2,up=2.0,low=.3,high=.35)
def dbcurl(t):
    """Palms look at the thighs at the bottom and turn up on the way: at the top they face the shoulders."""
    s=S(); stand(s,.12,12,.0,1); a=np.radians(mix(9,134,t)); d=A(0,np.sin(a),-np.cos(a)); up=A(0,np.cos(a),np.sin(a)); q=np.clip((t-.08)/.62,0,1); q=q*q*(3-2*q); d=unit(d); out=.125*(1-t)**2
    for i,m in enumerate((-1,1)):
        f=unit(d+X*m*out); e=s.sho(m)+unit(A(m*.18,.09,-1))*UPPER; c=np.radians(mix(8,84,q)); n=-X*m*np.cos(c)+up*np.sin(c); n=unit(n-f*(n@f)); ax=unit(np.cross(f,n)); h=e+f*FORE; s.arm(m,h,palm=n,bar=ax,el=e); s.dumbbell(110+5*i,h,ax)
    s.head(); s.folds(); return s,None

@add('dbbench','dumbbell-bench-press','Panca piana con manubri',M(['pectoralis'],['triceps','deltoid-ant','serratus']),(-50,20,(0,-.2,.6),2.0),(-122,24,(0,-.2,.6),2.0))
def dbbench(t):
    """Flat bench, elbows about 55 degrees from the trunk, forearms upright under the weights."""
    s=S(); top=.45; hip=A(0,0,top+.112); s.torso(hip,lying()); s.bench(top,-.80,.10); q=1-(t*t*(3-2*t)*.5+t*.5)
    q=1-q
    for m in(-1,1):
        toe=unit(A(m*.42,1,0)); s.leg(m,A(m*.30,.40,.09),toe,A(m*.25,.6,1)); d=slerp(A(m*(.20 if WOMAN else .10),.03,1),slerp(A(m*.62,.36,.40),A(m*.72,.50,-.42),q),q)
        e=s.sho(m)+unit(d)*UPPER; h=e+unit(A(-m*.10*np.sin(np.pi*q)-m*(.0 if WOMAN else .03),.0,1))*(ARM_-UPPER); s.arm(m,h,A(m*.7,.4,-1),Y,el=e); s.dumbbell(110+5*(m>0),h,X)
    s.head(-.20,back=.004); s.folds(); return s,None

@add('shrug','dumbbell-shrug','Scrollate con manubri',M(['trapezius'],[FA]),(-30,8,(0,0,.9),1.95),(-150,10,(0,0,.9),1.95),down=.9,up=1.4,low=.5,high=.35)
def shrug(t):
    """Straight arms: only the shoulders rise, straight towards the ears."""
    s=S(); stand(s,.12,12,.0,2); s.lift=.052*t
    for i,m in enumerate((-1,1)): h=s.sho(m)+A(m*.055,.02,-ARM_); s.arm(m,h,A(0,-1,0),-X*m,bar=Y); s.dumbbell(110+5*i,h,Y)
    s.head(); s.folds(); return s,None

def flexed(q,m,out,fwd,low):
    """Direction of the upper arm of a press: q=1 at the chest, 0 above the shoulder, always on the same smooth arc."""
    return slerp(A(m*.10,.03,1),slerp(A(m*.62,.36,.40),A(m*out,fwd,low),q),q)
@add('incbb','incline-barbell-press','Panca inclinata con bilanciere',M(['pectoralis'],['deltoid-ant','triceps']),(-54,14,(0,0,.8),2.2),(-122,14,(0,0,.8),2.2))
def incbb(t):
    """Backrest at 35 degrees; the bar comes down to the upper chest and ends straight above the shoulders."""
    s=S(); Rt=upright(35-90); hip=A(0,0,.565); s.torso(hip,Rt); f=Rt[:,1]; b=Rt[:,2]; g=.325; sh=s.sho(1)*A(0,1,1); lo=hip+Rt@A(0,.150,.390); hi=sh+A(0,.02,.604); u=1-t
    bar=A(0,lo[1]+(hi[1]-lo[1])*u**.8,mix(hi[2],lo[2],t)); s.barbell(bar)
    for m in(-1,1): s.leg(m,A(m*.24,.50,.09),unit(A(m*.3,1,0)),A(m*.25,.8,1)); s.arm(m,bar+X*m*g,A(m*.62,.45*t+.35*u,-t-.3*u),unit(Y+Z*.25))
    moves.adjustable_bench(s,hip-f*.110+b*((.110*Rt[2,1]-.104)/b[2]),b,.42,.80); s.head(-.04,back=.03); s.folds(crunch=.2); return s,None

@add('cgbench','close-grip-bench-press','Panca piana presa stretta',M(['triceps'],['pectoralis','deltoid-ant']),(-52,22,(0,-.2,.6),2.1),(-124,26,(0,-.2,.6),2.1))
def cgbench(t):
    """Hands at shoulder width, elbows close to the trunk; the bar touches the lower chest."""
    s=S(); top=.45; hip=A(0,0,top+.112); s.torso(hip,lying()); s.bench(top,-.80,.10); sh=s.sho(1); u=1-t; g=.205; bar=A(0,sh[1]+.205*(1-u**.8),sh[2]+mix(.612,.1335,t)); s.barbell(bar)
    for m in(-1,1): toe=unit(A(m*.42,1,0)); s.leg(m,A(m*.30,.40,.09),toe,A(m*.25,.6,1)); s.arm(m,bar+X*m*g,A(m*.34,.80*t+.55*u,-t-.25*u),Y)
    s.head(-.20,back=.004); s.folds(); return s,None

@add('cablefly','cable-fly','Croci ai cavi in piedi',M(['pectoralis'],['deltoid-ant','serratus']),(-16,8,(0,.1,1.05),3.0),(-142,10,(0,.1,1.05),3.0),down=1.2,up=1.9,low=.35,high=.35)
def cablefly(t):
    """The elbows keep the same slight bend: the arms close like a hug, the hands meet in front of the lower chest."""
    s=S(); lean=12; s.torso(A(0,-.02,.915),upright(lean)); s.leg(-1,A(-.10,.22,.09),Y,Y); toe=unit(A(.1,1,-.42)); s.leg(1,A(.10,-.36,.138),toe,Y,up=A(0,.42,1)); o,R=s.fr['torso']; r=.572
    for i,m in enumerate((-1,1)):
        sh=s.sho(m); d0=unit(A(m*.95,-.10,.06)); d1=unit(o+R@A(m*.045,.50,.27)-sh); mid=unit(A(m*.62,.80,-.12)); q=t; d=slerp(slerp(d0,mid,q),slerp(mid,d1,q),q); h=sh+d*r
        pal=slerp(unit(A(-m*.05,1,-.05)),-X*m,q); n=unit(pal-d*(pal@d)); ax=unit(np.cross(d,n)); s.arm(m,h,slerp(A(m*.05,-1,-.12),A(m*1,-.1,-.10),q),n,bar=ax)
        p=column(s,A(m*1.26,.10,0),-X*m,.05+.30*t,1,True,g=60 if m<0 else 124,out=.34,h=1.98); s.cyl(90+i,h-ax*.055,h+ax*.055,.0145); g=unit(p-h); k=h+g*.115; s.cone(92+i,h-ax*.055,k,.006,.006); s.cone(94+i,h+ax*.055,k,.006,.006); s.line(96+i,k,p)
    s.head(.0); s.folds(); return s,None

@add('facepull','face-pull','Face pull',M(['deltoid-post','trapezius'],['infraspinatus','teres-major','deltoid-lat']),(40,8,(0,.3,1.1),2.4),(142,10,(0,.3,1.1),2.4),down=1.2,up=1.9,low=.4,high=.35)
def facepull(t):
    """The rope comes to the face, elbows high and wide, and opens: the hands finish beside the ears."""
    s=S(); stand(s,.14,12,.0,-3); p=column(s,A(0,1.25,0),-Y,.05+.34*t,1,True,out=.45,h=1.78); H=[]
    for i,m in enumerate((-1,1)):
        sh=s.sho(m); a=sh+A(-m*.135,.585,.100); b=sh+A(m*.120,.170,.175); q=t; h=mix(a,b,q)+A(m*.05,0,.02)*np.sin(np.pi*q); f=unit(h-sh); th=unit(mix(A(0,.18,1),A(m*.18,.10,1),q)); s.arm(m,h,slerp(A(m*.7,-.35,-.75),A(m*1,-.55,-.22),q),-X*m,bar=th)
        s.cyl(90+i,h-th*.062,h+th*.05,.0135); s.cyl(92+i,h-th*.078,h-th*.056,.021); H.append(h+th*.05)
    rope(s,H,p,np.sqrt(max(.30**2-(np.linalg.norm(H[0]-H[1])/2)**2,.01))); s.head(.0); s.folds(); return s,None

@add('bulgarian','bulgarian-split-squat','Squat bulgaro',VW['split'][0],(-58,6,(0,-.2,.8),2.0),(-128,8,(0,-.2,.8),2.0))
def bulgarian(t):
    """The back foot rests on a bench by its instep; the weight stays on the whole front foot."""
    s=S(); s.torso(A(0,mix(-.06,-.055,t),mix(.855,.565,t)),upright(mix(6,15,t))); s.leg(-1,A(-.10,.30,.09),unit(A(-.06,1,0)),A(-.08,1,.0)); top=.43
    s.leg(1,A(.10,-.640,top+.052),unit(A(0,-.927,-.375)),A(.03,.8,-1),up=A(0,.375,-.927)); y=-.80
    for i,m in enumerate((-1,1)): h=s.sho(m)+A(m*.075,.015,-.619); s.arm(m,h,A(0,-1,0),-X*m,bar=Y); s.dumbbell(110+5*i,h,Y)
    s.box(40,A(0,y,top-.035),np.eye(3),A(.50,.145,.035),.012); s.tube(41,A(-.42,y,top-.10),A(.42,y,top-.10),.026)
    for i,m in enumerate((-1,1)): s.tube(42+i,A(m*.36,y,top-.10),A(m*.36,y,.03),.028); s.tube(44+i,A(m*.36,y-.21,.03),A(m*.36,y+.21,.03),.03,Z)
    s.head(np.radians(5)); s.folds(); return s,None

@add('fsquat','front-squat','Front squat',M([QUAD],[GL,'adductors',ES,'soleus']),(-40,8,(0,0,.85),2.0),(-140,8,(0,0,.85),2.0))
def fsquat(t):
    """Bar on the front of the shoulders with crossed arms, elbows as high as the bar all the way; the trunk stays more upright than in a back squat."""
    s=S(); hy=mix(-.075,-.255,t); u,f=.530,.102; lean=brentq(lambda a:hy+u*np.sin(a)+f*np.cos(a)-.012,-.5,1.); R=rotx(-lean); hip=A(0,hy,mix(.932,.435,t)); s.torso(hip,R); bar=hip+R@A(0,f,u); s.barbell(bar); o=np.radians(26)
    for m in(-1,1):
        toe=A(m*np.sin(o),np.cos(o),0); s.leg(m,A(m*.18,-.055,.09),toe,toe+Z*.02); k=.030 if m>0 else 0.; e=s.sho(m)+R@unit(A(-m*.05,1,-.06+k))*UPPER; s.arm(m,bar+R@A(-m*.085,.010,.034+k*.6),R@A(m*.2,1,-.2),-R[:,2],flat=R@unit(A(-m*1,-.62,.02)),el=e)
    s.head(lean*.5); s.folds(crunch=t); return s,None

@add('skull','skull-crusher','French press alla panca',M(['triceps']),(-52,20,(0,-.3,.6),1.9),(-122,22,(0,-.3,.6),1.9))
def skull(t):
    """The upper arms lean a little towards the head and stay still; only the elbows open and close. The bar passes just behind the forehead."""
    s=S(); top=.45; hip=A(0,0,top+.112); s.torso(hip,lying()); s.bench(top,-.80,.10); q=np.radians(14); ua=A(0,-np.sin(q),np.cos(q)); a=np.radians(mix(20,124,t)); d=A(0,-np.sin(a),np.cos(a)); N=A(0,np.cos(a),np.sin(a)); w=mix(-6,4,t); wa=np.radians(w); Nb=N*np.cos(wa)-d*np.sin(wa); gx=.205; H={}
    for m in(-1,1):
        toe=unit(A(m*.42,1,0)); s.leg(m,A(m*.30,.40,.09),toe,A(m*.25,.6,1)); e=s.sho(m)+unit(ua+X*m*.03)*UPPER; bar=unit(X*m*np.cos(np.radians(22))+Nb*np.sin(np.radians(22))); h=s.wrist(m,e,d,N,w,bar); d1=unit(A(m*gx-e[0],h[1]-e[1],h[2]-e[2])); n1=unit(N-d1*(N@d1)); H[m]=(e,s.wrist(m,e,d1,n1,w,bar),n1,bar)
    c=(H[1][1]+H[-1][1])/2; c[0]=0
    for m in(-1,1): e,h,n1,bar=H[m]; s.arm(m,h,palm=n1,el=e,bar=bar,bend=w)
    s.ezbar(c,Nb); s.head(-.20,back=.004); s.folds(); return s,None

@add('chinup','chin-up','Trazioni supine',M(['latissimus','biceps'],['teres-major','brachialis','trapezius',FA]),(-7,-4,(0,.2,1.2),2.7),(156,4,(0,.2,1.2),2.7),down=1.2,up=1.9,low=.35,high=.35)
def chinup(t):
    """Palms towards the face, hands at shoulder width; the elbows come down in front of the body."""
    s=S(); zb=2.20; g=.215; lean=mix(-2,-15,t); R=upright(lean); sh=A(0,mix(-.01,-.170,t),zb-mix(.590,.115,t)); s.torso(sh-R@A(0,0,.462),R); hip=s.fr["pelvis"][0]
    for m in(-1,1): s.leg(m,hip+A(m*.07,-.16,-.80),A(0,.55,-1),Y,up=A(0,.6,.8)); s.arm(m,A(m*g,0,zb),A(m*.42,.55,-1),-Y)
    moves.rack(s,0,1.05,2.25,.60,zbar=zb); s.head(mix(.02,.22,t)); s.folds(); return s,None

@add('sapd','straight-arm-pulldown','Pulldown a braccia tese',M(['latissimus'],['teres-major','triceps','deltoid-post']),(44,8,(0,.3,1.05),2.4),(136,10,(0,.3,1.05),2.4),down=1.2,up=1.9,low=.35,high=.35)
def sapd(t):
    """The arms stay almost straight and swing from the shoulders: from eye height to the thighs."""
    s=S(); lean=mix(26,17,t); s.torso(A(0,mix(-.12,-.07,t),.915),upright(lean)); g=.215
    for m in(-1,1): toe=unit(A(m*.2,1,0)); s.leg(m,A(m*.13,-.055,.09),toe,unit(A(m*.2,1,0)))
    a=np.radians(mix(122,14,t)); d=A(0,np.sin(a),-np.cos(a)); n=A(0,-np.cos(a),-np.sin(a)); sh=s.sho(1)*A(0,1,1); bar=sh+d*mix(.642,.606,t*t*(3-2*t)); p=column(s,A(0,1.18,0),-Y,.05+.50*t,1,True,out=.50,h=2.05)
    s.cyl(90,bar-X*.30,bar+X*.30,.0145); u=unit(p-bar); s.cyl(92,bar+u*.012,bar+u*.06,.012); s.line(91,p,bar+u*.05)
    for m in(-1,1): s.arm(m,bar+X*m*g,A(m*1,0,0)-n*.45,n)
    s.head(np.radians(lean)*.4); s.folds(); return s,None

@add('slbridge','single-leg-glute-bridge','Ponte glutei a una gamba',{'gluteus-maximus:R':1,'biceps-femoris:R':.5,'semitendinosus:R':.5,'gluteus-medius:R':.5,'rectus-abdominis':.5},(58,10,(0,0,.3),2.0),(118,14,(0,0,.3),2.0),down=1.1,up=1.7,low=.5,high=.35)
def slbridge(t):
    """Shoulders and one foot on the floor; the hips rise until trunk and raised leg make one line, without arching the back."""
    s=S(); th=np.radians(mix(0,27,t)); zc=A(0,-np.cos(th),-np.sin(th)); fr=A(0,-np.sin(th),np.cos(th)); R=np.stack([X,fr,zc],1); hip=A(0,-.462,.108)-zc*.462; s.torso(hip,R); s.leg(1,A(.10,.40,.09),unit(A(.05,1,0)),A(.05,.1,1))
    ph=np.radians(mix(40,27,t)); u=A(0,np.cos(ph),np.sin(ph)); f=A(0,-np.sin(ph),np.cos(ph)); s.leg(-1,s.fr['pelvis'][0]+s.fr['pelvis'][1]@A(-.088,0,0)+u*.857,unit(f+u*.35),f,up=unit(-u+f*.35))
    for m in(-1,1): q=s.sho(m); s.arm(m,A(m*.32,q[1]+.560,.026),A(m*1,-.1,.2),-Z,flat=unit(A(m*.05,1,0)))
    mat(s,-.95,.95,.42); s.head(mix(.05,-.36,t),neck=A(0,mix(-.022,.012,t),.50),back=mix(.026,-.012,t)); s.folds(); return s,None
