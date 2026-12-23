# SPDX-License-Identifier: AGPL-3.0-or-later
"""Gear primitives of the solved scene -> Blender meshes. Black iron, dark grey steel."""
import bpy,bmesh,numpy as np
from mathutils import Matrix
M={}
def mat(k):
    if k in M: return M[k]
    c,r,mt={'iron':((.028,.028,.031),.45,0),'steel':((.42,.43,.45),.28,.9),'frame':((.085,.088,.095),.42,.1),'pad':((.022,.022,.025),.6,0),'floor':((.55,.55,.56),.9,0)}[k]; m=bpy.data.materials.new(k); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=mt; M[k]=m; return m
def frame(a,b):
    z=np.array(b)-a; L=np.linalg.norm(z); z/=L; x=np.cross([0,0,1.] if abs(z[2])<.9 else [0,1.,0],z); x/=np.linalg.norm(x); return np.stack([x,np.cross(z,x),z],1),L
def put(bm,R,c,m,bevel=0.,name='g'):
    if bevel: bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.calc_face_angle(0)>.9],offset=bevel,segments=3,affect='EDGES',profile=.6)
    T=np.eye(4); T[:3,:3]=R; T[:3,3]=c; bm.transform(Matrix(T.tolist())); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(mat(m)); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    try: me.set_sharp_from_angle(angle=.6)
    except Exception: pass
    return o
def lathe(a,b,prof,m):
    """prof: (distance along a->b, radius) list"""
    R,L=frame(a,b); bm=bmesh.new(); n=64; rings=[[bm.verts.new((r*np.cos(t),r*np.sin(t),h)) for t in np.linspace(0,2*np.pi,n,endpoint=False)] for h,r in prof]
    for p,q in zip(rings,rings[1:]):
        for i in range(n): bm.faces.new((p[i],p[(i+1)%n],q[(i+1)%n],q[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); return put(bm,R,np.array(a),m)
def build(s):
    out=[]; k_n=0; disc={d[0]:d for d in s.discs}
    for p in s.p:
        g,t=int(p[0]),int(p[1]); v=p[3:]
        if g<=25 or g>=150: continue
        if t==3:
            a,b,r=v[:3],v[3:6],v[6]; L=np.linalg.norm(b-a)
            if g in disc and r>.05:
                e=.004; h=L; out.append(lathe(a,b,[(0,.030),(0,r*.30),(.006,r*.33),(.008,r*.70),(0,r*.76),(0,r-e),(e,r),(h-e,r),(h,r-e),(h,r*.76),(h-.008,r*.70),(h-.006,r*.33),(h,r*.30),(h,.030)],'iron'))
            else: e=min(.0025,r*.2); out.append(lathe(a,b,[(0,r-e),(e,r),(L-e,r),(L,r-e)],'pad' if r>.035 and L>.2 else 'steel'))
        elif t==0: a,b=v[:3],v[3:6]; out.append(lathe(a,b,[(0,v[6]),(np.linalg.norm(b-a),v[7])],'frame'))
        elif t==2:
            c=v[:3]; R=np.stack([v[3:6],v[6:9],v[9:12]],1); h=v[12:15]; k_n+=1; h=h-.00025*(k_n%7); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2.); bm.transform(Matrix(np.diag([*h,1.]).tolist())); pad=(h.min()>.03 and v[15]>.011) or g==40
            if pad: k_=int(np.argmin(h)); bmesh.ops.bevel(bm,geom=[e for e in bm.edges if abs((e.verts[0].co-e.verts[1].co)[k_])>1e-6],offset=min(.045,np.sort(h)[1]*.35),segments=6,affect='EDGES',profile=.5)
            out.append(put(bm,R,c,'pad' if pad else 'frame',min(v[15],h.min()*.8)))
        elif t==1: c=v[:3]; R=np.stack([v[3:6],v[6:9],v[9:12]],1); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=16,radius=1.); bm.transform(Matrix(np.diag([*v[12:15],1.]).tolist())); out.append(put(bm,R,c,'frame'))
    for Q,w in getattr(s,'sweep',[]):   # bent square tube in the y-z plane
        bm=bmesh.new(); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); U=np.cross(T,[1.,0,0]); rg=[[bm.verts.new((*(q+np.array([1.,0,0])*a*w+u*b*w),)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))] for q,u in zip(Q,U)]
        for p,q in zip(rg,rg[1:]):
            for i in range(4): bm.faces.new((p[i],p[(i+1)%4],q[(i+1)%4],q[i]))
        bm.faces.new(rg[0][::-1]); bm.faces.new(rg[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); out.append(put(bm,np.eye(3),np.zeros(3),'frame'))
    if getattr(s,'ez',None):
        cu=bpy.data.curves.new('ez','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0140; cu.bevel_resolution=6; P=[np.array(p) for p in s.ez]; Q=[P[0]]
        for a,b,c in zip(P,P[1:],P[2:]):   # rounded bends
            u=b+(a-b)/np.linalg.norm(a-b)*.018; v=b+(c-b)/np.linalg.norm(c-b)*.018; Q+=[(1-t)**2*u+2*t*(1-t)*b+t*t*v for t in np.linspace(0,1,7)]
        Q.append(P[-1]); sp=cu.splines.new('POLY'); sp.points.add(len(Q)-1); [setattr(p,'co',(*q,1)) for p,q in zip(sp.points,Q)]; o=bpy.data.objects.new('ez',cu); me=bpy.data.meshes.new_from_object(o); bpy.data.objects.remove(o); bpy.data.curves.remove(cu); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.clear(); me.materials.append(mat('steel')); o=bpy.data.objects.new('ez',me); bpy.context.scene.collection.objects.link(o); out.append(o)
    return out
