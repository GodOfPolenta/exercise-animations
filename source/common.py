# SPDX-License-Identifier: AGPL-3.0-or-later
"""Popular exercises that any gym or home can do: barbell, dumbbells, a bench, the floor. Written like more.py: one function of t per exercise, 0 = start, 1 = end."""
from scipy.interpolate import PchipInterpolator as curve
from scipy.optimize import brentq
from more import *
UPW=dict(down=1.2,low=.35,up=1.9,high=.35)   # the effort comes first, the way back is slower
ARM_=.6225   # shoulder to grip with a straight, not locked, arm

def hinge(by,dy,lean,legs,g):
    """Hips and bar height of a pull with straight arms. by: bar in front of the ankle line, dy: shoulder relative to the bar, legs: hip to ankle distance."""
    R=upright(lean); c=(R@A(0,0,.462)); hy=by+dy-c[1]; hz=.09+np.sqrt(legs**2-(hy+.055)**2); return A(0,hy,hz),R,hz+c[2]-np.sqrt(ARM_**2-dy**2-(g-.193)**2)
_lean=curve([0,.22,.45,.75,1],[57,56,46,19,-1]); _dy=curve([0,.4,1],[.035,.02,-.150]); _by=curve([0,.45,1],[.078,.080,.122]); _rise=curve([0,.25,.5,1],[0,.13,.232,.293]); G=.275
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

@add('pushup','push-up','Piegamenti sulle braccia',M(['pectoralis','triceps'],['deltoid-ant','serratus','rectus-abdominis']),(-62,10,(0,-.5,.3),2.1),(-118,26,(0,-.5,.3),2.1),down=1.6,low=.25,up=1.2,high=.35)
def pushup(t):
    """One straight line from head to heels; hands under the shoulders, elbows about 45 degrees from the trunk."""
    s=S(); L=.462+.8595; p=np.radians(66); toe=A(0,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); q=.015*Z-toe*.13+up*.09; z=mix(.576,.215,t)   # the feet do not move: the body turns about the ankles
    an=A(0,-np.sqrt(L*L-(.576-q[2])**2),q[2]); i_=np.arcsin((z-an[2])/L); zc=A(0,np.cos(i_),np.sin(i_)); fr=A(0,np.sin(i_),-np.cos(i_)); R=np.stack([X,fr,zc],1); s.torso(an+zc*.8595,R)
    for m in(-1,1): s.leg(m,an+X*m*.088,toe,fr,up=up); s.arm(m,A(m*.262,.035,.026),A(m*.75,-1,.25),-Z,flat=unit(A(m*.05,1,0)))
    mat(s,-1.50,.30); s.head(.16); s.folds(); return s,None

@add('incdb','incline-dumbbell-press','Panca inclinata con manubri',M(['pectoralis','deltoid-ant'],['triceps','deltoid-lat','serratus']),(-54,14,(0,0,.8),2.0),(-118,12,(0,0,.8),2.0))
def incdb(t):
    """Backrest at 30 degrees; elbows about 50 degrees from the trunk, forearms upright under the weights all the way."""
    s=S(); Rt=upright(30-90); hip=A(0,0,.565); s.torso(hip,Rt); f=Rt[:,1]; b=Rt[:,2]; q=t*t*(3-2*t)*.5+t*.5; q=1-q
    for m in(-1,1):
        s.leg(m,A(m*.22,.50,.09),unit(A(m*.25,1,0)),A(m*.2,.8,1)); d=slerp(A(m*.10,.02,1),slerp(A(m*.6,.30,.45),A(m*.68,.42,-.52),q),q)
        e=s.sho(m)+unit(d)*UPPER; w=unit(A(-m*.10*np.sin(np.pi*q)-m*.03,.0,1)); h=e+w*(ARM_-UPPER); s.arm(m,h,A(m*.7,.4,-1),Y,el=e); s.dumbbell(110+5*(m>0),h,X)
    moves.adjustable_bench(s,hip-f*.110+b*((.110*Rt[2,1]-.104)/b[2]),b,.42,.80); s.head(.04); s.folds(crunch=.2); return s,None

