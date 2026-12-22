# sidefix.py : no hard edge between the owner's video (x 0..480) and the strips beside it (x -48..0 and 480..528, seen only when he steers): right at the edge the strip takes over exactly the colours of the video,
# farther away only the wide, soft part of the difference, and at its outer end it stays as it was. The video itself is not touched, but for its outermost 2 pixels: there the owner's video often has a thin dark dashed line, which would stand
# in the picture as soon as he steers; it is closed from both sides.
import cv2,numpy as np
def soften(M,a=72,b=792,skip=3,Tp=None,L=None):
    """M: the video with its strips, 1.5 pixels for a film pixel, x from -48 (float, 0..1 or 0..255). Tp, L (1 pixel for a film pixel, y -104..8 and 840..1016): the same change goes on a little into the strips above and below"""
    top=255. if M.max()>2 else 1.;M=M.copy();h=M.shape[0];Tp=None if Tp is None else Tp.copy();L=None if L is None else L.copy();old=M.copy()
    for side in (0,1):
        F=M[:,a:a+72] if side==0 else M[:,b-72:b][:,::-1];S=M[:,:a][:,::-1] if side==0 else M[:,b:];n=S.shape[1]      # both seen from the edge outwards / inwards
        f=F[:,skip:skip+5].mean(1);s=S[:,2:7].mean(1);d=np.clip(f-s,-.5*top,.5*top);B=lambda q:cv2.GaussianBlur(d[None],(0,0),q)[0];Z=[(0,1.3),(4,3.),(10,8.),(24,20.),(60,44.)];bl=[B(q) for _,q in Z];C=np.zeros((h,n,3),np.float32)
        for x in range(n):
            j=max(k for k,(v,_) in enumerate(Z) if v<=x)
            if j+1<len(Z):w=(x-Z[j][0])/(Z[j+1][0]-Z[j][0]);c=bl[j]*(1-w)+bl[j+1]*w
            else:c=bl[-1]
            C[:,x]=c*(np.exp(-x/34.)*.8+.2*(1-x/n))
        T=(S+C).clip(0,top);p=F[:,skip:skip+2].mean(1);q=T[:,3:5].mean(1);E=F[:,:skip].copy()
        for i in range(skip+3):                                     # from 3 columns inside to 3 columns outside: one even step
            w=(i+1)/(skip+4.);c=p*(1-w)+q*w
            if i<skip:E[:,skip-1-i]=c
            else:T[:,i-skip]=c
        if side==0:M[:,:a]=T[:,::-1];M[:,a:a+skip]=E
        else:M[:,b:]=T;M[:,b-skip:b]=E[:,::-1]
    if Tp is None and L is None:return M
    D=M-old;G=lambda q:cv2.GaussianBlur(cv2.resize(q,(576,q.shape[0]),interpolation=cv2.INTER_AREA),(0,0),sigmaX=.6,sigmaY=.01);sm=lambda t:t*t*(3-2*t)
    if Tp is not None:                                              # rows 0..103: above the video, 104..111: the same 8 rows as at the top of the video
        e=G(D[:18]).mean(0);y=np.arange(Tp.shape[0],dtype=np.float32)-103.5;w=np.where(y<0,sm(np.clip(1+y/70,0,1)),1.)[:,None,None];Tp=(Tp+e[None]*w).clip(0,top)
        o=G(M[:12]);Tp[104:112]=o[:8] if o.shape[0]==8 else cv2.resize(M[:12],(576,8),interpolation=cv2.INTER_AREA)
    if L is not None:
        e=G(D[-18:]).mean(0);y=np.arange(L.shape[0],dtype=np.float32)-7.5;w=np.where(y>0,sm(np.clip(1-y/70,0,1)),1.)[:,None,None];L=(L+e[None]*w).clip(0,top)
    return M,Tp,L
