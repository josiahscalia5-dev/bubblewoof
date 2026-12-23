import sys; sys.argv=["x"]; exec(open("ride2.py").read())
import time
print(len(PIECES),"pieces"); cv2.imwrite("d3a.jpg",np.clip(np.hstack([src3(),W3(-.0021,VPg),W3(0,VP3),W3(.003,VP3)]),0,255).astype(np.uint8),[1,88])
a=[]
for t,q in((0,.0045),(1.5,.0044),(3,.0042),(5,.0038),(8,.0028),(12,.0015)):
    t0=time.time(); L=glass(t,q,VPg,.0043); dt=time.time()-t0; r=1/q; G,d=goldside(r,VPg); inside=np.clip(r-d+.5,0,1)*(1-smooth((1.96*(yy-VPg[1])*q-1)/.05)); P=lerp(G,W3(1/ZG3-q,VPg),inside[...,None]); 
    for i,l in enumerate(L): l=l*(inside[...,None] if i<2 else 1); P=over(P,l)
    a.append(P); print(t,round(dt,2),"s")
cv2.imwrite("d3b.jpg",np.clip(np.hstack(a[:3]),0,255).astype(np.uint8)[:640],[1,90]); cv2.imwrite("d3c.jpg",np.clip(np.hstack(a[3:]),0,255).astype(np.uint8)[:640],[1,90])
