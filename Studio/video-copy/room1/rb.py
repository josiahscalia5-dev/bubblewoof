import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from rl import *
out,x0,x1,y0,y1,s,n=sys.argv[1],*[int(v) for v in sys.argv[2:6]],float(sys.argv[6]),int(sys.argv[7]);r=[]
for f in [int(v) for v in sys.argv[8:]]:
    a=cv2.resize(cv2.imread(f'n/{f:03d}.png')[y0:y1,x0:x1],None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)
    for x in range((x0//20+1)*20,x1,20): cv2.line(a,(int((x-x0)*s),0),(int((x-x0)*s),a.shape[0]),(255,255,255) if x%100==0 else (150,150,150),1);x%40==0 and cv2.putText(a,str(x),(int((x-x0)*s)+2,a.shape[0]-4),0,.36,(255,255,255),1)
    for y in range((y0//20+1)*20,y1,20): cv2.line(a,(0,int((y-y0)*s)),(a.shape[1],int((y-y0)*s)),(255,255,255) if y%100==0 else (150,150,150),1);y%40==0 and cv2.putText(a,str(y),(2,int((y-y0)*s)-2),0,.36,(255,255,255),1)
    cv2.putText(a,str(f),(a.shape[1]-46,20),0,.6,(0,255,255),2);r.append(cv2.copyMakeBorder(a,0,3,0,3,cv2.BORDER_CONSTANT))
while len(r)%n: r.append(r[-1]*0)
cv2.imwrite(out,np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]),[1,84])
