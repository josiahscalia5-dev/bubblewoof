import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from rl import *
# sheet.py out.jpg width cols folder frames...
out,w,c,d=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4];r=[]
fs=[]
for q in sys.argv[5:]:
    if ':' in q: a,b,s=[int(v) for v in q.split(':')];fs+=list(range(a,b,s))
    else: fs.append(int(q))
for f in fs:
    a=cv2.imread(f'{d}/{f:03d}.png')
    if a is None: continue
    a=cv2.resize(a,(w,round(a.shape[0]*w/a.shape[1])),interpolation=cv2.INTER_AREA);cv2.putText(a,str(f),(4,20),0,.6,(0,0,0),4);cv2.putText(a,str(f),(4,20),0,.6,(255,255,255),2);r.append(a)
while len(r)%c: r.append(r[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(r[i:i+c]) for i in range(0,len(r),c)]),[1,88])
