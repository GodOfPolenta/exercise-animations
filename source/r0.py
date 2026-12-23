# SPDX-License-Identifier: AGPL-3.0-or-later
import bpy,numpy as np,sys,time
from body import load
def scene(W=700,samples=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=samples; s.cycles.use_denoising=True; s.render.resolution_x=s.render.resolution_y=W; s.render.film_transparent=True; s.view_settings.view_transform='Standard'
    if __import__('os').environ.get('GPU'):   # graphics card instead of the processor
        q=bpy.context.preferences.addons['cycles'].preferences; q.compute_device_type='OPTIX'; q.get_devices()
        for d in q.devices: d.use=d.type=='OPTIX'
        s.cycles.device='GPU'; s.cycles.denoising_use_gpu=True; s.render.use_persistent_data=True
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
    for loc,e,sz in(((-2.6,1.6,3.0),120,.7),((3.0,.6,1.2),34,1.6),((.4,-3,2.6),90,1.2)):
        l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=sz; o=bpy.data.objects.new('l',l); s.collection.objects.link(o); o.location=loc; from mathutils import Vector; o.rotation_euler=(Vector((0,0,.1))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return s
def cam(s,az,el,T,size):
    from mathutils import Vector
    a,e=np.radians(az),np.radians(el); d=np.array([np.sin(a)*np.cos(e),np.cos(a)*np.cos(e),np.sin(e)]); c=bpy.data.cameras.get('c') or bpy.data.cameras.new('c'); o=bpy.data.objects.get('c')
    if o is None: o=bpy.data.objects.new('c',c); s.collection.objects.link(o)
    D=7.; o.location=np.array(T)+d*D; o.rotation_euler=Vector(-d).to_track_quat('-Z','Y').to_euler(); c.angle=2*np.arctan(size/2/D); s.camera=o
def mesh(s,V,F,name='b',col=(.72,.72,.73),sub=2):
    used=np.unique(np.concatenate(F)); m=-np.ones(len(V),int); m[used]=np.arange(len(used)); me=bpy.data.meshes.new(name); me.from_pydata(V[used].tolist(),[],[[int(m[i]) for i in f] for f in F]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o=bpy.data.objects.new(name,me); s.collection.objects.link(o)
    if sub: q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=sub
    mt=bpy.data.materials.new(name); mt.use_nodes=True; b=mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=.55; me.materials.append(mt); return o
