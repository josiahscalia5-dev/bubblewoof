# dial.py out needle(degrees, 0 = right, 90 = up) active(0..3) [size] [samples] : the Cycle Dial as a real thing (gold, enamel, glass, wool), drawn by Blender -> bl/out.npy
import sys,math;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/enemy')
from kit import *
out,ang,act=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]);size=int(sys.argv[4]) if len(sys.argv)>4 else 700;smp=int(sys.argv[5]) if len(sys.argv)>5 else 64;s=start(size,size,smp)
rng=np.random.default_rng(1);root=bpy.data.objects.new('dial',None);s.collection.objects.link(root)
GOLD=mat('gold',(.98,.70,.20),1.,.16);GOLD2=mat('gold2',(.95,.62,.14),1.,.30);MINT=mat('mint',(.30,.76,.62),0.,.22,coat=1.);WOOL=mat('wool',(.36,.05,.58),0.,.9,sheen=.55,sheen_color=(.85,.45,1.),bump=40,bump_d=.03);PINK=mat('pink',(1.,.30,.55),0.,.8,sheen=.6,bump=70,bump_d=.008)
CREAM=mat('cream',(1.,.96,.86),0.,.35,emit=(1.,.93,.78),strength=.42,coat=.5);STEEL=mat('steel',(.93,.94,.97),1.,.10);NEED=mat('need',(1.,.93,.80),.6,.14,emit=(1.,.90,.70),strength=.35,coat=1.);DARK=mat('dark',(.10,.05,.14),0.,.3,coat=1.)
al=act==2;BULB=mat('bulb',(1,.9,.7),0.,.3,emit=(1.,.80,.52) if not al else (1.,.09,.12),strength=9. if not al else 6.5);LED=mat('led',(.3,1,1),0.,.3,emit=(.25,.95,1.),strength=9.)
# body
lathe('mint',[(1.02,0),(1.02,.10),(1.04,.146),(1.08,.172),(1.145,.180),(1.21,.172),(1.25,.146),(1.27,.10),(1.27,-.15)],MINT,parent=root)
lathe('rim',[(1.262,-.15),(1.262,.10),(1.278,.148),(1.312,.170),(1.346,.152),(1.366,.10),(1.368,.02),(1.368,-.2)],GOLD,parent=root)
lathe('step',[(1.040,.0),(1.040,.165),(1.028,.205),(1.004,.222),(.980,.212),(.966,.175),(.958,.130),(.942,.112),(.932,.086),(.918,.076),(.912,.02),(.912,-.05)],GOLD,parent=root)
lathe('back',[(0,-.05),(1.34,-.05)],DARK,parent=root)
# knitted cord round it: three strands
t=np.linspace(0,2*np.pi,1400,endpoint=False)
for k in range(3):
    p=t*30+k*2*np.pi/3;R=1.448+.056*np.cos(p);tube(f'cord{k}',np.stack([R*np.cos(t),R*np.sin(t),.02+.056*np.sin(p)],1),.058,WOOL,12,True,root)
# lamps on the mint ring, four small blue lights at the bottom (the girl's machine has the same)
sock=[(.066,-.01),(.066,.016),(.058,.030),(.046,.030),(.042,.012)]
for i in range(24):
    a=math.radians(i*15+7.5);dl=abs((math.degrees(a)-270+180)%360-180)
    if dl<20:continue
    p=(1.145*math.cos(a),1.145*math.sin(a),.186);q=lathe(f's{i}',sock,GOLD2,24,root);q.location=p;ball(f'b{i}',(p[0],p[1],p[2]+.022),.047,BULB,root,20)
