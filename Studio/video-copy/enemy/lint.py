# lint.py out cover(0..1, how far the wall is shut) [size] [samples] [hairs in thousands] : the Lint Trap: a giant wall of fluff from the dryer that slides into the round door from the left, everything that ever got lost in the wash sticks in it.
#   The round door has radius 1 and its middle at 0,0; the picture shows x,y -1.3..1.3 -> bl/out.npy
import sys,math;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/enemy')
from kit import *
out,cov=sys.argv[1],float(sys.argv[2]);size=int(sys.argv[3]) if len(sys.argv)>3 else 600;smp=int(sys.argv[4]) if len(sys.argv)>4 else 32;NH=int(float(sys.argv[5])*1000) if len(sys.argv)>5 else 90000;s=start(size,size,smp);s.cycles.max_bounces=6
rng=np.random.default_rng(7);edge=-1.05+2.15*cov                    # where the front edge stands
# ---- the shape: a thick soft wall, the front edge bulges
def noise(p,f,seed):
    r=np.random.default_rng(seed);o=0
    for k in range(5):d=r.normal(size=3);d/=np.linalg.norm(d);o=o+np.sin(p@d*f*(1+.35*k)+r.uniform(0,6.3)+1.3*np.sin(p@r.normal(size=3)*f*.5))
    return o/3.2
def front(y):return edge+.12*np.sqrt(np.clip(1-(y/1.25)**2,0,1))+.075*np.sin(y*6.3+1.4)+.040*np.sin(y*12.1+.4)
def surf(x,y):
    """height of the wall towards us, <0 where there is none"""
    e=front(y)-x;p=np.stack([x,y,0*x],-1);r=np.hypot(x,y);b=np.sqrt(np.clip(1-(1-np.clip(e/.42,0,1))**2,0,1));rim=np.sqrt(np.clip(1-(np.clip((r-.70)/.36,0,1))**2,0,1))
    L=np.abs(noise(p,5.2,3));return (.34*b*rim+.24*b*rim*(1-L**.7)+.07*b*noise(p,13.,5))*(e>0)*(r<1.055)
n=240;gx,gy=np.meshgrid(np.linspace(-1.08,1.08,n),np.linspace(-1.08,1.08,n));gz=surf(gx,gy);ok=(front(gy)-gx>0)&(np.hypot(gx,gy)<1.055);ids=np.arange(n*n).reshape(n,n);q=ok[:-1,:-1]&ok[1:,:-1]&ok[:-1,1:]&ok[1:,1:]
F=np.stack([ids[:-1,:-1][q],ids[:-1,1:][q],ids[1:,1:][q],ids[1:,:-1][q]],-1);BODY=mat('body',(.42,.36,.52),0.,1.);mesh('wall',np.stack([gx,gy,gz-.02],-1).reshape(-1,3),F,BODY)
# ---- fluff: soft hairs in tufts
def hairs(name,P,r0,r1,m):
    """P: count x points x 3"""
    N,k=P.shape[:2];c=bpy.data.hair_curves.new(name);c.add_curves([k]*N);c.attributes['position'].data.foreach_set('vector',P.astype(np.float32).ravel()) if 'position' in c.attributes else c.position_data.foreach_set('vector',P.astype(np.float32).ravel())
    ra=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT');ra.data.foreach_set('value',np.tile(np.linspace(r0,r1,k),N).astype(np.float32));o=bpy.data.objects.new(name,c);bpy.context.scene.collection.objects.link(o);c.materials.append(m);return o
def fur(name,c,rough=.75,tr=.5):
    m=bpy.data.materials.new(name)
    try:m.use_nodes=True
    except Exception:pass
    t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');a=t.nodes.new('ShaderNodeBsdfDiffuse');b=t.nodes.new('ShaderNodeBsdfTranslucent');mx=t.nodes.new('ShaderNodeMixShader');mx.inputs[0].default_value=tr
    for q in (a,b):q.inputs[0].default_value=(*lin(c),1)
    t.links.new(a.outputs[0],mx.inputs[1]);t.links.new(b.outputs[0],mx.inputs[2]);t.links.new(mx.outputs[0],o.inputs[0]);return m
def normal(x,y,h=.012):gx=(surf(x+h,y)-surf(x-h,y))/2/h;gy=(surf(x,y+h)-surf(x,y-h))/2/h;v=np.stack([-gx,-gy,np.ones_like(x)],-1);return v/np.linalg.norm(v,axis=-1,keepdims=True)
def roots(N):
    X=[];c=0
    while c<N:
        x,y=rng.uniform(-1.06,1.06,N*2),rng.uniform(-1.06,1.06,N*2);k=(front(y)-x>.004)&(np.hypot(x,y)<1.045);X.append(np.stack([x[k],y[k]],1));c+=k.sum()
    return np.concatenate(X)[:N]
