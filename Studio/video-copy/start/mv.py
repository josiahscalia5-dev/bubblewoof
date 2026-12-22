import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from rl import *
g=lambda n:cv2.imread(f'mv-{n}.png').astype(np.float32)
o=g('0');T=['1.2','3.02','5','6.5','8.42','12'];r=[]
for t in T:
    d=np.abs(g(t)-o).max(2);h,w=d.shape;k=w/887
    box=lambda x0,y0,x1,y1:d[int(y0*k):int(y1*k),int(x0*k):int(x1*k)].max()
    print(t,'face',box(200,600,665,1240),'name',box(160,40,755,510),'Play',box(185,1445,700,1600),'Quick play',box(312,1634,578,1692),'speaker',box(752,26,866,138),'castle',box(0,420,180,640),'water',box(0,1340,887,1430),d[int(1340*k):int(1430*k)].mean().round(2),'paw',box(700,850,870,1020))
    r.append(cv2.applyColorMap((d*4).clip(0,255).astype(np.uint8),cv2.COLORMAP_INFERNO))
cv2.imwrite('diff.jpg',cv2.resize(np.hstack(r),None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA),[1,90])
c=lambda n,x0,y0,x1,y1:cv2.imread(f'mv-{n}.png')[int(y0*k):int(y1*k),int(x0*k):int(x1*k)]
k=720/887
a=np.hstack([c(n,600,520,887,1060) for n in ('0','3.02','5','8.42','12')]);b=np.hstack([c(n,130,1410,757,1720) for n in ('0','play','quick','focus1','focus2')]);e=np.hstack([c(n,700,0,887,170) for n in ('0','hear','mute','focus3')])
W=max(q.shape[1] for q in (a,b,e));f=lambda q:cv2.copyMakeBorder(cv2.resize(q,None,fx=min(1.,2300/q.shape[1]),fy=min(1.,2300/q.shape[1]),interpolation=cv2.INTER_AREA) if q.shape[1]>2300 else q,0,6,0,max(0,2300-min(2300,q.shape[1])),cv2.BORDER_CONSTANT)
q=[f(v) for v in (a,b,e)];W=max(v.shape[1] for v in q);q=[cv2.copyMakeBorder(v,0,0,0,W-v.shape[1],cv2.BORDER_CONSTANT) for v in q];cv2.imwrite('mv.jpg',np.vstack(q),[1,93])
