# SPDX-License-Identifier: AGPL-3.0-or-later
"""Anatomical skin: the same joints as Scene, dressed with muscles that run from origin to insertion.
Each muscle keeps its volume, so it thickens when the joints bring its ends together."""
import figure
from figure import *
perp=lambda v,u:v-u*np.dot(v,u)
SKIN_IDS=[7,8,*range(11,23),HEAD,BEARD,HAIR,*range(150,160)]
RIB=(A(0,-.005,.325),A(.136,.096,.19))
class Anat(Scene):
    anat=True; widths=(3.3,1.9,1.5); BASE=1
    def __init__(s): super().__init__(); s.mus={}; s.n=200; s.limb=0
    def side_of(s,q):
        """1 for his right side, -1 for his left: from the limb, or from the chest's own frame, so that it stays the same while the trunk turns."""
        o,Rc=s.fr['torso']; return q['m'] or (1 if (np.mean([l.mean(0) for l,_ in q['poly']],0)-o)@Rc[:,0]>0 else -1)
    def muscle(s,name,strands,r,rest,peak=.5,tip=.3,k=.014,push=None,n=1,sub=1,gain=1.):
        """strands: list of point lists (origin..insertion). r: belly radius at rest length. push: (centre, R, radii) kept clear."""
        g=s.n; s.n+=1; Ls=[]; poly=[]
        P_=[]
        for st in strands:
            p=smooth(st,6) if len(st)>2 else np.linspace(st[0],st[-1],8)
            q=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; P_.append(np.stack([np.interp(np.linspace(0,q[-1],13),q,p[:,j]) for j in range(3)],1))
        if sub>1: P_=[P_[i]+(P_[i+1]-P_[i])*j/sub for i in range(len(P_)-1) for j in range(sub)]+[P_[-1]]
        for p in P_:
            if push is not None:
                c,R,e=push; l=(p-c)@R; f=np.sqrt(((l/e)**2).sum(1)); f=np.maximum(f,1e-6); l=np.where((f<1)[:,None],l/f[:,None],l); p=c+l@R.T
            L=np.linalg.norm(np.diff(p,axis=0),axis=1).sum(); Ls.append(L); rr=r*np.clip((rest/L)**(.5*gain),.80,1.38); v=np.linspace(0,1,13)
            w=np.where(v<peak,v/peak,(1-v)/(1-peak)); prof=rr*(tip+(1-tip)*np.sin(np.pi/2*w)**.9)
            for a in range(12): s.cone(g,p[a],p[a+1],prof[a],prof[a+1],k); s.p[-1][19]=a>0
            poly.append((p,prof))
        s.mus[g]=dict(name=name,m=s.limb,poly=[(np.stack([np.interp(np.linspace(0,12,49),np.arange(13),p[:,j]) for j in range(3)],1),w) for p,w in poly],n=n,c=rest/np.mean(Ls))
        return g
    def pad_(s,name,c,R,rad,ax,box=False):
        g=s.n; s.n+=1; s.box(g,c,R,rad,min(rad)*.92) if box else s.ell(g,c,R,rad); s.mus[g]=dict(name=name,m=s.limb,poly=[(np.linspace(c-ax*.06,c+ax*.06,5),np.full(5,rad[0]))],n=5,c=1.)
    def up(s,x,y,z):
        """Where a muscle starts on the trunk: with raised shoulders the outer end of collarbone and shoulder blade goes up too."""
        return A(x,y,z+s.lift*np.clip((abs(x)-.03)/.12,0,1)*np.clip((z-.36)/.10,0,1))
    def torso(s,hip,R,Rc=None):
        s.limb=0
        Rc=R if Rc is None else Rc; piv=hip+R@A(0,0,.16); ch=piv-Rc@A(0,0,.16); P=lambda *p:hip+R@A(*p); C=lambda *p:ch+Rc@s.up(*p); s.fr['pelvis']=(hip,R); s.fr['torso']=(ch,Rc)
        M=frame(R[:,2]+Rc[:,2],R[:,1]+Rc[:,1]); g=s.BASE
        s.ell(g,C(0,-.005,.325),Rc,(.134,.094,.185)); s.ell(g,piv,M,(.099,.078,.13),.05); s.ell(g,P(0,-.004,.040),R,(.118,.078,.078),.05); s.ell(g,P(0,.006,-.026),R,(.046,.054,.034),.05)
        s.cone(g,C(0,-.02,.47),C(0,-.018,.55),.050,.046,.05); [s.cone(g,C(.03*m,.03,.482),C(.165*m,-.005,.505),.013,.013,.02) for m in(-1,1)]
        s.cone(g,C(0,-.090,.26),C(0,-.092,.46),.0165,.0165,.02); s.cone(g,C(0,-.092,.46),C(0,-.070,.545),.0165,.013,.02); [s.cone(g,C(.100*q,.050,.365),C(.114*q,.030,.275),.030,.026,.03) for q in(-1,1)]   # spine: closes the groove between the two sides
        rib=(C(*RIB[0]),Rc,RIB[1]+.008)
        for m in(-1,1):
            for j,(z,h,x,w) in enumerate(((.262,.0275,.0355,.0365),(.2100,.0265,.0345,.0350),(.1585,.0265,.0335,.0340))):
                T,B=(C,Rc) if z>=.16 else (P,R); ry=np.array([[np.cos(.13*m),0,np.sin(.13*m)],[0,1,0],[-np.sin(.13*m),0,np.cos(.13*m)]])
                s.pad_('rectus-abdominis',T(x*m,(.094,.097,.096)[j]-.012,z),B@ry@rotx(.08*(1.5-j)),(w,.021,h),B[:,2],True)
            s.muscle('rectus-abdominis',[[P(.0320*m,.078,.128),P(.0310*m,.080,.085),P(.0240*m,.074,max(.030,getattr(s,'low',0.)+.02)),P(.0140*m,.062,getattr(s,'low',-.022))]],.0345,.16,peak=.22,tip=.55,n=6)
            s.muscle('obliques',[[C(.116*m,.052,.275),C(.094*m,.079,.225),C(.070*m,.087,.185)],[C(.125*m,.034,.262),C(.103*m,.066,.19),P(.067*m,.084,.130)],[C(.129*m,.010,.245),C(.110*m,.045,.16),P(.068*m,.080,.075)],[C(.127*m,-.018,.23),C(.112*m,.018,.14),P(.090*m,.064,.052)],[C(.118*m,-.045,.215),P(.110*m,-.010,.13),P(.111*m,.030,.070)],[C(.104*m,-.064,.20),P(.104*m,-.036,.13),P(.110*m,-.010,.092)]],.0180,.18,k=.026,tip=.72,sub=2)
            for j,z in enumerate((.345,.312,.280)): s.pad_('serratus',C((.128-.004*j)*m,.040-.008*j,z),Rc@rotx(-.7),(.020,.042,.0135),Rc[:,1])
            s.muscle('trapezius',[[C(.003*m,-.052,.595),C(.055*m,-.045,.545),C(.158*m,-.012,.512)],[C(.002*m,-.080,.535),C(.07*m,-.065,.525),C(.160*m,-.030,.508)],[C(.002*m,-.097,.475),C(.08*m,-.088,.485),C(.145*m,-.050,.495)],[C(.002*m,-.108,.40),C(.055*m,-.105,.43),C(.115*m,-.078,.475)],[C(.003*m,-.107,.30),C(.035*m,-.112,.38),C(.090*m,-.090,.462)]],.0175,.16,k=.02,tip=.65,sub=2)
            s.muscle('erector-spinae',[[P(.022*m,-.078,.02),P(.025*m,-.090,.12),C(.026*m,-.097,.22),C(.024*m,-.097,.32)]],.0285,.30,tip=.75,n=6)
            s.muscle('infraspinatus',[[C(.045*m,-.098,.42),C(.10*m,-.094,.43),C(.165*m,-.040,.455)],[C(.055*m,-.100,.375),C(.105*m,-.098,.39),C(.165*m,-.045,.440)]],.019,.13,k=.02,tip=.65,sub=2)
    def arm_body(s,m,i,g,sh,el,wr,u,f,n,pk,pole):
        s.limb=m
        o,Rc=s.fr['torso']; hip,Rp=s.fr['pelvis']; C=lambda *p:o+Rc@s.up(p[0]*m,p[1],p[2]); P=lambda *p:hip+Rp@A(p[0]*m,p[1],p[2]); X_,Y_,Z_=Rc.T
        hint=-unit(pole) if pole is not None else Y_
        a=perp(f+hint*.22,u); a=unit(a) if np.linalg.norm(a)>.05 else unit(perp(Y_+Z_*.3,u)); b=np.cross(u,a); b=b if b@(X_*m)>0 or abs(b@X_)<.05 else -b
        lat=unit(perp(X_*m+Z_*.55,u)); med=-pk
        bn=5+i; s.cone(bn,sh,el,.036,.029); s.cone(bn,el,wr-f*.02,.030,.0215,.03); s.ell(bn,el-a*.006,frame(u,a),(.030,.032,.038),.02); s.cone(g,wr-f*.036,wr,.0240,.0245)
        s.cone(s.BASE,C(.120,-.058,.420),sh+u*.075-lat*.022-Y_*.010,.032,.030,.03)   # behind the armpit
        rib=(C(*RIB[0]),Rc,RIB[1]+.012); ball=(sh,Rc,A(.047,.047,.047)); balla=(sh,Rc,A(.056,.056,.056))
        ins=sh+u*.098+unit(perp(Y_*.8+Z_*.0,u)+1e-6)*.020
        O=[(.132,.040,.500),(.100,.044,.497),(.050,.056,.487),(.014,.078,.455),(.012,.094,.418),(.012,.102,.380),(.013,.105,.345),(.028,.104,.315),(.060,.096,.297)]
        s.muscle('pectoralis',[[C(*q),C(q[0]*.45+.075,.112-abs(q[2]-.40)*.12,q[2]*.55+.183),ins-u*(j*.0022)] for j,q in enumerate(smooth(O,2))],.0225,.205,peak=.42,tip=.62,k=.020,push=rib,n=1,gain=1.4)
        s.muscle('latissimus',[[C(.012,-.100,z),C(.115+.02*(z-.1),-.075,z*.45+.20),C(.150,-.035,.365),sh+u*.075-lat*.012-a*.0] for z in(.33,.27,.21,.15)]+[[P(.045,-.088,.09),C(.120,-.055,.19),C(.150,-.030,.33),sh+u*.075-lat*.012]],.0165,.36,peak=.5,tip=.68,k=.018,push=(rib[0],Rc,RIB[1]+.004),sub=3)
        s.muscle('teres-major',[[C(.085,-.098,.345),C(.135,-.070,.375),sh+u*.075-lat*.01-Y_*.012]],.024,.16,n=5)
        s.cone(s.BASE,C(.110,.030,.462),sh+Y_*.022-lat*.005,.036,.034,.03)   # under the front deltoid: no hole beside the chest
        tub=sh+u*.150+lat*.026; hi=np.clip(u@Z_*1.3,0,1); up_=lambda p,q:p*(1-hi)+q*hi   # arm overhead: the deltoid lies along the arm instead of bulging
        s.muscle('deltoid-ant',[[C(.104,.040,.503),up_(sh+Y_*.058+Z_*.028-X_*m*.012,sh+u*.070+Y_*.046),tub+Y_*.006],[C(.150,.026,.510),up_(sh+Y_*.052+Z_*.036+X_*m*.018,sh+u*.075+Y_*.040+lat*.020),tub+Y_*.004]],.0275,.20,peak=.42,k=.02,gain=.5,push=balla,sub=3)
        s.muscle('deltoid-lat',[[C(.178,.006,.518),up_(sh+lat*.062+u*.03,sh+u*.080+lat*.046),tub],[C(.182,-.012,.516),up_(sh+lat*.060-Y_*.02+u*.03,sh+u*.080+lat*.042-Y_*.018),tub-Y_*.004]],.0255,.18,peak=.45,k=.02,gain=.5,push=ball,sub=3)
        s.muscle('deltoid-post',[[C(.170,-.030,.510),sh-Y_*.054+Z_*.026+X_*m*.012,tub-Y_*.006],[C(.120,-.066,.488),sh-Y_*.058+Z_*.006-X_*m*.012,tub-Y_*.008]],.0245,.20,peak=.42,k=.02,gain=.5,push=ball,sub=3)
        for sgn in(-1,1): s.muscle('biceps',[[sh+u*.045+a*.022+b*sgn*.010,sh+u*.165+a*.040+b*sgn*.0165,el-u*.035+a*.031+b*sgn*.007,el+f*.040+a*.008]],.0255,.29,peak=.52,tip=.28,n=5,gain=1.6)
        for sgn in(-1,1): s.muscle('brachialis',[[sh+u*.165+b*sgn*.022,el-u*.05+b*sgn*.026+a*.010,el+f*.035]],.0215,.16,peak=.5,tip=.4,n=5)
        s.muscle('triceps',[[sh+u*.035-a*.026-b*.012,sh+u*.13-a*.040-b*.019,el-u*.075-a*.031-b*.008,el-u*.005-a*.026]],.0290,.26,peak=.45,tip=.30,n=6,gain=1.6)
        s.muscle('triceps',[[sh+u*.060-a*.022+b*.016,sh+u*.135-a*.034+b*.022,el-u*.09-a*.030+b*.012,el-u*.008-a*.026]],.0275,.24,peak=.40,tip=.30,n=6,gain=1.6)
        t=unit(perp(med,f)); nn=unit(perp(n,f)); L=np.linalg.norm(wr-el)
        s.muscle('brachioradialis',[[el-u*.055+t*.022,el+f*.045+t*.034,el+f*.13+t*.026,wr-f*.012+t*.013]],.0200,L+.055,peak=.36,tip=.35,n=4)
        s.muscle('forearm-flexors',[[el-t*.020+nn*.012,el+f*.075-t*.014+nn*.026,wr-f*.012+nn*.009]],.0250,L,peak=.33,tip=.27,n=6); s.muscle('forearm-flexors',[[el-t*.026,el+f*.08-t*.030+nn*.004,wr-f*.012-t*.010]],.0215,L,peak=.33,tip=.28,n=5)
        s.muscle('forearm-extensors',[[el+t*.010-nn*.014,el+f*.08+t*.008-nn*.028,wr-f*.012-nn*.010]],.0225,L,peak=.33,tip=.28,n=6); s.muscle('forearm-extensors',[[el-t*.012-nn*.018,el+f*.08-t*.016-nn*.024,wr-f*.012-nn*.009-t*.007]],.0205,L,peak=.33,tip=.28,n=5)
    def leg_body(s,m,i,g,h,kn,ankle,u,f,fw,sf,F,S):
        s.limb=m
        hip,Rp=s.fr['pelvis']; P=lambda *p:hip+Rp@A(p[0]*m,p[1],p[2]); X_=Rp[:,0]*m
        lt=np.cross(fw,u); lt=lt if lt@X_>0 else -lt; ls=np.cross(sf,f); ls=ls if ls@lt>0 else -ls
        s.cone(g,h,kn,.045,.034); s.cone(g,kn,ankle,.032,.028,.03); s.ell(g,kn+(fw+sf)*.0215,frame(u+f if np.linalg.norm(u+f)>.3 else u,fw+sf),(.026,.025,.029),.010)
        s.cone(7+i,ankle-f*.066,ankle+f*.005,.0325,.0315,.03); s.cone(g,ankle-f*.17-sf*.028,ankle-f*.078-sf*.026,.012,.009,.02)
        s.muscle('vastus-lateralis',[[h+u*.055+lt*.040+fw*.012,h+u*.20+lt*.052+fw*.022,kn-u*.075+lt*.036+fw*.026,kn+u*.004+lt*.017+fw*.036]],.0385,.38,peak=.50,tip=.30,n=8,gain=1.3)
        s.muscle('vastus-medialis',[[h+u*.17-lt*.020+fw*.026,h+u*.29-lt*.036+fw*.028,kn-u*.055-lt*.034+fw*.030,kn+u*.014-lt*.016+fw*.034]],.0350,.27,peak=.62,tip=.28,n=7,gain=1.3)
        s.muscle('rectus-femoris',[[P(.092,.055,.055),h+u*.075+fw*.064+lt*.010,h+u*.21+fw*.066+lt*.004,kn-u*.075+fw*.052,kn-u*.002+fw*.046]],.0325,.47,peak=.52,tip=.32,n=6)
        s.muscle('adductors',[[P(.018,.028,-.045),h+u*.13-lt*.036+fw*.022,h+u*.24-lt*.020],[P(.018,.006,-.060),h+u*.17-lt*.040+fw*.000,h+u*.31-lt*.024],[P(.022,-.020,-.066),h+u*.18-lt*.038-fw*.018,h+u*.36-lt*.028]],.0315,.27,peak=.42,tip=.42,k=.02,sub=2)
        s.muscle('sartorius',[[P(.112,.050,.065),h+u*.09+fw*.078+lt*.004,h+u*.20-lt*.036+fw*.062,h+u*.30-lt*.054+fw*.030,kn-u*.03-lt*.046-fw*.004,kn+f*.05-ls*.028+sf*.010]],.0135,.52,peak=.5,tip=.75,n=2)
        s.muscle('biceps-femoris',[[P(.050,-.034,-.058),h+u*.17-fw*.046+lt*.022,kn-u*.09-fw*.036+lt*.030,kn+f*.035+ls*.032-sf*.010]],.0310,.44,peak=.48,tip=.22,n=6,gain=1.3)
        s.muscle('semitendinosus',[[P(.040,-.032,-.062),h+u*.17-fw*.048-lt*.018,kn-u*.09-fw*.036-lt*.026,kn+f*.045-ls*.030-sf*.006]],.0310,.44,peak=.48,tip=.22,n=6,gain=1.3)
        s.muscle('gluteus-medius',[[P(.070,-.045,.118),P(.118,-.030,.070),h+u*.03+lt*.052-fw*.006],[P(.105,.005,.115),P(.128,.004,.065),h+u*.03+lt*.054+fw*.004]],.0270,.16,peak=.45,tip=.5,k=.02,sub=3)
        s.muscle('tensor-fasciae',[[P(.114,.040,.075),h+u*.05+lt*.058+fw*.034,h+u*.17+lt*.062+fw*.014]],.0185,.24,peak=.45,tip=.4,n=4)
        it=h+u*.125+lt*.050-fw*.018
        s.muscle('gluteus-maximus',[[P(*q),P(.080,q[1]-.024,q[2]*.55-.012),it-u*(.018*j)] for j,q in enumerate(((.036,-.046,-.058),(.026,-.080,-.012),(.020,-.090,.020),(.014,-.098,.050),(.016,-.096,.080),(.040,-.084,.108),(.070,-.066,.118)))],.0320,.215,peak=.46,tip=.48,k=.025,push=(P(.075,-.030,.005),Rp,A(.070,.070,.080)),sub=2)
        ach=ankle-sf*.032-f*.015
        s.muscle('soleus',[[kn+f*.085+ls*.020-sf*.012,kn+f*.21+ls*.026-sf*.022,ach-f*.05]],.0300,.33,peak=.48,tip=.3,n=5); s.muscle('soleus',[[kn+f*.085-ls*.020-sf*.012,kn+f*.21-ls*.026-sf*.022,ach-f*.05]],.0300,.33,peak=.48,tip=.3,n=5)
        for q in(-1,1): s.muscle('gastrocnemius',[[kn-u*.025+lt*q*.018-fw*.024,kn+f*.075+ls*q*.024-sf*.040,kn+f*.17+ls*q*.017-sf*.042,ach-f*.12]],.0320,.33,peak=.40,tip=.28,n=6,gain=1.4)
        s.muscle('tibialis-anterior',[[kn+f*.045+ls*.020+sf*.020,kn+f*.15+ls*.018+sf*.026,ankle-f*.06+sf*.020]],.0225,.34,peak=.36,tip=.4,n=4)
        s.muscle('peroneus',[[kn+f*.05+ls*.034,kn+f*.17+ls*.035,ankle-f*.05+ls*.026-sf*.010]],.0190,.33,peak=.4,tip=.45,n=3)
    floor=None   # normal of the surface under the toes when it is not the ground
    def shoe(s,m,i,ankle,toe,up):
        """Bare foot, same sole plane as the shoe of the line-art man: 9 cm under the ankle joint. x < 0 is the big-toe side."""
        side=np.cross(toe,up); gz=ankle-up*.09; K=np.stack([side,toe,up],1); Q=lambda x,y,z:gz+K@A(x*m,y,z); g=7+i; c=(-up,Q(0,0,.001))
        s.ell(g,Q(0,-.026,.033),K,(.0305,.034,.036),.02,c); s.cone(g,Q(0,-.034,.095),Q(0,-.043,.040),.0125,.022,.03)
        s.cone(g,Q(0,.000,.088),Q(-.006,.055,.062),.0300,.0270,.03); s.cone(g,Q(-.006,.055,.062),Q(-.010,.112,.034),.0270,.0230,.03)
        s.cone(g,Q(.014,-.015,.024),Q(.027,.098,.019),.0230,.0200,.03,c); s.cone(g,Q(-.012,.050,.045),Q(-.024,.128,.025),.0220,.0235,.03,c); s.cone(g,Q(-.022,.130,.0235),Q(.030,.108,.0185),.0230,.0185,.03,c)
        s.ell(g,Q(-.031,.002,.093),K,(.0105,.013,.013),.018); s.ell(g,Q(.032,-.008,.082),K,(.0105,.013,.014),.018)
        # toes stay on the floor when the heel comes up
        b=0.; N=s.floor if s.floor is not None else A(0,0,1); w=1. if s.floor is not None else np.clip((.075-Q(0,.13,0)[2])/.03,0,1)
        if up@N>.2: b=w*np.clip(np.arcsin(np.clip(-toe@N,-1,1)),0,1.1)
        elif up@N<-.5: b=.5*np.clip((.14-ankle[2])/.05,0,1)   # kneeling: the top of the toes rests on the floor
        cb,sb=np.cos(b),np.sin(b); H=lambda x,y,z,y0:Q(x,y0+(y-y0)*cb-(z-.010)*sb,.010+(y-y0)*sb+(z-.010)*cb)
        for j,(x,dx,y,L,r1,r2) in enumerate(((-.0245,.004,.142,.046,.0150,.0132),(-.0025,.002,.146,.043,.0098,.0092),(.0125,.000,.141,.038,.0093,.0088),(.0258,-.002,.132,.033,.0089,.0085),(.0375,-.005,.120,.027,.0088,.0083))):
            a=H(x,y,.0190,y); mid=H(x+dx*.5,y+L*.55,.0195 if j else .0165,y); e=H(x+dx,y+L,r2+.0005,y); s.cone(g,Q(x*.9,y-.03,.024),a,r1*1.05,r1,.016); t=150+5*i+j; s.cone(t,a,mid,r1,r1*.97,.004); s.cone(t,mid,e,r1*.97,r2,.004)
        n=H(0,1,0,0)-H(0,0,0,0); v=H(0,0,1,0)-H(0,0,0,0); s.stroke(150+5*i,smooth([H(-.0290,.177,.2,.142),H(-.0270,.1725,.2,.142),H(-.0205,.1725,.2,.142),H(-.0165,.177,.2,.142)]),-unit(v),1.5)
    def head(s,*a,**k):
        super().head(*a,**k); c,H=s.fr['head']; o,R=s.fr['torso']
        for m in(-1,1): s.muscle('neck',[[c+H@A(.058*m,-.020,-.050),o+R@A(.046*m,.020,.535),o+R@A(.014*m,.052,.482)]],.0135,.17,tip=.6,n=3)
    relaxed=False
    def hand(s,m,i,g,hand,wr,n,fu,pk,flat):
        if flat is None or not s.relaxed: return super().hand(m,i,g,hand,wr,n,fu,pk,flat)
        for j in range(4):   # hanging hand: every finger curls a little more than the one before it
            o_=pk*(j-1.5)*.0195; L=[.040,.045,.042,.033][j]; q=np.radians(16+7*(3-j)*.6); b=hand+o_+fu*(.036-.004*abs(j-1)); s.cone(g,wr+o_*.75,b,.0165,.0125,.018); r=.0108-.0008*(j==3)
            for k,(l,c) in enumerate(((L,1),(L*.68,2.3),(L*.52,3.1))): e=b+(fu*np.cos(q*c)+n*np.sin(q*c))*l; s.cone(13+4*i+j,b,e,r-.0007*k,r-.0007*(k+1),.004); b=e
        t0=wr-pk*.014+n*.006; t1=hand-pk*.041+n*.014-fu*.012; t2=t1+unit(fu*.9-pk*.18+n*.45)*.034; t3=t2+unit(fu+n*.35+pk*.10)*.026
        s.cone(g,t0,t1,.0185,.0140,.02); s.cone(21+i,t1,t2,.0128,.0112,.004); s.cone(21+i,t2,t3,.0112,.0092,.004)
    def folds(s,*a,**k): pass

