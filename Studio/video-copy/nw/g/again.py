# again.py half|coins FROM TO : fills again. half: at half size and sharpened (crisper: World 1 and the calm pink river); coins: blue pictures where a coin of the film hangs over his head
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/lama.py").read().split('if __name__')[0])
cv2.setNumThreads(1); os.makedirs("lm",exist_ok=True); os.makedirs("um",exist_ok=True); so=ort.SessionOptions(); so.intra_op_num_threads=int(os.environ.get("T","2")); SR=ort.InferenceSession("/tmp/claude-0/s/518830892029/scratchpad/dl/m_general/model.onnx",so,providers=["CPUExecutionProvider"]); sn=SR.get_inputs()[0].name
def nice(u):                                                         # no holes, no crumbs
    u=cv2.morphologyEx(u,cv2.MORPH_CLOSE,EL(15)); n,l,s,_=cv2.connectedComponentsWithStats(u); k=np.array([1 if s[i,4]>=60 else 0 for i in range(n)],np.uint8); k[0]=0; return k[l]
def sr2(I):
    r=SR.run(None,{sn:np.clip(I[...,::-1],0,255).transpose(2,0,1)[None].astype(np.float32)/255})[0][0].transpose(1,2,0)[...,::-1]*255; return cv2.resize(r,(I.shape[1]*2,I.shape[0]*2),interpolation=cv2.INTER_AREA)
def lama_half(P,M):
    I=cv2.resize(P,(240,424),interpolation=cv2.INTER_AREA); m=(cv2.resize(M.astype(np.float32),(240,424),interpolation=cv2.INTER_AREA)>.02).astype(np.uint8); pad=lambda a:cv2.copyMakeBorder(a,44,44,136,136,cv2.BORDER_REFLECT_101); x=np.clip(pad(I)[...,::-1],0,255).transpose(2,0,1)[None].astype(np.float32)/255; mm=pad(m).astype(np.float32)
    y=LM.run(None,{"image":x*(1-mm[None,None]),"mask":mm[None,None]})[0][0].transpose(1,2,0)[...,::-1]; y=y*255 if y.max()<=2 else y; y=y[44:-44,136:-136]; y=lerp(I,y,m[...,None].astype(np.float32)); y=np.zeros((424,240,3),np.float32)+y; lo=170; y2=cv2.resize(y,(480,848),interpolation=cv2.INTER_CUBIC); y2[2*lo:]=sr2(np.ascontiguousarray(y[lo:]).astype(np.float32)); w=cv2.GaussianBlur(cv2.dilate(M,EL(3)).astype(np.float32),(0,0),1.5)[...,None]; return lerp(P,y2,w).astype(np.float32)
CP=np.zeros((H,W),np.uint8); cv2.fillPoly(CP,[np.array([(190,470),(190,335),(300,296),(420,280),(420,335),(330,440)],np.int32)],1)
def coin(n):
    P=src(n); b,g,r=P[...,0],P[...,1],P[...,2]; q=((r>b+18)&(g>b)&(r>84)&(CP>0)&(yy>366)).astype(np.uint8); q=cv2.morphologyEx(q,cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); return cv2.dilate(q,EL(15))
if __name__=="__main__":
    mode,a,b=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
    for n in range(a,b):
        u=U(n)
        if mode=="coins":
            c=coin(n)
            if not (c&(u==0)&(yy>384)).any(): continue
            u=np.maximum(u,c); Q=lama(src(n),nice(u))
        else: u=nice(u); Q=lama_half(src(n),u)
        cv2.imwrite(f"um/{n:03d}.png",u*255); cv2.imwrite(f"lm/{n:03d}.png",Q.clip(0,255).round().astype(np.uint8)); print(n,flush=True)
