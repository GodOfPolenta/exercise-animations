# SPDX-License-Identifier: AGPL-3.0-or-later
"""Rest-pose sculpt: subdivided MakeHuman body + relief of every muscle, taken from the strands (origin..insertion) of anatomy.py."""
import numpy as np, anatomy, figure
from scipy.spatial import cKDTree
from body import load as load0
A=lambda *a:np.array(a,float); unit=figure.unit
MIX={'universal-male-young-maxmuscle-averageweight':1,'caucasian-male-young':1,'male-young-maxmuscle-averageweight-idealproportions':.6,'stomach-tone-incr':.8,'torso-muscle-pectoral-incr':.8,'torso-muscle-dorsi-incr':1,'pelvis-tone-incr':.5,'torso-vshape-incr':.25,'measure-shoulder-dist-decr':1.,
 **{f'{q}-{k}-muscle-incr':v for q in 'lr' for k,v in(('upperarm',.9),('lowerarm',1.),('upperarm-shoulder',.35),('upperleg',.7),('lowerleg',.7))},'measure-neck-circ-incr':.5,
 }
import os
FACE=os.environ.get('FACE','iris')   # statue: square classical face with marble eyes; iris: the same with real eyes; dummy: no features
LR=lambda **k:{f"{q}-{a.replace('_','-')}":v for q in 'lr' for a,v in k.items()}
MIX.update({'head-square':.22,'head-oval':.22,'head-scale-horiz-decr':.22,'head-fat-decr':.15,'head-scale-depth-incr':.1,'chin-width-incr':.30,'chin-prominent-incr':.5,'chin-bones-incr':.62,'chin-height-incr':.2,'chin-cleft-incr':.3,'chin-jaw-drop-incr':.25,
 'forehead-nubian-decr':.15,'eyebrows-trans-down':.40,'eyebrows-trans-forward':.38,'eyebrows-angle-down':.1,'nose-greek-incr':.45,'nose-scale-vert-decr':.25,'nose-width1-decr':.1,'nose-width2-decr':.1,'nose-point-width-incr':.1,'nose-scale-horiz-decr':.10,'nose-hump-incr':.05,
 'mouth-lowerlip-volume-incr':.35,'mouth-upperlip-volume-incr':.15,'mouth-scale-horiz-incr':.15,'mouth-angles-up':.05,'measure-neck-circ-incr':.55,
 **LR(cheek_bones_incr=.55,cheek_volume_decr=.10,cheek_inner_decr=.35,eye_height1_incr=.12,eye_height2_incr=.16,eye_height3_incr=.12,eye_scale_decr=.0,eye_eyefold_down=.06,eye_corner2_up=.12,eye_bag_decr=.3,ear_wing_decr=.3)})
MAN=MIX; WOMAN=os.environ.get('MODEL')=='woman'; SCALE=1.; SFX='-woman' if WOMAN else ''   # her own joints, speeds and windows
if WOMAN:   # an athletic woman; limb lengths set so that the bones measure like the man's, because movements and gear are drawn around them
    SCALE=1.07; MIX={'universal-female-young-maxmuscle-averageweight':0.75,'universal-female-young-averagemuscle-averageweight':0.25,'female-young-maxmuscle-averageweight-idealproportions':0.6,'female-young-maxmuscle-averageweight-averagecup-maxfirmness':0.35,'measure-upperarm-length-incr':0.06,'measure-lowerarm-length-incr':0.42,'measure-upperleg-height-incr':0.33,'measure-lowerleg-height-incr':0.08,'stomach-tone-incr':0.5,'nipple-point-decr':1,'caucasian-female-young':1,
     'neck-scale-horiz-decr':0.75,'neck-scale-depth-decr':0.45,'mouth-angles-up':0.36,'head-oval':0.3,'head-scale-horiz-decr':0.22,'forehead-temple-decr':0.35,'forehead-scale-vert-decr':0.25,'chin-width-decr':0.1,'chin-bones-decr':0.12,'mouth-lowerlip-volume-incr':0.18,'mouth-upperlip-volume-incr':0.1,'nose-width2-decr':0.2,'nose-volume-decr':0.12,   # an ordinary face: every strong modifier made it look unnatural
     **LR(ear_wing_decr=0.6,eye_scale_incr=0.38,eye_bag_decr=1,cheek_bones_incr=0.12)}
