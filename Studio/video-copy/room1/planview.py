# planview.py out.jpg pictures... : the small gold buttons drawn into the tall pictures
import sys,json;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from rl import *
p=json.load(open('plan.json'));r=[]
for f in [int(v) for v in sys.argv[2:]]:
    a=cv2.resize(cv2.imread(f'ext/{f:03d}.png'),(576,1120),interpolation=cv2.INTER_AREA)
    for b in p['buttons']:
        f0,o=b[3];i=(f-f0)*5
        if 0<=i<len(o):
            x,y,k,ph,q=o[i:i+5];q/=10;c=(int(x/4+48),int(y/4+104));cv2.ellipse(a,c,(max(2,int(q*.8)),max(2,int(q))),0,0,360,(0,215,255),-1);cv2.ellipse(a,c,(max(2,int(q*.8)),max(2,int(q))),0,0,360,(0,90,160),2)
    for t,w,x,y in p['giants']:
        if abs(f-t)<1: cv2.circle(a,(x+48,y+104),70,(0,0,255),3)
    a=a[230:900];cv2.putText(a,str(f),(4,30),0,1,(255,255,255),2);r.append(cv2.resize(a,(268,312),interpolation=cv2.INTER_AREA))
while len(r)%7: r.append(r[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(r[i:i+7]) for i in range(0,len(r),7)]),[1,88])
