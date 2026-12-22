# farfit.py : middle, half width and half height of the big buttons while they are still far away (they also spin there) -> far.npy, sheet far.jpg
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/gold')
from gold import *
import gold
O=[];R=[];w0=sorted({f for t in FAR for f in range(t[0][0],t[-1][0]+1)})
for f in w0:
    a=cv2.imread(D+f'bw/r2/n/{f:03d}.png').astype(np.float32)/255;t=[np.array(t,float) for t in FAR if t[0][0]<=f<=t[-1][0]]
    t=t[0] if len(t)==1 else t[0]
    for t in [np.array(q,float) for q in FAR if q[0][0]<=f<=q[-1][0]]:
        cy=np.interp(f,t[:,0],t[:,1]);r=np.interp(f,t[:,0],t[:,2]);x0,x1,y0,y1=int(240-r*2.2),int(241+r*2.2),int(cy-r*2.2),int(cy+r*2.2);Z=8;c=cv2.resize(a[y0:y1,x0:x1],None,fx=Z,fy=Z,interpolation=cv2.INTER_CUBIC)
        b,g,q=c[...,0],c[...,1],c[...,2];m=((q-b>.13)&(q-g>.0)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((9,9),np.uint8));n,l,st,ce=cv2.connectedComponentsWithStats(m);best=None
        yy=(ce[:,1]/Z+y0-cy)/r;xx=(ce[:,0]/Z+x0-240.5)/r
        for i in range(1,n):
            if abs(yy[i])<1.2 and abs(xx[i])<.7 and st[i,4]>60 and (best is None or st[i,4]>st[best,4]):best=i
        if best is None:print(f,'nothing');continue
        k=(l==best).astype(np.uint8);k=cv2.morphologyEx(k,cv2.MORPH_CLOSE,np.ones((41,41),np.uint8));ys,xs=np.nonzero(k);col=k.sum(0);row=k.sum(1);X=np.nonzero(col>col.max()*.18)[0];Yy=np.nonzero(row>row.max()*.18)[0]
        rx=(X[-1]-X[0]+1)/2/Z;ry=(Yy[-1]-Yy[0]+1)/2/Z;cx=(X[-1]+X[0]+1)/2/Z+x0;cY=(Yy[-1]+Yy[0]+1)/2/Z+y0;i=[j for j,q2 in enumerate(FAR) if q2[0][0]==t[0,0]][0];O.append((i,f,cx,cY,rx,ry))
        v=cv2.resize(a[int(cY)-22:int(cY)+22,int(cx)-22:int(cx)+22],None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC);v=(v.clip(0,1)*255).astype(np.uint8);cv2.ellipse(v,(int((cx-int(cx)+22)*4),int((cY-int(cY)+22)*4)),(int(rx*4),int(ry*4)),0,0,360,(255,255,0),1);cv2.putText(v,f'{f}',(3,16),0,.5,(255,255,255),1);R.append(v)
np.save('far.npy',np.array(O));print(np.array(O).round(1).tolist())
while len(R)%16:R.append(R[0]*0)
cv2.imwrite('far.jpg',np.vstack([np.hstack(R[i:i+16]) for i in range(0,len(R),16)]),[1,90])
