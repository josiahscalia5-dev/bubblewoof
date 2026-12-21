import sys
import os;sys.path.insert(0,os.environ['BW_WORK']+'/pylib')
import cv2, numpy as np
# strip.py out dir cols scale f1 f2 ...
out,d,cols,scale=sys.argv[1],sys.argv[2],int(sys.argv[3]),float(sys.argv[4])
fr=[int(x) for x in sys.argv[5:]]
ims=[]
for f in fr:
    im=cv2.imread(f'{d}/{f:03d}.png')
    im=cv2.resize(im,None,fx=scale,fy=scale,interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_CUBIC)
    cv2.putText(im,f'{f} {f/24:.2f}s',(6,18),cv2.FONT_HERSHEY_SIMPLEX,.5,(0,0,0),3)
    cv2.putText(im,f'{f} {f/24:.2f}s',(6,18),cv2.FONT_HERSHEY_SIMPLEX,.5,(255,255,255),1)
    ims.append(im)
h,w=ims[0].shape[:2]
rows=(len(ims)+cols-1)//cols
sh=np.zeros((rows*(h+4),cols*(w+4),3),np.uint8)
for i,im in enumerate(ims):
    r,c=divmod(i,cols)
    sh[r*(h+4):r*(h+4)+h,c*(w+4):c*(w+4)+w]=im
cv2.imwrite(out,sh,[cv2.IMWRITE_JPEG_QUALITY,92])
print(out,sh.shape)
