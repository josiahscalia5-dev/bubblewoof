# test: how well do far-apart pictures of the laundry room lie on each other (top area / bottom area)?
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/open')
from cam import *
def sift(a,b,ra,rb,th=2.0,kind='H'):
    s=cv2.SIFT_create(6000,contrastThreshold=.01);ga,gb=[cv2.cvtColor(v,cv2.COLOR_BGR2GRAY) for v in (a,b)]
    ma=np.zeros(ga.shape,np.uint8);mb=ma.copy()
    for x0,y0,x1,y1 in ra:ma[y0:y1,x0:x1]=255
    for x0,y0,x1,y1 in rb:mb[y0:y1,x0:x1]=255
    for m in (ma,mb):m[:66,:66]=0;m[800:,310:]=0
    ka,da=s.detectAndCompute(ga,ma);kb,db=s.detectAndCompute(gb,mb);m=cv2.BFMatcher().knnMatch(da,db,k=2);g=[x for x,y in m if x.distance<.75*y.distance]
    p=np.float32([ka[x.queryIdx].pt for x in g]);q=np.float32([kb[x.trainIdx].pt for x in g])
    if kind=='H':H,i=cv2.findHomography(p,q,cv2.USAC_MAGSAC,th,maxIters=20000,confidence=.9999)
    else:
        H,i=cv2.estimateAffine2D(p,q,ransacReprojThreshold=th,maxIters=20000,confidence=.9999);H=np.vstack([H,[0,0,1]])
    return H,int(i.sum()),len(g)
if __name__=='__main__':
    rows=[]
    for a,b,ra,rb in ((46,124,[(0,0,480,250)],[(0,0,480,330)]),(1,46,[(0,0,480,250)],[(0,0,480,250)]),(1,46,[(0,500,480,848)],[(0,500,480,848)]),(46,74,[(0,500,480,848)],[(0,500,480,848)]),(46,96,[(0,500,480,848)],[(0,500,480,848)]),(74,100,[(150,500,480,848)],[(100,500,480,848)])):
        A,B=P(a),P(b);H,i,n=sift(A,B,ra,rb);c=cv2.perspectiveTransform(np.float32([[[0,0],[480,0],[480,848],[0,848]]]),H)[0];print(a,'->',b,i,'/',n,np.round(c).astype(int).tolist(),flush=True)
        w=cv2.warpPerspective(A,H,(480,848));m=cv2.warpPerspective(np.full(A.shape[:2],255,np.uint8),H,(480,848))>250
        o=B.copy();k=(np.indices(o.shape[:2]).sum(0)//40%2==0)&m;o[k]=w[k];rows.append(np.hstack([w,B,o]))
    cv2.imwrite('r1.jpg',np.hstack([r[:420] if i in (0,1) else r[428:] for i,r in enumerate(rows[:2])]));cv2.imwrite('r2.jpg',np.hstack([r[448:] for r in rows[2:4]]));cv2.imwrite('r3.jpg',np.hstack([r[448:] for r in rows[4:]]))
