# purple.py: World 3, pictures 186..214: where the drum's axis is, how fast it turns and how fast he moves on
from geo import *
cv2.setNumThreads(1)
G=lambda n:cv2.cvtColor(cv2.imread(f"c/{n:03d}.png"),cv2.COLOR_BGR2GRAY)
mask=np.zeros((H,W),np.uint8); cv2.fillPoly(mask,[np.array([(0,0),(480,0),(480,330),(400,370),(300,375),(230,345),(150,345),(60,390),(0,420)])],255); mask[:60,:70]=0
def tr(a):
    A,B=G(a),G(a+1); p=cv2.goodFeaturesToTrack(A,900,.006,5,mask=mask); q,s,_=cv2.calcOpticalFlowPyrLK(A,B,p,None,winSize=(21,21),maxLevel=3); w,_,_=cv2.calcOpticalFlowPyrLK(B,A,q,None,winSize=(21,21),maxLevel=3)
    ok=(s.ravel()==1)&(np.abs(w-p).reshape(-1,2).max(1)<.6); return p[ok].reshape(-1,2),q[ok].reshape(-1,2)
from concurrent.futures import ThreadPoolExecutor
N=list(range(186,206))
with ThreadPoolExecutor(2) as ex: T=list(ex.map(tr,N))
def fwd(p,vp,a,w,D):
    d=p-vp; b=d@a; c=1-a@a; r=(-b+np.sqrt(b*b+c*(d**2).sum(1)))/c; e=(d-a*r[:,None])/np.maximum(r[:,None],1e-3); r2=1/np.maximum(1/np.maximum(r,1)-D,1e-4); cs,sn=np.cos(w),np.sin(w); return vp+a*r2[:,None]+r2[:,None]*np.c_[e[:,0]*cs-e[:,1]*sn,e[:,0]*sn+e[:,1]*cs]
def res(x,full=False):
    vp,a=x[:2],x[2:4]/1000; o=[]
    for k,(p,q) in enumerate(T): e=fwd(p,vp,a,x[4+2*k]/1000,x[5+2*k]*1e-6)-q; n=np.sqrt((e**2).sum(1)); o.append(e*(1/np.sqrt(1+(n/1.5)**2))[:,None] if not full else n)
    return o if full else np.concatenate(o).ravel()
x=np.array([190,315,200,-150]+[-40,40]*len(N),float)
lam=1e-2; f=res(x); c=(f**2).sum()
for it in range(40):
    J=np.zeros((len(f),len(x)))
    for i in range(len(x)): h=.05 if i<2 else .2; y=x.copy(); y[i]+=h; J[:,i]=(res(y)-f)/h
    A=J.T@J; g=J.T@f
    while True:
        s=np.linalg.solve(A+lam*np.diag(np.diag(A)+1e-6),-g); y=x+s; f2=res(y); c2=(f2**2).sum()
        if c2<c: break
        lam*=4
        if lam>1e8: break
    if lam>1e8 or c-c2<1e-4*c: x,f,c=y,f2,c2; break
    x,f,c=y,f2,c2; lam=max(lam/5,1e-6)
print("heading point",x[:2].round(1),"axis",(x[2:4]/1000).round(3)); n=res(x,True)
for k,a in enumerate(N): print(a,"turn %.2f deg"%np.degrees(x[4+2*k]/1000),"speed %.0f"%x[5+2*k],"points",len(T[k][0]),"rest %.2f"%np.median(n[k]))
json.dump({"vp":x[:2].tolist(),"a":(x[2:4]/1000).tolist(),"n":N,"turn":x[4::2].tolist(),"speed":x[5::2].tolist()},open("purple.json","w"))
