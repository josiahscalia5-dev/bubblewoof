# lama.py : the free fill-in model LaMa on the lower part of a film picture (480x512, y 336..848), at its own size
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/um.py").read())
import onnxruntime as ort,os
o=ort.SessionOptions(); o.intra_op_num_threads=int(os.environ.get("T","4")); LM=ort.InferenceSession("/tmp/claude-0/s/518830892029/scratchpad/dl_lama/package/models/lama_inpaint.onnx",o,providers=["CPUExecutionProvider"])
def lama(P,M,y0=336):
    I=cv2.copyMakeBorder(P[y0:y0+512],0,0,16,16,cv2.BORDER_REFLECT_101); m=cv2.copyMakeBorder((M[y0:y0+512]>0).astype(np.uint8),0,0,16,16,cv2.BORDER_REFLECT_101).astype(np.float32); x=np.clip(I[...,::-1],0,255).transpose(2,0,1)[None].astype(np.float32)/255
    y=LM.run(None,{"image":x*(1-m[None,None]),"mask":m[None,None]})[0][0].transpose(1,2,0)[...,::-1]; y=y*255 if y.max()<=2 else y; Q=P.copy(); Q[y0:y0+512]=lerp(P[y0:y0+512],y[:,16:-16],cv2.GaussianBlur(m[:,16:-16],(0,0),1.5)[...,None]); return Q.astype(np.float32)
if __name__=="__main__":
    import time; rows=[]
    for n in [int(v) for v in sys.argv[2].split(",")]:
        P=src(n); u=U(n); t=time.time(); Q=lama(P,u); print(n,"%.1f s"%(time.time()-t)); V=P.copy(); V[u>0]=V[u>0]*.4+np.array([0,255,0])*.6; rows.append(np.hstack([P,V,Q])[336:])
    k=len(rows); g=2 if k>3 else 1; rows=[np.vstack(rows[i::g]) for i in range(g)]; cv2.imwrite(sys.argv[1],np.hstack(rows).clip(0,255).astype(np.uint8),[1,86])
