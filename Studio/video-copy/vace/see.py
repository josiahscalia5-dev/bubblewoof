# see.py out.jpg top|low scale pictures... : strips with 90 rows of the film next to them, enlarged, to find small flaws
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
S='/tmp/claude-0/s/518830892029/scratchpad/';out,side,z,*N=sys.argv[1:];z=float(z);R=[]
for n in map(int,N):
    f=cv2.resize(cv2.imread(S+f'open/up/{n:04d}.png'),(480,848),interpolation=cv2.INTER_AREA);a=cv2.imread(S+f'vace/strip/{side}/{n:04d}.png');a=np.vstack([a,f[:90]]) if side=='top' else np.vstack([f[-90:],a])
    a=cv2.resize(a,None,fx=z,fy=z,interpolation=cv2.INTER_CUBIC);y=int((104 if side=='top' else 90)*z);a[y,:8]=(0,255,255);a[y,-8:]=(0,255,255);cv2.putText(a,str(n),(4,16),0,.5,(255,255,255),1);R.append(a)
c=max(1,int(1900/(480*z)));rows=[np.hstack(R[i:i+c]+[np.zeros_like(R[0])]*(c-len(R[i:i+c]))) for i in range(0,len(R),c)];cv2.imwrite(out,np.vstack(rows),[1,90])
