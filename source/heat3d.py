# SPDX-License-Identifier: AGPL-3.0-or-later
"""heat3d.py OUT [px]: standing 3D man for the workout heatmap, front and back, no active muscles: body-<side>.webp (transparent) plus
body-<side>-map.png in the same frame, a lossless grey picture whose value is the number of the muscle (0 = none, no smoothing); numbers.json: number -> name.
Under the clothes of the woman the number is CLOTH higher: whoever colours the muscle has to lighten the dark cloth first."""
from ren import *; import os,json
from PIL import Image
CLOTH=100; OUT=sys.argv[1]; PX=int(sys.argv[2]) if len(sys.argv)>2 else 1400; os.makedirs(OUT,exist_ok=True)
def figure(t):
    """At ease: symmetrical, so left and right can be compared, arms a little away from the body, open hands, palms towards the thighs."""
    M=moves; s=M.Scene(); s.relaxed=True; M.stand(s,.12,14,.0,1); a,b=np.radians(18),np.radians(9)
    for m in(-1,1): e=s.sho(m)+unit(A(m*np.sin(a),-.03,-np.cos(a)))*M.UPPER; d=unit(A(m*np.sin(b),.12,-np.cos(b))); s.arm(m,e+d*(M.FORE-.02),palm=unit(A(-m*.75,.65,0)),el=e,flat=unit(d+A(-m*.05,.06,0)))
    s.head(.02); return s,None
class Open(Body):
    """The fold of the armpit is let out: under a hanging arm it would be a black hole in the picture."""
    def pose(b,s,*q,**k):
        V=super().pose(s,*q,**k); m=np.zeros(len(V))
        for l,g in(('l',-1),('r',1)):
            for y in(-1,1): Q=b.V-(b.J[l+'-shoulder']+A(-g*.012,y*.03,-.085)); m=np.maximum(m,np.clip(1.4*np.exp(-(Q**2/np.array([.030,.030,.040])**2).sum(1)),0,1))
        m=(m*b.used*(m>.03))[:,None]
        for _ in range(60): V=V+m*(b.L@V-V)
        return V
moves.figure=figure; VW['figure']=({},(0,2,(0,0,.93),1.95),(180,2,(0,0,.93),1.95))
z=Studio(PX,64); z.b.__class__=Open; z.frame('figure',0,[0,1],[OUT+'/f.png',OUT+'/b.png'],active={})
names=sorted(set(look.NM.values())); num={i+1:n for i,n in enumerate(names)}; own=np.array([look.NM[int(g)] for g in look.ids]); D=np.stack([look.S[:,own==n].min(1) for n in names],1)
none=look.head+look.hand+look.foot; me=z.f.data; mt=bpy.data.materials.new('n'); mt.use_nodes=True; N=mt.node_tree.nodes; N.clear(); L=mt.node_tree.links.new
em=N.new('ShaderNodeEmission'); o=N.new('ShaderNodeOutputMaterial'); L(em.outputs[0],o.inputs[0]); c=N.new('ShaderNodeCombineColor'); L(c.outputs[0],em.inputs[0]); at=[N.new('ShaderNodeAttribute') for _ in range(3)]; [L(a.outputs['Fac'],c.inputs[i]) for i,a in enumerate(at)]
C=np.concatenate([D,none[:,None],look.shF[:,None]],1); C=np.pad(C,((0,0),(0,-C.shape[1]%3)))+1.   # +1: distances stay positive
for k in range(C.shape[1]): me.attributes.new(f'd{k}','FLOAT','POINT').data.foreach_set('value',C[z.pm,k].astype(np.float32))
me.materials.clear(); me.materials.append(mt); s=z.s; s.cycles.samples=1; s.cycles.use_denoising=False; s.cycles.pixel_filter_type='BOX'; s.cycles.filter_width=.01; q=s.render.image_settings; q.file_format='OPEN_EXR'; q.color_depth='32'; q.color_mode='RGBA'
for g in s.collection.objects:
    if g is not z.f and g.type not in('CAMERA','LIGHT'): g.hide_render=True
F={}
for i,w in enumerate('fb'):
    X=[]
    for k in range(0,C.shape[1],3):
        for j in range(3): at[j].attribute_name=f'd{k+j}'
        cam(s,*VW['figure'][1+i]); s.render.filepath=f'{OUT}/x.exr'; bpy.ops.render.render(write_still=True); im=bpy.data.images.load(f'{OUT}/x.exr',check_existing=False); a=np.empty(PX*PX*4,np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); X.append(a.reshape(PX,PX,4)[::-1])
    al=X[0][...,3]>.5; Y=np.concatenate([x[...,:3] for x in X],2)-1; d=Y[...,:len(names)]; h=Y[...,len(names)]; cl=Y[...,len(names)+1]>0; m=np.where(al&((.085-d.min(2))*.6-.03*h>0)&(h<.5),d.argmin(2)+1,0).astype(np.uint8); m[(m>0)&cl]+=CLOTH; F[w]=m
os.remove(OUT+'/x.exr'); B=[]
for w in 'fb': B.append(Image.open(f'{OUT}/{w}.png').convert('RGBA'))
a=np.maximum(np.array(B[0])[...,3],np.array(B[1])[...,3])>8; ys,xs=np.where(a); half=max(PX/2-xs.min()+10,xs.max()-PX/2+10,286*PX/1470); box=(int(PX/2-half),max(0,ys.min()-10),int(PX/2+half),min(PX,ys.max()+11,max(0,ys.min()-10)+round(1372*PX/1470)))
for w,n,b in zip('fb',('front','back'),B):
    b.crop(box).save(f'{OUT}/body-{n}.webp',quality=90,method=6); Image.fromarray(F[w],'L').crop(box).save(f'{OUT}/body-{n}-map.png'); os.remove(f'{OUT}/{w}.png'); u=np.unique(F[w]); print(n,b.crop(box).size,[num[i%CLOTH] for i in u if i])
json.dump(num,open(OUT+'/numbers.json','w'),indent=1)
