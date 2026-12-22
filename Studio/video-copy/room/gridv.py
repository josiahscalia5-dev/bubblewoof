# gridv.py out scale y0 y1 frames...  : frames with a ruler grid in video pixels
import sys
S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np
out,sc,y0,y1=sys.argv[1],float(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4])
r=[]
for f in sys.argv[5:]:
    im=cv2.resize(cv2.imread(f'n/{int(f):03d}.png')[y0:y1],None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_CUBIC)
    for x in range(0,480,40):
        cv2.line(im,(round(x*sc),0),(round(x*sc),im.shape[0]),(255,255,255) if x%80==0 else (190,190,190),1)
        if x%80==0: cv2.putText(im,str(x),(round(x*sc)+2,11),0,.38,(0,0,0),2);cv2.putText(im,str(x),(round(x*sc)+2,11),0,.38,(255,255,255),1)
    for y in range((y0+39)//40*40,y1,40):
        cv2.line(im,(0,round((y-y0)*sc)),(im.shape[1],round((y-y0)*sc)),(255,255,255) if y%80==0 else (190,190,190),1)
        if y%80==0: cv2.putText(im,str(y),(2,round((y-y0)*sc)-2),0,.38,(0,0,0),2);cv2.putText(im,str(y),(2,round((y-y0)*sc)-2),0,.38,(255,255,255),1)
    cv2.putText(im,f,(im.shape[1]//2,28),0,.8,(0,0,0),4);cv2.putText(im,f,(im.shape[1]//2,28),0,.8,(80,255,255),2)
    r+= [im,np.zeros((im.shape[0],4,3),np.uint8)]
cv2.imwrite(out,np.hstack(r[:-1]),[1,88])
