# try.py out.jpg room T side tip W a A taus... : Suds drawn over the room's pictures (video numbers) in python, to find his size, way and place
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib');sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/suds')
import cv2,numpy as np
from ways import *
out,room,T,side,tip,W0,a,A=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),float(sys.argv[5]),float(sys.argv[6]),float(sys.argv[7]),float(sys.argv[8]);R=[];S=1.0
bank=float(__import__('os').environ.get('BANK',430));soft=float(__import__('os').environ.get('SOFT',90))
def film(s):
    m=cv2.transpose(s[0:864,0:1272]);m=cv2.resize(m,(576,848),interpolation=cv2.INTER_AREA)
    q=np.zeros((1120,576,3),np.uint8);q[104:952]=m;q[0:104]=s[880:984,600:1176];q[944:1120]=s[880:1056,8:584];return q
sp=cv2.imread(W+'suds/suds.png',-1).astype(np.float32)/255;sp=cv2.resize(sp,(1536,512),interpolation=cv2.INTER_AREA)
off=12 if room=='r1' else 0;lane=lane1 if room=='r1' else lane2
for tau in map(float,sys.argv[9:]):
    f=T-tau*24;k=near(tau,a,A);x,y,ph=lane(f,k);n=int(round(f))-off;s=cv2.imread(f'{W}{room}/stage/sn/{n:03d}.jpg');v=film(s).astype(np.float32)/255
    yy,xx=np.mgrid[0:1120,0:576].astype(np.float32);px,py=xx-48-x,yy-104-y;c,q=np.cos(ph),np.sin(ph);px,py=c*px+q*py,-q*px+c*py
    u=(side*px-tip*k)/(W0*k);w=py/(W0*k*512/1536)+.89                                     # u: 0 = his nose, 1 = his tail
    t=cv2.remap(sp,(u*1536+26).astype(np.float32),(w*512).astype(np.float32),cv2.INTER_AREA if 0 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    e=np.clip((bank*k+soft*k*.5-side*px)/(soft*k),0,1);e=e*e*(3-2*e);al=t[...,3:]*e[...,None];v=v*(1-al)+t[...,:3]*al;v=(v*255).clip(0,255).astype(np.uint8)
    cv2.circle(v,(int(x+48),int(y+104)),3,(0,255,255),-1);cv2.putText(v,f'{tau:.2f}s f{f:.0f} k{k:.2f}',(6,250),0,.6,(0,0,0),4);cv2.putText(v,f'{tau:.2f}s f{f:.0f} k{k:.2f}',(6,250),0,.6,(255,255,255),1);R.append(v[230:1000,48:528])
c=int(__import__('os').environ.get('COLS',5));R+=[np.zeros_like(R[0])]*(-len(R)%c);cv2.imwrite(W+'suds/'+out,np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,88])
