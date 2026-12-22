# joint.py : how fast does the picture move on both sides of the place where the new film goes over into the old one (camera: shift and growth per picture; him: his place)
from pol import *
T='/tmp/claude-0/s/336304574931/scratchpad/bw/bw'
new=[cv2.imread(f'{T}/new/n/{i:04d}.png') for i in range(98,122)];old=[cv2.imread(f'{T}/bw/t2/w/{i:04d}.png') for i in range(109,121)]
def fit(a,b):
    g=[cv2.cvtColor(v,cv2.COLOR_BGR2GRAY) for v in (a,b)];m=np.full(g[0].shape,255,np.uint8);m[150:480,120:370]=0;m[:70,:70]=0;m[795:,300:]=0
    p=cv2.goodFeaturesToTrack(g[0],900,.004,7,mask=m);q,s,_=cv2.calcOpticalFlowPyrLK(g[0],g[1],p,None,winSize=(25,25),maxLevel=4);k=s.ravel()>0
    M,i=cv2.estimateAffinePartial2D(p[k],q[k],ransacReprojThreshold=2.5);s=np.hypot(M[0,0],M[1,0]);c=M@np.array([240,424,1.]);return s,c[0]-240,c[1]-424,int(i.sum())
def pom(a):
    # his place: the yellow button on his hat and the purple ball
    h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);m=cv2.inRange(h,(18,140,150),(32,255,255));m[:200]=0;m[340:]=0;m[:,:200]=0;m[:,330:]=0
    n,l,st,ce=cv2.connectedComponentsWithStats(m);i=1+int(np.argmax(st[1:,4])) if n>1 else 0;return ce[i].round(1).tolist(),int(st[i,4])
print('new film');[print(98+i,'->',99+i,'grow %.4f shift %.1f %.1f (%d)'%fit(new[i],new[i+1]),'button',*pom(new[i+1])) for i in range(len(new)-1)]
print('old film',pom(old[0]));[print(109+i,'->',110+i,'grow %.4f shift %.1f %.1f (%d)'%fit(old[i],old[i+1]),'button',*pom(old[i+1])) for i in range(len(old)-1)]
