# crop.py out.jpg x y w h z columns pictures... : a piece of the finished tall pictures, enlarged, sharp (720x1680 pixels)
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np,os
x,y,w,h=map(int,sys.argv[2:6]);z=float(sys.argv[6]);k=int(sys.argv[7]);R=[];D=os.environ.get('DIR','film')
for n in map(int,sys.argv[8:]):
    a=cv2.imread('/tmp/claude-0/s/518830892029/scratchpad/tall/%s/%04d.png'%(D,n))[y:y+h,x:x+w];a=cv2.resize(a,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC);a=cv2.copyMakeBorder(a,0,3,0,3,cv2.BORDER_CONSTANT)
    cv2.putText(a,str(n),(6,22),0,.7,(0,0,0),4);cv2.putText(a,str(n),(6,22),0,.7,(255,255,255),2);R.append(a)
while len(R)%k:R.append(R[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+k]) for i in range(0,len(R),k)]),[1,94])
