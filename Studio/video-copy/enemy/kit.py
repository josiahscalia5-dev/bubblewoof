# kit.py : small helpers for Blender (bpy 5.3, free): materials, turned bodies, tubes, light, picture out as numbers
import bpy,sys,math,numpy as np,os
O='/tmp/claude-0/s/518830892029/scratchpad/bl/'
def start(w,h,samples=96,clear=True):
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';c=s.cycles;c.device='CPU';c.samples=samples;c.use_adaptive_sampling=True;c.adaptive_threshold=.03;c.use_denoising=True
    try:c.denoiser='OPENIMAGEDENOISE'
    except Exception as e:print('denoiser',e)
    c.max_bounces=8;c.diffuse_bounces=3;c.glossy_bounces=4;c.transmission_bounces=6;c.transparent_max_bounces=12;c.sample_clamp_indirect=6;c.caustics_reflective=False;c.caustics_refractive=False
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100;s.render.film_transparent=clear;s.render.threads_mode='FIXED';s.render.threads=4;s.view_settings.view_transform='Raw' if 'Raw' in [i.identifier for i in s.view_settings.bl_rna.properties['view_transform'].enum_items] else 'Standard';return s
def lin(c):return tuple(((v/12.92) if v<=.04045 else ((v+.055)/1.055)**2.4) for v in c)
def mat(name,color=(.8,.8,.8),metal=0.,rough=.4,emit=None,strength=0.,coat=0.,sheen=0.,sheen_color=None,sss=0.,trans=0.,ior=1.5,bump=None,bump_d=.02,srgb=True):
    m=bpy.data.materials.new(name)
    try:m.use_nodes=True
    except Exception:pass
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED');I=b.inputs;I['Base Color'].default_value=(*(lin(color) if srgb else color),1);I['Metallic'].default_value=metal;I['Roughness'].default_value=rough;I['IOR'].default_value=ior
    if emit:I['Emission Color'].default_value=(*(lin(emit) if srgb else emit),1);I['Emission Strength'].default_value=strength
    if coat:I['Coat Weight'].default_value=coat;I['Coat Roughness'].default_value=.03
    if sheen:I['Sheen Weight'].default_value=sheen;I['Sheen Roughness'].default_value=.5;I['Sheen Tint'].default_value=(*(lin(sheen_color or color)),1)
    if sss:I['Subsurface Weight'].default_value=sss;I['Subsurface Radius'].default_value=(.1,.05,.05);I['Subsurface Scale'].default_value=.3
    if trans:I['Transmission Weight'].default_value=trans
    if bump:
        t=m.node_tree;n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=bump;n.inputs['Detail'].default_value=4;q=t.nodes.new('ShaderNodeBump');q.inputs['Strength'].default_value=.6;q.inputs['Distance'].default_value=bump_d;co=t.nodes.new('ShaderNodeTexCoord');t.links.new(co.outputs['Object'],n.inputs['Vector']);t.links.new(n.outputs[0],q.inputs['Height']);t.links.new(q.outputs[0],I['Normal'])
    return m
def bsdf(m):return next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
def mesh(name,V,F,m=None,smooth=True,parent=None):
    me=bpy.data.meshes.new(name);me.from_pydata([tuple(map(float,v)) for v in V],[],[tuple(map(int,f)) for f in F]);me.update();o=bpy.data.objects.new(name,me);bpy.context.scene.collection.objects.link(o)
    if m:me.materials.append(m)
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    if parent:o.parent=parent
    return o
def lathe(name,P,m,n=256,parent=None,close=False):
    P=np.array(P,float);k=len(P);a=np.linspace(0,2*np.pi,n,endpoint=False);V=np.stack([np.outer(np.cos(a),P[:,0]),np.outer(np.sin(a),P[:,0]),np.tile(P[:,1],(n,1))],-1).reshape(-1,3);F=[]
    for i in range(n):
        j=(i+1)%n
        for q in range(k-1+close):p=(q+1)%k;F.append((i*k+q,j*k+q,j*k+p,i*k+p))
    return mesh(name,V,F,m,parent=parent)
