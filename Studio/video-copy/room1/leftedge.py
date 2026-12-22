# leftedge.py [test] : pictures 20..47 of room 1: the gold ring of the glass tube, carried along above the video at the left, has small teeth: they are rounded off (median filter, only there)
import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
import tall
from tall import *
T='/tmp/claude-0/s/058206007938/scratchpad/bw/bw/';test=len(sys.argv)>1;r=[]
for t in range(20,48):
    n=f'ext/{t:03d}.png';b=f'ext_l/{t:03d}.png'
    if not test:
        os.makedirs('ext_l',exist_ok=True)
        if not os.path.exists(b): os.link(n,b)
    A=cv2.imread(b if os.path.exists(b) else n);c=np.s_[:210,:200];B=A[c]
    m=cv2.medianBlur(cv2.medianBlur(cv2.copyMakeBorder(B,12,12,12,12,cv2.BORDER_REPLICATE),13),9)[12:-12,12:-12].astype(np.float32);m=m+(m-cv2.GaussianBlur(m,(0,0),1.6))*.8
    # only where it is gold, glass or white (much red and green), and right beside it
    gold=ss(18,60,B[...,1].astype(np.float32)-60)*1.;gold=lp(cv2.dilate((cv2.medianBlur(B,9)[...,1]>105).astype(np.float32),np.ones((15,15))),2.5)
    w=(gold*(1-ss(1,5,y[c]))*(1-ss(66,78,x[c])))[...,None];o=A.copy();o[c]=(B*(1-w)+m*w).clip(0,255).astype(np.uint8)
    if test:
        if t in (22,26,30,34,38,42): r+=[A[c],o[c]]
    else: cv2.imwrite(n+'.t.png',o,[cv2.IMWRITE_PNG_COMPRESSION,2]);os.replace(n+'.t.png',n)
if test: cv2.imwrite(T+'t.jpg',cv2.resize(np.vstack([np.hstack(r[:6]),np.hstack(r[6:])]),None,fx=1.6,fy=1.6,interpolation=cv2.INTER_CUBIC),[1,92])
