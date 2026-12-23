# speed.py: how far the camera moves on from picture to picture (in 1/z1), from points on the drum wall
from geo import *
cv2.setNumThreads(1)
from concurrent.futures import ThreadPoolExecutor
G=lambda n:cv2.cvtColor(cv2.imread(f"n/{n:03d}.png"),cv2.COLOR_BGR2GRAY)
def step(a,st,vp,ymax):
    A,B=G(a),G(a+st); m=np.zeros(A.shape,np.uint8); m[0:ymax]=255; m[:70,:70]=0
    p=cv2.goodFeaturesToTrack(A,900,.01,5,mask=m); q,s,_=cv2.calcOpticalFlowPyrLK(A,B,p,None,winSize=(19,19),maxLevel=3); w,_,_=cv2.calcOpticalFlowPyrLK(B,A,q,None,winSize=(19,19),maxLevel=3)
    ok=(s.ravel()==1)&(np.abs(w-p).reshape(-1,2).max(1)<.6); p,q=p[ok].reshape(-1,2)-vp,q[ok].reshape(-1,2)-vp
    za,zb=z_wall(p[:,0],p[:,1]),z_wall(q[:,0],q[:,1]); k=(za>45); d=(1/za-1/zb)[k]/st; big=(za>120)[k]
    return a,[round(float(v)*1e6,1) for v in (np.percentile(d,25),np.median(d),np.percentile(d,75),np.median(d[big]))],int(k.sum())
with ThreadPoolExecutor(2) as ex:
    print("World 1"); R1=list(ex.map(lambda a:step(a,4,VP1,320),range(0,56,4)))
    for r in R1: print(*r)
    print("World 2"); R2=list(ex.map(lambda a:step(a,4,VP2,330),range(78,142,4)))
    for r in R2: print(*r)
json.dump({"w1":[[r[0],r[1][1]] for r in R1],"w2":[[r[0],r[1][1]] for r in R2]},open("speed.json","w"))
