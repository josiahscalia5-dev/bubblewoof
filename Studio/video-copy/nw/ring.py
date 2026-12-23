# ring.py: finds the ring of light bulbs in World 1, picture by picture (centre and radius), and the point the ride heads for
import sys,json; sys.path.insert(0,sys.argv[1]+"/bw/pylib")
import numpy as np,cv2
guess={0:(290,305,148),40:(278,290,175),52:(270,300,205),64:(267,290,250)}
ks=sorted(guess); out={}
for n in range(0,66):
    g=[np.interp(n,ks,[guess[k][j] for k in ks]) for j in range(3)]
    im=cv2.imread(f"n/{n:03d}.png").astype(np.float32); b,gr,r=im[...,0],im[...,1],im[...,2]
    m=((r>235)&(gr>205)&(r-b>18)).astype(np.uint8)
    c,l,st,ce=cv2.connectedComponentsWithStats(m,8); P=[]
    for i in range(1,c):
        a=st[i,4]; x,y=ce[i]; d=np.hypot(x-g[0],y-g[1])
        if 12<=a<=600 and abs(d-g[2])<26 and max(st[i,2],st[i,3])<36: P.append((x,y,a))
    P=np.array(P)
    best=None; rng=np.random.default_rng(1)
    if len(P)>=4:
        for _ in range(600):
            q=P[rng.choice(len(P),3,replace=False),:2]; A=np.c_[2*q,np.ones(3)]
            if abs(np.linalg.det(A))<1e-3: continue
            s=np.linalg.solve(A,(q**2).sum(1)); R=s[2]+s[0]**2+s[1]**2
            if R<=0: continue
            R=R**.5
            if abs(R-g[2])>30: continue
            e=np.abs(np.hypot(P[:,0]-s[0],P[:,1]-s[1])-R); k=(e<3).sum()
            if best is None or k>best[0]: best=(k,s[0],s[1],R,e<3)
        q=P[best[4],:2]; A=np.c_[2*q,np.ones(len(q))]; s=np.linalg.lstsq(A,(q**2).sum(1),rcond=None)[0]; R=(s[2]+s[0]**2+s[1]**2)**.5
        out[n]=(round(float(s[0]),1),round(float(s[1]),1),round(float(R),1),int(best[0]))
for n in out:
    if n%4==0 or n>38: print(n,out[n],"1/r=%.6f"%(1/out[n][2]))
json.dump(out,open("ring.json","w"))
N=[n for n in out if out[n][3]>=7 and n<=62]; r=np.array([out[n][2] for n in N]); x=np.array([out[n][0] for n in N]); y=np.array([out[n][1] for n in N])
for nm,v in(("x",x),("y",y)):
    a,b=np.polyfit(r,v,1); print(nm,"= %.1f %+.4f r   rest %.2f"%(b,a,np.abs(v-a*r-b).mean()))
