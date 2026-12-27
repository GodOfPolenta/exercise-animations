# SPDX-License-Identifier: AGPL-3.0-or-later
"""Relief and paint of the subdivided body (rest-pose fields), and its material."""
import numpy as np,json,bpy,os; _H=os.path.dirname(os.path.abspath(__file__))+'/'
from scipy.spatial import cKDTree as cKDTree_
R=dict(np.load(_H+'rest-dummy.npz' if __import__('os').environ.get('FACE')=='dummy' else _H+('rest-woman.npz' if __import__('os').environ.get('MODEL')=='woman' else 'rest.npz'))); NM={int(k):v for k,v in json.load(open(_H+'names.json')).items()}
P0=R['PV'].astype(float) if 'PV' in R else R['P']; lab,gap,s1,fib=R['lab'],R['gap'],R['s1'],R['fib']; ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
x,y,z=P0.T; head=ss(z,.680,.735); hand=np.zeros(len(P0)); distal=hand.copy()
from sculpt import load,MIX,MAN,WOMAN
_J=load(MAN)[2]   # with the man's coordinates of every vertex the places below hold for her too
for q_ in 'lr':   # past the wrist, along the forearm
    e_,w_=_J[q_+'-elbow'],_J[q_+'-hand']; f_=(P0-e_)@(w_-e_)/((w_-e_)@(w_-e_)); g_=(np.sign(x)==np.sign(w_[0]))*(abs(x)>.35); hand=np.maximum(hand,ss(f_,.985,1.09)*g_); distal=np.maximum(distal,ss(f_,.66,.86)*g_)
foot=ss(z,-.735,-.775)
_hip=ss(z,-.42,-.30)*ss(-z,-.24,-.16)*.030*(__import__('os').environ.get('SHORTS','0')!='2')   # hips and upper thighs: the skin lies further from the muscle strands there, lines go on all the same
pres=ss(s1-_hip,.040,.016)*(1-head)*(1-hand)*(1-foot)
top=.180+.02*np.clip(y,0,.1)/.1; shF=np.minimum(np.minimum(top-z,z+.095+.10*(abs(x)-.13)),(.30-abs(x))); SW_=__import__('os').environ.get('SHORTS','0')   # 2 shorts, 1 brief, 0 nothing: only muscle, as in an anatomy atlas
if SW_=='1': _t=.115+.045*np.clip(abs(x)/.17,0,1); shF=np.minimum(_t-z,(z+.075-.95*np.clip(abs(x)-.028,0,1))*.72)
if SW_=='0': shF=np.full(len(x),-.05)
if WOMAN and __import__('os').environ.get('CLOTHES')=='1': shF=np.maximum(np.minimum(np.minimum(.195+.026*ss(-y,.0,.05)-z,z+.140+.10*(abs(x)-.13)),.30-abs(x)),np.minimum(np.minimum(z-.360,np.maximum(abs(x)-.082,.515+.35*np.clip(abs(x)-.02,0,1)-z)),np.interp(z,(.36,.47,.53,.585,.63),(.30,.176,.150,.130,.122))-abs(x)))   # CLOTHES=1: sports top and shorts, tight on the skin
sh_=ss(shF,-.003,.003)   # shorts, signed distance
rg=np.random.default_rng(3); tab=rg.uniform(-1,1,4096); lk=lambda u:np.interp(u%4096,np.arange(4096),tab)
warp=.0012*np.sin(x*31+z*23+1)*np.sin(y*37-z*17); fine=.55*lk((fib+warp)/.0032+900)+.45*lk((fib-warp)/.0075+2100)   # irregular strands along the fibres
belly=1-np.exp(-(gap/.017)**2)                                                       # 0 at the edge of a muscle, 1 in the middle
relief=pres*(1-sh_)*(.0068*(1-np.exp(-(gap/.012)**2))-.0034+.00045*fine)+sh_*.0062
S=R['S'].astype(np.float32); ids=R['ids']
for k_ in [i for i,g in enumerate(ids) if NM[int(g)]=='sartorius']: S[:,k_]+=.05*ss(z,-.20,-.14)   # no pale sliver above the thigh muscles
n0=.0025*np.sin(x*1900+y*300)*np.sin(z*900+y*1500); LIP=.7665
# hair: front hairline, temples, round the ears, nape
haS=np.zeros(len(x))
bx=abs(x); brow=np.exp(-((z-(.8235+.012*np.clip((bx-.012)/.025,0,1)-.010*np.clip((bx-.037)/.018,0,1)))/.0032)**2)*ss(bx,.010,.016)*ss(bx,.060,.050)*(y>.09)
SIDE={int(g):('L' if x[lab==g].mean()<0 else 'R') if (lab==g).any() else 'L' for g in ids}
def fields(act):
    """Signed distances (positive inside) of the prime and helper areas."""
    nm=np.array([act.get(f'{NM[int(g)]}:{SIDE[int(g)]}',act.get(NM[int(g)],0)) for g in ids]); big=np.full(len(P0),.5); f=lambda m:S[:,m].min(1) if m.any() else big
    p,h,o=f(nm==1),f((nm>0)&(nm<1)),f(nm==0); lim=lambda q:(.085-q)*.6-.03*(head+hand+foot); g=.1*ss(.10-z,0,.02)*(ss(.016-abs(x),0,.010)*ss(y,-.010,.015)*ss(z,-.012,.006) if WOMAN else ss(.013-abs(x),0,.010)*ss(y,-.030,.0)*ss(z,.004,.026))   # the groin stays grey, less of it on her: the whole inner thigh takes colour
    g=np.maximum(g,.035*ss(-z,.600,.720)*np.isin(name,['soleus','gastrocnemius','peroneus']))   # the calf fades out over its tendon, the same on both legs
    g=np.maximum(g,.1*ss(-z,.660,.740)*(name=='tibialis-anterior'))   # and the shin above the ankle: no patch of colour on the instep
    if WOMAN and act.get('adductors',0)==.5 and not any(k.startswith(('vastus','rectus-f')) for k in act): g=np.maximum(g,.1*ss(R['P'][:,1],-.005,.025)*(name=='adductors'))   # hip extension: only their back part helps, the front one bends the hip
    return np.minimum(np.minimum(o,h)-p,lim(p))-g,np.minimum(np.minimum(o,p)-h,lim(h))-g
