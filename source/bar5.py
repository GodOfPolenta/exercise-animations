# SPDX-License-Identifier: AGPL-3.0-or-later
"""More barbell exercises: pulls, squats and a push press. Written like common.py: one function of t per exercise, 0 = start, 1 = end."""
from legs2 import *
from common import _by,_dy,_lean,_rise,_low
from scipy.interpolate import PchipInterpolator
HD=np.radians

def feet(s,x,out,knee=None):
    o=HD(out); toe=A(np.sin(o),np.cos(o),0)
    for m in(-1,1): d=A(m*toe[0],toe[1],0); s.leg(m,A(m*x,-.055,.09),d,d+Z*.02 if knee is None else unit(A(m*knee,1,0)))

_sb=PchipInterpolator([0,.25,.5,.75,1],[.150,.115,.075,.048,.038])
@add('sldl','stiff-leg-deadlift','Stacco a gambe tese con bilanciere',M([HAM,GL],[ES,'adductors',FA]),(-56,8,(0,-.06,.82),2.15),(-126,10,(0,-.06,.82),2.15),down=2.0,low=.3,up=1.4,high=.4)
def sldl(t):
    """The knees stay almost straight and still; the flat back folds at the hips until the bar is half way down the shins, then comes up."""
    s=S(); lean=mix(3,80,t); hy=mix(-.005,-.275,t); hz=.09+np.sqrt(mix(.853,.846,t)**2-(hy+.055)**2); s.torso(A(0,hy,hz),upright(lean)); feet(s,.105,8,.16)
    sh=s.sho(1); g=.27; by=float(_sb(t)); bar=A(0,by,sh[2]-np.sqrt(ARM_**2-(g-.193)**2-(sh[1]-by)**2)); s.barbell(bar)
    for m in(-1,1): s.arm(m,bar+X*m*g,A(m*.4,-1,0),-Y)
    s.head(HD(lean)*.28); s.folds(); return s,None

def hexbar(s,c,g=.300):
    """Hexagonal bar round the body: centre c, the two handles run front to back at x = +-g."""
    s.barbell(c,inner=.62); s.p=[p for p in s.p if int(p[0])!=26]; P=[c+A(x,y,0) for x,y in((.46,0),(.235,.300),(-.235,.300),(-.46,0),(-.235,-.300),(.235,-.300))]
    for i in range(6): s.rod(120+i,P[i],P[(i+1)%6],.0165)
    q=.300*(.46-g)/(.46-.235)
    for i,m in enumerate((-1,1)): s.rod(126+i,c+A(m*.45,0,0),c+A(m*.625,0,0),.0165); s.rod(128+i,c+A(m*g,-q,0),c+A(m*g,q,0),.0145)
_tl=PchipInterpolator([0,.25,.5,.75,1],[46,45,36,18,0]); _tz=PchipInterpolator([0,.25,.5,.75,1],[0,.115,.235,.340,.385])
@add('trapbar','trap-bar-deadlift','Stacco con trap bar',M([GL,*QUAD],[HAM,ES,'adductors','trapezius',FA]),(-48,9,(0,0,.86),2.2),(-130,12,(0,0,.86),2.2),**UPW)
def trapbar(t):
    """Standing inside the bar, hands at the sides: legs and hips push together, the back keeps its angle until the bar passes the knees."""
    s=S(); lean=float(_tl(t)); R=upright(lean); c=R@A(0,0,.462); g=.300; r=np.sqrt(ARM_**2-(g-.193)**2); hy=mix(.025,.018,t)-c[1]
    zt=.09+np.sqrt(.853**2-.073**2)+.462-r; bz=.225+(zt-.225)*float(_tz(t))/.385   # the bar goes from the floor to where straight arms hold it
    hip=A(0,hy,bz+r-c[2]); s.torso(hip,R); feet(s,.115,10,.28); bar=A(0,s.sho(1)[1],bz); hexbar(s,bar,g)
    for m in(-1,1): s.arm(m,bar+X*m*g,A(m*.2,-1,0),-X*m,bar=Y)
    s.head(HD(max(lean,0))*.4); s.folds(); return s,None

_k0=brentq(lambda t:hinge(_by(t),_dy(t),_lean(t),_low+(.853-_low)*_rise(t)/.293,G)[2]-.465,.05,.9)
@add('rackpull','rack-pull','Rack pull',M([GL,ES,'trapezius'],[HAM,QUAD,'latissimus',FA]),(-52,8,(0,.05,.92),2.4),(-128,10,(0,.05,.92),2.4),**UPW)
def rackpull(t):
    """The upper half of a deadlift: the bar starts on the supports just below the knees, the hips come through until the body is upright."""
    s=S(); u=mix(_k0,1,t); hip,R,bz=hinge(_by(u),_dy(u),_lean(u),_low+(.853-_low)*_rise(u)/.293,G); s.torso(hip,R); bar=A(0,_by(u),bz); s.barbell(bar,inner=.70); feet(s,.115,11,.28)
    for m in(-1,1): s.arm(m,bar+X*m*G,A(m*.4,-1,0),-Y)
    for i,m in enumerate((-1,1)):   # two stands with a flat top, inside the plates
        x=m*.585; y=_by(_k0); s.box(60+i,A(x,y,.465-.0145-.022),np.eye(3),A(.045,.17,.022),.005); s.tube(62+i,A(x,y,.03),A(x,y,.41),.030); s.box(64+i,A(x,y,.018),np.eye(3),A(.055,.26,.018),.005)
    s.head(HD(max(float(_lean(u)),0))*.35); s.folds(); return s,None

