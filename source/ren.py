# SPDX-License-Identifier: AGPL-3.0-or-later
import bpy,numpy as np,sys,time
import os; HERE=os.path.dirname(os.path.abspath(__file__))+'/'
from r0 import scene,cam,mesh
from pose import *; from sculpt import FACE,egg,WOMAN; import look,gear3d,moves; from views import V as VW
moves.Scene=Man
import fixes; fixes.install()
import adjbench; adjbench.install(Man)
import more
S0,W0,Y0=18,-9,.155
def curl21(t):
    """EZ bar, hands on the outer bends (half-turned grip); the wrist opens a little at the bottom and closes at the top."""
    M=moves; s=M.Scene(); M.stand(s,.13,12,.0,1); ang=M.mix(S0,90,t*2) if t<.5 else M.mix(90,138,t*2-1); X=A(1,0,0); a=np.radians(ang); d=A(0,np.sin(a),-np.cos(a)); N=A(0,np.cos(a),np.sin(a)); w=float(np.interp(t,(0,.25,.5,1),(W0,W0*.4,4,16))); wa=np.radians(w); Nb=N*np.cos(wa)-d*np.sin(wa); gx=.205; H={}
    for m in(-1,1):
        e=s.sho(m)+unit(A(m*.03,Y0,-1))*M.UPPER; bar=unit(X*m*np.cos(np.radians(22))+Nb*np.sin(np.radians(22))); h=s.wrist(m,e,d,N,w,bar); d1=unit(A(m*gx-e[0],h[1]-e[1],h[2]-e[2])); n1=unit(N-d1*(N@d1)); h=s.wrist(m,e,d1,n1,w,bar); H[m]=(e,h,n1,bar)
    c=(H[1][1]+H[-1][1])/2; c[0]=0
    for m in(-1,1): e,h,n1,bar=H[m]; s.arm(m,h,palm=n1,el=e,bar=bar,bend=w)
    s.ezbar(c,Nb); s.head(.0); s.folds(); return s,None
for k,v in vars(moves.curl21).items(): setattr(curl21,k,v)
moves.curl21=curl21
def split(t):
    """Split squat, dumbbells at the sides: the feet never move, left foot in front, right one on the ball of the foot; back knee close to the floor."""
    M=moves; X,Y=A(1,0,0),A(0,1,0); s=M.Scene(); s.torso(A(0,M.mix(-.02,.01,t),M.mix(.80,.525,t)),M.upright(M.mix(3,9,t))); s.leg(-1,A(-.10,.36,.09),unit(A(-.06,1,0)),A(-.08,1,.0))
    p=np.radians(M.mix(42,64,t)); toe=A(.0,np.cos(p),-np.sin(p)); up=A(0,np.sin(p),np.cos(p)); s.leg(1,A(.10,-.50,.015)-toe*.13+up*.09,toe,A(.03,1,-.4),up=up)
    for i,m in enumerate((-1,1)): sh=s.sho(m); h=sh+A(m*.075,.015,-.619); s.arm(m,h,A(0,-1,0),-X*m,bar=Y); s.dumbbell(110+5*i,h,Y)
    s.head(np.radians(3)); s.folds(); return s,None