groove=np.exp(-(gap/.0045)**2)*pres
along=R['along']; name=np.array([NM[int(g)] for g in lab]); Nr=R['N']
def _tend():
    """Tendons seen under the skin, 0..1: the ends of the muscles that have a long one, then Achilles and patellar tendon."""
    t=np.zeros(len(P0))
    for k,a,b in(('biceps',.80,.90),('triceps',.66,.86),('biceps-femoris',.76,.88),('semitendinosus',.76,.88),('gastrocnemius',.80,.95),('forearm-flexors',.70,.92),('forearm-extensors',.70,.92),('brachioradialis',.66,.86),('tibialis-anterior',.72,.92)): t=np.where(name==k,ss(along,a,b)*(1 if k!='triceps' else ss(gap,.020,.004)*.4+.6),t)
    t=np.where(np.isin(name,['forearm-flexors','forearm-extensors','brachioradialis','tibialis-anterior']),t*(.25+.40*ss(gap,.002,.007)),t)*pres
    for q in 'lr':
        an_,kn_=_J[q+'-ankle'],_J[q+'-knee']; on=np.sign(x)==np.sign(an_[0]); h=np.linspace(-.60,-.775,15); cx=[]
        for h_ in h:
            i=np.where(on&(abs(z-h_)<.008))[0]; j=i[np.argsort(y[i])[:12]]; cx.append(x[j].mean())
        cx=np.convolve(np.pad(cx,2,'edge'),np.ones(5)/5,'valid'); dx=abs(x-np.interp(-z,-h,cx)); w=np.interp(-z,(.60,.70,.775),(.017,.0095,.015)); t=np.maximum(t,on*ss(w-dx,-.004,.004)*ss(-Nr[:,1],.15,.45)*ss(-z,.585,.635)*ss(z,-.785,-.765))
        zz=np.linspace(-.10,.11,15); c=[]
        for h_ in zz: i=np.where(on&(abs(z-kn_[2]-h_)<.006))[0]; j=i[np.argsort(-y[i])[:10]]; c.append(x[j].mean())
        c=np.interp(z-kn_[2],zz,np.convolve(np.pad(c,2,'edge'),np.ones(5)/5,'valid')); fr_=on*ss(Nr[:,1],.15,.5)*(abs(z-kn_[2])<.14); dz=z-kn_[2]
        t=np.maximum(t,fr_*ss(.0125-abs(x-c),-.004,.004)*ss(-dz,.012,.024)*ss(dz,-.088,-.074))                     # patellar tendon
        t=np.maximum(t,fr_*ss(1-np.hypot((x-c)/.024,(dz-.010)/.028),-.12,.12))                                      # kneecap
        t=np.maximum(t,fr_*ss(np.interp(dz,(.02,.10),(.019,.007))-abs(x-c),-.004,.004)*ss(dz,.015,.03)*ss(-dz,-.105,-.085))   # quadriceps tendon
    from scipy.spatial import cKDTree
    _,nn=cKDTree(P0).query(P0,k=9)
    for _ in range(5): t=t[nn].mean(1)
    return t*(1-sh_)
