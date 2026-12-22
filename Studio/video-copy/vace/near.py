# near.py out.jpg top|low file.npy first pictures... : painted strip put on the film, large
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/vace')
from film import *
out,side,f,a=sys.argv[1:5];o=np.load(f);R=[]
for n in map(int,sys.argv[5:]):
    c,m=canvas(n);s=o[n-int(a)]
    if side=='top':c[:TOP]=s[:TOP];c=c[:330]
    else:c[-LOW:]=s[-LOW:];c=c[760:]
    R.append(c)
k=6;W=[np.hstack(R[i:i+k]+[R[0]*0]*(k-len(R[i:i+k]))) for i in range(0,len(R),k)];cv2.imwrite(out,np.vstack(W),[1,88])
