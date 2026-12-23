# cutfix.py [n,n,... OUT.jpg] : repairs the cut-outs of him (s/ -> s2/, 480x848, film pictures): the neighbours (up to 7 before and after) are laid onto each picture by his own marks (whole body, then each paw by itself);
#   what most of them show is filled in, what hardly any of them shows is taken out. With arguments: only a look at some pictures (before | after)
import sys,os; os.environ["OPENCV_LOG_LEVEL"]="ERROR"; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); os.chdir("/tmp/claude-0/s/518830892029/scratchpad/nw")
import cv2,numpy as np,functools; cv2.setNumThreads(1)
PARTS=[(0,42),(78,169),(184,360)]; Y=np.arange(848)[:,None]*np.ones((1,480)); smooth=lambda u:(lambda v:v*v*(3-2*v))(np.clip(u,0,1))
@functools.lru_cache(40)
def pic(n): return cv2.imread(f"c/{n:03d}.png")
@functools.lru_cache(40)
def gray(n): return cv2.GaussianBlur(cv2.cvtColor(pic(n),cv2.COLOR_BGR2GRAY),(0,0),1.)
@functools.lru_cache(40)
def cut(n):
    a=cv2.imread(f"s/{n:03d}.png",0).astype(np.float32)/255; P=pic(n).astype(np.float32); b,g,r=P[...,0],P[...,1],P[...,2]
    if 78<=n<=170:
        gold=((r>b+45)&(g>b+18)&(Y<468)).astype(np.uint8); gold=cv2.dilate(cv2.morphologyEx(gold,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)),np.ones((5,5),np.uint8)); a=np.where(gold>0,0,a)
        c,l,st,_=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8),4); k=1+int(np.argmax(st[1:,4])); a=a*cv2.dilate((l==k).astype(np.uint8),np.ones((3,3),np.uint8)); a=cv2.GaussianBlur(a,(0,0),.6)
    return a.astype(np.float32)
def body(m,n):
    """affine map from picture n to picture m, from marks on him"""
    a=(cv2.erode((cut(n)>.9).astype(np.uint8),np.ones((5,5),np.uint8)))*255; p=cv2.goodFeaturesToTrack(gray(n),260,.004,7,mask=a)
    if p is None or len(p)<12: return None
    q,s,_=cv2.calcOpticalFlowPyrLK(gray(n),gray(m),p,None,winSize=(25,25),maxLevel=3); b,s2,_=cv2.calcOpticalFlowPyrLK(gray(m),gray(n),q,None,winSize=(25,25),maxLevel=3); ok=(s.ravel()>0)&(s2.ravel()>0)&(np.abs(b-p).reshape(-1,2).max(1)<.8)
    if ok.sum()<12: return None
    A,i=cv2.estimateAffine2D(p[ok],q[ok],ransacReprojThreshold=1.6); return A if A is not None and i.sum()>10 else None
def paws(n):
    """boxes of his two paws in picture n: the pale spots low on the left and right"""
    a=cut(n); ys=np.flatnonzero((a>.5).any(1)); y1=ys[-1]; xs=np.flatnonzero((a[y1-150:y1]>.5).any(0)); m=(xs[0]+xs[-1])/2; return [(int(m-104),int(y1-78),88,86),(int(m+16),int(y1-92),92,92)]
def onto(m,n,A,box):
    """the paw in box (picture n) found again in picture m, starting from the body's map A"""
    x,y,w,h=box; x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,480),min(y+h,848); T=gray(n)[y0:y1,x0:x1]; W=np.float32([[A[0,0],A[0,1],A[0,0]*x0+A[0,1]*y0+A[0,2]],[A[1,0],A[1,1],A[1,0]*x0+A[1,1]*y0+A[1,2]]])
    try: c,W2=cv2.findTransformECC(T,gray(m),W.copy(),cv2.MOTION_AFFINE,(cv2.TERM_CRITERIA_EPS|cv2.TERM_CRITERIA_COUNT,30,1e-3),None,5)
    except cv2.error: return None,0
    if np.abs(W2-W)[:,2].max()>14 or np.abs(W2-W)[:,:2].max()>.2: return None,0
    return W2,c
def fix(n):
    lo=next(p for p in PARTS if p[0]<=n<=p[1]); near=[m for m in range(max(lo[0],n-7),min(lo[1],n+7)+1) if m!=n]; L=[]; me=cut(n); B=paws(n); Z=np.zeros((848,480),np.float32)      # Z: where his paws are (his arms move, so there his own cut-out counts)
    for m in near:
        A=body(m,n)
        if A is None: continue
        a=cv2.warpAffine(cut(m),A.astype(np.float32),(480,848),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
        for i,b in enumerate(B):
            W,c=onto(m,n,A,b)
            if W is None or c<.80: continue
            x,y,w,h=b; x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,480),min(y+h,848); q=cv2.warpAffine(cut(m),W.astype(np.float32),(x1-x0,y1-y0),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); yy,xx=np.mgrid[y0:y1,x0:x1]; k=smooth(np.minimum(np.minimum(xx-x,x+w-1-xx),np.minimum(yy-y,y+h-1-yy))/12.).astype(np.float32); a[y0:y1,x0:x1]=a[y0:y1,x0:x1]*(1-k)+q*k; Z[y0:y1,x0:x1]=np.maximum(Z[y0:y1,x0:x1],k)
        L.append(a)
    if len(L)<5: return me
    L=np.sort(np.stack(L),0); j=len(L); fill=L[int(round((j-1)*.45))]; most=cv2.dilate(L[int(round((j-1)*.92))],cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    o=np.minimum(np.maximum(me,fill),np.maximum(most,fill)); o=me*(1-Z)+o*Z; return np.maximum(o,cv2.erode(fill,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))))
def one(n):
    o=fix(n); cv2.imwrite(f"s2/{n:03d}.png",np.clip(o*255+.5,0,255).astype(np.uint8)); return n,float((o-cut(n)).clip(0).sum()),float((cut(n)-o).clip(0).sum())
if __name__=="__main__":
    if len(sys.argv)>2:
        R=[]
        for n in [int(v) for v in sys.argv[1].split(",")]:
            P=pic(n).astype(np.float32); a,b=cut(n),fix(n); f=lambda a:(P*a[...,None]+np.array([60,120,60])*(1-a[...,None])).astype(np.uint8)[500:670,100:390]; q=np.vstack([P.astype(np.uint8)[500:670,100:390],f(a),f(b)]); cv2.putText(q,str(n),(5,22),0,.7,(255,255,255),2); R.append(q)
        c=8; R+=[R[0]*0]*(-len(R)%c); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(R[i:i+c]) for i in range(0,len(R),c)]),[1,90])
    else:
        from multiprocessing import Pool
        os.makedirs("s2",exist_ok=True)
        with Pool(4) as p: r=p.map(one,[n for a,b in PARTS for n in range(a,b+1)],chunksize=6)
        r.sort(key=lambda q:-q[1]-q[2]); print("most changed:",[(n,round(a),round(b)) for n,a,b in r[:30]])