def _near(Q,r):
    """Distance from every vertex to a polyline and position along it."""
    Q=np.array(Q,float); d=np.full(len(P0),9.); a=np.zeros(len(P0)); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]
    for i in range(len(Q)-1): u=Q[i+1]-Q[i]; t=np.clip((P0-Q[i])@u/(u@u),0,1); e=np.linalg.norm(P0-Q[i]-t[:,None]*u,axis=1); m=e<d; d[m]=e[m]; a[m]=(L[i]+t[m]*(L[i+1]-L[i]))/L[-1]
    return d,a
def _cords():
    """Neck muscles up to the skull, jaw, and the tendons on the back of the hands and on the top of the feet: height (m), pale colour 0..1, dark line 0..1."""
    from scipy.spatial import cKDTree
    T=cKDTree(P0); on=lambda q:P0[T.query(np.array(q,float))[1]]; H=np.zeros(len(P0)); C=H.copy(); D=H.copy()
    def cord(Q,r,h,col=0.,dark=.5,n=14,mask=1.,ends=(.06,.94)):
        Q=np.array(Q,float); s_=np.linspace(0,1,len(Q)); q=np.stack([np.interp(np.linspace(0,1,n),s_,Q[:,k]) for k in range(3)],1); q=on(q); q[1:-1]=(q[:-2]+q[1:-1]*2+q[2:])/4; d,a=_near(q,r); e=ss(a,0,ends[0])*ss(-a,-1,-ends[1])*mask; w=np.where(d<3*r,1,0)
        H[:]=np.maximum(H,h*np.exp(-(d/r)**2*1.2)*e*w); C[:]=np.maximum(C,col*ss(r*.75-d,-r*.35,r*.35)*e); D[:]=np.maximum(D,dark*np.exp(-((d-r*1.25)/(r*.38))**2)*e*w)
    for m,q in((-1,'l'),(1,'r')):
        A_=lambda *v:np.array([m*v[0],v[1],v[2]]); sd=np.sign(x)==m
        cord([A_(.070,.012,.778),A_(.062,.035,.735),A_(.042,.062,.685),A_(.013,.075,.628)],.0105,.0058,.0,.85,mask=sd,ends=(.12,.95))      # sternomastoid, to the breastbone
        cord([A_(.066,.018,.735),A_(.062,.036,.680),A_(.052,.056,.632)],.0085,.0034,.0,.60,mask=sd,ends=(.25,.95))                      # its part to the collarbone
        cord([A_(.012,.085,.705),A_(.013,.082,.672),A_(.012,.078,.640)],.0060,.0022,.0,.60,mask=sd,ends=(.2,.85))                       # front of the throat
        cord([A_(.066,.092,.792),A_(.064,.080,.768),A_(.060,.066,.742)],.0125,.0022,.0,.34,mask=sd,ends=(.2,.85))                       # chewing muscle
        w_=_J[q+'-hand']; e_=_J[q+'-elbow']; ax=(w_-e_)/np.linalg.norm(w_-e_); K=[_J[f'{q}-finger-{j}-1'] for j in(2,3,4,5)]; ac=K[0]-K[3]; nd=np.cross(ax,ac); nd/=np.linalg.norm(nd); nd=nd*(1 if nd[2]>0 else -1); back=ss(Nr@nd,.10,.45)*sd
        for j,k_ in enumerate(K): st=w_-ax*.012+ac/np.linalg.norm(ac)*(.009-.006*j); cord([st+nd*.02,st*.5+k_*.5+nd*.02,k_+nd*.016],.0036,.0019,.55,.42,mask=back,ends=(.12,.93))
        a_=_J[q+'-ankle']; up=ss(Nr[:,2]+.45*Nr[:,1],.15,.5)*sd
        for j in(1,2,3,4,5): k_=_J[f'{q}-toe-{j}-1']; st=a_+np.array([m*(-.012+.006*j),.045,.012]); cord([st+[0,.02,.02],st*.5+k_*.5+[0,0,.05],k_+[0,-.004,.02]],.0046 if j==1 else .0036,.0021,.55,.42,mask=up,ends=(.10,.93))
    nn=T.query(P0,k=7)[1]
    for _ in range(2): H=H[nn].mean(1); C=C[nn].mean(1); D=D[nn].mean(1)
    return H,C,D
