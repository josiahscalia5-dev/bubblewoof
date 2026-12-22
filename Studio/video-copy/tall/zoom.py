# zoom.py out.jpg top|low x y w h z pictures... : a piece of the finished tall picture enlarged (720x1680 pixels)
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/tall')
from tall import *
x,y,w,h=map(int,sys.argv[2:6]);z=float(sys.argv[6]);R=[]
for n in map(int,sys.argv[7:]):
    a=make(n)[y:y+h,x:x+w];a=cv2.resize(a,None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST if z>2 else cv2.INTER_CUBIC);cv2.putText(a,str(n),(6,24),0,.8,(255,255,255),2);R.append(a)
k=int(os.environ.get('N','4'))
while len(R)%k:R.append(R[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[i:i+k]) for i in range(0,len(R),k)]),[1,92])
