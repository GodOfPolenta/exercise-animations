# SPDX-License-Identifier: AGPL-3.0-or-later
"""Corrections found by looking at every exercise with the 3D man: the movement stays that of moves.py, single numbers change so that bars and hands do not enter the thicker body."""
from sculpt import WOMAN
import inspect,re,moves
SRC={}
from scipy.interpolate import PchipInterpolator
_p=[0,.10,.17,.33,.62,.70,.80,.92]; _v=[15,2,0,0,-42,-38,-8,14]
moves.WALK=PchipInterpolator([p+k for k in(-1,0,1) for p in _p],_v*3)
def patch(n,*subs):
    f=getattr(moves,n); src=SRC.get(n) or inspect.getsource(f); src=src[src.index('def '):]
    for a,b in subs: assert a in src,(n,a); src=src.replace(a,b)
    SRC[n]=src; ns=vars(moves); exec(src,ns); ns[n].__dict__.update(f.__dict__)
def install():
    # foot of the walk: belt speed on the ground, a smooth swing that meets the belt again at the same speed, no kinks in the roll of the foot
    patch('walk',("""        if p<.62:
            y=mix(.32,-.36,p/.62); pit=np.interp(p,[0,.08,.36,.62],[16,0,0,-42])
        else: v=(p-.62)/.38; e=v*v*(3-2*v); y=mix(-.36,.32,e); pit=np.interp(v,[0,.45,.8,1],[-42,-14,10,16])
        lift=0 if p<.62 else .055*np.sin(np.pi*(p-.62)/.38);""","""        pit=float(WALK(p))
        if p<.62: y=mix(.32,-.36,p/.62)
        else: v=(p-.62)/.38; g=-.68/.62*.38; y=(2*v**3-3*v*v+1)*-.36+(v**3-2*v*v+v)*g+(3*v*v-2*v**3)*.32+(v**3-v*v)*g
        lift=0 if p<.62 else .055*np.sin(np.pi*((p-.62)/.38)**.85)**2;"""))
    patch('lunge',('lift=.10*np.sin(np.pi*min(t/.75,1)); q=np.clip(t/.75,0,1)','q=np.clip(t/.86,0,1); q=q*q*(3-2*q); lift=.085*np.sin(np.pi*q)**2'))
    patch('rdl',('by=mix(.115,-.015,t)','by=mix(.153,-.015,t)'))
    patch('hipthrust',('r=.20)','r=.225)'),('bar=hip+R@A(0,.158,.015)','bar=hip+R@A(0,'+('mix(.172,.140,min(1,2*t))' if WOMAN else 'mix(.172,.160,t)')+',mix(.062,.015,min(1,t*1.3)))'))
    patch('pulldown',('ch=o+R@A(0,.135,.415)','ch=o+R@A(0,.166,.415)'))
    patch('lmrow',('toe=A(m*.2,1,0); s.leg(m,A(m*.21,-.08,.09),toe,toe)','toe=unit(A(m*.42,1,0)); s.leg(m,A(m*.31,-.08,.09),toe,unit(A(m*.75,1,0)))'))
    patch('sideplank',('q=o+R@A(-.155,.045,.10)','q=o+R@A(-.186,.030,.110)'),('flat=R@A(.35,.55,-.75)','flat=R@A(.16,.55,-.75)'))
    # the hips sit in the corner of the bench whatever the angle of the backrest: seat under the glutes, backrest against the back
    sit=lambda p,q:(f'adjustable_bench(s,hip-{p}*.125-b*.10,b',f'adjustable_bench(s,hip-{p}*.110+b*((.110*{p}[2]-.104)/b[2]),b')
    patch('jchest',('-.55+.2*t,mix(eh,-.62,t)),d)','-.55+.2*t,mix(eh,-.62,t)),unit(d*.25-Rt[:,2]))'))   # the palm looks towards the feet all the way
    patch('jchest',('s.head(.30)','s.head(.04)'))   # head resting on the pad, eyes to the ceiling
    patch('jchest',sit('f','')); patch('jleg',tuple(q.replace('-.104','-.068') for q in sit('Rt[:,1]','')))
    patch('jchest',('rack(s,py-1.1,py)','rack(s,py-.92,py)')); patch('jshoulder',('rack(s,py+1.1,py)','rack(s,py+.92,py)')); patch('jrow',('rack(s,py+1.1,py)','rack(s,py+.92,py)'))
    patch('walk',('A(.36,.03,.13)','A(.376,.034,.13)'),('b1=A(m*.33,.86,1.30)','b1=A(m*.33,.866,1.275)'),('b1-Z*.10','b1-Z*.075'))
    patch('landmine',('s=Scene(); q=2*t-1','s=Scene(); s.grip_r=.0215; q=2*t-1'),('B(L+.05),.025','B(L+.075),.0215'),('m*.8,-.1,-1),R@A(-m,.10,.25)','m*.8,-.1,-1),R@A(-m,.10,.25)'))
    patch('legcurl',('A(m*.156,.70,top-.050),A(m*1,.1,-.75),A(-m*.4,0,1),bar=Y','A(m*.166,.62,top-.040),A(m*1,-.2,-.35),A(-m,0,.05),flat=A(0,1,-.30)'))
    patch('backext',('s=Scene(); q=','s=Scene(); s.grip_r=.018; q='),('s.arm(m,c+R@A(-m*.075,.042+.040*i,.035-.05*i),R@A(m*.8,.25,-.9),-R[:,1],flat=R@A(-m*.95,0,.25))','s.arm(m,c+R@A(m*.150,0,-.03),R@A(m*.8,-.15,-.9),R@A(-m,0,0),bar=R@A(m*.15,0,1))'))
    # gear: neutral 80 cm handle on the lat machine, big plates on the landmine, back extension without a plate
    patch('pulldown',('rod3(s,(90,90,90),[bar-X*.52-Z*.07,bar-X*.36,bar+X*.36,bar+X*.52-Z*.07],.0145)',"rod3(s,(90,90,90,90),[bar-X*.355-Z*.055,bar-X*.19-Z*.05,bar,bar+X*.19-Z*.05,bar+X*.355-Z*.055],.0135); [(s.cyl(97+j,bar+X*u*.385-Y*.075,bar+X*u*.385+Y*.075,.0155,.004),s.cone(100+j,bar+X*u*.350-Z*.055,bar+X*u*.385-Y*.066,.012,.012)) for j,u in enumerate((-1,1))]"),
        ('s.arm(m,bar+X*m*.345,A(m*.55,-.35,-1),Y)','s.arm(m,bar+X*m*.385,A(m*.55,-.35,-1),-X*m,bar=Y)'))
    patch('landmine',('s.disc(29,B(L-.295),d,.018,.115)','s.disc(29,B(L-.285),d,.030,.225); s.disc(64,B(L-.222),d,.022,.225)'))
    patch('backext',('s.disc(90,c,R[:,1],.017,.165)','None'),('s.arm(m,c+R@A(m*.150,0,-.03),R@A(m*.8,-.15,-.9),R@A(-m,0,0),bar=R@A(m*.15,0,1))','s.arm(m,o+R@A(-m*.105,.138+.030*i,.425-.035*i),R@A(m*.55,.10,-1),-R[:,1],flat=R@A(-m*.72,-.42,.60))'))
    # joint angles compared with published biomechanics (biomeccanica.md): really straight arms, fuller ranges
    patch('bench',('g=.352','g=.325'),('[.0,.603]','[.0,.607]'))
    patch('squat',('hy=.052-.312*t','hy=.052-.292*t'))
    patch('rdl',('.619**2','.6235**2'))
    patch('ohp',('mix(.055,.612,t)','mix(.055,.620,t)'))
    patch('legraise',('zb-.612','zb-.619'))
    patch('jshoulder',('-.607','-.622')); patch('jrow',('-.607','-.622')); patch('jchest',('-.605','-.621'))
    patch('lunge',('A(m*.05,.02,-.615)','A(m*.05,.02,-.6205)'))
    patch('calf',('A(m*.05,.03,-.612)','A(m*.05,.02,-.6205)'),('mix(-20,38,t)','mix(-13,38,t)'),('.853**2','mix(.8575,.856,t)**2'))
    patch('latraise',('d=A(m*np.sin(a),.10,-np.cos(a))','d=A(m*np.sin(a),mix(.10,.36,t),-np.cos(a))'),('mix(.16,.32,t)','mix(.16,.52,t)'))
    patch('cablelat',('d*mix(.585,.612,t)','d*.617'),('a1=A(.985,.16,-.03)','a1=A(.95,.34,-.03)'))
    patch('hipthrust',('mix(36,0,t)','mix(42,0,t)'))
    patch('jleg',('-u*.045','+u*.02'),('py=.60;','py=.68;'),('-.825,','-.838,'),('-.60,-.5','-.62,-.5'),('+u*.03,np','+u*.06,np'))
    patch('pullup',('drop=mix(.608,','drop=mix(.6165,'))
    patch('cablecrunch',('h=c+Hh@A(m*.150,.075,-.02); d=unit(j-h); s.arm(m,h,R@A(m*.35,.8,-.9),-X*m,bar=d)','h=c+Hh@A(m*.145,.085,-.03); d=unit(j-h); from_=ik(s.sho(m),h,UPPER,FORE,R@A(m*.45,1,.05)); f_=unit(h-from_); d=unit(Hh@A(0,.30,1)); d=unit(d-f_*(f_@d)); s.arm(m,h,palm=-X*m,bar=d,el=from_)'))
    patch('landmine',('-40*q-7*','-54*q-7*'),('x=.36*','x=.33*'),('s.grip_r=.0215','s.grip_r=.0215; s.tilt=.55'))
