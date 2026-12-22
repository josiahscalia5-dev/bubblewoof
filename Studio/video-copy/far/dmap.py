from base import *
C=np.load('color.npy');c=lambda m:m@C[:,:3].T+C[:,3]
r=[]
for i in [int(v) for v in sys.argv[2:]]:
    a=ext(i);b=c(ref(i));d=np.abs(cv2.GaussianBlur(a,(0,0),1.2)-cv2.GaussianBlur(b,(0,0),1.2)).max(2)
    h=cv2.applyColorMap(np.clip(d*5,0,255).astype(np.uint8),cv2.COLORMAP_INFERNO).astype(np.float32);h=np.clip(h*.75+a*.25,0,255).astype(np.uint8)
    cv2.putText(h,str(i),(6,24),0,.8,(255,255,255),2);r.append(h[:,60:640])
n=4
while len(r)%n:r.append(r[0]*0)
o=np.vstack([np.hstack(r[k:k+n]) for k in range(0,len(r),n)]);o=cv2.resize(o,None,fx=2000/o.shape[1],fy=2000/o.shape[1],interpolation=cv2.INTER_AREA);show(sys.argv[1],o);print(o.shape)
