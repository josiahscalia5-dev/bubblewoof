# grade.py A.jpg B.jpg ... : how bright and how strong the colours are, wall (upper part) and water (lower part) apart, so that the 3D ride can be compared with the film
import sys,numpy as np,cv2
for f in sys.argv[1:]:
    a=cv2.imread(f);h,w=a.shape[:2];a=cv2.resize(a,(270,int(270*h/w)),interpolation=cv2.INTER_AREA);h=a.shape[0]
    b=a.astype(np.float32)/255;mx=b.max(2);mn=b.min(2);sat=(mx-mn)/np.maximum(mx,1e-3);chroma=mx-mn
    y=(b*[.114,.587,.299]).sum(2)
    out=[]
    for n,(p,q) in {'wall':(.0,.36),'water':(.52,1.)}.items():
        s=slice(int(p*h),int(q*h));Y=y[s].ravel()
        out.append(f"{n}: light {np.percentile(Y,5):.2f} {np.percentile(Y,25):.2f} {np.percentile(Y,50):.2f} {np.percentile(Y,75):.2f} {np.percentile(Y,95):.2f}  max {np.median(mx[s]):.2f}  chroma {chroma[s].mean():.2f}  sat {sat[s].mean():.2f}  white {np.mean((mn[s]>.8))*100:.1f}%")
    print(f.split('/')[-1].ljust(16),' | '.join(out))
