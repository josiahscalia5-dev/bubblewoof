# wparts.py cut <names> | plate | sheet : parts for World 2 and World 3 out of the owner's own pictures -> w2/ : plate.png (World 1 without the toy, the two socks, LaMa), sock_*.png and star_*.png (cut out, see-through)
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import cv2,numpy as np,onnxruntime as ort,time
S='/tmp/claude-0/s/518830892029/scratchpad/';O=S+'w2/';R='/home/user/bubblewoof/Studio/originals/'
o=ort.SessionOptions();o.log_severity_level=3;o.intra_op_num_threads=4;ses=lambda n:ort.InferenceSession(n,o,providers=['CPUExecutionProvider'])
E=cv2.imread(S+'look/empty.png');A=cv2.imread(R+'new-world-1-look-the-owner-likes.png');P1=cv2.imread(R+'machine-look-1-he-flies-in.jpg');P2=cv2.imread(R+'machine-look-2-blue-ring.jpg');H,W=A.shape[:2]
MODE=sys.argv[1];L=ses(S+'bw/dl/m_lama/model.onnx') if MODE=='plate' else None
def lama(im,m,x0,y0,n=512):
    c=im[y0:y0+n,x0:x0+n];c=cv2.resize(c,(512,512),interpolation=cv2.INTER_AREA) if n!=512 else c;k=(cv2.resize(m[y0:y0+n,x0:x0+n],(512,512),interpolation=cv2.INTER_NEAREST)>0).astype(np.float32);t=c[...,::-1].astype(np.float32)/255*(1-k[...,None]);r=L.run(None,{'image':t.transpose(2,0,1)[None].astype(np.float32),'mask':k[None,None]})[0][0].transpose(1,2,0)[...,::-1];r=r*(255 if r.max()<=2 else 1);r=cv2.resize(r,(n,n),interpolation=cv2.INTER_CUBIC) if n!=512 else r
    q=im.astype(np.float32).copy();a=cv2.GaussianBlur((m[y0:y0+n,x0:x0+n]>0).astype(np.float32),(0,0),1.2)[...,None];q[y0:y0+n,x0:x0+n]=q[y0:y0+n,x0:x0+n]*(1-a)+r*a;return q.clip(0,255).astype(np.uint8)
def box_mask(im,rect,it=6):                                     # GrabCut: the thing inside the box
    m=np.zeros(im.shape[:2],np.uint8);cv2.grabCut(im,m,rect,np.zeros((1,65)),np.zeros((1,65)),it,cv2.GC_INIT_WITH_RECT);m=((m==1)|(m==3)).astype(np.uint8);n,l,s,_=cv2.connectedComponentsWithStats(m);m=(l==1+np.argmax(s[1:,4])).astype(np.uint8) if n>1 else m;f=cv2.copyMakeBorder(m,1,1,1,1,cv2.BORDER_CONSTANT,value=0);z=f.copy();cv2.floodFill(z,None,(0,0),2);return ((z!=2)[1:-1,1:-1]).astype(np.uint8)
lite=ses(S+'bw/dl/m_lite/model.onnx') if MODE=='cut' else None
def matte(im):
    i=lite.get_inputs()[0];n=i.shape[-1] if isinstance(i.shape[-1],int) else 1024;c=cv2.resize(im,(n,n),interpolation=cv2.INTER_CUBIC)[...,::-1].astype(np.float32)/255;c=((c-np.array([.485,.456,.406]))/np.array([.229,.224,.225])).transpose(2,0,1)[None].astype(np.float32);r=lite.run(None,{i.name:c})[-1].squeeze();r=1/(1+np.exp(-r)) if r.min()<-.01 or r.max()>1.01 else r;return cv2.resize(r.astype(np.float32),(im.shape[1],im.shape[0]),interpolation=cv2.INTER_LINEAR).clip(0,1)
G=ses('/home/user/bubblewoof/Studio/video-copy/models/general/model.onnx');gn=G.get_inputs()[0].name
def crisp(im,k):                                                # Real-ESRGAN general, then to k x the size
    r=G.run(None,{gn:(im[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None]})[0][0].transpose(1,2,0)[...,::-1]*255;return cv2.resize(r,(int(im.shape[1]*k),int(im.shape[0]*k)),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8)
t=time.time();show=[]
parts=dict(sock_red=(A,300,148,482,300,1.),sock_yellow=(A,655,130,825,278,1.),star_yellow=(A,92,342,222,478,1.),star_pink=(A,650,48,756,152,1.),sock_rainbow=(P1,24,836,262,1014,2.),sock_peach=(P1,0,416,130,608,2.),sock_lilac=(P2,262,380,412,525,2.),sock_orange=(P2,560,364,676,496,2.))
if MODE=='cut':
    for n in sys.argv[2:]:
        im,x0,y0,x1,y1,k=parts[n];c=im[y0:y1,x0:x1];d=crisp(c,k) if k>1 else c.copy();m=matte(d);cv2.imwrite(O+n+'.png',np.dstack([d,(m*255).astype(np.uint8)]));print(n,d.shape,'%.1f s'%(time.time()-t),flush=True)
if MODE=='sheet':
    for n in parts:
        q=cv2.imread(O+n+'.png',-1).astype(np.float32);m=q[...,3:]/255;v=(q[...,:3]*m+np.array((160,120,30))*(1-m)).astype(np.uint8);show.append(cv2.resize(v,(int(v.shape[1]*300/v.shape[0]),300),interpolation=cv2.INTER_AREA))
    w=max(sum(q.shape[1] for q in show[:4]),sum(q.shape[1] for q in show[4:]));row=lambda q:cv2.copyMakeBorder(np.hstack(q),0,0,0,w-sum(i.shape[1] for i in q),cv2.BORDER_CONSTANT);cv2.imwrite(O+'parts.jpg',np.vstack([row(show[:4]),row(show[4:])]),[1,92])
if MODE=='plate':
    m=np.zeros((H,W),np.uint8)
    for n in('sock_red','sock_yellow'):
        im,x0,y0,x1,y1,k=parts[n];a=cv2.imread(O+n+'.png',-1)[...,3];m[y0:y1,x0:x1]=np.maximum(m[y0:y1,x0:x1],(a>25).astype(np.uint8)*255)
    m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)));p=lama(E,m,140,0);p=lama(p,m,429,0);cv2.imwrite(O+'plate.png',p);cv2.imwrite(O+'plate-top.jpg',p[:520],[1,90]);print('plate %.1f s'%(time.time()-t))