RED,PINK=A(206,38,38),A(243,163,146); NEU,BONE,SKIN,GEAR=A(226,216,206),A(247,242,232),A(250,241,231),A(252,252,251); LINE=A(43,30,28)
STYLES={ # prime, helper, neutral, bone, skin, gear, silhouette, inner line, hair, shading (dark, light), fibre strength, gloss, background
'rifinita':dict(p=(212,32,36),h=(255,176,170),n=(221,221,223),b=(241,241,242),s=(251,240,229),g=(252,252,251),sil=(43,30,28),inn=(112,108,112),hair=(43,30,28),sh=(.74,.34),fib=(.13,.05),gl=0,bg=(255,255,255)),
'morbida':dict(p=(226,42,46),h=(250,160,146),n=(214,218,224),b=(232,235,239),s=(240,226,214),g=(238,240,243),sil=None,inn=None,hair=(52,44,46),sh=(.60,.48),fib=(.12,.05),gl=.35,bg=(255,255,255)),
'atlante':dict(p=(176,42,34),h=(217,140,112),n=(226,206,172),b=(243,232,206),s=(238,220,188),g=(240,230,206),sil=(72,46,32),inn=(128,92,66),hair=(66,42,30),sh=(.72,.34),fib=(.34,.24),gl=0,bg=(246,237,216)),
'scura':dict(p=(255,58,54),h=(255,168,156),n=(142,157,178),b=(172,184,201),s=(208,184,166),g=(166,177,192),sil=(16,23,35),inn=(52,64,83),hair=(66,58,62),sh=(.68,.42),fib=(.13,.06),gl=.12,edge=(196,212,232),bg=(20,29,43)),
}
def paint(s,cam,active,W=1024,ss=1.5,style='rifinita'):
    return paints(s,cam,active,W,ss,[style])[0]
