# lumps.py : finds the yellow sock pieces (saturated yellow-orange cloth) in the raw pictures, prints their boxes
import sys; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib")
import cv2,numpy as np
def find(p,k):
    a=cv2.imread(S+f"wan/t{p}/{k:03d}.png"); h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV); H,Sa,V=[h[...,i].astype(int) for i in range(3)]
    m=((H>=17)&(H<=28)&(Sa>150)&(V>140)).astype(np.uint8); m[330:]=0; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
    n,l,st,c=cv2.connectedComponentsWithStats(m,8); return a,m,[(int(st[i,0]),int(st[i,1]),int(st[i,2]),int(st[i,3]),int(st[i,4])) for i in range(1,n) if st[i,4]>60 and st[i,0]>200]
if __name__=="__main__":
    for p,ks in (("A",range(1,58)),("B",range(1,14))):
        for k in ks: print(p,k-1," ".join(f"[x{x}-{x+w} y{y}-{y+h} a{A}]" for x,y,w,h,A in find(p,k)[2]))
