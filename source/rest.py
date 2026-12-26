# SPDX-License-Identifier: AGPL-3.0-or-later
"""Once: subdivided rest body, muscle fields smoothed on the surface, fibre coordinate. -> rest.npz"""
import bpy,numpy as np,time,scipy.sparse as sp,scipy.sparse.linalg as sl
from r0 import scene,mesh
from sculpt import *
V,G,J=load(MAN if WOMAN else MIX); s=scene(); o=mesh(s,V,G['body'],sub=2); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); n=len(me.vertices)
def get(c,a,k,t=np.float32): b=np.empty(len(c)*k,t); c.foreach_get(a,b); return b.reshape(-1,k)
P=get(me.vertices,'co',3).astype(float); N=get(me.vertex_normals,'vector',3).astype(float); E=get(me.edges,'vertices',2,np.int32)
W=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(n,n)).tocsr(); W=sp.diags(1/np.asarray(W.sum(1)).ravel())@W
an=rest_anat(J); ids=np.array(list(an.mus)); S=np.empty((n,len(ids)),np.float32); T=np.zeros((n,3)); best=np.full(n,9.)
raw=[]; AL=np.zeros((n,len(ids)),np.float32)
for c,g in enumerate(ids):
    q=an.mus[g]; X=np.concatenate([p for p,_ in q['poly']]); r=np.concatenate([np.interp(np.linspace(0,1,len(p)),np.linspace(0,1,len(w)),w) for p,w in q['poly']]); t=np.concatenate([np.gradient(p,axis=0) for p,_ in q['poly']]); t/=np.linalg.norm(t,axis=1,keepdims=True)
    d,i=cKDTree(X).query(P,k=5); sd=(d-r[i]).min(1)
    if 'pad' in q: c_,R_,e_,k_=q['pad']; e_=e_*np.array([1,2.2,1]); l=np.abs((P-c_)@R_)/e_; sd=((l**k_).sum(1)**(1/k_)-1)*e_[[0,2]].min()
    elif q['name']=='rectus-abdominis': sd=sd+.004
    elif q['name']=='sartorius': sd=sd+.014
    S[:,c]=sd; w=1/(d+.004)**2; al=np.concatenate([np.linspace(0,1,len(p)) for p,_ in q['poly']]); AL[:,c]=(w*al[i]).sum(1)/w.sum(1); raw.append((w[...,None]*t[i]).sum(1)/w.sum(1)[:,None])
for _ in range(14): S=.35*S+.65*(W@S)
o2=np.argsort(S,1)[:,:2]; a=np.arange(n); s1,s2=S[a,o2[:,0]],S[a,o2[:,1]]
raw=np.stack(raw,1)[a,o2[:,0]]; side=np.cross(raw,N); side/=np.linalg.norm(side,axis=1,keepdims=True)+1e-9
along=AL[a,o2[:,0]]
lab=o2[:,0]; same=lab[E[:,0]]==lab[E[:,1]]; e=E[same]; m=len(e); B=sp.coo_matrix((np.r_[np.ones(m),-np.ones(m)],(np.r_[a[:0],np.arange(m),np.arange(m)],np.r_[e[:,0],e[:,1]])),(m,n)).tocsr(); rhs=((P[e[:,0]]-P[e[:,1]])*(side[e[:,0]]+side[e[:,1]])/2).sum(1)
u,info=sl.cg(B.T@B+1e-7*sp.eye(n),B.T@rhs,maxiter=1500,rtol=1e-4); print('T cg',info,u.min(),u.max())
PV=None
if WOMAN:   # the same vertices on her: muscles, hairline, face and seams are described once, on the man. Muscles measured on her own shape have ragged edges
    PV=P; o=mesh(s,load(MIX)[0],G['body'],'w',sub=2); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); P=get(me.vertices,'co',3).astype(float); N=get(me.vertex_normals,'vector',3).astype(float); assert len(PV)==n
H=__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/'; np.savez(H+('rest-dummy.npz' if FACE=='dummy' else 'rest-woman.npz' if WOMAN else 'rest.npz'),P=P,N=N,**({} if PV is None else {'PV':PV}),lab=ids[lab],gap=s2-s1,s1=s1,fib=u,along=along,S=S.astype(np.float16),ids=ids); import json; json.dump({int(g):q['name'] for g,q in an.mus.items()},open(H+'names.json','w'))
