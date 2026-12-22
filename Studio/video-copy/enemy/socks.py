# socks.py : odd socks one by one, with transparency -> bl/sock1..4.npy
import sys,math;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/enemy')
from kit import *
src=open('/tmp/claude-0/s/518830892029/scratchpad/enemy/lint.py').read();i=src.index('def sock(');j=src.index('def button(');CODE=src[i:j].replace('default_value=4.4','default_value=2.5')
for n,(c1,c2,r) in enumerate([((.93,.16,.30),(1.,.95,.90),(.35,.5,0)),((.06,.62,.72),(1.,.93,.80),(-.4,-.5,0)),((.42,.12,.74),(1.,.70,.88),(.5,-.3,0))],1):
    s=start(560,560,32);exec(CODE);o=sock((-.10,-.02,0),0,c1,c2,1.15);o.rotation_euler=r;o.scale=(1,1,.8)
    light('AREA',(-1.5,2.2,2.6),(0,0,0),70,(1.,.95,.95),1.6);light('AREA',(2.,.3,1.2),(0,0,0),46,(1.,.72,.35),1.);light('AREA',(-1.6,-1.8,1.4),(0,0,0),34,(.35,.8,1.),1.5);world(None,1.,(.16,.16,.26));camera((0,0,6.),(0,0,0),lens=36/(2*.55)*6.,sensor=36);render(O+'sock%d'%n)
