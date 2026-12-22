# rim.py out room encounter taus... : where is the edge of the water beside Suds? Ticks at his water line, 440..720 film pixels (at the toy) from the middle, both sides
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib');sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/suds')
import cv2,numpy as np
from ways import *
from hoops import film
out,room,i=sys.argv[1],sys.argv[2],int(sys.argv[3]);e=PLAN[room][i];off=12 if room=='r1' else 0;lane=lane1 if room=='r1' else lane2;R=[];S=2.4
for tau in map(float,sys.argv[4:]):
    f=e['T']-tau*24;k=near(tau,e['a'],e['A']);x,y,ph=lane(f,k);v=film(room,int(round(f))-off);y0=int(y+104-90);v=cv2.resize(v[y0:y0+150],None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
    for b in range(440,730,40):
        for s in(-1,1):
            X=(x+s*b*k+48)*S;Y=90*S;c=(0,255,255) if b%80==40 else (255,255,255)
            if 0<X<v.shape[1]:cv2.line(v,(int(X),int(Y-9)),(int(X),int(Y+3)),c,1);cv2.putText(v,str(b),(int(X)-9,int(Y+16)),0,.32,c,1)
    cv2.putText(v,f'{tau} f{f:.0f} k{k:.2f}',(560,20),0,.6,(255,255,255),2);R.append(v)
R+=[np.zeros_like(R[0])]*(-len(R)%2);cv2.imwrite(out,np.vstack([np.hstack(R[j:j+2]) for j in range(0,len(R),2)]),[1,88])
