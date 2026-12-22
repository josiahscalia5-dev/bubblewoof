# pick.py out y0 y1 W C dir:frame ... : chosen strips, large
import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from rl import *
out,y0,y1,W,C=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]);r=[]
for q in sys.argv[6:]:
    d,f=q.split(':');E=cv2.imread(f'{d}/{int(f):03d}.png');k=E.shape[1]/576;T=300 if d[:2] in ('cw','dw') else -104;e=E[round((y0-T)*k):round((y1-T)*k)];e=cv2.resize(e,(W,round((y1-y0)*W/576)),interpolation=cv2.INTER_AREA);yy=int((848-y0)*W/576);cv2.line(e,(0,yy),(6,yy),(0,255,255),1);cv2.line(e,(W-6,yy),(W,yy),(0,255,255),1);cv2.putText(e,q,(8,20),0,.6,(255,255,255),1,cv2.LINE_AA);r.append(cv2.copyMakeBorder(e,1,1,1,1,cv2.BORDER_CONSTANT))
while len(r)%C: r.append(np.zeros_like(r[0]))
cv2.imwrite(out,np.vstack([np.hstack(r[i:i+C]) for i in range(0,len(r),C)]),[cv2.IMWRITE_JPEG_QUALITY,92])
