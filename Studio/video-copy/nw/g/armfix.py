# armfix.py : purple world (film pictures 184..321): his arms come from his fur colour (s2/ -> s2/, keeps the picture before it in s2a/). Needs g/cutfix.py first
import sys,os,shutil; os.environ["OPENCV_LOG_LEVEL"]="ERROR"; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); os.chdir("/tmp/claude-0/s/518830892029/scratchpad/nw"); import cv2,numpy as np
cv2.setNumThreads(1); EL=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)); smooth=lambda u:(lambda v:v*v*(3-2*v))(np.clip(u,0,1)); yy,xx=np.mgrid[0:848,0:480].astype(np.float32); os.makedirs("s2a",exist_ok=True)
def one(n):
    src=f"s2a/{n:03d}.png"
    if not os.path.exists(src): shutil.copy(f"s2/{n:03d}.png",src)
    a=cv2.imread(src,0).astype(np.float32)/255; P=cv2.GaussianBlur(cv2.imread(f"c/{n:03d}.png").astype(np.float32),(0,0),.5); b,g,r=P[...,0],P[...,1],P[...,2]
    y1=np.flatnonzero((a>.5).any(1))[-1]; xs=np.flatnonzero((a[y1-150:y1]>.5).any(0)); mx=(xs[0]+xs[-1])/2
    zone=smooth((np.abs(xx-mx)-52)/8)*smooth((yy-(y1-182))/8)*(1-smooth((yy-(y1-(44 if n<316 else 63)))/(10 if n<316 else 8))); near=np.abs(xx-mx)<128
    s=np.clip(np.minimum((r-g-78)/34,(146-g)/36),0,1)*np.clip((r-128)/24,0,1); F=((s>.5)&near&(yy>y1-182)&(yy<y1-5)).astype(np.uint8); F=cv2.morphologyEx(F,cv2.MORPH_OPEN,EL(7 if n<316 else 15));
    if n>=316: F[(yy>y1-53)&(np.abs(xx-mx)>70)]=0
    c,l,st,_=cv2.connectedComponentsWithStats(F,4); k=l[int(y1-75),int(mx)]
    if k==0: k=1+int(np.argmax(st[1:,4]))
    F=(l==k).astype(np.uint8); soft=np.clip(cv2.GaussianBlur(cv2.dilate(F,EL(3)).astype(np.float32),(0,0),1.)*1.25-.12,0,1)*np.where(cv2.dilate(F,EL(5))>0,np.maximum(s,.0),0); soft=np.maximum(soft,cv2.erode(F,EL(3)))
    soft=np.maximum(soft,cv2.morphologyEx(F,cv2.MORPH_CLOSE,EL(11))*a)
    hat=((b-g>45)&(r<168)&(g<90))|(P.sum(2)<235); keep=cv2.GaussianBlur(cv2.dilate(hat.astype(np.uint8),EL(5)).astype(np.float32),(0,0),1.)          # hat and the dark line under it: as they were
    fur=(r-g>70)&(g<150); pale=((a>.5)&~fur&~hat&(yy>y1-112)&(r>150)).astype(np.uint8); pale=cv2.morphologyEx(pale,cv2.MORPH_OPEN,EL(5)); c,l,st,_=cv2.connectedComponentsWithStats(pale,8); paw=np.zeros_like(pale)
    for i in range(1,c):
        if st[i,4]>380 and st[i,1]+st[i,3]>y1-45: q=(l==i).astype(np.uint8); H,_=cv2.findContours(q,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.drawContours(paw,[cv2.convexHull(np.vstack(H))],-1,1,-1)      # his paws (pale, big, low): as they were
    gold=((a>.5)&(r>b+45)&(g>b+18)&(b<112)&(yy<y1-108)).astype(np.uint8); gold=cv2.morphologyEx(gold,cv2.MORPH_OPEN,EL(5)); keep=np.maximum(keep,cv2.GaussianBlur(np.maximum(cv2.dilate(paw,EL(7)),cv2.dilate(gold,EL(15))).astype(np.float32),(0,0),1.2))
    o=a*keep+soft*(1-keep); o=np.maximum(o,np.minimum(a,soft)); o=a*(1-zone)+o*zone; o=np.maximum(o,soft*zone); cv2.imwrite(f"s2/{n:03d}.png",np.clip(o*255+.5,0,255).astype(np.uint8)); return n
if __name__=="__main__":
    from multiprocessing import Pool
    L=[int(v) for v in sys.argv[1].split(",")] if len(sys.argv)>1 else list(range(184,331))
    with Pool(4) as p: p.map(one,L)
