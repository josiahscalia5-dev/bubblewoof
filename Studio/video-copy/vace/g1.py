import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/vace')
from glide import *
for side,y in ((0,848),(1,0)):
    f=par(side);e=[]
    for q in C[(C[:,1]==side)&(C[:,0]<=48)]:
        P=np.array([[40,y,1],[240,y,1],[440,y,1.]]).T;e.append([int(q[0]),*np.linalg.norm(q[2:].reshape(2,3)@P-f(q[0])@P,axis=0).round(2)])
    e=np.array(e);print(side,'largest',e[:45,1:].max(0),'at',e[e[:,1:].max(1).argmax()])
R=[]
for n in (1,20,41):
    a=np.vstack([cv2.imread(D+f'bw/open/up/{n:04d}.png')[1050:],cv2.resize(cv2.imread(f'strip/low/{n:04d}.png'),(720,252),interpolation=cv2.INTER_CUBIC)]);R.append(a)
cv2.imwrite('g1.jpg',np.hstack(R),[1,92])
