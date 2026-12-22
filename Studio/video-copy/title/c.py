# c.py : the title picture without the leaping toy (free tool: LaMa)
import sys,time
S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw'
sys.path.insert(0,S+'/pylib')
import cv2,numpy as np,onnxruntime as ort
o=ort.SessionOptions();o.intra_op_num_threads=4;o.inter_op_num_threads=1;o.log_severity_level=3;o.enable_cpu_mem_arena=False;o.enable_mem_pattern=False
s=ort.InferenceSession(f'{S}/dl/m_lama/model.onnx',o,providers=['CPUExecutionProvider']);names=[i.name for i in s.get_inputs()]
im=cv2.imread('cover.png')[:,:627].astype(np.float32);m=cv2.imread('old_matte.png',0);m[925:,:205]=0
h=cv2.dilate((m>8).astype(np.uint8)*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)))
def lama(img,h,x0,y0,q,n=512):
    a=cv2.resize(img[y0:y0+q,x0:x0+q,::-1],(n,n),interpolation=cv2.INTER_AREA).clip(0,255)/255;k=cv2.resize(h[y0:y0+q,x0:x0+q],(n,n),interpolation=cv2.INTER_NEAREST)>0
    r=s.run(None,{names[0]:a.transpose(2,0,1)[None].astype(np.float32),names[1]:k[None,None].astype(np.float32)})[0][0].transpose(1,2,0)
    if r.max()<2:r=r*255
    r=cv2.resize(r,(q,q),interpolation=cv2.INTER_CUBIC)[...,::-1];g=cv2.GaussianBlur((h[y0:y0+q,x0:x0+q]>0).astype(np.float32),(0,0),1.5)[...,None]
    out=img.copy();out[y0:y0+q,x0:x0+q]=out[y0:y0+q,x0:x0+q]*(1-g)+r*g;return out
t=time.time()
# from the outside in, so that the round door goes on properly: first the whole door small, then the rim again in full size
a=lama(im,h,0,392,627)
cv2.imwrite('clean_a.png',a.clip(0,255).astype(np.uint8));print(round(time.time()-t,1))
cv2.imwrite('c.jpg',a[380:1060],[1,90])
