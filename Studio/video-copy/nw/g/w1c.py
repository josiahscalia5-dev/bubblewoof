# test: World 1's river without him, LaMa at half size and sharpened afterwards; and real water of later pictures moved back up
import sys; sys.argv=["x"]
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/lama.py").read().split('if __name__')[0]); exec("\n".join(l for l in open("/tmp/claude-0/s/518830892029/scratchpad/nw/magic.py").read().split("# ---------- the giant soap bubble")[0].split("\n")[1:]))
import glob; M=glob.glob("/tmp/claude-0/s/518830892029/scratchpad/dl/m_general/**/*.onnx",recursive=True)[0]; so=ort.SessionOptions(); so.intra_op_num_threads=2; SR=ort.InferenceSession(M,so,providers=["CPUExecutionProvider"]); inn=SR.get_inputs()[0]; print(inn.name,inn.shape,[ (o.name,o.shape) for o in SR.get_outputs()])
def sr2(I):
    r=SR.run(None,{inn.name:np.clip(I[...,::-1],0,255).transpose(2,0,1)[None].astype(np.float32)/255})[0][0].transpose(1,2,0)[...,::-1]*255; return cv2.resize(r,(I.shape[1]*2,I.shape[0]*2),interpolation=cv2.INTER_AREA)
def lama_half(P,M):
    I=cv2.resize(P,(240,424),interpolation=cv2.INTER_AREA); m=(cv2.resize(M.astype(np.float32),(240,424),interpolation=cv2.INTER_AREA)>.02).astype(np.uint8); pad=lambda a:cv2.copyMakeBorder(a,44,44,136,136,cv2.BORDER_REFLECT_101); x=np.clip(pad(I)[...,::-1],0,255).transpose(2,0,1)[None].astype(np.float32)/255; mm=pad(m).astype(np.float32)
    y=LM.run(None,{"image":x*(1-mm[None,None]),"mask":mm[None,None]})[0][0].transpose(1,2,0)[...,::-1]; y=y*255 if y.max()<=2 else y; y=y[44:-44,136:-136]; y=lerp(I,y,m[...,None].astype(np.float32)); y=sr2(np.ascontiguousarray(y).astype(np.float32)); w=cv2.GaussianBlur(cv2.dilate(M,EL(3)).astype(np.float32),(0,0),1.5)[...,None]; return lerp(P,y,w).astype(np.float32)
if __name__=="__main__":
    rb=rainbow(); G=lambda P,s:cv2.GaussianBlur(P,(0,0),s); o=[]
    for n in(6,20,38):
        P=src(n); u=U(n); F=lama(P,u); h=lama_half(P,u); w=G(cv2.dilate(u,EL(5)).astype(np.float32),6)[...,None]; A=lerp(h,h-G(h,14)+rb,w*.999); o.append(np.hstack([P,F,h,A])[336:])
    cv2.imwrite("g/w1c.jpg",np.vstack(o).clip(0,255).astype(np.uint8),[1,86])