def load(mix):
    if mix is not MAN: return load_woman(mix)
    return load_man(mix)
def load_woman(mix,LIPS=.6):   # LIPS: how far the lips close
    V,G,J=load0(mix); Q,_,m=load0(MAN); body=np.unique(np.array(G['body'])); P=Q[body]; w=np.clip(1-(P[:,0]/.040)**8,0,1)*(P[:,1]>.140); lo=P[:,2]<.7508; V[body,2]+=LIPS*w*np.where(lo,.0022*np.exp(-((P[:,2]-.7497)/.0045)**2),-.0024*np.exp(-((P[:,2]-.7525)/.0050)**2)); dz=np.mean([m[q+'-ankle'][2]-SCALE*J[q+'-ankle'][2] for q in 'lr']); f=lambda P:P*SCALE+A(0,0,dz); return f(V),G,{k:f(v) for k,v in J.items()}
def load_man(mix):
    """Base body, then real arm girths: the forearm of the base mesh is too thin towards the wrist (12-14 cm around, a real one is about 17)."""
    V,G,J=load0(mix); body=np.unique(np.array(G['body']))
    for q in 'lr':
        e,w,k=J[q+'-elbow'],J[q+'-hand'],J[q+'-finger-3-1']; d=unit(w-e); L=np.linalg.norm(w-e); P=V[body]; f=(P-e)@d/L; r=P-e-np.outer(f*L,d); near=(np.linalg.norm(r,axis=1)<.085)&(f>-.70)&(f<1.6)
        s=np.interp(f,(-.62,-.45,-.28,-.12,.02,.2,.4,.6,.8,.95,1.1,1.45),(1,1.02,1.02,.98,.98,1.10,1.15,1.22,1.27,1.24,1.12,1.)); s=.25*np.interp(f-.05,*(FX_:=((-.62,-.45,-.28,-.12,.02,.2,.4,.6,.8,.95,1.1,1.45),(1,1.02,1.02,.98,.98,1.10,1.15,1.22,1.27,1.24,1.12,1.))))+.5*s+.25*np.interp(f+.05,*FX_); V[body]=np.where(near[:,None],P+r*(s-1)[:,None],P)
        # upper arm: full biceps and triceps, thickest in the middle, slim at the elbow
        h=J[q+'-shoulder']; d=unit(e-h); L=np.linalg.norm(e-h); P=V[body]; f=(P-h)@d/L; r=P-h-np.outer(f*L,d); n=np.linalg.norm(r,axis=1); on=np.clip((.095-n)/.02,0,1)*(np.sign(P[:,0])==np.sign(h[0])); V[body]=P+r*(on*(np.interp(f,(.15,.28,.40,.52,.64,.76,.88,1.),(1,1.04,1.10,1.135,1.13,1.08,1.02,1))-1))[:,None]
    # closed lips
    P=V[body]; w=np.clip(1-(P[:,0]/.034)**6,0,1)*(P[:,1]>.150); lo=P[:,2]<.7508; V[body,2]+=w*np.where(lo,.0022*np.exp(-((P[:,2]-.7497)/.0045)**2),-.0024*np.exp(-((P[:,2]-.7525)/.0050)**2))
    if FACE=='dummy': faceless(V,G,body)
    return V,G,J
