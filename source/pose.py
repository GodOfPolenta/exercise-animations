# SPDX-License-Identifier: AGPL-3.0-or-later
"""Moves the body with the joints solved by moves.py: skinning on the base mesh, then a smoothing pass that keeps the detail (delta mush)."""
import numpy as np,json,scipy.sparse as sp
from sculpt import *
from body import D
from figure import ik
def fr3(z,y): z=unit(z); y=unit(y-z*(y@z)); return np.stack([np.cross(y,z),y,z],1)
def rotv(k,a): k=unit(k); K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
def logr(R): a=np.arccos(np.clip((np.trace(R)-1)/2,-1,1)); return np.zeros(3) if a<1e-6 else a/(2*np.sin(a)+1e-12)*np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])
def part(R,f): v=logr(R); a=np.linalg.norm(v); return np.eye(3) if a<1e-6 else rotv(v,a*f)
class Body:
    def __init__(b):
        b.V,b.G,b.J=load(MIX); b.V0=b.V; b.V=__import__('eyes').lids(b.V,b.G); b.an=rest_anat(b.J); w=json.load(open(D+'rigs/standard/weights.default.json'))['weights']; b.bones=list(w); n=len(b.V); W=np.zeros((n,len(w)))
        for j,k in enumerate(b.bones):
            for i,x in w[k]: W[i,j]=x
        eye=[i for f in b.G['helper-l-eye']+b.G['helper-r-eye'] for i in f]; W[eye]=0; W[eye,b.bones.index('head')]=1
        t=W.sum(1); W[t==0,b.bones.index('head')]=1; b.W=W/W.sum(1,keepdims=True)
        b.knuckles()
        E=np.unique(np.sort(np.concatenate([[(f[i],f[(i+1)%len(f)]) for i in range(len(f))] for f in b.G['body']]),1),axis=0); M=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); d=np.asarray(M.sum(1)).ravel(); b.used=d>0; M=sp.diags(1/np.maximum(d,1))@M; b.L=.5*sp.eye(n)+.5*M; b.L=sp.diags(b.used*1.)@b.L+sp.diags(1.-b.used)
        b.F=np.array(b.G['body']); 
        fine=[j for j,k in enumerate(b.bones) if k.startswith(('finger','toe','metac','wrist','head','jaw','eye','oris','orb','ocul','levat','riso','spec','tempo','tong','foot','neck03'))]; b.keep=np.clip(b.W[:,fine].sum(1)*1.5,0,1)[:,None]
        b.S0=b.smooth(b.V); f0=b.frames(b.S0); b.delta=np.einsum('nji,nj->ni',f0,b.V-b.S0)
    def knuckles(b,back=.017):
        """The finger joints of the body sit at the web between the fingers; the real knuckle is further back, otherwise a closed hand can never make a fist."""
        ss=lambda x,a,c:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(c-a),0,1)); ix={k:i for i,k in enumerate(b.bones)}
        for l,c,i in(('l','L',0),('r','R',1)):
            g=b.an.hand_[i]; fu,n,pk=g['fu'],g['n'],unit(g['pk']); w=b.J[l+'-hand']; Q=(b.V-w)@np.stack([fu,n,pk],1); P=np.array([(b.J[f'{l}-finger-{j}-1']-w)@np.stack([fu,n,pk],1) for j in range(2,6)]); pal=[ix[f'metacarpal{j}.{c}'] for j in range(1,5)]+[ix['wrist.'+c]]; th=[ix[f'finger1-{e}.{c}'] for e in(1,2,3)]
            m=np.where((b.W[:,pal].sum(1)>.02)&(b.W[:,th].sum(1)<.3)&(Q[:,0]>.07))[0]; j=abs(Q[m,2][:,None]-P[:,2]).argmin(1); t=ss(Q[m,0]-P[j,0]+back,-.007,.011+.012*ss(Q[m,1]-P[j,1],0,.012))
            for k,jj,tt in zip(m,j,t): x=b.W[k,pal].sum()*tt; b.W[k,pal]*=1-tt; b.W[k,ix[f'finger{jj+2}-1.{c}']]+=x
            for q in range(2,6): p=b.J[f'{l}-finger-{q}-1']; b.J[f'{l}-finger-{q}-1']=p-fu*back-n*.001
    def smooth(b,V,k=22):
        for _ in range(k): V=b.L@V
        return V
    def frames(b,S):
        q=S[b.F]; fn=np.cross(q[:,2]-q[:,0],q[:,3]-q[:,1]); N=np.zeros_like(S); [np.add.at(N,b.F[:,k],fn) for k in range(4)]; N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12
        T=np.zeros_like(S); T[b.F[:,0]]=S[b.F[:,1]]-S[b.F[:,0]]; T[b.F[:,2]]=np.where((np.abs(T[b.F[:,2]]).sum(1)>0)[:,None],T[b.F[:,2]],S[b.F[:,3]]-S[b.F[:,2]]); m=np.abs(T).sum(1)==0; T[m]=np.array([1.,.3,.2]); T-=N*(T*N).sum(1,keepdims=True); T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-12; return np.stack([T,np.cross(N,T),N],2)
    def pose(b,s,grip=None):
        """s: solved Anat scene. grip: per side 'bar' or 'flat'."""
        r=b.an.fr; q=s.fr; J=b.J; X={}; b.soft=getattr(s,'soft_',.9925)
        def xf(R,p0,p1,st=None): return R,p1-R@p0,st
        Rp=q['pelvis'][1]@r['pelvis'][1].T; Rc=q['torso'][1]@r['torso'][1].T; h0=r['pelvis'][0]; h1=q['pelvis'][0]
        for k in('root','pelvis.L','pelvis.R','spine05'): X[k]=xf(Rp,h0,h1)
        rel=Rp.T@Rc; p0,p1,Rq=J['spine-4'],None,Rp; p1=Rp@(p0-h0)+h1
        for k,f,nx in(('spine04',.4,'spine-3'),('spine03',.8,'spine-2'),('spine02',1,'spine-1')): Rq=Rp@part(rel,f); X[k]=xf(Rq,p0,p1); n0=J[nx]; p1=Rq@(n0-p0)+p1; p0=n0
        ch=xf(Rc,(r['arm0'][0]+r['arm1'][0])/2,(q['arm0'][0]+q['arm1'][0])/2-Rc@A(0,0,s.lift)); X['spine02']=X['spine01']=ch
        for k in('breast.L','breast.R','clavicle.L','clavicle.R'): X[k]=ch
        hc0,H0=r['head']; hc1,H1=q['head']; Rh=H1@H0.T; hd=xf(Rh,hc0,hc1); nk0=J['neck']; nk1=ch[0]@nk0+ch[1]
        for k,f in(('neck01',.25),('neck02',.5),('neck03',.8)): Rn=Rc@part(Rc.T@Rh,f); a_=Rn,nk1-Rn@nk0; X[k]=(Rn,a_[1]*(1-f*f)+(hc1-Rn@hc0)*f*f,None)
        X['head']=hd; b.headX=hd
        for m,i,c,l in((-1,0,'L','l'),(1,1,'R','r')):
            h0_,k0,a0,fw0,sf0=r[f'leg{i}']; h1_,k1,a1,fw1,sf1=q[f'leg{i}']; h0_=J[l+'-upper-leg']; h1_=q['pelvis'][0]+q['pelvis'][1]@A(.108*m,0,0)
            R1=fr3(k1-h1_,fw1)@fr3(k0-h0_,fw0).T; R2=fr3(a1-k1,sf1)@fr3(a0-k0,sf0).T; st1=(unit(k0-h0_),np.linalg.norm(k1-h1_)/np.linalg.norm(k0-h0_)); st2=(unit(a0-k0),np.linalg.norm(a1-k1)/np.linalg.norm(a0-k0))
            X['upperleg01.'+c]=xf(Rp@part(Rp.T@R1,.82),h0_,h1_,st1); X['upperleg02.'+c]=xf(R1,h0_,h1_,st1); X['lowerleg01.'+c]=X['lowerleg02.'+c]=xf(R2,k0,k1,st2)
            _,t0,u0=b.an.foot[i]; _,t1,u1=s.foot[i]; Rf=fr3(u1,t1)@fr3(u0,t0).T; sole0=A(a0[0],a0[1],-.818); sole1=a1-u1*.09+u1*(a0[2]+.818-.0725)*0; X['foot.'+c]=xf(Rf,sole0,sole1)
            for j in range(1,6):
                bn=s.toeb[i]; ax=np.cross(t1,u1); Rt=rotv(ax,bn)@Rf; p=J[f'{l}-toe-{j}-1']
                for e in range(1,4): X[f'toe{j}-{e}.{c}']=xf(Rt,p,X['foot.'+c][0]@p+X['foot.'+c][1])
            s0,e0,w0,n0=r[f'arm{i}']; s1,e1,w1,n1=q[f'arm{i}']; gp=b.grip(s,i,l,m); w0=J[l+'-hand']; w1=w1 if gp is None else gp[1]; s1,Xc=b.girdle(Rc,ch,s0,s1,e1,m,J[l+'-shoulder'],s.lift); X['clavicle.'+c]=Xc; e1=b.elbow(s1,e1,w1,np.linalg.norm(w0-e0),(s.tab or {}).get(i,{}).get('u'),(lambda q:None if q is None else np.array([np.interp(s.now,np.linspace(0,1,len(q)),c) for c in np.array(q).T]))((s.tab or {}).get(i,{}).get('p'))); b.rch=getattr(b,'rch',{}); b.rch[i]=b.reach; b.sh1=getattr(b,'sh1',{}); b.sh1[i]=(s1,e1); b0=lambda s_,e_,w_,n_:(lambda v:v if np.linalg.norm(v)>.06 else v*0)(np.cross(unit(e_-s_),unit(w_-e_)))
            hin1=b0(s1,e1,w1,n1); hin0=b0(s0,e0,w0,n0)
            # elbow hinge: from the bend, from the hand when the arm is straight
            g1=s.hand_[i]; g0=b.an.hand_[i]
            hh=hin1 if np.linalg.norm(hin1)>.12 else s.hinge(i,e1,w1,s1)
            hh=b.turn(s1,e1,w1,hh,w0-e0,hin0,g0,g1,s,i)
            Ru=fr3(e1-s1,hh)@fr3(e0-s0,hin0).T; Rl=fr3(w1-e1,hh)@fr3(w0-e0,hin0).T
            sa=(unit(e0-s0),np.linalg.norm(e1-s1)/np.linalg.norm(e0-s0)); sf=(unit(w0-e0),np.linalg.norm(w1-e1)/np.linalg.norm(w0-e0))
            swing=fr3(e1-s1,Rc@unit(np.cross(e0-s0,A(0,1,0))))@fr3(e0-s0,unit(np.cross(e0-s0,A(0,1,0)))).T   # upper arm without its twist
            X['shoulder01.'+c]=xf(Rc@part(Rc.T@Ru,.42),s0-A(m*.03,0,0),s1-Rc@A(m*.03,0,0)); X['upperarm01.'+c]=xf(Ru@part(Ru.T@Rc@part(Rc.T@Ru,.8),.35),s0,s1,sa); X['upperarm02.'+c]=xf(Ru,s0,s1,sa)
            kn=J[l+'-finger-3-1']; F0=np.stack([unit(np.cross(g0['fu'],g0['n'])),g0['n'],g0['fu']],1); F1=np.stack([unit(np.cross(g1['fu'],g1['n'])),g1['n'],g1['fu']],1); Rw=F1@F0.T
            tw=Rl.T@Rw; v=logr(tw); ax=unit(w0-e0); ta=v@ax; b.tw=getattr(b,'tw',{}); b.tw[c]=(ta,e0,ax,np.linalg.norm(w0-e0)); X['lowerarm01.'+c]=X['lowerarm02.'+c]=xf(Rl,e0,e1,sf)
            b.dbg=getattr(b,"dbg",[]); b.dbg.append((l,sf[1],sa[1],np.degrees(ta),np.degrees(np.arccos(np.clip(unit(w1-e1)@g1["fu"],-1,1))),np.linalg.norm(w0-e0)))
            hx=xf(Rw,w0,w1); X['wrist.'+c]=hx
            for j in range(1,5): X[f'metacarpal{j}.{c}']=hx
            b.fingers(X,l,c,hx,g0,{**g1,'gp':gp and gp[0]},m)
        for k in b.bones:
            if k not in X: X[k]=hd
        V=np.zeros_like(b.V)
        for j,k in enumerate(b.bones):
            R,t,st=X[k]; w=b.W[:,j]; m=w>0
            if not m.any(): continue
            P=b.V[m]
            if k.startswith('lowerarm'):   # the palm turns because radius and ulna cross: nothing at the elbow, everything at the wrist, never a kink
                ta,e0,ax,L=b.tw[k[-1]]; r=P-e0; f=np.clip((r@ax)/L,0,1); an=(ta*(.12*f+.88*f*f*(3-2*f)))[:,None]; P=e0+r*np.cos(an)+np.cross(ax,r)*np.sin(an)+ax*(r@ax)[:,None]*(1-np.cos(an))
            Q=P@R.T+t
            if st is not None:
                base=b._anchor[k]; Q=Q+(((P-base)@st[0])[:,None]*(st[1]-1))*(R@st[0]) if base is not None else Q
            V[m]+=w[m][:,None]*Q
        for m,i,c,l in((-1,0,'L','l'),(1,1,'R','r')):   # a raised arm keeps its thickness at the root: skinning alone wrings it like a cloth
            s0,e0=b.an.fr[f'arm{i}'][:2]; s0=J[l+'-shoulder']; s1,e1=b.sh1[i]; u0=unit(e0-s0); u1=unit(e1-s1); L0=np.linalg.norm(e0-s0); L1=np.linalg.norm(e1-s1); up=np.clip((np.degrees(np.arccos(np.clip(-(Rc.T@u1)[2],-1,1)))-50)/70,0,1)
            if up<=0: continue
            wa=b.W[:,[b.bones.index(f'{k}.{c}') for k in('upperarm01','upperarm02','shoulder01')]]@np.array([1,1,.6]); k=np.where((wa>.25)&b.used)[0]; f0=(b.V[k]-s0)@u0/L0; r0=np.linalg.norm(b.V[k]-s0-np.outer(f0*L0,u0),axis=1); f1=(V[k]-s1)@u1; q1=V[k]-s1-np.outer(f1,u1); r1=np.linalg.norm(q1,axis=1)
            w=up*np.clip((wa[k]-.25)/.35,0,1)*np.clip((f0+.05)/.15,0,1)*np.clip((1.0-f0)/.25,0,1); g=np.clip(r0-r1,0,.035)*w; V[k]+=q1/np.maximum(r1,.01)[:,None]*g[:,None]
        for m,i,l in((-1,0,'l'),(1,1,'r')):   # shoulder blade: turns up and slides round the ribs with the arm
            s1,e1=q[f'arm{i}'][:2]; u=Rc.T@unit(e1-s1); th=np.degrees(np.arccos(np.clip(-u[2],-1,1))); up=np.radians(np.clip((th-25)*.38,0,52)); sl=.030*np.clip(u[1]*1.1,-1,1); c0=J[l+'-shoulder']
            P=b.V-c0; w=np.exp(-((abs(b.V[:,0])-(abs(c0[0])-.085))/.060)**2-((P[:,2]+.085)/.085)**2)*np.clip((.0-b.V[:,1])/.03,0,1)*(np.sign(b.V[:,0])==m)*b.used
            D=P@(rotv(A(0,1,0),-m*up)-np.eye(3)).T+A(m*sl,0,0); V+=np.minimum(w,1)[:,None]*(D@Rc.T)
        S=b.smooth(V); M=S+np.einsum('nij,nj->ni',b.frames(S),b.delta); V=np.where(b.used[:,None],M*(1-b.keep)+V*b.keep,V)
        V=b.relax(V,s,Rc,Rp)
        for l,c,i in(('l','L',0),('r','R',1)):   # the flesh of a closed hand flattens against the bar instead of entering it
            gp=s.hand_[i].get('gp')
            if not gp: continue
            f=lambda q:np.stack([unit(np.cross(q['fu'],q['n'])),q['n'],q['fu']],1); ax=s.hand_[i]['bar'] if 'bar' in s.hand_[i] else f(s.hand_[i])@f(b.an.hand_[i]).T@gp['ax']; r=getattr(s,'grip_r',.0145)+.0004
            k=np.where((b.W[:,[j for j,n in enumerate(b.bones) if n.endswith('.'+c) and n.startswith(('finger','metac','wrist'))]].sum(1)>.5)&b.used)[0]; d=V[k]-s.hand_[i]['c']; t=d@ax; q=d-t[:,None]*ax; n=np.linalg.norm(q,axis=1); h=(n<r)&(abs(t)<.075)&(n>r-.009); V[k[h]]+=(q/n[:,None]*(r-n)[:,None])[h]
        return V
    def relax(b,V,s,Rc,Rp,n=44):
        """Where a joint folds deeply (side of the hip when the thigh comes up, top of the shoulder under a raised arm) the squeezed skin is let out, so no lump stands out of it."""
        m=np.zeros(len(V))
        for i,l,sg in((0,'l',-1),(1,'r',1)):
            h=b.J[l+'-upper-leg']; h1,k1=s.fr[f'leg{i}'][:2]; f=np.degrees(np.arccos(np.clip(-(Rp.T@unit(k1-h1))[2],-1,1))); f=np.clip((f-45)/55,0,1)
            if f>0: P=b.V-(h+A(sg*.052,.030,-.010)); m=np.maximum(m,f*f*(3-2*f)*np.clip(1.25*np.exp(-(P**2/np.array([.055,.075,.085])**2).sum(1)),0,1))
            if WOMAN and f>0: P=b.V-(h+A(sg*.045,-.005,.115)); m=np.maximum(m,.8*f*np.clip(1.25*np.exp(-(P**2/np.array([.070,.090,.055])**2).sum(1)),0,1))   # the bare waist does not fold like paper
            sh=b.J[l+'-shoulder']; s1,e1=b.sh1[i]; r=np.degrees(np.arccos(np.clip(-(Rc.T@unit(e1-s1))[2],-1,1))); r=np.clip((r-85)/60,0,1)
            if r>0: P=b.V-(sh+A(-sg*.015,0,.045)); m=np.maximum(m,r*r*(3-2*r)*np.clip(1.2*np.exp(-(P**2/np.array([.060,.065,.055])**2).sum(1)),0,1))
        if not m.any(): return V
        m=(m*b.used)[:,None]; m=m*(m>.02)
        for _ in range(n): V=V+m*(b.L@V-V)
        return V
    def girdle(b,Rc,ch,s0,s1,e1,m,j,lift=0.):
        """An arm that goes up takes the shoulder with it: the collarbone turns on the breastbone, the joint rises and moves in a little."""
        u=Rc.T@unit(e1-s1); th=np.degrees(np.arccos(np.clip(-u[2],-1,1))); k=np.clip((th-55)/95,0,1); k=k*k*(3-2*k)
        if k<=0 and lift<=0: return s1,ch
        s2=s1+Rc@A(-m*.010*k,0,.034*k); R0,t0,_=ch; p0=s0*A(.14,1,1)+A(0,.035,.0); p1=R0@p0+t0; a,c=unit(R0@s0+t0-p1),unit(s2-p1); v=np.cross(a,c); n=np.linalg.norm(v); Q=(rotv(v,np.arcsin(np.clip(n,0,1))) if n>1e-6 else np.eye(3))@R0; return s2,(Q,p1-Q@p0,None)
    U0=.268; soft=.9925   # upper arm of this exercise (joints.json 'u'); an arm never locks harder than about 14 degrees of flexion
    def elbow(b,s,e,w,L,U=None,pole=None):
        """The bones keep their length: once the grip has placed the wrist, the elbow is found again in the same plane, with one upper arm length for the whole exercise, so the arm opens and closes without a snap."""
        d=np.linalg.norm(w-s); U=U or b.U0; k=max(1.,d/((U+L)*b.soft)); a=unit(w-s); p=(e-s)-a*((e-s)@a); p=p if pole is None else pole-a*(pole@a); n=np.linalg.norm(p); b.reach=(d,L,p); return ik(s,w,U*k,L*k,p if n>1e-4 else A(0,-1,0))
    def turn(b,s,e,w,hh,f0,hin0,g0,g1,sc,i,free=50.):
        """With the arm almost straight the whole arm turns from the shoulder, so the forearm never twists further than a real one."""
        F=lambda q:np.stack([unit(np.cross(q['fu'],q['n'])),q['n'],q['fu']],1); fl=np.degrees(np.arccos(np.clip(unit(e-s)@unit(w-e),-1,1))); k=np.clip((60-fl)/40,0,1); k=k*k*(3-2*k)
        Rl=fr3(w-e,hh)@fr3(f0,hin0).T; ta=np.degrees(logr(Rl.T@(F(g1)@F(g0).T))@unit(f0)); b.raw=getattr(b,'raw',{}); b.raw[i]=(fl,ta)
        if sc.tab and i in sc.tab and 'ta' in sc.tab[i]: q=sc.tab[i]['ta']; k=np.clip((45-fl)/20,0,1); k=k*k*(3-2*k); x=(ta-float(np.interp(sc.now,np.linspace(0,1,len(q)),q))+180)%360-180
        else: x=ta-np.clip(ta,-free,free)
        return hh if k<=0 else rotv(unit(w-e),np.radians(x*k))@hh
    @property
    def _anchor(b):
        if not hasattr(b,'_a'):
            b._a={}
            for c,l in(('L','l'),('R','r')):
                for k,j in(('upperleg01','upper-leg'),('upperleg02','upper-leg'),('lowerleg01','knee'),('lowerleg02','knee'),('upperarm01','shoulder'),('upperarm02','shoulder'),('lowerarm01','elbow'),('lowerarm02','elbow')): b._a[f'{k}.{c}']=b.J[f'{l}-{j}']
        return b._a
    def grip(b,s,i,l,m):
        """(closed hand, wrist position) for a hand that holds something; None for an open hand."""
        g1,g0=s.hand_[i],b.an.hand_[i]
        if g1['flat'] or g1.get('rel'): return None
        import grasp; g=grasp.close(b,l,g0,getattr(s,'grip_r',.0145),getattr(s,'grip_a',.076)*(.82 if WOMAN else 1)); f=lambda q:np.stack([unit(np.cross(q['fu'],q['n'])),q['n'],q['fu']],1); return g,g1['c']-f(g1)@f(g0).T@(g['o']-b.J[l+'-hand'])
    def fingers(b,X,l,c,hx,g0,g1,m):
        J=b.J; R,t,_=hx; n,fu=g1['n'],g1['fu']; pk=unit(g1['pk']); flat=g1['flat']
        for j in range(2,6):
            P=[J[f'{l}-finger-{j}-{e}'] for e in(1,2,3,4)]; p=R@P[0]+t; an=(8,16,22) if flat else (72,158,222)
            if g1.get('rel'): an=(14+3*j,32+5*j,44+6*j)
            if g1.get('curl'): an=g1['curl']   # an open hand that lies round something: angles of the three finger bones towards the palm
            if g1.get('gp'): an=g1['gp']['ang'][j]
            for e in range(3):
                d0=unit(P[e+1]-P[e]); a=np.radians(an[e]); d1=fu*np.cos(a)+n*np.sin(a)+pk*(g1['gp']['lean'][j] if g1.get('gp') else 0); s0=unit(g0['pk']-d0*(g0['pk']@d0)); Rf=fr3(d1,pk)@fr3(d0,s0).T; X[f'finger{j}-{e+1}.{c}']=(Rf,p-Rf@P[e],None); p=p+Rf@(P[e+1]-P[e])
        P=[J[f'{l}-finger-1-{e}'] for e in(1,2,3,4)]; p=R@P[0]+t
        D1=[fu*.75+pk*.45+n*.35,fu*.9+pk*.25+n*.25,fu*1.+pk*.1+n*.15] if flat else [fu*.52-pk*.22+n*.76,fu*.78+pk*.12+n*.54,fu*.78+pk*.52-n*.26]
        for e in range(3):
            d0=unit(P[e+1]-P[e]); d1=unit(D1[e]); s0=g0['n']; tq=g1.get('gp'); Fh=np.stack([pk,n,fu],1)
            if tq: d1,s1=(Fh@v for v in tq['thumb'][e]); s0=unit(g0['n']-d0*(g0['n']@d0)); Rf=fr3(d1,s1)@fr3(d0,s0).T; X[f'finger1-{e+1}.{c}']=(Rf,p-Rf@P[e],None); p=p+Rf@(P[e+1]-P[e]); continue
            pass; s1=n if flat else unit(n*(.5-.3*e)-fu*.4*e-pk*(.6)); Rf=fr3(d1,s1)@fr3(d0,s0).T; X[f'finger1-{e+1}.{c}']=(Rf,p-Rf@P[e],None); p=p+Rf@(P[e+1]-P[e])
class Man(Rec,anatomy.Anat): pass
