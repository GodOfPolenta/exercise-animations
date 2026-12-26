# SPDX-License-Identifier: AGPL-3.0-or-later
"""Hair, eyebrows and lashes of the female figure as real strands, built once on the rest head; they follow the head."""
import bpy,numpy as np
from scipy.spatial import cKDTree
A=lambda *a:np.array(a,float); ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); un=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def curves(name,Q,r0,taper,col,rough=.38,mat={}):
    """Q: strands x points x 3."""
    n,k,_=Q.shape; cu=bpy.data.hair_curves.new(name); cu.add_curves([k]*n); cu.points.foreach_set('position',Q.astype(np.float32).ravel()); cu.points.foreach_set('radius',(np.broadcast_to(np.asarray(r0,float).reshape(-1,1),(n,1))*np.asarray(taper)[None]).astype(np.float32).ravel())
    mt=bpy.data.materials.new(name); mt.use_nodes=True; nt=mt.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    i=nt.nodes.new('ShaderNodeHairInfo'); m=nt.nodes.new('ShaderNodeMapRange'); nt.links.new(i.outputs['Random'],m.inputs['Value']); m.inputs['To Min'].default_value=.55; m.inputs['To Max'].default_value=1.6
    v=nt.nodes.new('ShaderNodeVectorMath'); v.operation='SCALE'; v.inputs[0].default_value=col; nt.links.new(m.outputs[0],v.inputs['Scale']); nt.links.new(v.outputs[0],b.inputs['Base Color'])
    cu.materials.append(mt); o=bpy.data.objects.new(name,cu); bpy.context.scene.collection.objects.link(o); return o
def scalp(P,N,f,BUN,style='bun',n=11000,seed=4,off=0.):
    """Strands from the hairline and the scalp to the knot. f: signed height above the hairline."""
    rg=np.random.default_rng(seed); c=A(0,.030,.850); a=un(BUN-c); D=un(P-c); R=np.linalg.norm(P-c,axis=1); hd=np.where((R<.150)&(P[:,2]>.745))[0]; tr=cKDTree(D[hd]); T=np.linspace(0,1,14)
    w=np.where(f>-.0015,(.10+.90*ss(f,-.0015,.0075))*(1+1.6*(f<.014)),0.); w*=ss(-(D@a),-.985,-.93); w*=1+(2.5*np.exp(-((P[:,0]-off)/.007)**2)*ss(P[:,2],.86,.89) if style=='part' else 0); i=rg.choice(len(P),n,p=w/w.sum()); p=P[i]+rg.normal(0,.0008,(n,3)); d0=un(p-c); fe=ss(f[i],0,.012)
    th=np.arccos(np.clip(d0@a,-1,1)); ax=np.cross(d0,a); ax=un(ax)
    # the way to the knot: along the great circle, or first away from the parting
    ang=th[:,None]*(T**.95)[None]*(1-.10/np.maximum(th,.2))[:,None]
    def turn(v,k,q): s,co=np.sin(q)[...,None],np.cos(q)[...,None]; v=v[:,None];k=k[:,None]; return v*co+np.cross(k,v)*s+k*(k*v).sum(-1,keepdims=True)*(1-co)
    dr=turn(d0,ax,ang)
    if style=='part':
        side=np.where(p[:,0]>=0,1.,-1.); front=ss(p[:,1],-.01,.09)*ss(p[:,2],.80,.86); side=np.where(p[:,0]>=off,1.,-1.); bow=np.sin(np.pi*T**.8)[None]*(.42*front*side*(1-.9*np.exp(-((p[:,0]-off)/.006)**2)))[:,None]; dr=un(dr+np.stack([bow,0*bow,-.30*abs(bow)],-1))
    _,j=tr.query(dr.reshape(-1,3),k=30); rho=R[hd][j].mean(1).reshape(n,-1); rho[:,0]=np.linalg.norm(p-c,axis=1)-.001; rho[:,2:-1]=(rho[:,1:-2]+2*rho[:,2:-1]+rho[:,3:])/4
    lock=rg.integers(0,900,n); lh=rg.normal(0,1,900)[lock]; vol=(.0055+.0045*ss(p[:,2],.84,.90))*(.75+.25*rg.random(n))+.0009*lh
    h=vol[:,None]*np.clip(T/.22,0,1)[None]**.7*(1-.55*T[None]**3)
    wob=rg.normal(0,.010,900)[lock][:,None]*np.sin(np.pi*T)[None]+rg.normal(0,.0045,n)[:,None]*np.sin(np.pi*T)[None]; dr=un(dr+ax[:,None]*wob[...,None]); return c+dr*(rho+h)[...,None]