def paints(s,cam,active,W,ss,styles):
    """active: muscle name -> 1 (prime mover) or .5 (helper). Returns one W x W x 4 uint8 picture per style."""
    from PIL import Image
    w=int(W*ss); mask,I,D,P,key,(Rt,U,F)=trace(s,cam,w)
    fg=(I>0).astype(np.float32); gw=figure.nd.gaussian_filter(fg,1.1*w/1024)+1e-6; Q=np.stack([figure.nd.gaussian_filter(np.where(I>0,P[...,j],0),1.1*w/1024)/gw for j in range(3)],-1)
    dx=np.gradient(Q,axis=1); dy=np.gradient(Q,axis=0); N=np.cross(dy,dx).astype(np.float32); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9; N*=np.where((N@F)>0,-1,1)[...,None]
    L=unit(-F*.75+U*.75-Rt*.45); lam=np.clip(N@L,0,1); hv=unit(L-F); spec=np.clip(N@hv,0,1)**28; rim=np.clip(-(N@F),0,1)
    kind=np.zeros((w,w),np.uint8); fib=np.zeros((w,w),np.float32); kind[I>0]=5; kind[np.isin(I,[1,3,4,5,6])]=3; kind[np.isin(I,SKIN_IDS)]=4; head=np.isin(I,[HEAD,BEARD,HAIR]); boost=np.ones((w,w),np.float32)
    for g,q in s.mus.items():
        m=I==g
        if not m.any(): continue
        a=active.get(q['name'],active.get(q['name']+(':R' if s.side_of(q)>0 else ':L'),0))*(1 if not s.side or s.side_of(q)==s.side else 0); kind[m]=1 if a==1 else 2 if a else 6; p=P[m].astype(np.float32); ds=[]; off=[]
        if a: boost[m]=1+.22*np.clip(q['c']-1,-.6,.5)   # a shortened muscle glows a little
        for pl,_ in q['poly']:
            d2=((p[:,None]-pl[None].astype(np.float32))**2).sum(-1); j=d2.argmin(1); ar=np.arange(len(p)); ds.append(np.sqrt(d2[ar,j])); off.append(pl[j])
        if len(ds)==1:
            pl=q['poly'][0][0]; tg=np.gradient(pl,axis=0)[j]; sd=np.cross(tg,F); sd/=np.linalg.norm(sd,axis=1,keepdims=True)+1e-9; o_=((p-pl[j])*sd).sum(1)/(q['poly'][0][1].max()+1e-6); x=np.arcsin(np.clip(o_,-1,1))/np.pi*q['n']+.5*(q['n']%2)
        else:
            ds=np.stack(ds,1); near=np.stack(off,1); K_=ds.shape[1]; i0=ds.argmin(1); lo=np.where(i0>0,ds[ar,np.maximum(i0-1,0)],9); hi=np.where(i0<K_-1,ds[ar,np.minimum(i0+1,K_-1)],9); i1=np.where(lo<hi,i0-1,i0+1); a0=np.minimum(i0,i1); a1=np.maximum(i0,i1)
            g2=((near[ar,a0]-near[ar,a1])**2).sum(1)+1e-7; x=(a0+np.clip(.5+(ds[ar,a0]**2-ds[ar,a1]**2)/(2*g2),0,1))*q['n']+.5
        fib[m]=np.clip((abs((x%1)-.5)*2-.80)/.16,0,1)
    blk=(key==BEARD*16+9)|(key==HAIR*16+9); out=[]
    # face strokes and the lines of shoes, hands and gear stay dark; lines between muscles are softer
    dout=figure.nd.distance_transform_edt((I>0)|mask); outer=((I>0)|mask)&(dout<=1.7*w/1024*1.3)
    soft=np.isin(kind,(1,2,3,6)); sil=s.sil
    for name in styles:
        c=STYLES[name]; pal=np.array([c['g'],c['p'],c['h'],c['b'],c['s'],c['g'],c['n']],np.float32); col=pal[kind]; d,l=c['sh']; f=d+l*lam
        f=np.where(np.isin(kind,(3,4,5)),.5*f+.5*(d+.9*l),f); f[head]=.95+.05*lam[head]
        f=f*boost*(1-np.where(np.isin(kind,(1,2)),c['fib'][0],c['fib'][1])*fib*soft)
        if c['sil'] is None: f=f*(.55+.45*np.clip(rim*1.9,0,1))
        col=col*f[...,None]
        if c['gl']: col=col+(255*c['gl']*spec*np.where(head,.2,1))[...,None]
        col=np.clip(col,0,255); al=I>0
        if c['sil'] is not None:
            inn=mask&~sil&~blk; col[inn&soft]=c['inn']; col[inn&~soft]=c['sil']; col[sil|(mask&head)]=c['sil']; al=al|mask
        else:
            e=mask&~blk&(I>0); col[e&~head]*=.72; col[e&head]=c['hair']
        col[blk]=np.array(c['hair'])
        if 'edge' in c and s.cables: col[figure.nd.binary_dilation(np.isin(I,s.cables),iterations=max(1,round(1.3*w/1024)))]=c['edge']
        if 'edge' in c: col[outer]=c['edge']
        im=np.dstack([col.astype(np.uint8),(al*255).astype(np.uint8)]); im[~al]=(*(c['sil'] or c['bg']),0)
        out.append(np.asarray(Image.fromarray(im,'RGBA').resize((W,W),Image.LANCZOS)))
    return out