_pz=PchipInterpolator([0,.05,.13,.20,.26,.32,.40,.50,.58,1],[0,-.007,-.045,-.085,-.100,-.085,-.040,-.008,0,0]); _pu=PchipInterpolator([0,.22,.30,.38,.46,.55,.64,.73,.82,.91,1],[0,0,.006,.030,.085,.190,.345,.53,.735,.915,1])   # the elbow turns evenly: slow near the shoulders
@add('pushpress','push-press','Push press',M([['deltoid-ant','deltoid-lat'],QUAD],['triceps',GL,'trapezius','serratus']),(-34,6,(0,0,1.10),2.5),(-146,6,(0,0,1.10),2.5),down=1.7,low=.45,up=2.0,high=.4)
def pushpress(t):
    """A short dip with the trunk upright, then the legs drive the bar off the shoulders and the arms finish the press."""
    u=float(_pu(t)); d=float(_pz(t)); s=S(); hz=.935+d; s.torso(A(0,.005+d*.12,hz),upright(float(moves.ohp_lean(u)))); feet(s,.13,14)
    sh=s.sho(1); bar=A(0,float(moves.ohp_y(u)),sh[2]+mix(.040,.612,u)); s.barbell(bar)
    for m in(-1,1): s.arm(m,bar+X*m*.280,A(m*mix(.16,.42,u),mix(.55,.42,u),-1+.5*u),Y)
    b=float(moves.ohp_back(u)); s.head(.02+2.2*b,back=b); s.folds(crunch=-d); return s,None

@add('boxsquat','box-squat','Box squat',M([QUAD,GL],['adductors',HAM,ES]),(-46,9,(0,-.08,.86),2.1),(-130,10,(0,-.08,.86),2.1),down=2.0,low=.6,up=1.3,high=.4)
def boxsquat(t):
    """The hips go far back and sit down on the box without falling on it; the shins stay almost upright, the back stays firm, then he stands up."""
    s=S(); hz=mix(.919,.512,t); hy=mix(.030,-.325,t**.92); Lb,off=.475,W(-.105,-.102); lean=brentq(lambda a:hy+Lb*np.sin(a)+off*np.cos(a)-mix(-.01,.0,t),-.3,1.4); R=rotx(-lean); hip=A(0,hy,hz); s.torso(hip,R); feet(s,.215,24); bar=hip+R@A(0,off,Lb); s.barbell(bar)
    for m in(-1,1): s.arm(m,bar+A(m*.42,0,0),A(m*.25,-.30,-1),R[:,1])
    bt=W(.450,.425); yb=-.415; s.box(42,A(0,yb,bt-.02),np.eye(3),A(.25,.17,.020),.006); s.box(41,A(0,yb,(bt-.04)/2),np.eye(3),A(.225,.145,(bt-.04)/2),.004)
    s.head(lean*.55); s.folds(crunch=t); return s,None

@add('revrow','reverse-grip-barbell-row','Rematore con bilanciere a presa supina',M(['latissimus','trapezius'],['biceps','brachialis','deltoid-post','teres-major',ES]),(-52,8,(0,0,.8),2.1),(-132,16,(0,0,.8),2.1),down=1.1,up=1.8,low=.35,high=.35)
def revrow(t):
    """Palms forward, hands at shoulder width: the trunk stays still and the elbows pass close to the body, the bar comes to the navel."""
    s=S(); a=55; R=upright(a); hip=A(0,-.255,.09+np.sqrt(.800**2-.20**2)); s.torso(hip,R); g=.225; sh=s.sho(1); feet(s,.120,11,.25)
    b0=A(0,sh[1]-.03,sh[2]-np.sqrt(ARM_**2-(g-.193)**2-.03**2)); b1=(hip+R@A(0,W(.172,.160),.120))*A(0,1,1); bar=mix(b0,b1,t)+Y*W(.036,.018)*np.sin(np.pi*t); s.barbell(bar)
    for m in(-1,1): s.arm(m,bar+X*m*g,R@A(m*W(.34,.22),-1,-.35),unit(mix(Y,R[:,1]*.4+Y,t)))
    s.head(HD(a)*.35); s.folds(); return s,None

@add('zercher','zercher-squat','Zercher squat',M([QUAD,GL],['adductors',ES,'biceps','soleus']),(-40,8,(0,0,.85),2.0),(-138,8,(0,0,.85),2.0),down=2.0,low=.3,up=1.3,high=.4)
def zercher(t):
    """The bar lies in the bend of the elbows, close to the belly, fists up: a deep squat with the trunk more upright than with the bar on the back."""
    s=S(); hy=mix(-.045,-.265,t); u,f=.262,W(.205,.190); lean=brentq(lambda a:hy+u*np.sin(a)+f*np.cos(a)-mix(.145,.040,t),-.5,.85); R=rotx(-lean); hip=A(0,hy,mix(.925,.470,t)); s.torso(hip,R); bar=hip+R@A(0,f,u); s.barbell(bar); feet(s,.200,26)
    for m in(-1,1):
        sh=s.sho(m); v=bar+R@A(m*.225,-.035,-.030)-sh; e=sh+unit(v)*UPPER; h=e+R@unit(A(-m*.42,.60,.86))*FORE; s.arm(m,h,None,R@unit(A(0,-.75,.55)),bar=R@unit(A(1,0,m*.35)),el=e)
    s.head(lean*.5); s.folds(crunch=t); return s,None
