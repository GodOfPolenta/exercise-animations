# SPDX-License-Identifier: AGPL-3.0-or-later
"""Eyes: upper lids slid up over the eyeball, dark lash line, iris with rim, pupil and a catchlight. LID = lift in mm (0 = as before)."""
import os, numpy as np
from sculpt import WOMAN
LID=float(os.environ.get('LID','-.5')); ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
IRIS_DZ=-.0002
def ball(V,G,q): E=V[np.unique(np.array(G[f'helper-{q}-eye']))]; c=E.mean(0); return c,float(np.median(np.linalg.norm(E-c,axis=1)))
def polar(P,c): D=P-c; return D[:,0],np.degrees(np.arctan2(D[:,2],D[:,1])),np.linalg.norm(D,axis=1),D
def lids(V,G):
    """Body vertices with the upper lids raised: they turn about the eyeball, less towards the corners and up to the fold."""
    V=V.copy(); B=np.unique(np.array(G['body']))
    for q in 'lr':
        c,R=ball(V,G,q); dx,th,d,D=polar(V[B],c); w=np.sqrt(np.clip(1-(dx/.0150)**2,0,1))*ss(-d,-(R+.0095),-(R+.0030))*ss(th,-14,-3)*ss(-th,-62,-22)*(D[:,1]>0)
        a=np.radians(np.degrees(LID/1000/R)*w); s,k=np.sin(a),np.cos(a); y,z=D[:,1],D[:,2]; N=D.copy(); N[:,1]=y*k-z*s; N[:,2]=z*k+y*s; V[B]=c+N
    return V
def lash(P,V,G):
    """0..1 on the edge of the lids (upper strong, lower weak) of the subdivided rest body P."""
    L=np.zeros(len(P))
    for q in 'lr':
        c,R=ball(V,G,q); dx,th,d,D=polar(P,c); near=(d<R+.0030)&(D[:,1]>0)&(abs(dx)<.0150); X=np.linspace(-.0105,.0105,15); up=[];lo=[];x_=[]
        for x in X:
            t=np.sort(th[near&(abs(dx-x)<.0011)]); t=t[(t>-45)&(t<45)]
            if len(t)<8: continue
            g=np.diff(t); i=int(np.argmax(g))
            if g[i]<9 or not -6<t[i+1]<24 or not -38<t[i]<-14: continue   # inner corner: no clean opening
            up.append(t[i+1]); lo.append(t[i]); x_.append(x)
        pu,pl=np.polyfit(x_,up,3),np.polyfit(x_,lo,2); e=np.clip(dx,x_[0]-.001,x_[-1]+.001); end=ss(dx,x_[0]-.0030,x_[0]+.0005)*ss(-dx,-x_[-1]-.0030,-x_[-1]+.0005); n=near*end
        out=np.where(np.sign(dx)==np.sign(c[0]),1.,.75)   # a little stronger on the outer half
        L=np.maximum(L,n*out*np.exp(-(np.clip(th-np.polyval(pu,e)-(3. if WOMAN else 1.5),0,None)/(3.4 if WOMAN else 2.6))**2)*(th>np.polyval(pu,e)-6)); L=np.maximum(L,.38*n*np.exp(-(np.clip(np.polyval(pl,e)-th-1,0,None)/2.)**2)*(th<np.polyval(pl,e)+6)*(th<0))
    return L
def material(o,V,J,eu,G):
    """Iris painted from the position on the eyeball, so it stays round and sharp at any size."""
    P=V[eu]; A=np.ones((len(eu),3),np.float32)
    for q in 'lr': j=J[q+'-eye']; m=(np.sign(P[:,0])==np.sign(j[0]))&(P[:,1]>j[1]); A[m]=np.stack([P[m,0]-(j[0]+np.sign(j[0])*.0002),P[m,2]-(j[2]+IRIS_DZ),0*P[m,0]],1)*100   # cm
    o.data.attributes.new('exy','FLOAT_VECTOR','POINT').data.foreach_set('vector',A.ravel()); nt=o.data.materials[0].node_tree; N=nt.nodes; L=nt.links.new; bs=N['Principled BSDF']; bs.inputs['Roughness'].default_value=.35
    a=N.new('ShaderNodeAttribute'); a.attribute_name='exy'; ln=N.new('ShaderNodeVectorMath'); ln.operation='LENGTH'; L(a.outputs['Vector'],ln.inputs[0]); r=N.new('ShaderNodeValToRGB'); L(ln.outputs['Value'],r.inputs[0]); cr=r.color_ramp
    S=((.0,.004),(.225,.004),(.255,.045 if WOMAN else .10),(.40,.085 if WOMAN else .19),(.50,.045 if WOMAN else .10),(.545,.022),(.590,.030),(.650,.80),(1.,.74))
    while len(cr.elements)<len(S): cr.elements.new(.5)
    for e,(p,v) in zip(cr.elements,S): e.position=p; e.color=(v,v,v,1)
    dl=N.new('ShaderNodeVectorMath'); dl.operation='DISTANCE'; dl.inputs[1].default_value=(-.17,.17,0); L(a.outputs['Vector'],dl.inputs[0]); mr=N.new('ShaderNodeMapRange'); L(dl.outputs['Value'],mr.inputs['Value']); [setattr(mr.inputs[k],'default_value',v) for k,v in(('From Min',.085),('From Max',.115),('To Min',1.),('To Max',0.))]
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L(mr.outputs[0],mx.inputs[0]); L(r.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(1,1,1,1); L(mx.outputs[2],bs.inputs['Base Color'])
    bs.inputs['Emission Color'].default_value=(1,1,1,1); em=N.new('ShaderNodeMath'); em.operation='MULTIPLY'; em.inputs[1].default_value=.75; L(mr.outputs[0],em.inputs[0]); L(em.outputs[0],bs.inputs['Emission Strength'])
