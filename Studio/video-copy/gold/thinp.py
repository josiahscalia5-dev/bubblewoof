# thinp.py : follows the thin grey ring (pictures 206..223) all the way round -> thinp.npz (centre, radius, its exact line and how well it is seen, for 720 directions), thinp.jpg
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/'
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def circ(P):
    P=np.array(P,float);A=np.c_[2*P,np.ones(len(P))];s=np.linalg.lstsq(A,(P**2).sum(1),rcond=None)[0];return s[0],s[1],np.sqrt(s[2]+s[0]**2+s[1]**2)
G={int(q[0]):q[1:4] for q in np.load('thin.npy')};G[222]=np.array(circ([(18.6,141),(110,60),(233,37),(360,78),(466,188)]));G[223]=G[222]+np.array([0,2,34.])
TH=np.deg2rad(np.arange(0,360,.5));out={}
def him(f):
    a=cv2.imread(D+f'bw/r2/stage/sn/{f:03d}.jpg')[662:1080,1288:1693,1];y,x=np.mgrid[0:848,0:480].astype(np.float32)
    return cv2.remap(a,((x+.5-77)/283*405-.5).astype(np.float32),((y+.5-358)/315*418-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
for f in range(206,224):
    cx,cy,r=G[f];a=cv2.imread(D+f'bw/r2/n/{f:03d}.png').astype(np.float32)/255;q=cv2.GaussianBlur(a[...,2]-.45*a[...,0]+.25*a[...,1],(0,0),.7);w=max(7,.055*r);rr=np.arange(-w-9,w+9.01,.5)
    X=(cx+(r+rr[None])*np.cos(TH)[:,None]).astype(np.float32);Y=(cy+(r+rr[None])*np.sin(TH)[:,None]).astype(np.float32);P=cv2.remap(q,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);ok=((X>1)&(X<478)&(Y>1)&(Y<846)).astype(np.float32);ok*=(cv2.remap(him(f),X,Y,cv2.INTER_LINEAR)<10)
    g=int(round(max(3.,.022*r)*2));d=P-np.maximum(np.roll(P,g,1),np.roll(P,-g,1));d[:,:18]=-1;d[:,-18:]=-1;d=np.clip(d,-.03,.12)*ok;d=cv2.GaussianBlur(np.vstack([d]*3),(1,9),0)[720:1440]
    n=d.shape[1];S=np.zeros((1440+1,n));B=np.zeros((1441,n),int);pen=.010                         # the best line round, bending only slowly
    for i in range(1440):
        c=np.stack([np.r_[-9,S[i][:-1]]-pen,S[i],np.r_[S[i][1:],-9]-pen]);k=c.argmax(0);S[i+1]=c.max(0)+d[(i+360)%720];B[i+1]=k-1
    j=int(S[-1].argmax());path=np.zeros(1440,int)
    for i in range(1440,0,-1):path[i-1]=j;j=int(np.clip(j+B[i][j],0,n-1))
    path=np.array([path[(i+360)%1440] if (i+360)%1440>=0 else 0 for i in range(1440)]);p=path[360:1080];p=np.array([path[i] for i in range(0,720)])                          # direction 0..719
    off=rr[p];con=d[np.arange(720),p];off=np.convolve(np.r_[off[-24:],off,off[:24]],np.hanning(49)/np.hanning(49).sum(),'valid')
    con=np.convolve(np.r_[con[-20:],con,con[:20]],np.hanning(41)/np.hanning(41).sum(),'valid');lum=P[np.arange(720),p];lum=np.convolve(np.r_[lum[-10:],lum,lum[:10]],np.hanning(21)/np.hanning(21).sum(),'valid')
    deg=np.arange(0,360,.5);deg=np.where(deg>180,deg-360,deg);low=np.where(deg>90,180-deg,deg);con=con*(1-ss(34,58,low));A=np.stack([np.ones(720)]+[fn(k*TH) for k in (1,2,3,4) for fn in (np.cos,np.sin)],1);wt=np.clip(con,0,.05);reg=np.diag([0,0,0,.3,.3,1.2,1.2,4,4.])*max(wt.sum(),.2)*.10;e=np.ones(720)
    for rep in range(12):
        W=wt*e;c=np.linalg.solve((A*W[:,None]).T@A+reg,(A*W[:,None]).T@off);res=off-A@c;e=1/(1+(res/1.5)**2)
    smooth=A@c;out[f]=(cx,cy,r,off,con,lum,smooth);print('   left over',np.abs(res[wt>.01]).mean().round(2) if (wt>.01).any() else '-',end=' ');print(f,round(cx),round(cy),round(r),'seen',round(float((con>.012).mean()),2),'line',off.min().round(1),off.max().round(1))
F=sorted(out);C=np.array([out[f][4] for f in F]);C=np.array([C[max(0,i-1):i+2].mean(0) for i in range(len(F))])
np.savez('thinp.npz',f=np.array(F),c=np.array([out[f][:3] for f in F]),off=np.array([out[f][3] for f in F]),con=C,lum=np.array([out[f][5] for f in F]),line=np.array([out[f][6] for f in F]))
R=[]
for i,f in enumerate(F):
    if f<208:continue
    a=cv2.imread(D+f'bw/r2/n/{f:03d}.png');cx,cy,r,_,_,_,off=out[f]
    for k in range(0,720,2):
        if C[i][k]>.012:cv2.circle(a,(round(cx+(r+off[k])*np.cos(TH[k])),round(cy+(r+off[k])*np.sin(TH[k]))),1,(0,255,255),-1)
    cv2.putText(a,str(f),(6,30),0,1,(255,255,255),2);R.append(a[40:560])
while len(R)%8:R.append(R[0]*0)
cv2.imwrite('thinp.jpg',np.vstack([np.hstack(R[k:k+8]) for k in range(0,len(R),8)]),[1,86])
