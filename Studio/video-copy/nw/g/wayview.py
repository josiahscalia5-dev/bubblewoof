# wayview.py OUT.jpg k,k,... : the coins of g/info.json drawn into the pictures (L/), as the game will draw them
import sys,json,os; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); os.chdir("/tmp/claude-0/s/518830892029/scratchpad/nw")
import cv2,numpy as np
I=json.load(open("g/info.json")); CO=[cv2.imread(f"coin/{i:02d}.png",-1).astype(np.float32) for i in range(1,15)]; o=[]
def at(b,k):
    first,w=b[3]; q=k-first; n=len(w)//5
    if q<0 or q>n-1: return None
    a=np.array(w[int(q)*5:int(q)*5+5],float); return a[0]/4,a[1]/4,a[2]/1000,a[4]/10,min(1,q/12)
def draw(P,k):
    P=P.astype(np.float32)
    for front in(False,True):
        for i,b in reversed(list(enumerate(I["buttons"]))):
            r=at(b,k)
            if r is None or (k>=b[0]*30-.5 and not front) or (front and k<b[0]*30-.5): continue
            x,y,f,h,a=r
            if front: continue
            n=max(4,int(2*h)); S=cv2.resize(CO[int((k*.55+b[0]*30*.21)%14)],(n,n),interpolation=cv2.INTER_AREA); x0,y0=int(x+48-n/2),int(y+104-n/2); xa,xb,ya,yb=max(0,x0),min(576,x0+n),max(0,y0),min(1120,y0+n)
            if xa<xb and ya<yb: s=S[ya-y0:yb-y0,xa-x0:xb-x0]; m=s[...,3:]/255*a; P[ya:yb,xa:xb]=P[ya:yb,xa:xb]*(1-m)+s[...,:3]*m
    return P
for k in [int(v) for v in sys.argv[2].split(",")]:
    P=draw(cv2.imread(f"L/{k:03d}.png"),k); C=cv2.imread(f"L/{k:03d}.png").astype(np.float32); m=cv2.imread(f"L/{k:03d}a.png",0); m=0 if m is None else m[...,None].astype(np.float32)/255; P=P*(1-m)+C*m; P=P[180:900].clip(0,255).astype(np.uint8); cv2.putText(P,str(k),(8,40),0,1.2,(255,255,255),3); o.append(cv2.resize(P,None,fx=.56,fy=.56,interpolation=cv2.INTER_AREA))
c=int(sys.argv[3]) if len(sys.argv)>3 else 6; o+=[np.zeros_like(o[0])]*(-len(o)%c); cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)]),[1,87])
