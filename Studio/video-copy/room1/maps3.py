import sys
from importlib.machinery import SourceFileLoader
rl=SourceFileLoader('rl','rl.py').load_module();cv2,np=rl.cv2,rl.np
C=(240.,320.)
def rule(v,x,y):                 # where a point of this picture was one picture earlier
    k0,k1,k2,k3,sx,sy,ro=v[...,:7].T if np.ndim(v)>1 else v[:7]
    qx,qy=x-C[0],y-C[1];r=np.hypot(qx,qy)+1e-3;s,c=qy/r,qx/r
    k=np.maximum((k0+k1*s+k2*c+k3*s*s)*1e-4,-4e-4);g=1/np.maximum(1+k*r,.4)
    return C[0]+(qx-ro*1e-2*qy)*g+sx,C[1]+(qy+ro*1e-2*qx)*g+sy
if __name__=='__main__':
    Z={**np.load('s0.npz'),**np.load('s1.npz')};T=np.arange(1,361)
    pri=np.array([3.2,0,0,0,0,0,0.]);w0=1/np.array([2.,1.,.8,1.2,8.,8.,1.])**2;h=np.array([.05,.05,.05,.05,.1,.1,.02])
    V=np.tile(pri,(361,1));I=np.zeros(361)
    def fit(t,start,anchor,reg,sig):
        x,y,u,v=Z[str(t)];n=len(x);p=start.copy()
        if n<60: return p,0.
        tx,ty=x+u,y+v
        for it in range(7):
            mx,my=rule(p,x,y);ex,ey=mx-tx,my-ty;w=1/(1+(ex*ex+ey*ey)/sig**2)**2
            J=[]
            for i in range(7):
                q=p.copy();q[i]+=h[i];a,b=rule(q,x,y);J.append(np.concatenate([(a-mx)/h[i],(b-my)/h[i]]))
            J=np.array(J);W2=np.concatenate([w,w])/sig**2/n;e=np.concatenate([ex,ey])
            d=np.linalg.solve((J*W2)@J.T+np.diag(w0*reg),-((J*W2)@e+(p-anchor)*w0*reg));p=p+d
            if np.abs(d/h).max()<.1: break
        mx,my=rule(p,x,y);return p,float((np.hypot(mx-tx,my-ty)<4).mean())
    for reg,sig,sm in((.02,8.,4.),(.06,5.,2.5),(.15,4.,2.),(.15,4.,1.6)):
        N=V.copy()
        for t in T: N[t],I[t]=fit(t,V[t],V[t],reg,sig)
        # smooth over time, trusting well measured pictures more
        for t in T:
            j=np.arange(max(1,t-10),min(361,t+11));w=np.exp(-.5*((j-t)/sm)**2)*(I[j]**2+1e-3);V[t]=(N[j]*w[:,None]).sum(0)/w.sum()
        print('pass',reg,'share of points within 4 px',round(float(I[1:].mean()),3))
    np.save('maps.npy',np.c_[V,I]);np.set_printoptions(suppress=True,precision=2,linewidth=150)
    print(np.c_[T,V[1:],I[1:]][3::15])
