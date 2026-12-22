# btnchk.py out.jpg K,f0,f1,step ... : video | video with the clean button laid over it at the fitted place (half see-through at its border)
import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from btnfit import *
F={(chr(65+int(r[0])),int(r[1])):r[2:5] for r in np.load('btnfit.npy')};S=sprite();R=[]
for q in sys.argv[2:]:
    k,a,b,s=q.split(',');row=[]
    for f in range(int(a),int(b),int(s)):
        x,y,r=F.get((k,f),(240,400,30));O=patch(f);x0=int(np.clip(x-PX0-65,0,576-130));y0=int(np.clip(y-PY0-60,0,716-120));sl=np.s_[y0:y0+120,x0:x0+130];c,m=lay(S[0],S[1],x,y,r,xx[sl],yy[sl]);ry,_=lay(S[2],S[1],x,y,r,xx[sl],yy[sl]);A=(him(f)[sl]>.05)*1.;m=m*(1-.65*A)
        c=np.vstack([O[sl],O[sl]*(1-m[...,None])+c*m[...,None]+ry*(1-A[...,None])]);c=cv2.resize((c*255).clip(0,255).astype(np.uint8),None,fx=1.4,fy=1.4,interpolation=cv2.INTER_CUBIC);cv2.putText(c,f'{k}{f}',(3,14),0,.5,(255,255,255),1);row.append(c)
    while len(row)<14:row.append(row[0]*0)
    R.append(np.hstack(row[:14]))
cv2.imwrite(sys.argv[1],np.vstack(R),[1,88])
