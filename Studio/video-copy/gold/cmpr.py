# (needs a phone recording taken apart into rec/f/bNNNN.jpg, 30 a second from 24.2 s on; the recording itself never goes into the repository)
# cmpr.py out.jpg width y0 y1 pictures... : phone recording (top) against the film that is in the game now (below), laundry room pictures (0..360)
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/518830892029/scratchpad/';W=int(sys.argv[2]);y0,y1=int(sys.argv[3]),int(sys.argv[4]);T0=float(__import__('os').environ.get('T0','36.75'));A=[];B=[];C=[]
for f in map(int,sys.argv[5:]):
    s=cv2.imread(D+f'bw/r2/stage/sn/{f:03d}.jpg');M=cv2.resize(cv2.transpose(s[0:864,0:1272]),(576,848),interpolation=cv2.INTER_AREA);t=np.vstack([s[880:984,600:1176],M,s[888:1056,8:584]])[104+y0:104+y1,48:528]
    k=round((T0+f/24-24.2)*30);r=cv2.imread(D+f'rec/f/b{k:04d}.jpg');h,w=r.shape[:2];r=cv2.resize(r,(480,round(h*480/w)),interpolation=cv2.INTER_AREA);r=r[82+y0:82+y1]
    o=np.zeros((y1-y0,480,3),np.uint8);q=cv2.resize(cv2.imread(D+f"bw/r2/n/{f:03d}.png"),(480,848),interpolation=cv2.INTER_AREA);yy0=max(y0,0);yy1=min(y1,848);o[yy0-y0:yy1-y0]=q[yy0:yy1]
    for v,L in ((r,A),(t,B),(o,C)):
        v=cv2.resize(v,(W,round(W*v.shape[0]/480)),interpolation=cv2.INTER_AREA);v=cv2.copyMakeBorder(v,0,3,0,3,cv2.BORDER_CONSTANT);cv2.putText(v,str(f),(5,20),0,.6,(0,0,0),4);cv2.putText(v,str(f),(5,20),0,.6,(255,255,255),2);L.append(v)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(A),np.hstack(B),np.hstack(C)]),[1,90])
