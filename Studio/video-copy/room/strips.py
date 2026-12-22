# strips.py dir first last out [y0 y1 x0 x1] : one strip of every picture on one sheet
import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from rl import *
d,a,b,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];y0,y1=(int(sys.argv[5]),int(sys.argv[6])) if len(sys.argv)>6 else (770,1016);W=int(os.environ.get('W',210));C=int(os.environ.get('C',12));T=300 if d=='cw' else -104
r=[]
for f in range(a,b):
    E=cv2.imread(f'{d}/{f:03d}.png');k=E.shape[1]/576;e=E[round((y0-T)*k):round((y1-T)*k)];e=cv2.resize(e,(W,round(e.shape[0]*W/e.shape[1])),interpolation=cv2.INTER_AREA);cv2.putText(e,str(f),(4,15),0,.5,(255,255,255),1,cv2.LINE_AA);r.append(cv2.copyMakeBorder(e,1,1,1,1,cv2.BORDER_CONSTANT))
while len(r)%C: r.append(np.zeros_like(r[0]))
cv2.imwrite(out,np.vstack([np.hstack(r[i:i+C]) for i in range(0,len(r),C)]),[cv2.IMWRITE_JPEG_QUALITY,90])
