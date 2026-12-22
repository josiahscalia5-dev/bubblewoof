import sys
S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
out=[]
for d in('mt_big','mt_lite'):
    r=[]
    for f in(59,186,240,149):
        im=cv2.resize(cv2.imread(f'n/{f:03d}.png')[350:670,80:400],(512,512),interpolation=cv2.INTER_CUBIC).astype(np.float32)
        a=cv2.imread(f'{d}/{f:03d}.png',0).astype(np.float32)[...,None]/255
        r.append(im*a+np.array([60,200,60],np.float32)*(1-a))
    out.append(np.hstack(r))
o=np.vstack(out);cv2.imwrite('mv.jpg',cv2.resize(o,None,fx=.9,fy=.9,interpolation=cv2.INTER_AREA),[1,92])