def faceless(V,G,body):
    """The head of the body withdraws inside the smooth head of egg()."""
    ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); c=A(0,.045,.815); P=V[body]; w=ss(P[:,2]+1.2*np.clip(P[:,1]-.03,-.02,.09),.752,.785); V[body]=c+(P-c)*(1-.38*w)[:,None]
def egg(n=96):
    """Head of a mannequin: skull and jaw melted together, a hint of brow and nose, no eyes, no mouth, no ears. Vertices and faces."""
    E=lambda P,c,r:(np.sqrt((((P-A(*c))/A(*r))**2).sum(1))-1)*min(r)
    def f(P):
        u=P*A(1,1,1); d=[E(u,(0,.036,.856),(.0745,.0985,.0890)),E(u,(0,.092,.764),(.0520,.0610,.0600)),E(u,(0,.062,.790),(.0660,.0640,.0600)),E(u,(0,.131,.733),(.0270,.0260,.0240))]; k=.030; q=d[0]
        for e in d[1:]: h=np.clip(.5+.5*(q-e)/k,0,1); q=q*(1-h)+e*h-k*h*(1-h)
        x,z=P[:,0],P[:,2]; fr=np.clip((P[:,1]-.09)/.03,0,1); g=lambda v,s:np.exp(-(v/s)**2)
        return q-fr*(.0125*g(x,.0100)*np.clip((.832-z)/.034,0,1)**1.3*np.clip((z-.779)/.006,0,1)+.0030*g(z-.838,.012)*g(x,.045)-.0050*g(abs(x)-.029,.017)*g(z-.816,.014)+.0022*g(x,.020)*g(z-.740,.012))
    c=A(0,.05,.82); th=np.linspace(0,np.pi,n); ph=np.linspace(0,2*np.pi,2*n,endpoint=False); T,H=np.meshgrid(th,ph,indexing='ij'); D=np.stack([np.sin(T)*np.sin(H),np.sin(T)*np.cos(H),np.cos(T)],2).reshape(-1,3); lo=np.zeros(len(D)); hi=np.full(len(D),.25)
    for _ in range(26): m=(lo+hi)/2; k=f(c+D*m[:,None])<0; lo=np.where(k,m,lo); hi=np.where(k,hi,m)
    m=2*n; F=[(a*m+b,(a+1)*m+b,(a+1)*m+(b+1)%m,a*m+(b+1)%m) for a in range(n-1) for b in range(m)]; return c+D*lo[:,None],F
