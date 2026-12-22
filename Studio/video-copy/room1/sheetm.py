# sheetm.py folder out.jpg first last step cols size : his cut-outs on plain green, to find the pictures that need care
import sys
sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from rl import *
d,o,a,b,st,co,sz=sys.argv[1],sys.argv[2],*[int(v) for v in sys.argv[3:8]];r=[]
for f in range(a,b,st):
    p=f'{d}/{f:03d}.png'
    if not os.path.exists(p): break
    m=cv2.imread(p,0).astype(np.float32)/255;m=cv2.resize(m,(HS,HS),interpolation=cv2.INTER_AREA)[...,None];n=raw(f)[HY:HY+HS,HX:HX+HS]
    v=n*m+np.array((.25,.75,.35),np.float32)*(1-m);v=cv2.resize(v,(sz,sz),interpolation=cv2.INTER_AREA);v=(v*255).clip(0,255).astype(np.uint8);cv2.putText(v,str(f),(2,12),0,.42,(0,0,0),1,cv2.LINE_AA);r.append(v)
while len(r)%co: r.append(np.zeros_like(r[0]))
cv2.imwrite(o,np.vstack([np.hstack(r[i:i+co]) for i in range(0,len(r),co)]),[1,88])
