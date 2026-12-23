# socks.py : the owner's own yellow sock out of the approved ride, at every distance ("phase": 0 = where the near sock is in ride picture 0, one arch = 48 pictures).
# Phases -40..-1 = the second sock in ride pictures 8..47 (partly behind the arch, exactly as in the ride), 0..34 = the near sock in pictures 0..34. -> socks.npz: small pictures with cover, place in the film's 480x848 picture
import sys,json; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib")
import cv2,numpy as np
def wide(k):      # the ride's sharp picture, film places x -48..528, y 0..848, 1.5 times as large
    return cv2.imread(S+f"bw/nw/sn/{k:03d}.jpg")[0:864,0:1272].transpose(1,0,2)
def yellow(a):
    h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV); H,Q,V=[h[...,i].astype(int) for i in range(3)]; return ((H>=15)&(H<=27)&(Q>135)&(V>120)).astype(np.uint8)
def grab(k,box):
    x0,y0,x1,y1=box; a=wide(k); c=a[y0:y1,x0:x1]; m=yellow(c); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); s=max(9,int(.16*(y1-y0)))|1
    m=cv2.morphologyEx(cv2.copyMakeBorder(m,30,30,30,30,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(s,s)))[30:-30,30:-30]
    n,l,st,ce=cv2.connectedComponentsWithStats(m,8)
    if n<2: return None
    i=1+int(np.argmax(st[1:,4])); m=(l==i).astype(np.uint8); return c,m,st[i]
if __name__=="__main__":
    T=[]
    for k in (8,14,20,26,32,38,44,47,0,4,8,12,16,20,24,28,32,34):
        pass
    for name,ks,win in (("far",range(6,48,3),(560,120,800,330)),("near",range(0,36,3),(560,0,864,260))):
        for k in ks:
            g=grab(k,win)
            if g is None: print(name,k,"-"); continue
            c,m,st=g; v=c.copy(); v[m==0]=(v[m==0]*.25+np.float32([60,140,60])*.75).astype(np.uint8); v=cv2.resize(v,(300,260)); cv2.putText(v,f"{name} {k}",(6,20),0,.6,(255,255,255),2); T.append(v); print(name,k,"box in film places x %.0f..%.0f y %.0f..%.0f area %d"%((st[0]+win[0])/1.5-48,(st[0]+st[2]+win[0])/1.5-48,(st[1]+win[1])/1.5,(st[1]+st[3]+win[1])/1.5,st[4]))
    while len(T)%7: T.append(np.zeros_like(T[0]))
    cv2.imwrite(S+"look/socks.jpg",np.vstack([np.hstack(T[i:i+7]) for i in range(0,len(T),7)]),[1,90])
    Z=json.load(open(S+"wan/speed.json")); r=Z["ride"]; q=sorted(map(int,r)); ride=np.interp(np.arange(0,120),q,[r[str(i)] for i in q])/30; R=np.r_[0,np.cumsum(ride)]
    print("one arch = zoom factor %.3f"%np.exp(R[48])); a=np.r_[0,np.cumsum([Z["tA"][str(i)]/16 for i in range(1,57)])]; b=a[-1]+np.r_[0,np.cumsum([Z["tB"][str(i)]/16 for i in range(1,65)])]
    ph=lambda z:np.interp(z,R,np.arange(len(R)))+max(0,0); print("phase of A pictures:",{i:round(float(np.interp(a[i]%R[48],R,np.arange(len(R)))+48*(a[i]//R[48])),1) for i in range(0,57,4)}); print("phase of B pictures:",{i:round(float(np.interp(b[i]%R[48],R,np.arange(len(R)))+48*(b[i]//R[48])),1) for i in range(0,20,2)})