def knot(BUN,axis,r=.029,n=2600,seed=7):
    """The bun: strands wound round its axis, not too neat."""
    rg=np.random.default_rng(seed); ax=un(axis); e=un(np.cross(ax,A(1,0,0))); q=np.cross(ax,e); T=np.linspace(0,1,16); u=rg.random(n); ph=rg.uniform(0,2*np.pi,n); turn=rg.uniform(1.6,3.2,n); th0=np.arccos(1-1.75*u); dth=rg.normal(0,.20,n)
    th=np.clip(th0[:,None]+dth[:,None]*(T-.5)[None]+.10*np.sin(3*(ph[:,None]+turn[:,None]*T[None])),.05,2.6); an=ph[:,None]+turn[:,None]*T[None]; R=r*(1+.10*np.sin(an*2+th*3)*np.sin(th)+.05*np.sin(an*5-th*4))*(rg.uniform(.90,1.03,n))[:,None]
    D=np.sin(th)[...,None]*(np.cos(an)[...,None]*e+np.sin(an)[...,None]*q)+.74*np.cos(th)[...,None]*ax; return BUN+ax*r*.42+D*R[...,None]
def baby(P,N,f,n=420,seed=11):
    """Short loose hairs along the hairline."""
    rg=np.random.default_rng(seed); k=np.where((abs(f)<.0022)&(P[:,2]>.78))[0]; i=rg.choice(k,n); T=np.linspace(0,1,6); L=rg.uniform(.005,.011,n); d=un(np.stack([np.sign(P[i,0])*.35+rg.normal(0,.35,n),-.55+rg.normal(0,.2,n),.35+rg.normal(0,.35,n)],1)); d=un(d-N[i]*(d*N[i]).sum(1,keepdims=True)*.9); return P[i][:,None]+d[:,None]*(L[:,None]*T[None])[...,None]+N[i][:,None]*(.0016*np.sin(np.pi*T*.7))[None,:,None]
def brows(P,N,w,n=300,seed=5,L=.0070):
    rg=np.random.default_rng(seed); w=w**3*(.12+.88*ss(abs(P[:,0]),.013,.026)); i=rg.choice(len(P),n,p=w/w.sum()); u=np.clip((abs(P[i,0])-.012)/.040,0,1); s=np.sign(P[i,0]); a=np.radians(52-48*ss(u,.0,.30)-28*u+rg.normal(0,9,n)); d=np.stack([s*np.cos(a),0*a,np.sin(a)],1); m=N[i]; d=un(d-m*(d*m).sum(1,keepdims=True)); T=np.linspace(0,1,5); l=L*rg.uniform(.6,1.,n)*(1-.25*u)
    return P[i][:,None]+d[:,None]*(l[:,None]*T[None])[...,None]+m[:,None]*(.0003+.0009*np.sin(np.pi*T*.8))[None,:,None]
def lashes(V,G,up=.85,low=.35,seed=6):
    """Along the lash strips of the base mesh."""
    rg=np.random.default_rng(seed); O=[]
    for q in 'lr':
        c=V[np.unique(np.array(G[f'helper-{q}-eye']))].mean(0)
        for k,(nm,sc,cnt) in enumerate((('1',None,0),('2',None,0))):
            F=G[f'helper-{q}-eyelashes-{nm}']; E={}
            for f in F:
                for x,y in zip(f,f[1:]+f[:1]): E.setdefault(x,set()).add(y); E.setdefault(y,set()).add(x)
            vs=list(E); d={i:np.linalg.norm(V[i]-c) for i in vs}; lim=np.percentile(list(d.values()),33); root=[i for i in vs if d[i]<lim+1e-9]
            def path(r):
                p=[r]
                while len(p)<4:
                    nx=[j for j in E[p[-1]] if j not in p and d[j]>d[p[-1]]+.0006]
                    if not nx: break
                    p.append(max(nx,key=lambda j:d[j]-.6*np.linalg.norm(V[j]-V[p[-1]])))
                return p
            Pn={r:path(r) for r in root}; Pn={r:p for r,p in Pn.items() if len(p)>=2}; T=np.linspace(0,1,6)
            line=lambda p:np.stack([np.interp(T,np.linspace(0,1,len(p)),V[p][:,a]) for a in range(3)],1)
            upper=np.mean([V[r][2] for r in Pn])>c[2]; s=up if upper else low
            for r in Pn:
                for t in E[r]:
                    if t in Pn and r<t:
                        a,b=line(Pn[r]),line(Pn[t]); m=max(2,int(np.linalg.norm(a[0]-b[0])/(.00042 if upper else .0008)))
                        for u in rg.random(m): z=a*(1-u)+b*u; l=s*rg.uniform(.75,1.05); O.append(z[0]+(z-z[0])*l)
    return np.array(O)
