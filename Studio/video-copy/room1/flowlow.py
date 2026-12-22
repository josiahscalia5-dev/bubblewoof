# flowlow.py : how fast the water runs towards us in every picture (measured below him, on his own wake and foam)
import sys;sys.path.insert(0,__file__.rsplit('/',1)[0])
from rl import *
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);D.setFinestScale(0)
Y,X=np.mgrid[0:848,0:480].astype(np.float32)
def g(f): return cv2.cvtColor(cv2.imread(f'n/{f:03d}.png'),cv2.COLOR_BGR2GRAY)
a=g(0);out=[]
for t in range(1,331):
    b=g(t);R=D.calc(b,a,None);F=D.calc(a,b,None);bx=cv2.remap(F,X+R[...,0],Y+R[...,1],cv2.INTER_LINEAR,borderValue=(99,99))
    ok=(np.hypot(*(R+bx).transpose(2,0,1))<1.5)&(Y>690)&(Y<840)
    row=[]
    for y0 in(700,730,760,790,820):
        q=ok&(np.abs(Y-y0)<15);row.append(np.median(R[...,1][q]) if q.sum()>400 else np.nan)
    L=ok&(X<120);Rr=ok&(X>360);row+= [np.median(R[...,0][L]) if L.sum()>300 else np.nan,np.median(R[...,0][Rr]) if Rr.sum()>300 else np.nan,ok.mean()*100]
    out.append(row);a=b
out=np.array(out);np.save('flowlow.npy',out);np.set_printoptions(suppress=True,precision=1,linewidth=170)
print('picture | upward flow at rows 700 730 760 790 820 | sideways at the left, right | share measured');print(np.c_[np.arange(1,331),out][4::8])
