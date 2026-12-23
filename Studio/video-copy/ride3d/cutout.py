# cutout.py : cuts the toy and the laundry out of the sharpened film pictures (up4/, four times the film's size) with the free model ISNet; the matte is refined at full size along the colours (guided filter)
#   python3 py/cutout.py NAME:FRAME:x,y,w,h[:keep=x,y] ...    (box in film pixels; keep = a point that must belong to the thing, only the part connected to it stays)
import sys,os; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib")
import numpy as np,cv2,onnxruntime as ort; cv2.setNumThreads(2)
V=S+"v3/"; o=ort.SessionOptions(); o.intra_op_num_threads=int(os.environ.get("T","2")); s=ort.InferenceSession(S+"bw/dl/m_isnet/model.onnx",o,providers=["CPUExecutionProvider"]); inp=s.get_inputs()[0].name
def net(c):
    a=cv2.cvtColor(cv2.resize(c,(1024,1024),interpolation=cv2.INTER_AREA if c.shape[0]>1024 else cv2.INTER_CUBIC),cv2.COLOR_BGR2RGB).astype(np.float32); y=s.run(None,{inp:((a-128)/256).transpose(2,0,1)[None]})[0].squeeze()
    return cv2.resize(np.clip(y,0,1).astype(np.float32),(c.shape[1],c.shape[0]),interpolation=cv2.INTER_CUBIC).clip(0,1)
def guided(I,p,r,eps):
    I=I.astype(np.float32)/255; k=(2*r+1,2*r+1); b=lambda x:cv2.blur(x,k); mI=b(I); mp=b(p); cov=b(I*p[...,None])-mI*mp[...,None]; v=np.empty(I.shape[:2]+(3,3),np.float32)
    for i in range(3):
        for j in range(3): v[...,i,j]=b(I[...,i]*I[...,j])-mI[...,i]*mI[...,j]+(eps if i==j else 0)
    a=np.linalg.solve(v,cov[...,None])[...,0]; q=b(a); return (q*I).sum(-1)+b(mp-(a*mI).sum(-1))
for spec in sys.argv[1:]:
    part=spec.split(":"); name,f,box=part[0],int(part[1]),[int(v) for v in part[2].split(",")]; keep=None
    for q in part[3:]:
        if q.startswith("keep="): keep=[int(v) for v in q[5:].split(",")]
    im=cv2.imread(V+f"up4/{f:03d}.png"); x,y,w,h=[4*v for v in box]; pad=0; c=im[max(0,y):y+h,max(0,x):x+w]
    m=net(c)
    if keep:
        n,lab=cv2.connectedComponents((m>.5).astype(np.uint8)); l=lab[keep[1]*4-max(0,y),keep[0]*4-max(0,x)]
        if l: g=cv2.dilate((lab==l).astype(np.uint8),np.ones((25,25),np.uint8)); m=m*g
    fine=guided(c,m,10,1e-4).clip(0,1); a=np.where((m>.97)&(cv2.erode((m>.9).astype(np.uint8),np.ones((9,9),np.uint8))>0),1,fine); a=((a-.06)/.88).clip(0,1)
    # the colour at the edge without the background: colours from inside grow outward
    solid=(a>.96).astype(np.float32); col=c.astype(np.float32); acc=col*solid[...,None]; wt=solid.copy(); fill=col.copy(); done=solid>0; cur=acc; cw=wt
    for r in (3,7,15,31,61):
        A=cv2.GaussianBlur(acc,(0,0),r/2.5); W=cv2.GaussianBlur(wt,(0,0),r/2.5); ok=(~done)&(W>.02); fill[ok]=(A/np.maximum(W,1e-6)[...,None])[ok]; done|=ok
    k=a[...,None]; clean=np.where(k>.96,col,np.where(k>.5,(col-(1-k)*cv2.GaussianBlur(col,(0,0),12))/np.maximum(k,.5)*.5+fill*.5,fill)).clip(0,255)
    cv2.imwrite(V+f"cut/{name}.png",np.dstack([clean,a*255]).round().astype(np.uint8)); print(name,c.shape,round(float(a.mean()),3),flush=True)
