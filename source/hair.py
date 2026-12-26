# SPDX-License-Identifier: AGPL-3.0-or-later
"""Short haircut made of strands: longer and swept on top, short on the sides, fading at the edges. Built once on the rest head, then it follows the head."""
import bpy,numpy as np
from mathutils import Matrix
KP=(0,18,34,46,58,72,80,85,94,98,108,118,126,145,180); KZ=(.876,.878,.886,.879,.858,.838,.806,.793,.790,.787,.786,.785,.780,.773,.769)
EAR=((.056,.8245),(.048,.8285),(.040,.8245),(.0345,.814),(.0335,.802),(.038,.788),(.047,.7765),(.056,.7715),(.0615,.776),(.0600,.790),(.0595,.805),(.0605,.817))   # outline of the ear seen from the side (y, z)
def ear(P):
    """Distance from the outline of the ear, negative on the ear."""
    q=P[:,1:3]; E=np.array(EAR); d=np.full(len(q),9.); inn=np.zeros(len(q),bool)
    for a,b in zip(E,np.roll(E,-1,0)):
        e=b-a; t=np.clip((q-a)@e/(e@e),0,1); d=np.minimum(d,np.linalg.norm(q-a-t[:,None]*e,axis=1)); c=(a[1]>q[:,1])!=(b[1]>q[:,1]); inn^=c&(q[:,0]<(b[0]-a[0])*(q[:,1]-a[1])/(b[1]-a[1]+1e-12)+a[0])
    return np.where(np.abs(P[:,0])>.05,np.where(inn,-d,d),9.)
def line(P):
    """Signed height above the hairline (forehead, temples, sideburns, round the ears, nape)."""
    x,y,z=P.T; ph=np.degrees(np.arctan2(abs(x),y-.060)); h=z-np.interp(ph,KP,KZ)+(.0022*np.sin(ph*1.3+x*90)+.0016*np.sin(ph*3.1+2))*(ph<70); return np.where(z<.74,-1,np.minimum(h,(ear(P)-.0030)*1.)),ph
def make(P,N,n=15000,seed=5):
    rg=np.random.default_rng(seed); ss=lambda v,a,b:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1)); f,ph=line(P); k=np.where(f>-.004)[0]
    i=rg.choice(k,n); f=f[i]; p=P[i]+rg.normal(0,.0009,(n,3)); m=N[i]; p-=m*((p-P[i])*m).sum(1,keepdims=True); keep=rg.random(n)<.15+.85*ss(f,-.004,.012); p,m,f=p[keep],m[keep],f[keep]; n=len(p); z=p[:,2]
    top=ss(z,.856,.888)*ss(m[:,2],.05,.55); fro=ss(p[:,1],.08,.14)*top; L=(.0045+.0165*top+.004*fro)*(.45+.55*ss(f,0,.02))*rg.uniform(.75,1.15,n)
    sw=np.stack([.55+0*z,.30+.0*z,.0*z],1)*top[:,None]+np.stack([0*z,-.35+0*z,-.9+0*z],1)*(1-top[:,None]); sw-=m*(sw*m).sum(1,keepdims=True); sw/=np.linalg.norm(sw,axis=1,keepdims=True)+1e-9
    lift=(.42+.40*fro)*top+.16*(1-top); d=sw+m*lift[:,None]+rg.normal(0,.13,(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); T=np.linspace(0,1,6)
    Q=p[:,None]+d[:,None]*(L[:,None]*T)[...,None]-m[:,None]*(L*(.30*top+.08))[:,None,None]*(T**2)[None,:,None]
    from scipy.spatial import cKDTree
    c=rg.choice(n,max(1,n//22),replace=False); _,j=cKDTree(p[c]).query(p); w=(.62*top+.15)[:,None,None]*(T**1.3)[None,:,None]; tip=Q[c[j]]-p[c[j]][:,None]+p[:,None]*.35+p[c[j]][:,None]*.65; Q=Q*(1-w)+tip*w   # tufts
    cu=bpy.data.hair_curves.new('hair'); cu.add_curves([6]*n); cu.points.foreach_set('position',Q.astype(np.float32).ravel()); cu.points.foreach_set('radius',np.tile(np.array([.00042,.00042,.0004,.00034,.00024,.0001],np.float32),n))
    mt=bpy.data.materials.new('hair'); mt.use_nodes=True; b=mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.050,.044,.040,1); b.inputs['Roughness'].default_value=.42; cu.materials.append(mt); o=bpy.data.objects.new('hair',cu); bpy.context.scene.collection.objects.link(o); return o
def follow(o,R,t): M=np.eye(4); M[:3,:3]=R; M[:3,3]=t; o.matrix_world=Matrix(M.tolist())

def bun(c,axis,r=.027,n=72):
    """Bun of the female figure: hair wound round its axis, with a tie at the base. Vertices, faces and shade of each vertex, on the rest head."""
    axis=axis/np.linalg.norm(axis); e=np.cross(axis,(1.,0,0)); e/=np.linalg.norm(e); q=np.cross(axis,e); th=np.linspace(0,np.pi,n); ph=np.linspace(0,2*np.pi,2*n,endpoint=False); T,H=np.meshgrid(th,ph,indexing='ij')
    w=T*5.2-H; k=np.sin(w*1.)*np.sin(T); g=np.sin(w*9+np.sin(T*7))*np.sin(T); R=r*(1+.055*k+.012*g); D=np.sin(T)[...,None]*(np.cos(H)[...,None]*e+np.sin(H)[...,None]*q)+.80*np.cos(T)[...,None]*axis
    V=(np.array(c)+axis*r*.52+D*R[...,None]).reshape(-1,3); m=2*n; F=[(a*m+b,(a+1)*m+b,(a+1)*m+(b+1)%m,a*m+(b+1)%m) for a in range(n-1) for b in range(m)]; return V,F
