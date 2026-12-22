import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
OUT=os.environ.get('OUT','out2');fs=[int(x) for x in sys.argv[3:]];o=[];k=float(sys.argv[2])
for f in fs:
    a=cv2.imread(f'{sys.argv[0] and OUT}/{f:03d}.png');a=a[156:156+1272,72:72+720];a=cv2.resize(a,None,fx=k,fy=k,interpolation=cv2.INTER_AREA);cv2.putText(a,str(f),(6,24),0,.7,(255,255,255),2);o.append(a)
c=int(len(o)**.5*1.5+.99);c=min(c,len(o));r=[np.hstack(o[i:i+c]+[np.zeros_like(o[0])]*max(0,c-len(o[i:i+c]))) for i in range(0,len(o),c)]
cv2.imwrite(sys.argv[1],np.vstack(r),[1,90])
