# for every picture: how fast things leave the video's border, separately for every direction (rings are faster than laundry)
import sys
from importlib.machinery import SourceFileLoader
rl=SourceFileLoader('rl','rl.py').load_module();cv2,np=rl.cv2,rl.np
M=np.load('maps.npy');C=(240.,320.);NB=96
Y,X=np.mgrid[0:424,0:240].astype(np.float32);PX,PY=X*2+1,Y*2+1
qx,qy=PX-C[0],PY-C[1];r=np.hypot(qx,qy)+1e-3;th=np.arctan2(qx,-qy)            # 0 = up, + = right
band=(np.minimum(np.minimum(PX,480-PX),np.minimum(PY,848-PY))<64)
band&=~((PX<62)&(PY<60));water=(PY>330)&(np.abs(PX-240)<.62*(PY-320));band&=~water
bi=((th+np.pi)/(2*np.pi)*NB).astype(int)%NB
KS=np.arange(1.0,8.01,.5)
def pic(f): return cv2.resize(cv2.imread(f'n/{f:03d}.png'),(240,424),interpolation=cv2.INTER_AREA).astype(np.float32)
def src(t,k):
    sx,sy,ro=M[t,4],M[t,5],M[t,6]*1e-2;g=1/(1+k*1e-4*r)
    return (C[0]+(qx-ro*qy)*g+sx).astype(np.float32),(C[1]+(qy+ro*qx)*g+sy).astype(np.float32)
out=np.zeros((361,NB),np.float32);pa=pic(0)
for t in range(1,361):
    b=pic(t);E=[]
    lb=b-cv2.GaussianBlur(b,(0,0),9)
    for k in KS:
        sx,sy=src(t,k);w=cv2.remap(pa,sx/2-.5,sy/2-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=(-999,)*3)
        bad=w[...,0]<0;d=np.abs((w-cv2.GaussianBlur(w,(0,0),9))-lb).mean(-1);d=np.minimum(d,30);d[bad]=12
        m=band;E.append(np.bincount(bi[m],d[m],NB)/np.maximum(np.bincount(bi[m],minlength=NB),1))
    E=np.array(E)                                   # speeds x directions
    k=np.r_[E[:,-6:].T,E.T,E[:,:6].T];g=np.exp(-.5*(np.arange(-6,7)/2.2)**2);g/=g.sum()
    E=np.array([np.convolve(k[:,i],g,'same')[6:-6] for i in range(len(KS))])
    E=E+.10*np.abs(KS-np.clip(M[t,0],1.8,6))[:,None]
    # best path round the border: neighbouring directions should move alike
    D=E[:,0].copy();B=np.zeros((NB,len(KS)),int);pen=.55*np.abs(KS[:,None]-KS[None])
    for i in range(1,NB):
        c=D[None]+pen;B[i]=c.argmin(1);D=c.min(1)+E[:,i]
    j=D.argmin();p=[j]
    for i in range(NB-1,0,-1): j=B[i,j];p.append(j)
    out[t]=KS[np.array(p[::-1])];pa=b
np.save('edgek_raw.npy',out)
# steady over time
o=out.copy()
for t in range(1,361):
    j=np.arange(max(1,t-2),min(361,t+3));w=np.exp(-.5*((j-t)/.8)**2);o[t]=(out[j]*w[:,None]).sum(0)/w.sum()
o[0]=o[1];np.save('edgek.npy',o)
np.set_printoptions(precision=1,suppress=True,linewidth=170)
print('rows: pictures 20,34,48,60,66,90,96,120,180,205,235,250,276,300,328,340  columns: directions, top is in the middle')
print(o[[20,34,48,60,66,90,96,120,180,205,235,250,276,300,328,340]][:,18:80:4])