split.id='split-squat'; split.cyclic=False; split.timeline=[[0,0],[.5,0],[2.4,1],[2.65,1],[3.85,0]]; moves.split=split
_q=('vastus-lateralis','vastus-medialis','rectus-femoris')   # one-sided: ':L' is his left (front) leg, ':R' the right
VW['split']=({**{k+':L':1 for k in _q},'gluteus-maximus:L':1,**{k+':R':.5 for k in _q},**{k+':L':.5 for k in('adductors','biceps-femoris','semitendinosus','soleus')}},(-58,6,(0,-.06,.80),1.86),(128,8,(0,-.06,.80),1.86))
VW['cablelat']=({'deltoid-lat:R':1,'deltoid-ant:R':.5,'deltoid-post:R':.5,'trapezius:R':.5},)+VW['cablelat'][1:]; VW['lunge']=(VW['split'][0],)+VW['lunge'][1:]
VW['bench']=(VW['bench'][0],(-52,26,(.02,-.27,.60),2.05),VW['bench'][2])
for _n,_a,_b in(('jchest',((-.285,-.092,1.047),2.62),((.158,-.544,.937),2.75)),('jshoulder',((-.149,.86,.993),2.73),((.298,.43,1.042),2.45)),('jrow',((-.051,.759,1.034),2.57),((.249,.526,1.09),2.45)),('jleg',((.002,.127,1.026),2.56),((-.023,.209,.931),2.66)),('legext',((.032,.085,.704),1.71),((-.055,-.014,.62),1.93)),('legcurl',((-.017,.013,.484),1.80),((-.038,-.068,.508),1.84))): VW[_n]=(VW[_n][0],VW[_n][1][:2]+_a,VW[_n][2][:2]+_b)   # whole rack and bench in the picture (fit.py)
VW['hipthrust']=(VW['hipthrust'][0],VW['hipthrust'][1],(60,-8,(-.02,.245,.40),1.8))   # from low on the side: the glutes are the point of this exercise
import fixes2; fixes2.install(); import fixes3; fixes3.install()
import common, rings, assisted, machines, cardio, cables, free, bodyweight, kettle, bands, floor, gym2, cables2, dumb2, legs2, stretch, bar5   # popular exercises, rings, rower and floor, assisted versions, machines of a gym, cardio, cables, more free weights
import fixes4; fixes4.install(); import fixes5; fixes5.install(); cardio.install()
_c=HERE+'cams'+SFX+'.json'   # windows measured by fit.py: man and gear always inside the picture
if __import__('os').path.exists(_c):
    for _k,_v in __import__('json').load(open(_c)).items():
        _n,_i=_k.rsplit('-',1)
        if _n in VW: _t=list(VW[_n]); _t[1+int(_i)]=_t[1+int(_i)][:2]+(tuple(_v[:3]),_v[3]); VW[_n]=tuple(_t)
PRESS=('bench','ohp','jchest','jshoulder','dip','squat','dbpress','seatbb','chestdip')   # the bar low on the palm, over the forearm; everything that pulls hangs nearer the fingers
BEND={**{k:(-17,-5) for k in ('pulldown','closepulldown','pullup','pullupbar')},'legraise':(-14,-14),'bench':(-6,-15),'squat':(-14,-10),'ohp':(-14,-8),'seatbb':(-14,-8),'chestdip':(-10,-14),'dip':(-10,-14),'dbpress':(-10,-6),'jchest':(-14,-6),'jshoulder':(-14,-8)}   # wrist at the start and at the end: under a bar it is slightly open, never rigid
_j=HERE+'joints'+SFX+'.json'; TAB={k:{int(i):v for i,v in q.items()} for k,q in __import__('json').load(open(_j)).items()} if __import__('os').path.exists(_j) else {}
_w=HERE+'warp'+SFX+'.json'; WARP=__import__('json').load(open(_w)) if __import__('os').path.exists(_w) else {}   # warp.py: even speed of the body along the movement
OUT=dict.fromkeys(('lunge','calf','dbsquat','split','shrug','bulgarian','fwdlunge'),.022) if WOMAN else {}
if WOMAN: OUT['fwdlunge']=.032; OUT['lunge']=.032; OUT['dbcurl']=.024
_g=HERE+'pads'+SFX+'.json'; PADS=__import__('json').load(open(_g)) if WOMAN and __import__('os').path.exists(_g) else {}   # contact.py: how much thicker each pad is for her, so she touches it as he does
def pads(s,n):
    """Thicker or thinner upholstery: only the face the body touches moves."""
    k=0
    for p in s.p:
        g,ty=int(p[0]),int(p[1]); v=p[3:]
        if g<=25 or g>=150: continue
        d=PADS.get(n,{}).get(str(k)); k+=1
        if d is None: continue
        if ty==2: x,q,m=d; v[:3]+=v[3+3*x:6+3*x]*q*m/2000; v[12+x]+=m/2000
        else: v[6]+=d[2]/1000; v[7]+=(d[2]/1000 if ty==0 else 0)
def scene_at(n,t):
    if n in WARP: t=float(np.interp(t,np.linspace(0,1,len(WARP[n])),WARP[n]))
    Man.out=OUT.get(n,0.)
    Man.bend0=float(np.interp(t,(0,1),BEND.get(n,(0,0)))); Man.grip_a=.070 if n in PRESS else .076; Man.tab=TAB.get(n); Man.now=t; Man.soft_=.998 if n in('birddog','deadbug') else .9925; s=getattr(moves,n)(t)[0]; pads(s,n); return s
