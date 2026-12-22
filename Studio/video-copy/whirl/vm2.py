from move import *
o=[]
for n in [int(v) for v in sys.argv[2:]]:
    a=load(n);m=mask(n,17 if n<71 else 12);c=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0];cv2.drawContours(a,c,-1,(0,255,0),2);cv2.putText(a,str(n),(10,110),0,1.2,(255,255,255),3);o.append(cv2.resize(a[90:620],None,fx=.85,fy=.85,interpolation=cv2.INTER_AREA))
k=len(o)//2;cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[:k]),np.hstack(o[k:2*k])]))
