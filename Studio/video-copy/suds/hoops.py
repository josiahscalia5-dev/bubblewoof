# hoops.py : rings and big buttons that are nearer than Suds and must stand in front of him. Finds their circles in the pictures: film x, y, inner and outer radius
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib');sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/suds')
import cv2,numpy as np
W='/tmp/claude-0/s/518830892029/scratchpad/'
def film(room,n):
    s=cv2.imread(f'{W}{room}/stage/sn/{n:03d}.jpg');m=cv2.transpose(s[0:864,0:1272]);m=cv2.resize(m,(576,848),interpolation=cv2.INTER_AREA)
    q=np.zeros((1120,576,3),np.uint8);q[104:952]=m;q[0:104]=s[880:984,600:1176];q[944:1120]=s[880:1056,8:584];return q        # film x+48, y+104
def polar(im,cx,cy,R,n=360):
    a=np.linspace(0,2*np.pi,n,endpoint=False);r=np.arange(4,R);x=cx+48+np.outer(np.cos(a),r);y=cy+104+np.outer(np.sin(a),r);return cv2.remap(im,x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR),a,r
if __name__=='__main__':
    o,room=sys.argv[1:3];R=[]
    for n in map(int,sys.argv[3:]):
        v=film(room,n)[104:,48:528].copy();cv2.putText(v,str(n),(6,30),0,.9,(255,255,255),2)
        for q in range(0,848,100):cv2.putText(v,str(q),(446,q+4),0,.35,(255,255,255),1)
        for q in range(40,480,40):cv2.line(v,(q,0),(q,8),(255,255,255),1);cv2.putText(v,str(q),(q-8,18),0,.33,(255,255,255),1)
        R.append(v[:640])
    c=6;R+=[np.zeros_like(R[0])]*(-len(R)%c);cv2.imwrite(W+'suds/'+o,np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,86])
