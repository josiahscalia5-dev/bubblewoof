import sys
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from water import *
E=cv2.imread('ext/022.png').astype(np.float32)/255
A=matte(22);save('lay/a022.png',A)
x,y=grid()
u=(x-240)/np.maximum((y-324)*.72,1)
C=clean(u.clip(-1.4,1.4)*.68,y)
band=poly([(140,548),(108,575),(-48,790),(-48,1018),(528,1018),(528,790),(374,575),(340,548)])
soft=cv2.GaussianBlur(band,(0,0),14*K/2)
# colour of the water in this moment: the blue strips between trail and foam
def pick(x0,y0,x1,y1): return np.median(E[box(x0,y0,x1,y1)].reshape(-1,3),0)
lo=(pick(60,760,85,790)+pick(395,730,420,760)+pick(128,660,140,690)+pick(338,660,350,690))/4
g=lo/np.median(C[box(120,700,360,800)].reshape(-1,3),0)
print('water',lo,'gain',g)
med=np.median(C[box(120,700,360,800)].reshape(-1,3),0)
C=(C*.0+C+(lo-med)).clip(0,1)
m=soft*ss(598,640,y)
P=E*(1-m[...,None])+C*m[...,None]
hole=np.maximum(grow(A>.03,11),band*(y<672))
b=box(20,360,460,800)
P[b]=lama(P[b],hole[b],2)
save('lay/p022.png',P)
