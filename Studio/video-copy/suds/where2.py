# where2.py out pics... : Room 2's stills, larger, with the water's plane at some nearnesses
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import cv2,numpy as np
W='/tmp/claude-0/s/518830892029/scratchpad/'
def film(s):
    m=cv2.transpose(s[0:864,0:1272]);m=cv2.resize(m,(576,848),interpolation=cv2.INTER_AREA)
    a=np.zeros((1120,576,3),np.uint8);a[104:952]=m;a[0:104]=s[880:984,600:1176];a[944:1120]=s[880:1056,8:584];return a
out,room=sys.argv[1],sys.argv[2];R=[];S=1.6
for f in map(int,sys.argv[3:]):
    a=cv2.resize(film(cv2.imread(f'{W}{room}/stage/sn/{f:03d}.jpg')),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
    for k in(.15,.25,.4,.6,1.):
        for x in(-300,-160,0,160,300):
            cv2.circle(a,(int((240+x*k+48)*S),int((320+303*k+104)*S)),3,(0,255,255) if x==0 else (0,0,255),-1)
    cv2.putText(a,str(f),(6,430),0,.9,(0,0,0),5);cv2.putText(a,str(f),(6,430),0,.9,(255,255,255),2)
    R.append(a[400:1200])
c=4;R+=[np.zeros_like(R[0])]*(-len(R)%c);cv2.imwrite(W+'suds/'+out,np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,88])