tendon=_tend(); cordH,cordC,cordD=_cords(); tendon=np.maximum(tendon,cordC); relief=relief+cordH*(1-sh_)-.0008*cordD; relief=relief+.0016*tendon-.0010*tendon*np.clip(-fine,0,1)
# contraction: a muscle that shortens swells in the middle, one that is stretched gets flatter
def lengths(s):
    d={}; [d.setdefault(q['name'],[]).append(np.mean([np.linalg.norm(np.diff(p,axis=0),axis=1).sum() for p,_ in q['poly']])) for q in s.mus.values()]; return d
_occ=np.zeros(len(P0),int); _c={}
for g in sorted(NM): k=NM[g]; _occ[lab==g]=_c.setdefault(k,0); _c[k]+=1
RAD={'biceps':.030,'triceps':.024,'brachialis':.012,'deltoid-ant':.018,'deltoid-lat':.018,'deltoid-post':.018,'pectoralis':.022,'latissimus':.018,'brachioradialis':.016,'forearm-flexors':.012,'forearm-extensors':.012,'rectus-femoris':.022,'vastus-lateralis':.024,'vastus-medialis':.026,'biceps-femoris':.026,'semitendinosus':.024,'gastrocnemius':.026,'soleus':.012,'gluteus-maximus':.030,'trapezius':.012,'infraspinatus':.010,'teres-major':.014,'erector-spinae':.012}
def swell(s,ref):
    L=lengths(s); d=np.zeros(len(P0)); f=s.fr; an=lambda a,b,c:np.arccos(np.clip((b-a)@(c-b)/np.linalg.norm(b-a)/np.linalg.norm(c-b),-1,1)); T_=[]
    # muscles that cross the elbow or knee over the bone: their length follows the joint angle
    el=[an(*f[f'arm{i}'][:3]) for i in(0,1)]; kn=[an(*f[f'leg{i}'][:3]) for i in(0,1)]
    for k,a,r0,arm in(('triceps',el,.45,.022),('vastus-lateralis',kn,.45,.045),('vastus-medialis',kn,.45,.045),('rectus-femoris',kn,.45,.035)):
        for j in range(len(L.get(k,[]))): i=j*2//len(L[k]); L[k][j]=ref[k][j]+(a[i]-r0)*arm+(L[k][j]-ref[k][j])*(k=='rectus-femoris')
    for k,r in RAD.items():
        for j in range(len(ref.get(k,[]))):
            q=np.clip(np.sqrt(ref[k][j]/L[k][j]),.90,1.38)-1; m=(name==k)&(_occ==j); a=along[m]; pk=.52-.10*max(q,0)/.38 if k=='biceps' else .5; w=.34-.10*max(q,0)/.38   # the belly gets shorter and rounder
            d[m]=r*q*np.exp(-((a-pk)/w)**2)*belly[m]*pres[m]*(1-tendon[m])
    return d*(1-sh_)
streak=pres*np.clip(-fine-.05,0,1)*(1.0-.55*belly)
import face
_fn,_F,_X=face.fields(P0); _nn=cKDTree_(P0).query(P0,k=13)[1]
for _ in range(3): _F=_F[_nn].mean(1)
_o=np.argsort(_F,1)[:,:2]; _a=np.arange(len(P0)); fgap=_F[_a,_o[:,1]]-_F[_a,_o[:,0]]; _fx=_X[_a,_o[:,0]]; _k=_o[:,0]; hd_=ss(z,.700,.735)*(1-.0*x)
_ear=ss(np.hypot(y-.030,(z-.815)*.9)-.036,-.004,.004)+(abs(x)<.070); _ear=np.clip(_ear,0,1); _amp=np.array([dict(cap=.12,nose=.2,front=.6,nape=.35,cheek=.6).get(n,1.) for n in _fn])[_k]*hd_*_ear
for _ in range(3): _amp=_amp[_nn].mean(1)
ffine=.55*lk((_fx+warp*.5)/.0019+300)+.45*lk((_fx-warp*.5)/.0046+1500); fgroove=np.exp(-(fgap/.0032)**2)*hd_*_ear; _gw=np.array([[.35 if 'nape' in(a,b) else .45 if 'cheek' in(a,b) else 1. for b in _fn] for a in _fn])[_o[:,0],_o[:,1]]
# cavities (eyelids, nostrils, lips, ears, between the fingers and toes) get darker
def cavity(k,pw):
    i=cKDTree_(P0).query(P0,k=k)[1][:,1:]; c=((P0[i].mean(1)-P0)*Nr).sum(1); d=np.linalg.norm(P0[i]-P0[:,None],axis=2).mean(1); return np.clip(c/d,0,1)**pw
