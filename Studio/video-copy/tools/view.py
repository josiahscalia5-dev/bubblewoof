import sys
import os;sys.path.insert(0,os.environ['BW_WORK']+'/pylib')
import cv2, numpy as np
# view.py out scale file[:x0,y0,x1,y1] ...   side by side
out,scale=sys.argv[1],float(sys.argv[2])
ims=[]
for a in sys.argv[3:]:
    p,_,c=a.partition(':')
    im=cv2.imread(p,cv2.IMREAD_UNCHANGED)
    if im.ndim==2: im=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR)
    if im.shape[2]==4:
        al=im[...,3:]/255.; ch=np.indices(im.shape[:2]).sum(0)//16%2*60+90
        im=(im[...,:3]*al+ch[...,None]*(1-al)).astype(np.uint8)
    if c:
        x0,y0,x1,y1=[int(float(v)) for v in c.split(',')]; im=im[y0:y1,x0:x1]
    im=cv2.resize(im,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_CUBIC)
    ims.append(im)
h=max(i.shape[0] for i in ims)
o=np.zeros((h,sum(i.shape[1]+6 for i in ims)-6,3),np.uint8);x=0
for i in ims: o[:i.shape[0],x:x+i.shape[1]]=i; x+=i.shape[1]+6
cv2.imwrite(out,o,[cv2.IMWRITE_JPEG_QUALITY,94]); print(o.shape)
