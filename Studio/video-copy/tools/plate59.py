import sys
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from water import *
E=cv2.imread('ext/059.png').astype(np.float32)/255
A=matte(59);save('lay/a059.png',A)
x,y=grid()
e59=([375,437,500,562,625,687,725,848,1018],[206,178,141,106,69,25,0,-85,-200],[270,303,341,375,400,437,466,545,655])
L,R=edge(e59,y);u=(x-(L+R)/2)/((R-L)/2)
C=clean(u,y)
m=(1-ss(.86,1.0,np.abs(u)))*ss(642,662,y)
P=E*(1-m[...,None])+C*m[...,None]
hole=np.maximum(grow(A>.03,9),((np.abs(u)<.93)&(y>556)&(y<658)).astype(np.float32))
b=box(20,330,460,770)
P[b]=lama(P[b],hole[b],2)
save('lay/p059.png',P)