c=[(1.145*math.cos(math.radians(270+d)),1.145*math.sin(math.radians(270+d)),.180) for d in np.linspace(-16,16,24)];tube('panel',c,.058,DARK,12,False,root)
for d in (-11.4,-3.8,3.8,11.4):a=math.radians(270+d);ball('led',(1.145*math.cos(a),1.145*math.sin(a),.226),.026,LED,root,16)
# face: enamel
E=mat('enamel',(1,1,1),.35,.28,coat=1.);FC=O+(sys.argv[6] if len(sys.argv)>6 else 'face');texture(E,FC+'_c.png','Base Color',scale=.5/.93);texture(E,FC+'_e.png','Emission Color',scale=.5/.93,strength=3.4);texture(E,FC+'_b.png','Bump',False,.35,.5/.93)
lathe('face',[(0,.040),(.30,.040),(.60,.038),(.80,.030),(.93,.018)],E,parent=root)
for a in (45,135,225,315):
    u=np.array([math.cos(math.radians(a)),math.sin(math.radians(a))]);tube('bar',[(*(u*q),.040) for q in np.linspace(.28,.925,12)],.013,GOLD,10,False,root)
for i in range(48):
    a=math.radians(i*7.5+3.75);ball('tick',(.882*math.cos(a),.882*math.sin(a),.030),.011,GOLD,root,10)
# words and small signs
EDGE=mat('edge',(.09,.03,.13),0.,.4,coat=.6)
def edge(w,size,p):
    for k in range(14):q=k/14*2*math.pi;text(w,size,EDGE,(p[0]+.020*math.cos(q),p[1]+.020*math.sin(q),.050),root,.006,.004,space=1.03)
for w,p in (('WASH',(-.600,-.085)),('RINSE',(0,.530)),('SPIN',(.600,-.085)),('DRY',(0,-.655))):(text(w,.205 if w!='RINSE' else .200,CREAM,(p[0],p[1],.066),root,.012,.006,space=1.03),edge(w,.205 if w!='RINSE' else .200,p))
def ring(p,r,w,m=CREAM):a=np.linspace(0,2*np.pi,40,endpoint=False);tube('o',np.stack([p[0]+r*np.cos(a),p[1]+r*np.sin(a),np.full(40,.066)],1),w,m,8,True,root)
for p,r in (((-.655,.105),.062),((-.555,.150),.044),((-.570,.062),.030)):ring(p,r,.012)
def drop(p,h):a=np.linspace(0,2*np.pi,60,endpoint=False);q=np.stack([p[0]+h*.36*np.sin(a)*(1-np.cos(a))*.5*1.25,p[1]+h*.5*np.cos(a),np.full(60,.060)],1);mesh('d',np.vstack([q,q+[0,0,.02],[[p[0],p[1]-h*.1,.094]]]),[(i,(i+1)%60,60+(i+1)%60,60+i) for i in range(60)]+[(60+i,60+(i+1)%60,120) for i in range(60)],CREAM,parent=root)
drop((-.085,.755),.155);drop((.035,.735),.20);drop((.135,.765),.12)
a=np.linspace(0,2*np.pi*2.15,90);r=.018+.0082*a;tube('w',np.stack([.605+r*np.cos(a),.110+r*np.sin(a),np.full(90,.066)],1),np.linspace(.008,.017,90),CREAM,8,False,root)
for dx in (-.085,0,.085):y=np.linspace(-.515,-.385,26);tube('h',np.stack([dx+.020*np.sin((y+.5)*62),y,np.full(26,.066)],1),np.concatenate([np.full(20,.014),np.linspace(.014,.004,6)]),CREAM,8,False,root)
# the needle: a big dressmaker's pin with a glowing glass head
u=np.array([math.cos(math.radians(ang)),math.sin(math.radians(ang))]);z=.150;L=np.linspace(-.44,.62,30);tube('pin',[(*(u*q),z) for q in L],np.interp(L,[-.44,-.32,.0,.62],[.006,.030,.044,.034]),NEED,16,False,root)
HEAD=mat('head',(1.,.05,.16),0.,.05,emit=(1.,.06,.20),strength=3.2 if not al else 6.,coat=1.);ball('head',(*(u*.715),z+.02),.098,HEAD,root,40);q=lathe('collar',[(.040,-.03),(.058,-.018),(.058,.018),(.040,.03)],GOLD,24,root);q.location=(*(u*.612),z+.005);q.rotation_euler=(0,math.radians(90),math.radians(ang))
# the knob: a golden button, sewn on with pink wool
B=mat('button',(1.,.76,.08),.55,.20,coat=1.);lathe('knob',[(.0,.225),(.17,.225),(.195,.232),(.215,.262),(.245,.285),(.275,.278),(.298,.245),(.305,.20),(.300,.06)],B,160,root)
for sx in (-1,1):
    for sy in (-1,1):p=(sx*.062,sy*.062,.2262);ball('hole',(p[0],p[1],p[2]-.006),.033,DARK,root,20,(1,1,.25));q=lathe('hr',[(.030,.0),(.034,.008),(.044,.006),(.048,.0)],B,32,root);q.location=p