class Rec:
    """Mixin that records what the solver knows and the body needs."""
    bend0=0.   # wrist angle used by exercises that do not give one
    def __init__(s): super().__init__(); s.foot={}; s.toeb={}; s.hand_={}; s._pole={}
    def hand(s,m,i,g,hand,wr,n,fu,pk,flat): s.hand_[i]=dict(c=hand,n=n,fu=fu,pk=pk,flat=flat is not None,rel=s.relaxed and flat is not None); super().hand(m,i,g,hand,wr,n,fu,pk,flat)
    def arm_body(s,m,i,g,sh,el,wr,u,f,n,pk,pole): s._pole[i]=pole; super().arm_body(m,i,g,sh,el,wr,u,f,n,pk,pole)
    def wrist(s,m,el,d,n,ang,bar):
        """Centre of the grip when the forearm points along d and the wrist bends by ang degrees (+ towards the palm)."""
        fu,n1=s.bent(d,n,ang,bar); return el+d*.257+fu*.078+n1*.012
    def bent(s,d,n,ang,bar): b=unit(bar); fu=unit(d-b*(d@b)); n=np.cross(b,fu)*(1 if np.cross(b,fu)@n>0 else -1); a=np.radians(ang); return fu*np.cos(a)+n*np.sin(a),n*np.cos(a)-fu*np.sin(a)
    tilt=.19; tab=None; now=0.   # joints.json: elbow position and forearm turn of each exercise, smooth over the whole movement
    SW=np.arange(-40,40.1,1.25); PR0=-98.   # elbow positions that are tried around the line from shoulder to hand; offset of a neutral forearm
    def arm(s,m,hand,pole=None,palm=None,bar=A(1,0,0),el=None,flat=None,bend=None):
        """A closed hand turns with its bar, so the forearm must stay about square to the bar (a wrist gives 15-20 degrees sideways) and the palm cannot turn further than radius and ulna let it. Where the exercise leaves the elbow free, it goes where both are respected."""
        bend=s.bend0 if bend is None else bend
        if s.out: hand=np.array(hand,float)+A(m*s.out,0,0)
        if flat is not None: return super().arm(m,hand,pole,palm,bar,el,flat)
        from figure import ik,UPPER,FORE
        i=0 if m<0 else 1; sh=s.sho(m); hand=np.array(hand,float); free=el is None; el=ik(sh,hand,UPPER,FORE,pole) if free else el; B=unit(bar)
        def solve(el):
            fu,n=s.bent(unit(hand-el),palm,0,bar)
            for _ in range(4): f=unit(hand-fu*.078-n*.012-el) if _ else unit(hand-el); fu,n=s.bent(f,palm,bend,bar)
            f=unit(hand-fu*.078-n*.012-el); return f,fu,n
        def turned(f,n,el):   # degrees of pronation (+) or supination from the neutral grip
            h=np.cross(el-sh,f); q=np.linalg.norm(h)/np.linalg.norm(el-sh)
            if q<.12: return 0.,q
            h=unit(h); nn=unit(n-f*(n@f)); c=np.cross(f,h); return np.degrees(np.arctan2(nn@h,nn@c))*m,q
        if free:
            a=unit(hand-sh); r=el-sh; K=[]; E=[]; tb=s.tab[i]['w'] if s.tab and i in s.tab and 'w' in s.tab[i] else None
            for w in (s.SW if tb is None else [float(np.interp(s.now,np.linspace(0,1,len(tb)),tb))]):
                c=np.radians(w); e=sh+r*np.cos(c)+np.cross(a,r)*np.sin(c)+a*(a@r)*(1-np.cos(c)); f,fu,n=solve(e); dv=np.degrees(np.arcsin(np.clip(f@B,-1,1))); tw,q=turned(f,n,e)
                k=(max(0,abs(dv)-8)/10)**2+(max(0,abs(s.neutral(tw))-65)/15)**2*min(1,q*1.6)+(w/22)**2
                K.append(k); E.append(e)
            el=E[int(np.argmin(K))]; s.costs=getattr(s,'costs',{}); s.costs[i]=np.array(K)
        f,fu,n=solve(el); pk=-np.cross(fu,n)*m; dv=np.arcsin(np.clip(f@pk,-1,1)); d=np.clip(dv*.6,-s.tilt,s.tilt); fu,pk=fu*np.cos(d)+pk*np.sin(d),pk*np.cos(d)-fu*np.sin(d)   # the bar may lie a little slanted in the fist
        s.dbg=getattr(s,'dbg',{}); s.dbg[i]=(np.degrees(dv-d),turned(f,n,el)[0])
        wr=hand-fu*.078-n*.012; f=unit(wr-el); s.fr[f'arm{i}']=(sh,el,wr,n); s.arm_body(m,i,11+i,sh,el,wr,unit(el-sh),f,n,pk,pole); s.hand(m,i,11+i,hand,wr,n,fu,pk,None); s.hand_[i]['bar']=B; return el
    out=0.   # hands this much further from the body: her hips are wider than her shoulders ask for
    def dumbbell(s,g,c,ax,**k): super().dumbbell(g,np.array(c,float)+A(np.sign(c[0])*s.out,0,0),ax,**k)
    def neutral(s,a): a=a-s.PR0; return (a+180)%360-180
    def ezbar(s,c,N,r=.115,half=.018,inner=.40,sleeve=.20):
        """EZ curl bar: centre c, bends in the plane of x and N; the outer grips rise 22 degrees towards N."""
        X=A(1,0,0); s.barbell(c,r=r,half=half,inner=inner,sleeve=sleeve); s.p=[p for p in s.p if int(p[0])!=26]
        h=[(-.41,0),(-.335,0),(-.278,.031),(-.125,-.031),(-.055,.012),(.055,.012),(.125,-.031),(.278,.031),(.335,0),(.41,0)]; s.ez=[c+X*a+N*b for a,b in h]
    def hinge(s,i,e,w,sh): p=s._pole[i]; p=-s.fr['torso'][1][:,1] if p is None else p; return unit(np.cross(unit(p),unit(w-sh)))
    def shoe(s,m,i,ankle,toe,up):
        gz=ankle-up*.09; N=s.floor if s.floor is not None else A(0,0,1); w=1. if s.floor is not None else np.clip((.075-(gz+toe*.13)[2]+getattr(s,'deck',0.))/.03,0,1); bn=0.
        if up@N>.2: bn=w*np.clip(np.arcsin(np.clip(-toe@N,-1,1)),0,1.1)
        elif up@N<-.5: bn=.5*np.clip((.14-ankle[2])/.05,0,1)
        s.foot[i]=(ankle,toe,up); s.toeb[i]=bn; super().shoe(m,i,ankle,toe,up)