@add('goblet','goblet-squat','Goblet squat',M([QUAD,GL],['adductors',HAM,ES,'deltoid-ant']),(-38,8,(0,0,.8),1.9),(-142,8,(0,0,.8),1.9))
def goblet(t):
    """The dumbbell stays upright against the chest, the trunk more upright than with a bar; the knees follow the toes."""
    s=S(); s.relaxed=True; lean=mix(2,21,t); hip=A(0,mix(.0,-.235,t),mix(.935,.43,t)); R=upright(lean); s.torso(hip,R); o=np.radians(27); c=hip+R@A(0,.232,.330)
    for m in(-1,1): toe=A(m*np.sin(o),np.cos(o),0); s.leg(m,A(m*.185,-.055,.09),toe,toe+Z*.02)
    ax=R[:,2]; s.dumbbell(110,c,ax,r=.078)
    for m in(-1,1): s.arm(m,c+ax*.056+R@A(m*.066,-.030,0),R@A(m*.40,-.35,-1),ax,flat=unit(R[:,1]*.9-X*m*.18))   # palms up under the upper head, fingers round its rim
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
    s=S(); stand(s,.12,12,.0,1); a=np.radians(mix(9,134,t)); d=A(0,np.sin(a),-np.cos(a)); up=A(0,np.cos(a),np.sin(a)); q=np.clip(t/.6,0,1); q=q*q*(3-2*q)
    for i,m in enumerate((-1,1)):
        e=s.sho(m)+unit(A(m*.10,.09,-1))*UPPER; c=np.radians(mix(8,84,q)); n=unit(-X*m*np.cos(c)+up*np.sin(c)); ax=unit(np.cross(d,n)); h=e+d*FORE; s.arm(m,h,palm=n,bar=ax,el=e); s.dumbbell(110+5*i,h,ax)
    s.head(); s.folds(); return s,None

@add('dbbench','dumbbell-bench-press','Panca piana con manubri',M(['pectoralis'],['triceps','deltoid-ant','serratus']),(-50,20,(0,-.2,.6),2.0),(-122,24,(0,-.2,.6),2.0))
def dbbench(t):
    """Flat bench, elbows about 55 degrees from the trunk, forearms upright under the weights."""
    s=S(); top=.45; hip=A(0,0,top+.112); s.torso(hip,lying()); s.bench(top,-.80,.10); q=1-(t*t*(3-2*t)*.5+t*.5)
    q=1-q
    for m in(-1,1):
        toe=unit(A(m*.42,1,0)); s.leg(m,A(m*.30,.40,.09),toe,A(m*.25,.6,1)); d=slerp(A(m*.10,.03,1),slerp(A(m*.62,.36,.40),A(m*.72,.50,-.42),q),q)
        e=s.sho(m)+unit(d)*UPPER; h=e+unit(A(-m*.10*np.sin(np.pi*q)-m*.03,.0,1))*(ARM_-UPPER); s.arm(m,h,A(m*.7,.4,-1),Y,el=e); s.dumbbell(110+5*(m>0),h,X)
    s.head(-.20,back=.004); s.folds(); return s,None

@add('shrug','dumbbell-shrug','Scrollate con manubri',M(['trapezius'],[FA]),(-30,8,(0,0,.9),1.95),(-150,10,(0,0,.9),1.95),down=.9,up=1.4,low=.5,high=.35)
def shrug(t):
    """Straight arms: only the shoulders rise, straight towards the ears."""
    s=S(); stand(s,.12,12,.0,2); s.lift=.055*t
    for i,m in enumerate((-1,1)): h=s.sho(m)+A(m*.055,.02,-ARM_+.055*t); s.arm(m,h,A(0,-1,0),-X*m,bar=Y); s.dumbbell(110+5*i,h,Y)
    s.head(); s.folds(); return s,None
