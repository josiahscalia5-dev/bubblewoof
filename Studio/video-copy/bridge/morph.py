# morph.py : one picture of him bent softly into another one of him from behind (drawn him -> real him): marks on pompom, hat, button, arms, paws and body are found by colour and outline and moved together (thin plate spline)
import numpy as np,cv2
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,np.float32)-a)/(b-a),0,1))
def marks(P):
    """P premultiplied BGRA float; marks in pixels (x,y)"""
    A=P[...,3];C=P[...,:3]/np.maximum(A,1e-3)[...,None];b,g,r=C[...,0],C[...,1],C[...,2];S=cv2.morphologyEx((A>.5).astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))
    n,l,st,_=cv2.connectedComponentsWithStats(S);S=(l==1+np.argmax(st[1:,4]));ys=np.flatnonzero(S.any(1));y0,y1=ys[0],ys[-1];H=y1-y0
    lo=np.array([np.argmax(S[y]) for y in range(y0,y1+1)],np.float32);hi=np.array([S.shape[1]-1-np.argmax(S[y][::-1]) for y in range(y0,y1+1)],np.float32);wid=cv2.GaussianBlur((hi-lo)[None],(0,0),sigmaX=2.5,sigmaY=.1)[0];M=[]
    k=int(np.argmax(wid[int(.10*H):int(.24*H)]))+int(.10*H);neck=k+int(np.argmin(wid[k:int(.42*H)]));mid=(lo[k]+hi[k])/2                              # pompom's widest row, then the waist between pompom and hat
    M+=[((lo[3]+hi[3])/2,y0),(lo[k],y0+k),(hi[k],y0+k),(lo[neck],y0+neck),(hi[neck],y0+neck)]
    hat=S&(r-b<.10)&(np.minimum(b,np.minimum(g,r))<.62);hat=cv2.morphologyEx(hat.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5)))>0;c=int(round(mid));col=hat[:,c-26:c+27].mean(1)>.5;bot=int(np.flatnonzero(col&(np.arange(len(col))<y0+.75*H))[-1])
    q=slice(neck+int(.06*H),bot-y0-int(.10*H));kl=int(np.argmin(lo[q]))+q.start;kr=int(np.argmax(hi[q]))+q.start;M+=[(lo[kl],y0+kl),(hi[kr],y0+kr),(mid,bot)]
    for f in (.35,.7):j=int(neck+f*(min(kl,kr)-neck));M+=[(lo[j],y0+j),(hi[j],y0+j)]
    gold=S&(np.minimum(r,g)-b>.28);gold[:y0+neck]=0;gold[bot+6:]=0;yy,xx=np.nonzero(gold);M+=[(xx.mean(),yy.mean()),(xx.mean(),np.percentile(yy,2)),(xx.mean(),np.percentile(yy,98)),(np.percentile(xx,2),yy.mean()),(np.percentile(xx,98),yy.mean())]
    a0=max(kl,kr)+int(.07*H);wh=(S&(np.minimum(b,np.minimum(g,r))>.62)).astype(np.uint8);wh[:bot+int(.12*H)]=0;wh=cv2.morphologyEx(wh,cv2.MORPH_CLOSE,np.ones((9,9)));feet=[]
    for half in (np.s_[:,:c],np.s_[:,c:]):
        w=np.zeros_like(wh);w[half]=wh[half];n,l,st,ce=cv2.connectedComponentsWithStats(w);i=1+int(np.argmax(st[1:,4]));x,y,ww,hh,_=st[i];f=l==i;feet.append((x,y,ww,hh));Y,X=np.nonzero(f)
        M+=[(X[Y<=y+2].mean(),y),(x+ww/2,int(np.flatnonzero(S[:,int(x+ww/2)])[-1])),(x,Y[X<=x+2].mean()),(x+ww,Y[X>=x+ww-3].mean()),(ce[i][0],ce[i][1])]
    q=slice(bot-y0-int(.02*H),int(min(feet[0][1],feet[1][1])-y0-.005*H))
    for e,s in ((lo,1),(hi,-1)):
        j=(int(np.argmin(e[q])) if s==1 else int(np.argmax(e[q])))+q.start;x=e[j];v=np.flatnonzero(S[:,int(x+s*22)]);v=v[(v>y0+q.start-12)&(v<y0+q.stop+8)];M+=[(x,(v[0]+v[-1])/2),(x+s*22,v[0]),(x+s*22,v[-1])]
    M+=[(c,int(np.flatnonzero(S[:,c])[-1]))];return np.array(M,np.float64)
def tps(src,dst,shape,step=6):
    """map: for each pixel of the target (marks src) the place in the picture with marks dst"""
    n=len(src);sc=500.;s=src/sc;d=dst/sc;U=lambda r2:np.where(r2>0,r2*np.log(np.maximum(r2,1e-12)),0);K=U(((s[:,None]-s[None])**2).sum(-1))+np.eye(n)*2e-4;Q=np.hstack([np.ones((n,1)),s]);L=np.block([[K,Q],[Q.T,np.zeros((3,3))]]);w=np.linalg.solve(L,np.vstack([d-s,np.zeros((3,2))]))
    h,wd=shape;gy,gx=np.mgrid[0:h+step:step,0:wd+step:step].astype(np.float64);p=np.stack([gx,gy],-1).reshape(-1,2)/sc;v=U(((p[:,None]-s[None])**2).sum(-1))@w[:n]+w[n]+p@w[n+1:];v=(v*sc).reshape(gy.shape+(2,)).astype(np.float32)
    y,x=np.mgrid[0:h,0:wd].astype(np.float32);f=cv2.remap(v,x/step,y/step,cv2.INTER_LINEAR);return x+f[...,0],y+f[...,1]
def morph(F,R,e,mf=None,mr=None):
    """F at e=0, R at e=1 (premultiplied BGRA)"""
    y0,y1,x0,x1=430,1260,130,734;f,r=F[y0:y1,x0:x1],R[y0:y1,x0:x1];a=marks(f) if mf is None else mf;b=marks(r) if mr is None else mr;m=a*(1-e)+b*e;edge=np.array([[0,0],[302,0],[604,0],[0,415],[604,415],[0,830],[302,830],[604,830]],np.float64)
    g=lambda P,to:cv2.remap(P,*tps(np.vstack([m,edge]),np.vstack([to,edge]),P.shape[:2]),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT);o=F*(1-e)+R*e;o[y0:y1,x0:x1]=g(f,a)*(1-e)+g(r,b)*e;return o.clip(0,1)