for sx,sy in ((1,1),(1,-1)):
    e=np.linspace(-1,1,20);tube('sew',np.stack([sx*.062*e,sy*.062*e,.222+.040*np.sqrt(np.clip(1-e**4,0,1))+(.010 if sy>0 else 0)],1),.017,PINK,10,False,root)
# glass over it
G=bpy.data.materials.new('glass')
try:G.use_nodes=True
except Exception:pass
nt=G.node_tree;nt.nodes.clear();o_=nt.nodes.new('ShaderNodeOutputMaterial');mx=nt.nodes.new('ShaderNodeMixShader');tr=nt.nodes.new('ShaderNodeBsdfTransparent');gl=nt.nodes.new('ShaderNodeBsdfGlossy');gl.inputs['Roughness'].default_value=.02;lw=nt.nodes.new('ShaderNodeFresnel');lw.inputs[0].default_value=1.45;mu=nt.nodes.new('ShaderNodeMath');mu.operation='MULTIPLY';mu.inputs[1].default_value=.62;nt.links.new(lw.outputs[0],mu.inputs[0]);nt.links.new(mu.outputs[0],mx.inputs[0]);nt.links.new(tr.outputs[0],mx.inputs[1]);nt.links.new(gl.outputs[0],mx.inputs[2]);nt.links.new(mx.outputs[0],o_.inputs[0])
RR=1.9;r=np.linspace(0,.955,40);lathe('dome',np.stack([r,.17+np.sqrt(RR**2-r**2)-math.sqrt(RR**2-.955**2)],1),G,160,root)
# light: a dark blue-green room with soft windows and rows of warm lamps, for the gold to mirror
H,W=256,512;yy,xx=np.mgrid[0:H,0:W].astype(np.float32);la=90-(yy+.5)/H*180;lo=(xx+.5)/W*360-180;env=np.zeros((H,W,3),np.float32);env[:]=np.array([.006,.022,.045])*(1+.9*(la[...,None]>0)*np.clip(la[...,None]/60,0,1))
def win(lo0,la0,w,h,c,k=14):d=(np.abs((lo-lo0+180)%360-180)/w)**4+(np.abs(la-la0)/h)**4;env[:]+=np.array(c)*(1/(1+np.exp(np.clip((d-1)*k,-60,60))))[...,None]
win(-60,42,26,20,(5.5,5.0,4.4));win(75,30,14,34,(2.2,1.0,2.0));win(-120,-8,16,26,(.4,1.8,2.2));win(20,-55,50,10,(1.4,.75,.25));win(150,20,30,30,(1.2,1.3,1.6))
for k in range(28):win(k*13-180,8+6*math.sin(k*.9),1.6,1.6,(9,5.4,2.2))
world(env[...,:3],1.)

for q in (light('AREA',(-3.2,3.6,5.0),(0,0,0),260,(1,.95,.88),2.4),light('AREA',(3.6,-1.4,3.0),(0,0,0),80,(1.,.55,.85),1.6),light('AREA',(-2.5,-3.4,2.6),(0,0,0),70,(.45,.9,1.),1.8)):q.visible_glossy=False

root.rotation_euler=(math.radians(-13),math.radians(7),0);camera((0,0,11.5),(0,0,.02),lens=36/(2*1.64)*11.5,sensor=36);render(O+out)
