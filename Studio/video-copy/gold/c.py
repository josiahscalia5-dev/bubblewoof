import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/gold')
from gold import *
import gold
want=(36,114,129,144,174,207,243,357);R=[]
for f,o in frames(0,358):
    if f in want:
        T=warm(o[880:992,600:1176].astype(np.float32)/255);g=T[...,1];r=T[...,2];b=T[...,0];w=ss(.60,.76,g)*ss(.50,.66,r)*ss(-.02,.04,g-r)
        n,l,st,c=cv2.connectedComponentsWithStats((w>.5).astype(np.uint8));q=[(int(st[i,4]),[int(v) for v in c[i]],[round(float(v),2) for v in T[l==i].mean(0)]) for i in range(1,n) if st[i,4]>40];print(f,q[:7])
