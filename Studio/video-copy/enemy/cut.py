# cut.py name frames... : makes the pictures of layers.cjs 1080 x 2403 and the toy a cut-out with transparency (name_F_him.png)
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
B='/tmp/claude-0/s/518830892029/scratchpad/bl/';R=[]
for f in sys.argv[2:]:
    q=B+sys.argv[1]+'_'+f+'_';b,w=[cv2.imread(q+m+'.png').astype(np.float32) for m in ('black','white')];al=np.clip(1-(w-b).mean(-1)/255,0,1);h=np.dstack([np.clip(b/np.maximum(al[...,None],.02),0,255),al*255]).astype(np.uint8);h[al<.004]=0
    for m,a in (('him',h),('bg',cv2.imread(q+'bg.png')),('wake',cv2.imread(q+'wake.png'))):
        a=cv2.resize(a,(1080,2403),interpolation=cv2.INTER_CUBIC);cv2.imwrite(q+m+'.png',a)
        if m=='him':a=(a[...,:3]*(a[...,3:]/255.)+90*(1-a[...,3:]/255.)).astype(np.uint8)
        R.append(cv2.resize(a,(128,285),interpolation=cv2.INTER_AREA))
cv2.imwrite(B+'layers.jpg',np.hstack(R),[1,90])