def tube(name,C,rad,m,sides=10,closed=False,parent=None):
    """a tube along the points C; rad = one number or one per point"""
    C=np.array(C,float);n=len(C);rad=np.broadcast_to(np.array(rad,float),(n,));T=np.roll(C,-1,0)-np.roll(C,1,0) if closed else np.gradient(C,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9;N=np.zeros_like(C);u=np.cross(T[0],(0,0,1) if abs(T[0][2])<.9 else (1,0,0));u/=np.linalg.norm(u)
    for i in range(n):u=u-T[i]*u.dot(T[i]);u/=np.linalg.norm(u);N[i]=u
    B=np.cross(T,N);a=np.linspace(0,2*np.pi,sides,endpoint=False);V=(C[:,None]+rad[:,None,None]*(np.cos(a)[None,:,None]*N[:,None]+np.sin(a)[None,:,None]*B[:,None])).reshape(-1,3);F=[]
    for i in range(n if closed else n-1):
        j=(i+1)%n
        for q in range(sides):p=(q+1)%sides;F.append((i*sides+q,j*sides+q,j*sides+p,i*sides+p))
    if not closed:F+= [tuple(range(sides))[::-1],tuple((n-1)*sides+q for q in range(sides))]
    return mesh(name,V,F,m,parent=parent)
def ball(name,p,r,m,parent=None,seg=24,scale=(1,1,1)):
    a=np.linspace(0,np.pi,seg//2+1);b=np.linspace(0,2*np.pi,seg,endpoint=False);V=np.stack([np.outer(np.sin(a),np.cos(b)),np.outer(np.sin(a),np.sin(b)),np.outer(np.cos(a),np.ones(seg))],-1).reshape(-1,3)*r*np.array(scale)+np.array(p);F=[(i*seg+q,(i+1)*seg+q,(i+1)*seg+(q+1)%seg,i*seg+(q+1)%seg) for i in range(seg//2) for q in range(seg)];return mesh(name,V,F,m,parent=parent)
def text(s,size,m,p,parent=None,depth=.012,bevel=.006,rot=0.,font='/home/user/bubblewoof/Game/web/art/nunito.ttf',space=1.):
    c=bpy.data.curves.new(s,'FONT');c.body=s;c.font=bpy.data.fonts.load(font,check_existing=True);c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.extrude=depth;c.bevel_depth=bevel;c.bevel_resolution=3;c.space_character=space;o=bpy.data.objects.new(s,c);c.materials.append(m);bpy.context.scene.collection.objects.link(o);o.location=p;o.rotation_euler=(0,0,rot)
    if parent:o.parent=parent
    return o
def light(kind,p,look,power,color=(1,1,1),size=2.,size_y=None):
    from mathutils import Vector
    l=bpy.data.lights.new('l',kind);l.energy=power;l.color=color
    if kind=='AREA':
        l.size=size
        if size_y:l.shape='RECTANGLE';l.size_y=size_y
    elif kind=='SPOT':l.shadow_soft_size=size
    else:l.shadow_soft_size=size
    o=bpy.data.objects.new('l',l);bpy.context.scene.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(look)-Vector(p)).to_track_quat('-Z','Y').to_euler();return o
def camera(p,look,lens=50,sensor=36,shift=(0,0)):
    from mathutils import Vector
    c=bpy.data.cameras.new('c');c.lens=lens;c.sensor_width=sensor;c.sensor_fit='HORIZONTAL';c.shift_x,c.shift_y=shift;o=bpy.data.objects.new('c',c);bpy.context.scene.collection.objects.link(o);o.location=p;o.rotation_euler=(Vector(look)-Vector(p)).to_track_quat('-Z','Y').to_euler();bpy.context.scene.camera=o;return o
def world(img=None,strength=1.,color=(.05,.05,.05)):
    """img: float array h x w x 3 (linear), all round picture"""
    w=bpy.data.worlds.new('w');bpy.context.scene.world=w
    try:w.use_nodes=True
    except Exception:pass
    t=w.node_tree;b=next((n for n in t.nodes if n.type=='BACKGROUND'),None) or t.nodes.new('ShaderNodeBackground');b.inputs[1].default_value=strength
    if img is None:b.inputs[0].default_value=(*color,1)
    else:e=t.nodes.new('ShaderNodeTexEnvironment');e.image=image('env',img);t.links.new(e.outputs[0],b.inputs[0])
def image(name,a):
    h,w=a.shape[:2];i=bpy.data.images.new(name,w,h,float_buffer=True,alpha=True);i.colorspace_settings.name='Linear Rec.709' if 'Linear Rec.709' in [e.identifier for e in i.colorspace_settings.bl_rna.properties['name'].enum_items] else i.colorspace_settings.name;q=np.ones((h,w,4),np.float32);q[...,:a.shape[2]]=a;i.pixels.foreach_set(q[::-1].ravel());i.update();i.pack();return i
def texture(m,path,socket,srgb=True,strength=None,scale=None):
    """a picture on a material, laid flat over x,y -1..1 (or scale)"""
    t=m.node_tree;co=t.nodes.new('ShaderNodeTexCoord');mp=t.nodes.new('ShaderNodeMapping');k=scale or .5;mp.inputs['Scale'].default_value=(k,k,1);mp.inputs['Location'].default_value=(.5,.5,0);i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(path,check_existing=True)
    if not srgb:i.image.colorspace_settings.name='Non-Color'
    t.links.new(co.outputs['Object'],mp.inputs[0]);t.links.new(mp.outputs[0],i.inputs[0])
    if socket=='Bump':q=t.nodes.new('ShaderNodeBump');q.inputs['Strength'].default_value=strength or .4;q.inputs['Distance'].default_value=.02;t.links.new(i.outputs[0],q.inputs['Height']);t.links.new(q.outputs[0],bsdf(m).inputs['Normal'])
    else:t.links.new(i.outputs[0],bsdf(m).inputs[socket])
    if socket=='Emission Color':bsdf(m).inputs['Emission Strength'].default_value=strength or 1.
def render(out):
    """-> out.npy, linear rgb with alpha, height x width x 4"""
    import time;t=time.time();s=bpy.context.scene;i=s.render.image_settings
    try:i.media_type='IMAGE'
    except Exception:pass
    i.file_format='OPEN_EXR';i.color_mode='RGBA';i.color_depth='32';s.render.filepath=out+'.exr';bpy.ops.render.render(write_still=True);m=bpy.data.images.load(out+'.exr');w,h=m.size;a=np.empty(w*h*4,np.float32);m.pixels.foreach_get(a);np.save(out+'.npy',a.reshape(h,w,4)[::-1]);os.remove(out+'.exr');print('rendered',out,w,h,'%.0fs'%(time.time()-t),flush=True)
