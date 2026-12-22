import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from rl import *
a=cv2.imread('out/041.png');e=cv2.imread('../r2/ext/000.png');print(a.shape,e.shape)
x=432;r=[a[100:420,x-150:x+150],e[100:420,x-150:x+150]]
b=cv2.imread('up/900.png');u=cv2.imread('../r2/up/000.png');print(b.shape,u.shape)
r+= [cv2.resize(u[0:480,540-225:540+225],(300,320))]
top=np.hstack(r)
s=[cv2.imread('out/000.png')[1000:1290,200:660],cv2.imread('out/005.png')[1000:1290,200:660]]
s=np.hstack(s)
w=max(top.shape[1],s.shape[1]);cv2.imwrite('z.jpg',np.vstack([np.pad(i,((0,6),(0,w-i.shape[1]),(0,0))) for i in (top,s)]),[1,93])
for n in ('000','005','010'):
    i=cv2.imread(f'out/{n}.png').astype(float);print(n)
A=cv2.imread('out/041.png').astype(float)
g=A[60:260].mean((0,2));d=g-np.convolve(g,np.ones(9)/9,'same');i=np.argsort(-abs(d[20:-20]))[:6]+20;print('columns that stand out',i,d[i].round(1))
g=e[60:260].astype(float).mean((0,2));d=g-np.convolve(g,np.ones(9)/9,'same');i=np.argsort(-abs(d[20:-20]))[:6]+20;print('same in the ride picture',i,d[i].round(1))