R=roots(NH);TC=roots(1300);TD=rng.normal(size=(1300,3))*.75
from scipy.spatial import cKDTree
_,near=cKDTree(TC).query(R);B=np.stack([R[:,0],R[:,1],surf(R[:,0],R[:,1])],1);No=normal(R[:,0],R[:,1]);ed=np.clip(1-(front(R[:,1])-R[:,0])/.10,0,1)[:,None];K=7
D=No*(.75+.5*rng.random((NH,1)))+TD[near]*.55+rng.normal(size=(NH,3))*.42+np.array([.55,0,.0])*ed;D/=np.linalg.norm(D,axis=1,keepdims=True);Ln=(rng.gamma(4.,.028,NH)+.035)[:,None]*(1+.35*ed);tip=np.c_[TC[near],surf(TC[near,0],TC[near,1])+.10]
S_=np.random.default_rng(2);side=np.cross(D,S_.normal(size=(NH,3)));side/=np.linalg.norm(side,axis=1,keepdims=True);up=np.cross(D,side);ph=S_.uniform(0,6.28,NH)[:,None];w=S_.uniform(3,9,NH)[:,None];am=(S_.gamma(2.,.006,NH))[:,None]
P=np.zeros((NH,K,3),np.float32)
for i in range(K):
    t=i/(K-1);p=B+D*Ln*t;pull=(tip-p)*(.30*t);p=p+pull+side*am*np.sin(w*t+ph)*(t**.6)*1.6+up*am*np.cos(w*t+ph)*(t**.6)*1.6;P[:,i]=p
cl=noise(B,3.2,11)+.45*S_.normal(size=NH);G=[('lilac',(.80,.70,.92)),('rose',(.95,.70,.84)),('grey',(.72,.70,.82)),('cream',(.98,.93,.95)),('blue',(.62,.72,.93))];cut=np.quantile(cl,[.28,.46,.70,.86])
for i,(nm,c) in enumerate(G):k=np.digitize(cl,cut)==i;hairs(nm,P[k],.0021,.0009,fur(nm,c))
# loose threads of every colour
for c,nm,N in (((.95,.20,.35),'red',70),((.10,.75,.80),'teal',70),((1.,.75,.15),'yel',60),((.55,.15,.80),'pur',70)):
    q=roots(N);b=np.c_[q,surf(q[:,0],q[:,1])+.07];K2=22;T=np.linspace(0,1,K2);an=rng.uniform(0,6.28,(N,1));cu=rng.normal(size=(N,1))*7;L=rng.uniform(.10,.30,(N,1));a=an+cu*T[None]*.6+1.1*np.sin(T[None]*6+an);X=np.cumsum(np.cos(a)*L/K2,1);Y=np.cumsum(np.sin(a)*L/K2,1);x,y=b[:,:1]+X,b[:,1:2]+Y;z=np.maximum(surf(x,y),0)+.075+.03*np.sin(T[None]*9+an);hairs('t'+nm,np.stack([x,y,z],-1),.0042,.0036,fur('f'+nm,c,tr=.25))
# ---- lost things
def sock(p,rot,c1,c2,sc=1.,tilt=0.):
    """an odd sock, striped, half sunk in"""
    m=mat('sock',c1,0,.9,sheen=.5,bump=60,bump_d=.01);t=m.node_tree;co=t.nodes.new('ShaderNodeTexCoord');wv=t.nodes.new('ShaderNodeTexWave');wv.wave_type='BANDS';wv.bands_direction='Y';wv.inputs['Scale'].default_value=4.4;wv.inputs['Distortion'].default_value=0;ra=t.nodes.new('ShaderNodeValToRGB');ra.color_ramp.interpolation='CONSTANT';ra.color_ramp.elements[0].color=(*lin(c1),1);ra.color_ramp.elements[1].color=(*lin(c2),1);ra.color_ramp.elements[1].position=.5;t.links.new(co.outputs['Object'],wv.inputs[0]);t.links.new(wv.outputs[0],ra.inputs[0]);t.links.new(ra.outputs[0],bsdf(m).inputs['Base Color'])
    a=np.linspace(0,1,40);C=np.array([(0,.34,0),(0,.20,0),(0,.06,0),(.01,-.06,0),(.05,-.15,0),(.14,-.20,0),(.25,-.215,0),(.33,-.215,0)]);u=np.linspace(0,1,len(C));C=np.stack([np.interp(a,u,np.convolve(np.r_[C[0,i],C[:,i],C[-1,i]],[.2,.6,.2],'valid')) for i in range(3)],1);r=np.interp(a,[0,.04,.10,.3,.55,.75,.93,1.],[.088,.096,.082,.080,.086,.080,.066,.012]);o=tube('sock',C*sc,r*sc,m,28);o.scale=(1,1,.62);o.location=p;o.rotation_euler=(tilt,0,rot);cuff=lathe('cuff',[(.080,-.022),(.100,-.018),(.104,0),(.100,.018),(.080,.022)],mat('cuff',c2,0,.9,sheen=.5),40,o);cuff.scale=(sc,sc,sc);cuff.location=(0,.335*sc,0);cuff.rotation_euler=(math.radians(90),0,0);return o
