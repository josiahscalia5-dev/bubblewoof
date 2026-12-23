# resharp.py OLD NEW UPOLD UPNEW THREADS FROM-TO|n ... : the layers were drawn again (OLD/ -> NEW/): only where a main picture changed it is sharpened again and laid softly into the sharpened one (UPOLD/ -> UPNEW/)
import sys,time,os; S='/tmp/claude-0/s/518830892029/scratchpad/'; sys.path.insert(0,S+'pl_ov'); sys.path.insert(1,S+'bw/pylib'); os.environ["OPENVINO_TELEMETRY_OPT_OUT"]="1"; os.chdir(S+"nw")
import cv2,numpy as np,openvino as ov
a0,a1,u0,u1,th=sys.argv[1:5]+[int(sys.argv[5])]; L=[]; cv2.setNumThreads(1); os.makedirs(u1,exist_ok=True)
for v in sys.argv[6:]:
    if "-" in v: a,b=v.split("-"); L+=list(range(int(a),int(b)))
    else: L.append(int(v))
c=ov.Core(); m=c.read_model(S+'bw/dl/m_general/model.onnx'); m.reshape([1,3,-1,-1]); n=c.compile_model(m,"CPU",{"INFERENCE_PRECISION_HINT":"bf16","INFERENCE_NUM_THREADS":th,"PERFORMANCE_HINT":"LATENCY"}); r=n.create_infer_request(); o=n.output(0); H,W=848,576; EL=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n)); t0=time.time(); area=0; done=0
def boxes(m):
    """boxes round everything that changed, on a grid of 32, joined where they touch"""
    g=cv2.resize(m,(W//16,H//16),interpolation=cv2.INTER_AREA)>0; g=cv2.dilate(g.astype(np.uint8),np.ones((3,3),np.uint8)); c,l,st,_=cv2.connectedComponentsWithStats(g,8); B=[[s[0]*16,s[1]*16,(s[0]+s[2])*16,(s[1]+s[3])*16] for s in st[1:]]; again=True
    while again:
        again=False
        for i in range(len(B)):
            for j in range(i+1,len(B)):
                p,q=B[i],B[j]
                if p[0]<q[2]+32 and q[0]<p[2]+32 and p[1]<q[3]+32 and q[1]<p[3]+32: B[i]=[min(p[0],q[0]),min(p[1],q[1]),max(p[2],q[2]),max(p[3],q[3])]; del B[j]; again=True; break
            if again: break
    return B
for k in L:
    f=f"{u1}/{k:03d}.png"
    if os.path.exists(f) and os.environ.get("AGAIN")!="1": continue
    A,B=[cv2.imread(f"{d}/{k:03d}.png")[104:952] for d in(a0,a1)]; U=cv2.imread(f"{u0}/{k:03d}.png").astype(np.float32); D=cv2.GaussianBlur(np.abs(A.astype(np.float32)-B).max(2),(0,0),1.2); M=cv2.dilate((D>1.6).astype(np.uint8),EL(9)); w=cv2.GaussianBlur(cv2.dilate(M,EL(11)).astype(np.float32),(0,0),3); w=cv2.resize(w,(864,1272),interpolation=cv2.INTER_LINEAR)[...,None]
    for x0,y0,x1,y1 in boxes(M*255):
        e=lambda v,s,hi:max(0,min(hi,v+s)); a,b,cc,d=e(x0,-32,W),e(y0,-32,H),e(x1,32,W),e(y1,32,H); p=B[b:d,a:cc]; y=r.infer([np.ascontiguousarray((p[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None])])[o][0].transpose(1,2,0); y=cv2.resize(np.clip(y,0,1),((cc-a)*3//2,(d-b)*3//2),interpolation=cv2.INTER_AREA)[...,::-1]*255; X,Y=a*3//2,b*3//2; h,ww=y.shape[:2]; q=w[Y:Y+h,X:X+ww].copy()
        yy,xx=np.mgrid[0:h,0:ww]; ed=np.full((h,ww),1e3,np.float32)
        if a>0: ed=np.minimum(ed,xx)
        if cc<W: ed=np.minimum(ed,ww-1-xx)
        if b>0: ed=np.minimum(ed,yy)
        if d<H: ed=np.minimum(ed,h-1-yy)
        q*=np.clip((ed-12)/12,0,1)[...,None]; U[Y:Y+h,X:X+ww]=U[Y:Y+h,X:X+ww]*(1-q)+y*q; area+=(cc-a)*(d-b)
    cv2.imwrite(f,np.clip(U+.5,0,255).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1]); done+=1
print(done,"pictures",round((time.time()-t0)/max(done,1),2),"s each, sharpened again",round(100*area/max(done,1)/(W*H)),"%",flush=True)
