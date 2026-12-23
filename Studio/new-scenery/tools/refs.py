# refs.py : small reference pictures for the painter: the toy from behind (his own pixels) and the inside of the machine from the opening film without him
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import cv2,numpy as np
S='/tmp/claude-0/s/518830892029/scratchpad/';h=cv2.imread(S+'paint/refs/him.png',-1).astype(np.float32);ys,xs=np.where(h[...,3]>10)
c=h[ys.min()-40:ys.max()+40,xs.min()-40:xs.max()+40];a=c[...,3:]/255;o=c[...,:3]*a+np.array([215,205,170],np.float32)*(1-a);cv2.imwrite(S+'paint/refs/him_s.png',cv2.resize(o,(272,288),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8))
d=cv2.imread(S+'paint/s1/out/empty_a.png')
if d is not None:cv2.imwrite(S+'paint/refs/drum_s.png',cv2.resize(d,(320,560),interpolation=cv2.INTER_AREA));print('both refs')
else:print('only him')
