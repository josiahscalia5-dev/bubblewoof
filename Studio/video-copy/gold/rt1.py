# rt1.py : radius of every gold ring in every picture, seen along rays upward from (240,320): how gold each radius is
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import cv2,numpy as np
from multiprocessing import Pool
D='/tmp/claude-0/s/518830892029/scratchpad/r2/stage/sn/';ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
A=np.deg2rad(np.arange(-50,51,2.));R=np.arange(60,330,1.);X=(240+np.sin(A)[:,None]*R[None]).astype(np.float32);Y=(320-np.cos(A)[:,None]*R[None]).astype(np.float32)
def one(f):
    o=cv2.imread(D+f'{f:03d}.jpg');M=cv2.transpose(o[0:864,0:1272]).astype(np.float32)/255;q=cv2.remap(M,(X+48)*1.5-.5,Y*1.5-.5,cv2.INTER_LINEAR);g=ss(.10,.40,q[...,2]-q[...,0])*ss(-.05,.05,q[...,2]-q[...,1]-.02);ok=(Y>1)&(X>2)&(X<478);return np.where(ok,g,np.nan)
if __name__=='__main__':
    with Pool(2) as P:G=np.stack(P.map(one,range(361),chunksize=8))
    np.save('/tmp/claude-0/s/518830892029/scratchpad/gold/rt1.npy',G.astype(np.float16));m=np.nanmedian(G,1);I=(np.nan_to_num(m).T[::-1]*255).astype(np.uint8);I=cv2.resize(I,None,fx=5,fy=2,interpolation=cv2.INTER_NEAREST);I=cv2.cvtColor(I,cv2.COLOR_GRAY2BGR)
    for f in range(0,361,20):cv2.line(I,(f*5,0),(f*5,I.shape[0]),(90,60,0),1);cv2.putText(I,str(f),(f*5+2,12),0,.4,(255,255,255),1)
    for r in range(80,330,40):cv2.line(I,(0,2*(329-r)),(I.shape[1],2*(329-r)),(60,60,0),1);cv2.putText(I,str(r),(2,2*(329-r)),0,.4,(0,255,255),1)
    cv2.imwrite('/tmp/claude-0/s/518830892029/scratchpad/gold/rt1.png',I)
