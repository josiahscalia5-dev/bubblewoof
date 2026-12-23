# arches.py : World 1, every picture: where the walls are (mask) and circles through the golden arches (inner edge), so that the drum can follow the tunnel's bend. -> mach/m1/NNN.png, mach/arch.npy (picture, x, y, radius, error)
import sys,numpy as np,cv2
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1);S='/tmp/claude-0/s/248242175845/scratchpad/';ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1));bl=lambda a,s:cv2.GaussianBlur(a.astype(np.float32),(0,0),s)
def circ(p):
    w=np.ones(len(p));
    for _ in range(25):
        A=np.c_[2*p,np.ones(len(p))]*w[:,None];b=(p**2).sum(1)*w;s=np.linalg.lstsq(A,b,rcond=None)[0];r=np.sqrt(max(s[2]+s[0]**2+s[1]**2,1e-6));e=np.hypot(p[:,0]-s[0],p[:,1]-s[1])-r;w=1/(1+(e/1.2)**2)
    return s[0],s[1],r,float(np.median(np.abs(e)))
def one(n):
    a=cv2.imread(S+f'w3/m/r1/{n:03d}.png').astype(np.float32);b,g,r=[bl(a[...,i],.9) for i in range(3)];m=ss(4,20,b-g)*ss(128,104,g)*ss(470,400,r+b);m[8:56,10:64]=cv2.morphologyEx(m[:70,:80],cv2.MORPH_CLOSE,np.ones((13,13),np.uint8))[8:56,10:64]     # the thin letters in the corner go, an arch that passes there stays
    k=(m>.5).astype(np.uint8);k[440:]=0;c,l,st,_=cv2.connectedComponentsWithStats(k,connectivity=4);ok=np.zeros_like(k);out=[]
    big=1+np.argmax(st[1:,4])
    for i in range(1,c):
        x,y,w,h,A=st[i]
        if A<60 or y>330: continue
        ok[l==i]=1
        if i==big or A<350 or w<36: continue
        q=cv2.findContours((l==i).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0];q=max(q,key=len)[:,0,:].astype(np.float64)
        # outer edge: for every column the topmost point, and only the upper part of the arch
        top={}
        for X,Y in q:
            if X not in top or Y<top[X]:top[X]=Y
        p=np.array(sorted(top.items()));p=p[(p[:,0]>2)&(p[:,0]<477)&(p[:,1]>2)]
        if len(p)<24: continue
        s=circ(p);out.append((n,*s,len(p)))
    m=m*bl(cv2.dilate(ok,np.ones((5,5),np.uint8)),.8);cv2.imwrite(S+f'paint/mach/m1/{n:03d}.png',(m*255).astype(np.uint8));return out
if __name__=='__main__':
    import os;os.makedirs(S+'paint/mach/m1',exist_ok=True)
    with ThreadPoolExecutor(3) as ex:R=[r for o in ex.map(one,range(331)) for r in o]
    R=np.array(R);np.save(S+'paint/mach/arch.npy',R);g=R[(R[:,4]<1.0)&(R[:,3]>18)&(R[:,3]<420)];print(len(R),'circles, good',len(g))
    for t in range(0,331,15):print(t,[tuple(np.round(v[1:5],1)) for v in g[g[:,0]==t]])