def button(p,r,rot=(0,0,0)):
    B=mat('button',(1.,.74,.08),.55,.22,coat=1.);H=mat('hole',(.25,.10,.02),0,.6);e=bpy.data.objects.new('bt',None);bpy.context.scene.collection.objects.link(e);lathe('b',[(.0,.10),(.55,.10),(.62,.12),(.70,.20),(.80,.26),(.90,.24),(.98,.14),(1.,.0),(.96,-.12)],B,64,e)
    for sx in(-1,1):
        for sy in(-1,1):ball('h',(sx*.20,sy*.20,.095),.105,H,e,16,(1,1,.2))
    e.scale=(r,r,r);e.location=p;e.rotation_euler=rot
def peg(p,rot,sc=1.):
    W=mat('wood',(.93,.66,.34),0,.55,coat=.3,bump=20,bump_d=.01);St=mat('st',(.9,.9,.95),1,.2);e=bpy.data.objects.new('peg',None);bpy.context.scene.collection.objects.link(e)
    for k in(-1,1):V=[(x,y,z) for z in(-.035,.035) for x,y in((k*.004,-.17),(k*.050,-.15),(k*.056,.0),(k*.040,.17),(k*.012,.17),(k*.004,.02))];n_=6;mesh('p',V,[tuple(range(6))[::k],tuple(range(6,12))[::-k]]+[(i,(i+1)%6,6+(i+1)%6,6+i) for i in range(6)],W,False,e)
    a=np.linspace(0,2*np.pi*3,60);tube('sp',np.stack([.050*np.cos(a),.015+.030*np.sin(a),np.linspace(-.05,.05,60)],1),.008,St,8,False,e);e.scale=(sc,)*3;e.location=p;e.rotation_euler=(0,0,rot)
def on(x,y,d=0.):return (edge+x,y,float(surf(np.array([edge+x]),np.array([y]))[0])+d)
if cov<=1:
    sock(on(-.42,.44,.15),math.radians(28),(.93,.22,.36),(1.,.95,.90),.92);sock(on(-.74,-.30,.15),math.radians(-38),(.10,.66,.70),(1.,.80,.22),.95);sock(on(-.27,-.50,.15),math.radians(74),(.50,.20,.78),(1.,.62,.80),.86)
    if cov>.5:sock(on(-.93,.62,.14),math.radians(-12),(1.,.60,.15),(.98,.96,.90),.9)
    button(on(-.22,.06,.13),.105,(.25,.30,0));button(on(-.70,.16,.12),.085,(-.2,-.25,0));button(on(-.66,-.70,.11),.090,(.3,-.1,0));peg(on(-1.02,.14,.15),math.radians(-52),1.15)
else:                      # shut: everything has its place on the whole round wall
    at=lambda x,y,d:(x,y,float(surf(np.array([x]),np.array([y]))[0])+d)
    sock(at(.30,.52,.15),math.radians(35),(.93,.22,.36),(1.,.95,.90),.92);sock(at(-.58,.02,.15),math.radians(-28),(.10,.66,.70),(1.,.80,.22),.95);sock(at(.62,-.12,.15),math.radians(150),(.50,.20,.78),(1.,.62,.80),.86);sock(at(-.42,.62,.14),math.radians(-14),(1.,.60,.15),(.98,.96,.90),.9)
    button(at(.02,.24,.13),.105,(.25,.30,0));button(at(.72,.34,.12),.085,(-.2,-.25,0));button(at(-.74,-.42,.11),.090,(.3,-.1,0));peg(at(-.12,.78,.14),math.radians(-62),1.1)
# little fluffs that fly off
FL=fur('fl',(.86,.76,.92))
for i in range(9 if cov<=1 else 0):
    x,y=edge+.10+rng.gamma(2.,.09),rng.uniform(-.8,.8);r=rng.uniform(.016,.038);N=260;d=rng.normal(size=(N,3));d/=np.linalg.norm(d,axis=1,keepdims=True);c=np.array([x,y,.25+rng.uniform(0,.3)]);t=np.linspace(0,1,5)[None,:,None];hairs(f'fl{i}',c+d[:,None]*t*r*rng.uniform(.6,1.4,(N,1,1))+rng.normal(size=(N,1,3))*.25*r*t**2,.0016,.0007,FL)
# ---- light: gold from behind the door, soft pink and white from the tunnel, turquoise from the water
light('AREA',(1.7,.25,-.7),(-.1,0,.25),260,(1.,.62,.22),1.3,1.9);light('AREA',(.75,1.15,-.6),(0,.1,.3),90,(1.,.74,.40),.9);light('AREA',(-1.7,2.5,2.2),(0,0,0),230,(1.,.94,.97),1.6);light('AREA',(2.4,.6,2.6),(0,0,.2),42,(1.,.62,.60),1.8);light('AREA',(0,-2.6,1.8),(0,-.2,.2),34,(.35,.85,1.),2.2);world(None,1.,(.20,.10,.15))
camera((0,-.10,7.),(0,0,0),lens=36/(2*1.3)*7.,sensor=36);render(O+out)
