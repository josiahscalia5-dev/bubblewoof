# btnlook.py out.jpg K f0 f1 step : one of the video's own gold buttons: video above, clean world below
import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from calm import *
cv2.setNumThreads(1)
out=sys.argv[1];R=[]
for q in sys.argv[2:]:
    k,a,b,s=q.split(',');row=[]
    for f in range(int(a),int(b),int(s)):
        t=tracks()[k];x,y=t.get(f,(240,400));O=(patch(f)*255).astype(np.uint8);P=cv2.imread(f'cw/{f:03d}.png');x0=int(np.clip(x-PX0-65,0,576-130));y0=int(np.clip(y-PY0-60,0,716-120));c=np.vstack([O[y0:y0+120,x0:x0+130],P[y0:y0+120,x0:x0+130]]);c=cv2.resize(c,None,fx=1.4,fy=1.4,interpolation=cv2.INTER_CUBIC);cv2.putText(c,f'{k}{f}',(3,14),0,.5,(255,255,255),1);row.append(c)
    while len(row)<14:row.append(row[0]*0)
    R.append(np.hstack(row[:14]))
cv2.imwrite(out,np.vstack(R),[1,88]);print(np.vstack(R).shape)
