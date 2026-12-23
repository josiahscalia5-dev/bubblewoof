# body.py: his whole outline in purple pictures where the cut-out only found the hat: the outline of a good picture near by is moved along with his fur (turn, shift, size). -> s/NNN.png
import sys; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib")
import cv2,numpy as np,os
G={}; g=lambda n:G.setdefault(n,cv2.imread(f"c/{n:03d}.png",0)); m=lambda n:cv2.imread(f"m0s/{n:03d}.png",0)
os.makedirs("m0s",exist_ok=True)
for n in range(184,361):
    if not os.path.exists(f"m0s/{n:03d}.png"): cv2.imwrite(f"m0s/{n:03d}.png",cv2.imread(f"s/{n:03d}.png",0))
A={n:int((m(n)>127).sum()) for n in range(184,361)}
med=np.median([a for a in A.values() if a>30000]); good=[n for n in range(184,361) if abs(A[n]-med)<.055*med and n not in(191,192)]; print("median",med,"good:",len(good),"bad:",[n for n in A if n not in good])
kr=dict(winSize=(25,25),maxLevel=3,criteria=(3,40,.01))
def follow(a,b):
    """his movement from picture a to picture b (picture by picture)"""
    mk=cv2.erode((m(a)>200).astype(np.uint8)*255,np.ones((9,9),np.uint8)); p=cv2.goodFeaturesToTrack(g(a),260,.004,6,mask=mk); p0=p.copy(); st=1 if b>a else -1
    for n in range(a,b,st):
        q,s1,_=cv2.calcOpticalFlowPyrLK(g(n),g(n+st),p,None,**kr); r,s2,_=cv2.calcOpticalFlowPyrLK(g(n+st),g(n),q,None,**kr); ok=(s1.ravel()>0)&(s2.ravel()>0)&(np.abs(r-p).max(2).ravel()<.7); p,p0=q[ok],p0[ok]
    M,inl=cv2.estimateAffinePartial2D(p0,p,method=cv2.RANSAC,ransacReprojThreshold=2.); return M,int(inl.sum()),len(p)
bad=[n for n in list(range(186,206))+list(range(284,312))+list(range(316,329)) if n not in good]; rep=[]
for n in bad:
    o=[]
    for a in([max([v for v in good if v<n],default=None),min([v for v in good if v>n],default=None)]):
        if a is None or abs(a-n)>14: continue
        M,i,t=follow(a,n); o.append((abs(a-n),cv2.warpAffine(m(a),M,(480,848),flags=cv2.INTER_LINEAR).astype(np.float32),a,i,t,round(float(np.degrees(np.arctan2(M[1,0],M[0,0]))),1)))
    w=np.array([1/x[0]**2 for x in o]); w/=w.sum(); R=sum(x[1]*v for x,v in zip(o,w)); R=np.clip((R-90)/75,0,1)*255; hat=m(n).astype(np.float32); hat[540:]=0; R=np.maximum(R,hat*(hat>90)); cv2.imwrite(f"s/{n:03d}.png",cv2.GaussianBlur(R,(0,0),.7).round().astype(np.uint8)); rep.append((n,int((R>127).sum()/1000),[(x[2],x[3],x[4],x[5]) for x in o]))
for r in rep: print(*r)
r=[]
for n in(193,199,203,300,317,320,323,327):
    p=cv2.imread(f"c/{n:03d}.png").astype(np.float32); a=cv2.imread(f"s/{n:03d}.png",0)[...,None]/255.; r.append((p*a+np.array([60,160,60])*(1-a))[370:700,90:390])
cv2.imwrite("ms.jpg",cv2.resize(np.hstack(r).astype(np.uint8),None,fx=.8,fy=.8,interpolation=cv2.INTER_AREA),[1,88])
