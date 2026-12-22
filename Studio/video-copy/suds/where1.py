# where1.py out n pics... : where the places of the water that reach him at video picture n are in earlier pictures (Room 1)
import sys
sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/r1")
import os;os.chdir('/tmp/claude-0/s/518830892029/scratchpad/r1')
from calm import *
SEAT=np.load('seat.npy')
out,n=sys.argv[1],int(sys.argv[2]);pics=[int(v) for v in sys.argv[3:]]
rs=SEAT[n][1]-HZ;print('seat',SEAT[n],'rs',rs);R=[]
for f in pics:
    m=n-f;a=cv2.imread(f'ext/{f:03d}.png');a=cv2.resize(a,None,fx=1/1.5*1.6,fy=1/1.5*1.6,interpolation=cv2.INTER_AREA);S=1.6
    P={}
    for x in(-480,-400,-320,-240,-160,-80,0,30,80,160,240,320,400,480):
        X,Y=flow.back(n,240.+x,SEAT[n][1],m) if m>=0 else flow.fore(n,240.+x,SEAT[n][1],-m);P[x]=(float(X),float(Y))
        q=(int((P[x][0]+48)*S),int((P[x][1]+104)*S));cv2.circle(a,q,3,(0,0,255) if x>30 else (0,255,0) if x<0 else (0,255,255),-1)
    k=(P[0][1]-HZ)/rs;w=(P[480][0]-P[-480][0])/960
    print(f,'m',m,'k %.3f'%k,'side scale %.3f'%w,'x0 %.0f'%P[0][0],'y %.0f %.0f %.0f'%(P[-480][1],P[0][1],P[480][1]))
    cv2.putText(a,f'{f} k{k:.2f}',(6,120),0,.8,(0,0,0),5);cv2.putText(a,f'{f} k{k:.2f}',(6,120),0,.8,(255,255,255),2)
    R.append(a[int(300*S)-60:int(790*S)-60])
c=4;R+= [np.zeros_like(R[0])]*(-len(R)%c);cv2.imwrite('/tmp/claude-0/s/518830892029/scratchpad/suds/'+out,np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,88])