_ck=np.maximum(ss(abs(x),.030,.036)*ss(-z,-.808,-.800),np.maximum(ss(abs(x),.041,.046)*ss(-z,-.832,-.826),.8*ss(abs(x),.013,.018)*ss(-z,-.813,-.807)*ss(z,.786,.792)))*ss(z,.700,.715)*ss(y,.050,.065) if WOMAN else 0; _zone=(1-_ck)*np.maximum(np.maximum(ss(z,.690,.730),ss(-z,.735,.760)),hand); cav=_zone*np.clip(1.9*cavity(17,1.)+1.5*cavity(60,1.),0,.8)
FK=float(__import__('os').environ.get('FK','.06' if WOMAN else '.2'))
relief=relief+FK*_amp*(.0016*(1-np.exp(-(fgap/.0065)**2))-.0009+.00016*ffine)
cav=np.minimum(cav,np.where((z>.735)&(z<.765)&(y>.12),.45,1.))
if WOMAN: cav=cav*(1-.5*ss(z,.803,.808)*ss(-z,-.838,-.832)*(y>.05)); cav=np.minimum(cav,np.where((z>.735)&(z<.765)&(y>.10),.22,1.))   # lighter eye sockets and lips
fshade=(1-.09*head)*(1-.50*FK*fgroove*_gw)*(1-.42*FK*_amp*np.clip(-ffine-.05,0,1))*(1-cav)
def shade(): return fshade*_shade()
def _shade(): return tendon*.9+(1-tendon*.9)*np.clip((1-.52*groove)*(1-pres*.42*(1-belly))*(1-.75*streak)*(1-.30*brow)*(1-.62*cordD),0,1)
glute=np.ones(len(P0)) if WOMAN else ss(-y,-.02,.03)   # colour shows through the shorts only on the back (glutes)
GLm=np.array([NM[int(g)] in('gluteus-maximus','biceps-femoris','semitendinosus') or WOMAN for g in ids])
# short light eyebrows: without them the face looks stern
_u=np.abs(x); _bz=(.8395+.0072*np.sin(np.clip((_u-.012)/.046,0,1)**1.25*np.pi*.80) if WOMAN else .8405+.0036*np.sin(np.clip((_u-.012)/.046,0,1)*np.pi*.72)); _bw=.0050*np.interp(_u,(.010,.018,.040,.058),(.75,1,.8,.35))
_bz=_bz-(.0030+.0012*ss(-_u,-.030,-.012) if WOMAN else 0); _bw=_bw*(.86 if WOMAN else 1); brow=np.exp(-((z-_bz)/_bw)**2)*ss(_u,.010,.015)*ss(-_u,-.060,-.052)*(y>.10); BRW=brow.copy(); fshade=fshade*(1-(.26 if WOMAN else .55)*brow)*(1-(.27 if WOMAN else .16)*ss(-(np.sqrt((x/.0275)**2+((z-.7512)/.0085)**2)-1),-.15,.15)*(y>.12))
# hair modelled like the rest of the body: HAIR=1 quiff with short sides, HAIR=2 the same with a beard as short as the sides
DUMMY=__import__('os').environ.get('FACE')=='dummy'
if DUMMY: _m=ss(z,.745,.775); fshade=fshade*(1-_m)+.91*_m; relief=relief*(1-_m); brow=brow*0
push=np.zeros((len(P0),3)); HV=int(__import__('os').environ.get('HAIR','1' if WOMAN else '2'))
def _hair():
    from hair import line,ear
    global haS,push,relief,fshade
    f,ph=line(P0); f=np.where(f<-.5,-.03,f)
    for _ in range(4): f=f[_nn].mean(1)
    rg=np.random.default_rng(8); dots=rg.uniform(0,1,len(P0)); zone=ss(f,-.0035,.0035)*ss(z,.735,.745)
    edge=.873+.012*ss(-y,.0,.10); top=ss(z,edge,edge+.030)*ss(f,-.001,.007)
    fr=ss(y,.045,.125)*top; h=top*(.010+.017*fr); up=np.array([.10,.10,1.]); d=Nr*(1-.62*fr)[:,None]+up*(.95*fr)[:,None]; d/=np.linalg.norm(d,axis=1,keepdims=True)
    u=x*np.cos(.5)+(y-.02)*np.sin(.5)*.75+.004*np.sin(y*45+x*20); lock=.7*lk(u/.0075+500)+.45*lk((u*1.3-y*.35)/.012+77); strand=.6*lk(u/.0021+1200)+.4*lk((u+y*.05)/.0034+90)
    push=d*(h*(1+.17*lock+.05*strand))[:,None]; relief=relief+(1-top)*zone*.0016
    side=zone*(1-top)*(.50+.28*ss(f,0,.05)+.14*(dots-.5)); tc=.95+.05*np.clip(strand,-1,0)-.17*np.clip(strand+.6*lock,0,1); tt=ss(top,.0,.45)*zone; haS=tt*tc+(1-tt)*zone*(.58+.24*ss(f,0,.05)+.14*(dots-.5))
    if HV>1:
        up_=np.interp(y,(.040,.060,.069,.085,.110,.135,.150,.20),(.832,.830,.803,.777,.759,.763,.7750,.7775)); lo=np.interp(y,(.03,.06,.10,.15),(.762,.742,.716,.700)); b=np.minimum(np.minimum(up_-z,z-lo),(y-.047-.10*np.clip(.79-z,0,.05))*.8)
        lip=(np.sqrt((x/.0275)**2+((z-.7512)/.0098)**2)-1)*.0098; nos=np.hypot(x/1.3,z-.789)-.011; soul=np.where(z<.744,0,.0); b=np.minimum(np.minimum(b,lip+soul),nos)
        b=np.minimum(b,ear(P0)-.0015)
        for _ in range(2): b=b[_nn].mean(1)
        be=ss(b,-.0025,.0045)*(z>.69); beard=be*(.66-.12*ss(z,.752,.775)*ss(-y,-.145,-.10)+.14*(dots-.5)+.10*ss(b,.003,.02)); haS=np.maximum(haS,beard); relief=relief+be*.0014
