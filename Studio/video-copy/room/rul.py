import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
out,y0,y1,s,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]),int(sys.argv[5]);r=[]
for f in [int(v) for v in sys.argv[6:]]:
    a=cv2.resize(cv2.imread(f'n/{f:03d}.png')[y0:y1],None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
    for x in range(0,480,50): cv2.line(a,(int(x*s),0),(int(x*s),a.shape[0]),(255,255,255) if x%100==0 else (170,170,170),1);x%100==0 and cv2.putText(a,str(x),(int(x*s)+2,a.shape[0]-4),0,.38,(255,255,255),1)
    for y in range((y0//50+1)*50,y1,50): cv2.line(a,(0,int((y-y0)*s)),(a.shape[1],int((y-y0)*s)),(255,255,255) if y%100==0 else (170,170,170),1);cv2.putText(a,str(y),(2,int((y-y0)*s)-2),0,.38,(255,255,255),1)
    cv2.putText(a,str(f),(a.shape[1]-46,20),0,.6,(0,255,255),2);r.append(cv2.copyMakeBorder(a,0,3,0,3,cv2.BORDER_CONSTANT))
while len(r)%n: r.append(r[-1]*0)
cv2.imwrite(out,np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]),[1,82])
