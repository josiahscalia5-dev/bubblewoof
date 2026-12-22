# crop2.py out x0 x1 y0 y1 W C dir:frame ...
import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from rl import *
out=sys.argv[1];x0,x1,y0,y1,W,C=map(int,sys.argv[2:8]);r=[]
for q in sys.argv[8:]:
    d,f=q.split(':');E=cv2.imread(f'{d}/{int(f):03d}.png');k=E.shape[1]/576;T=300 if d[:2] in('cw','dw') else -104;e=E[round((y0-T)*k):round((y1-T)*k),round((x0+48)*k):round((x1+48)*k)];e=cv2.resize(e,(W,round((y1-y0)*W/(x1-x0))),interpolation=cv2.INTER_AREA if W<(x1-x0)*k else cv2.INTER_CUBIC);cv2.putText(e,q,(8,20),0,.6,(255,255,255),1,cv2.LINE_AA);r.append(cv2.copyMakeBorder(e,1,1,1,1,cv2.BORDER_CONSTANT))
while len(r)%C: r.append(np.zeros_like(r[0]))
cv2.imwrite(out,np.vstack([np.hstack(r[i:i+C]) for i in range(0,len(r),C)]),[cv2.IMWRITE_JPEG_QUALITY,92])