class Studio:
    def __init__(z,W=560,samples=24):
        z.s=scene(W,samples); z.b=Body(); z.o=mesh(z.s,z.b.V0,z.b.G['body'],sub=2); z.used=np.unique(z.b.F); z.mat=z.o.data.materials[0]; z.shader(); z.o.hide_render=True; z.match()
        ef=z.b.G['helper-l-eye']+z.b.G['helper-r-eye']; z.e=mesh(z.s,z.b.V,ef,'e',(.75,.75,.75)); z.eu=np.unique(np.array(ef)); z.egg=egg() if FACE=='dummy' else None; z.e.hide_render=FACE=='dummy'; z.e=mesh(z.s,z.egg[0],[list(f) for f in z.egg[1]],'egg',(.43,.43,.44)) if z.egg else z.e; z.gear=[]; z.f=None; z.lash=0.; Man.bend0=0.; z.ref=look.lengths(moves.curl21(0.)[0])
        if z.egg: return
        if WOMAN:
            import strands as T_,hair; f_=look.HF; P_,N_=look.P0,look.R['N']; B_=look.BUNP; c_=lambda n,q,r,t,col=z.HAIR,**k:z.str.append(T_.curves(n,q,r,t,col,**k)); z.str=[]; t1=1-.35*np.linspace(0,1,14)**4
            c_('scalp',T_.scalp(P_,N_,f_,B_,style='part'),.00034,t1); c_('bun_',T_.knot(B_,B_-A(0,.030,.850)),.00036,np.ones(16)); c_('baby',T_.baby(P_,N_,f_),.00013,1-np.linspace(0,1,6)*.8); c_('brow_',T_.brows(P_,N_,look.BRW),.00014,1-np.linspace(0,1,5)*.8,(.050,.046,.043)); L_=T_.lashes(z.b.V,z.b.G); c_('lash_',L_,.00016,1-np.linspace(0,1,6)*.85,(.006,.006,.006))
        import eyes; eyes.material(z.e,z.b.V,z.b.J,z.eu,z.b.G); z.o.data.vertices.foreach_set('co',z.b.V[z.used].astype(np.float32).ravel()); z.o.data.update(); me=bpy.data.meshes.new_from_object(z.o.evaluated_get(bpy.context.evaluated_depsgraph_get())); Q=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',Q); bpy.data.meshes.remove(me); z.lash=np.empty(len(z.pm)); z.lash[z.pm]=eyes.lash(Q.reshape(-1,3).astype(float),z.b.V,z.b.G)   # in rest.npz order
    def edges(z,me): e=np.empty(len(me.edges)*2,np.int32); me.edges.foreach_get('vertices',e); return e
    def match(z):
        """Blender numbers the subdivided vertices differently on each system: pm[i] = row of rest.npz for vertex i of this machine."""
        from scipy.spatial import cKDTree
        me=bpy.data.meshes.new_from_object(z.o.evaluated_get(bpy.context.evaluated_depsgraph_get())); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); d,z.pm=cKDTree(look.P0).query(P.reshape(-1,3)); u=len(np.unique(z.pm)); z.ed=z.edges(me); bpy.data.meshes.remove(me); assert u==len(look.P0)==len(z.pm) and d.max()<1e-4,(u,d.max())
    TEND=(.86,.83,.77); SKIN=(.56,.56,.57); RED=(.74,.060,.018); PINK=(.80,.27,.15); BLACK=(.016,.016,.018); HAIR=(.024,.022,.021) if WOMAN else (.055,.052,.050)
    def shader(z):
        nt=z.mat.node_tree; N=nt.nodes; L=nt.links.new; bs=N['Principled BSDF']; bs.inputs['Roughness'].default_value=.6 if WOMAN else .5
        def at(k): a=N.new('ShaderNodeAttribute'); a.attribute_name=k; return a.outputs['Fac']
        def edge(k,w,o=0.): m=N.new('ShaderNodeMapRange'); L(at(k),m.inputs['Value']); m.inputs['From Min'].default_value=o-w; m.inputs['From Max'].default_value=o+w; return m.outputs[0]
        def mix(f,a,b,mode='MIX',k=1.):
            m=N.new('ShaderNodeMix'); m.data_type='RGBA'; m.blend_type=mode
            if k!=1.: q=N.new('ShaderNodeMath'); q.operation='MULTIPLY'; q.inputs[1].default_value=k; L(f,q.inputs[0]); f=q.outputs[0]
            L(f,m.inputs[0]) if not isinstance(f,float) else setattr(m.inputs[0],'default_value',f)
            for v,s in((a,m.inputs[6]),(b,m.inputs[7])): L(v,s) if not isinstance(v,tuple) else setattr(s,'default_value',(*v,1))
            return m.outputs[2]
        pr,he,sh=edge('prime',.0012),edge('helper',.0012),edge('shorts',.0010); 
        def fade(f): m=N.new('ShaderNodeMath'); m.operation='MULTIPLY'; L(f,m.inputs[0]); L(at('cfade'),m.inputs[1]); return m.outputs[0]
        pc,hc=fade(pr),fade(he); c=mix(hc,z.SKIN,z.PINK); c=mix(pc,c,z.RED); c=mix(at('tendon'),c,z.TEND,k=.85)
        g=N.new('ShaderNodeCombineColor'); s=at('shade'); [L(s,g.inputs[i]) for i in range(3)]; c=mix(1.,c,g.outputs[0],'MULTIPLY')
        lw=N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value=.5; rm=N.new('ShaderNodeMapRange'); L(lw.outputs['Facing'],rm.inputs['Value']); rm.inputs['From Min'].default_value=.25; rm.inputs['From Max'].default_value=1.; rm.inputs['To Min'].default_value=1.; rm.inputs['To Max'].default_value=.12
        g=N.new('ShaderNodeCombineColor'); [L(rm.outputs[0],g.inputs[i]) for i in range(3)]; c=mix(1.,c,g.outputs[0],'MULTIPLY')
        mx=N.new('ShaderNodeMath'); mx.operation='MAXIMUM'; L(pc,mx.inputs[0]); L(hc,mx.inputs[1]); on=N.new('ShaderNodeMath'); on.operation='SUBTRACT'; on.inputs[0].default_value=1.; L(mx.outputs[0],on.inputs[1]); so=N.new('ShaderNodeMath'); so.operation='MULTIPLY'; L(sh,so.inputs[0]); L(on.outputs[0],so.inputs[1]); dk=mix(mx.outputs[0],z.BLACK,c,k=.30 if WOMAN else .86); c=mix(sh,c,dk); c=mix(at('hair'),c,z.HAIR); L(c,bs.inputs['Base Color'])
    def frame(z,n,t,view,out,active=None,cams=None):
        s=scene_at(n,t); V=z.b.pose(s); z.o.data.vertices.foreach_set('co',V[z.used].astype(np.float32).ravel()); z.o.data.update(); z.e.data.vertices.foreach_set('co',(z.egg[0]@z.b.headX[0].T+z.b.headX[1] if z.egg else V[z.eu]).astype(np.float32).ravel()); z.e.data.update()
        if WOMAN:
            import hair
            for o_ in z.str: hair.follow(o_,*z.b.headX[:2])
        z.o.hide_viewport=False; me=bpy.data.meshes.new_from_object(z.o.evaluated_get(bpy.context.evaluated_depsgraph_get())); k=len(me.vertices); assert np.array_equal(z.edges(me),z.ed),'vertex order changed'; P=np.empty(k*3,np.float32); N=P.copy(); me.vertices.foreach_get('co',P); me.vertex_normals.foreach_get('vector',N); me.vertices.foreach_set('co',P+N*np.repeat((look.relief+look.swell(s,z.ref))[z.pm],3).astype(np.float32)+(look.push@z.b.headX[0].T)[z.pm].ravel().astype(np.float32))
        p,h=look.fields(VW[n][0] if active is None else active)
        for nm,v in(('prime',p),('helper',h),('shorts',look.shF),('hair',look.haS),('cfade',1-look.distal),('glute',look.glute*(look.S[:,look.GLm].min(1)<.012)),('tendon',look.tendon),('shade',look.shade()*(1-.90*z.lash)),('fine',look.fine*look.pres)): me.attributes.new(nm,'FLOAT','POINT').data.foreach_set('value',np.asarray(v)[z.pm].astype(np.float32))
        if z.f: old=z.f.data; bpy.data.objects.remove(z.f); bpy.data.meshes.remove(old)
        z.f=bpy.data.objects.new('f',me); z.s.collection.objects.link(z.f)
        for g in z.gear: m=g.data; bpy.data.objects.remove(g); bpy.data.meshes.remove(m)
        z.gear=gear3d.build(s)
        for i,v in enumerate(view if isinstance(view,(list,tuple)) else [view]):
            cam(z.s,*(cams[i] if cams else VW[n][1+v])); z.s.render.filepath=out if isinstance(out,str) else out[i]; bpy.ops.render.render(write_still=True)