class RA(Rec,anatomy.Anat):
    def pad_(s,name,c,R,rad,ax,box=False): super().pad_(name,c,R,rad,ax,box); s.mus[s.n-1]['pad']=(np.array(c),np.array(R),np.array(rad),4. if box else 2.)
def rest_anat(J):
    """The strand man standing in the rest pose of the body."""
    s=RA(); hip=(J['l-upper-leg']+J['r-upper-leg'])/2; sh=(J['l-shoulder']+J['r-shoulder'])/2
    up=unit(sh-hip); X=A(1,0,0); R=np.stack([X,np.cross(up,X),up],1); figure.SHO[:]=(abs(J['r-shoulder'][0]),0,np.linalg.norm(sh-hip)); s.torso(hip,R)
    for m,q in((-1,'l'),(1,'r')):
        toe=unit(J[q+'-foot-2']-J[q+'-ankle']); toe[2]=0; s.leg(m,J[q+'-ankle'],unit(toe),A(0,1,0),kn=J[q+'-knee'])
        el,wr=J[q+'-elbow'],J[q+'-hand']; k=J[q+'-finger-3-1']; f=unit(k-wr); side=J[q+'-finger-2-1']-J[q+'-finger-5-1']; n=unit(np.cross(f,side))*(-m); n=n if n@A(-m,0,-1)>0 else -n   # palm looks in and down
        s.arm(m,wr+f*.055+n*.004,None,n,flat=f,el=el)
    s.head(0.); return s
def relief(P,N,s,skin=None):
    """Per vertex: displacement along the normal, id of the muscle under the skin, how much of a muscle there is."""
    ids=[];S=[]
    for g,q in s.mus.items():
        pts=np.concatenate([p for p,_ in q['poly']]); r=np.concatenate([w for _,w in q['poly']]); r=np.interp(np.linspace(0,1,len(pts)),np.linspace(0,1,len(r)),r) if len(r)!=len(pts) else r
        d,i=cKDTree(pts).query(P,k=4,distance_upper_bound=.12); i=np.minimum(i,len(r)-1); S.append(np.min(np.where(np.isfinite(d),d,.2)-r[i],1)); ids.append(g)
    S=np.stack(S,1); o=np.argsort(S,1)[:,:2]; a=np.arange(len(P)); s1,s2=S[a,o[:,0]],S[a,o[:,1]]; pres=np.clip((.040-s1)/.022,0,1); gap=s2-s1
    return np.array(ids)[o[:,0]],np.array(ids)[o[:,1]],gap,pres,s1
