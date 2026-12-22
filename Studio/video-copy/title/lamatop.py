# the ceiling above the video's picture, filled in by LaMa (free), in two overlapping pieces
import sys
S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw';sys.path.insert(0,S+'/pylib')
import cv2,numpy as np,onnxruntime as ort
o=ort.SessionOptions();o.intra_op_num_threads=4;o.log_severity_level=3;o.enable_cpu_mem_arena=False
s=ort.InferenceSession(f'{S}/dl/m_lama/model.onnx',o,providers=['CPUExecutionProvider']);names=[i.name for i in s.get_inputs()]
p=cv2.resize(cv2.imread(S+'/turn/up/153.png'),(480,848),interpolation=cv2.INTER_AREA).astype(np.float32);T=176
a=np.vstack([p[1:T+1][::-1],p]);h=np.zeros(a.shape[:2],np.uint8);h[:T]=255
# the small badge and the bubble cut by the edge do not go on upwards
h[T:T+34,14:58]=255
def lama(img,h,x0,y0,q):
    c=np.zeros((q,q,3),np.float32);m=np.full((q,q),255,np.uint8);yy=slice(max(0,y0),y0+q);xx=slice(max(0,x0),min(480,x0+q));cy,cx=max(0,-y0),max(0,-x0);v=img[yy,xx];c[cy:cy+v.shape[0],cx:cx+v.shape[1]]=v;m[cy:cy+v.shape[0],cx:cx+v.shape[1]]=h[yy,xx]
    x=cv2.resize(c[...,::-1],(512,512),interpolation=cv2.INTER_AREA).clip(0,255)/255;k=cv2.resize(m,(512,512),interpolation=cv2.INTER_NEAREST)>0
    r=s.run(None,{names[0]:x.transpose(2,0,1)[None].astype(np.float32),names[1]:k[None,None].astype(np.float32)})[0][0].transpose(1,2,0);r=r*255 if r.max()<2 else r
    r=cv2.resize(r,(q,q),interpolation=cv2.INTER_CUBIC)[...,::-1][cy:cy+v.shape[0],cx:cx+v.shape[1]];g=(m[cy:cy+v.shape[0],cx:cx+v.shape[1]]>0).astype(np.float32);g=cv2.GaussianBlur(g,(0,0),1.2)[...,None];out=img.copy();out[yy,xx]=v*(1-g)+r*g;return out
one=lama(a,h,0,0,480)                                   # all at once
h2=h.copy();h2[:]=0;h2[88:T]=255;h2[T:T+34,14:58]=255;two=lama(a,h2,0,88,480);h3=np.zeros_like(h);h3[:88]=255;two=lama(two,h3,0,0,480)       # in two steps
cv2.imwrite('top1.png',one.clip(0,255).astype(np.uint8));cv2.imwrite('top2.png',two.clip(0,255).astype(np.uint8));cv2.imwrite('top.jpg',np.hstack([a,one,two])[:620].clip(0,255).astype(np.uint8),[1,90])
