# cmp.py : first and last picture of the move next to the owner's own pictures
import sys
S='/tmp/claude-0/s/058206007938/scratchpad/bw/bw';sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
a=cv2.imread('c0.png');b=cv2.imread('c1.png');k=a.shape[1]/576
A=np.zeros((1120,576,3),np.uint8);A[104:952,48:528]=cv2.imread('in/152.png');E=cv2.resize(cv2.imread(S+'/r2/ext/000.png'),(576,1120),interpolation=cv2.INTER_AREA)
f=lambda i:cv2.resize(i,(1152,2240),interpolation=cv2.INTER_CUBIC)
c=lambda i:f(i)[2*(104+262):2*(104+672),2*(48+50):2*(48+430)]
cv2.imwrite('c0.jpg',np.hstack([c(A),c(a)]),[1,90]);d=lambda i:f(i)[2*(104+385):2*(104+660),2*(48+110):2*(48+370)]
cv2.imwrite('c1.jpg',np.hstack([d(E),d(b)]),[1,90])