haS=np.zeros(len(P0)) if DUMMY else globals().get('haS')
BUN=np.array([0,-.030,.934])   # her hair is gathered in a small bun high on the crown: it never touches a bench or a bar
def _tied():
    """Hair combed back into the bun: strands run from the hairline to it, close to the head."""
    global haS,push,relief
    from hair import line
    f,_=line(P0); f=np.where(f<-.5,-.03,f)
    for _ in range(4): f=f[_nn].mean(1)
    c=np.array([0,.030,.850]); a=(BUN-c)/np.linalg.norm(BUN-c); d=P0-c; d/=np.linalg.norm(d,axis=1,keepdims=True); e=np.array([1.,0,0]); q=np.cross(a,e); th=np.arctan2(d@e,d@q); far=np.arccos(np.clip(d@a,-1,1))
    lock=.6*lk(th*13+400)+.4*lk(th*31+900); strand=.6*lk(th*95+1200)+.4*lk(th*61+90); zone=ss(f,-.0025,.0045); near=ss(far,.10,.55)
    push=Nr*0.
    global HF; HF=f; haS=ss(f,-.004,.010)*.94   # dark skin under the strands of strands.py
if HV and not DUMMY: _tied() if WOMAN else _hair()

if WOMAN:
    P0=R['P']; BUNP=P0[np.argsort(np.linalg.norm(R['PV']-BUN,axis=1))[:40]].mean(0); BUN_AT=P0[np.argsort(np.linalg.norm(R['PV']-BUN,axis=1))[:40]]+np.array([0,-.018,.034])   # top of the bun, for the camera windows
    relief=relief*(.62-.36*ss(z,.545,.63)); _nk=1-.55*ss(z,.545,.63); groove=groove*_nk; streak=streak*_nk; pres=pres*(1-.4*ss(z,.545,.63))   # softer relief on her real shape
    RAD={k:v*.72 for k,v in RAD.items()}
