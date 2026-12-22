import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
out=sys.argv[1];s=np.load('seat.npy');r=[]
for f in [int(v) for v in sys.argv[2:]]:
    a=cv2.imread(f'ext/{f:03d}.png');cx,cy=s[f];x0,y0,x1,y1=[int(round(v)) for v in((cx-112+48)*K,(cy-90+104)*K,(cx+112+48)*K,(cy+34+104)*K)]
    a=cv2.resize(a[y0:y1,x0:x1],None,fx=1.8,fy=1.8,interpolation=cv2.INTER_CUBIC);cv2.putText(a,str(f),(5,28),0,.9,(255,255,255),2);r.append(a)
while len(r)%4: r.append(r[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(r[i:i+4]) for i in range(0,len(r),4)]),[1,90])
