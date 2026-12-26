# SPDX-License-Identifier: AGPL-3.0-or-later
"""Fourth round of corrections, after six independent reviewers of technique and biomechanics looked at all 73 exercises. Applied after common.py and rings.py."""
import moves
from fixes2 import patch
from views import V as VW
def ease(a,b,t): q=min(1,max(0,(t-a)/(b-a))); return q*q*(3-2*q)
moves.ease4=ease
def tempo(n,down,up,low,high):   # seconds from t=0 to 1, from 1 to 0, pause at 1, pause at 0
    a=high; b=a+down; c=b+low; getattr(moves,n).timeline=[[0,0],[a,0],[b,1],[c,1],[round(c+up,3),0]]
def install():
    # forearms nearly upright at the bottom: the hands are beside the chest, not in front of the shoulders
    patch('pushup',('A(m*.262,.035,.026)','A(m*.262,-.045,.026)'),('mix(.576,.215,t)','mix(.560,.215,t)'))
    patch('diamond',('A(m*.078,-.075,.026)','A(m*.078,-.150,.026)'),('mix(z0,.235,t)','mix(z0-.022,.235,t)'))
    # rings: elbows along the body, straps outside the arms, not too deep
    patch('ringpush',('H+.205','H+.275'),('z0=H+.600','z0=H+.612'),('A(m*.55,-1,.25)','A(m*.15,-1,.25)'),('(.33,.0)','(.43,.0)'))
    patch('ringdip',('mix(.262,.285,t)','mix(.255,.245,t)'),('(.36,.02)','(.40,.02)'),('mix(.620,.370,t)','mix(.620,.385,t)'),('mix(.01,.12,t)','mix(.01,.19,t)'))
    patch('dip',('A(m*.300,.02,zb)','A(m*.262,.02,zb)'),('station(s,.50,-1,out=.15)','station(s,.50,-1,out=.15,gd=.262)'),('mix(.620,.365,t)','mix(.620,.380,t)'),('mix(.02,.125,t)','mix(.02,.185,t)'))
    patch('ringrow',('b[2]*.075','b[2]*.165'))
    # rows stop when the upper arm is just past the trunk
    patch('dbrow',('hip+R@A(.262,.075,.165)','hip+R@A(.262,.200,.215)'))
    patch('chinup',('mix(.590,.115,t)','mix(.614,.115,t)'))
    # the dumbbell rests against the breastbone
    patch('goblet',('A(0,.232,.330)','A(0,.260,.335)'))
    # step first with the hips high, then straight down
    patch('fwdlunge',('q=ease(0,.84,t); hy=mix(0,.445,t); hz=mix(.94,.545,t**1.25)','E5=lambda a,b:(lambda u:u**3*(10-15*u+6*u*u))(np.clip((t-a)/(b-a),0,1)); q=E5(0,.66); hy=mix(0,.445,E5(0,.92)); r_=mix(.842,.836,E5(0,.5)); hz=mix(.09+np.sqrt(r_**2-(hy+.055)**2),.545,E5(.40,1.))'),('np.radians(mix(0,50,t))','np.radians(mix(0,50,E5(.12,.95)))'),('.015*t)','.015*E5(.12,.95))'))
    patch('split',('M.mix(.80,.525,t)','M.mix(.845,.525,t)'))
    # hips higher than in a squat at the start
    patch('hipthrust',('mix(42,0,t)','mix(42,-2,t)'))
    patch('sapd',('mix(.642,.606,t*t*(3-2*t))','mix(.638,.618,t)'))
    patch('ezcurl',('mix(16,136,t)','mix(24,136,t)'),('A(m*.05,.12,-1)','A(m*.05,.155,-1)'))
    # wrists in line with the forearms
    patch('skull',('w=mix(-6,4,t)','w=mix(-6,24,t)'))
    patch('walk',('.17+.895+bob','.17+.922+bob'),('bob=.012*np.cos(4*np.pi*(t-.08))','bob=.004*np.cos(4*np.pi*(t-.30))'))
    patch('rower',('mix(.500,.835,leg)','mix(.500,.850,leg)'),('hz=.610','hz=.578+.036*ease(.20,.70,t)'),('hy-.01,.492','hy+.015,.506'),('hy-.01,.452','hy+.015,.458'))
    tempo('onearmtri',1.9,1.3,.35,.3); tempo('rower',1.0,2.0,.2,.2)
    # the way against gravity is quicker than the way back; these four had it the wrong way round (t=0 is the bottom)
    for n in('hammer','latraise','incdb','dbpress'): tempo(n,1.2,1.9,.35,.35)
    # every repetition of the overhead press starts and ends with the bar on the front of the shoulders; it goes round the chin, the head makes room
    from sculpt import WOMAN; from scipy.interpolate import PchipInterpolator as P_
    moves.ohp_y=P_([0,.10,.24,.42,.62,.82,1],[.050 if WOMAN else .070,.086,.102,.103,.078,.034,0]); moves.ohp_lean=P_([0,.30,.70,1],[-5,-6,-1,1]); moves.ohp_back=P_([0,.20,.42,.75,1],[.022,.036,.034,.006,0])
    patch('ohp',('-3*(1-t)+1*t','float(ohp_lean(t))'),('mix(.055,.620,t)','mix(.040,.612,t)'),('mix(.155,.0,np.clip((t-.45)/.55,0,1)**1.3)','float(ohp_y(t))'),('mix(.75,.42,t)','mix(.55,.42,t)'),('s.head(.02,back=.02*(1-t))','s.head(.02+2.2*float(ohp_back(t)),back=float(ohp_back(t)))'))
    tempo('ohp',1.3,2.0,.45,.4); tempo('jshoulder',1.2,1.8,.4,.5); tempo('jchest',1.2,1.8,.45,.5)
    for n in('pullup','pullupbar','closepulldown','csrow','pushdown','barpush','preacher'):   # as long a pause where the muscle is short as where it is long
        d,u=[round(b[0]-a[0],3) for a,b in zip(getattr(moves,n).timeline,getattr(moves,n).timeline[1:])][1::2]; tempo(n,d,u,.35,.35)
    tempo('deadbug',1.9,1.5,.65,.5); tempo('hipthrust',1.2,1.9,.55,.35); tempo('lmrow',1.1,1.9,.35,.35)
    # 21s: a half from the bottom, a half to the top, then a whole curl without a stop
    T=[[0,0]]
    for d,x in((.4,0),(.8,.5),(.2,.5),(1.1,0),(.2,0),(.8,.5),(.2,.5),(.8,1),(.2,1),(1.1,.5),(.2,.5),(1.1,0),(.3,0),(1.2,1),(.3,1),(2.0,0)): T.append([round(T[-1][0]+d,3),x])
    moves.curl21.timeline=T
    # long ways need more time, or they look like a swing
    tempo('legraise',1.6,2.3,.35,.35); tempo('sapd',1.5,2.1,.35,.35); tempo('fwdlunge',2.2,1.6,.25,.5); tempo('lunge',2.2,1.6,.25,.5)
    c=lambda n,**k: VW.__setitem__(n,({**VW[n][0],**{a.replace('_','-'):b for a,b in k.items()}},)+VW[n][1:])
    c('hipthrust',vastus_lateralis=.5,vastus_medialis=.5,rectus_femoris=.5); c('birddog',rectus_abdominis=.5,obliques=.5)
