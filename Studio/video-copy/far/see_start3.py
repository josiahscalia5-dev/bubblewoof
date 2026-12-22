# the very last picture of the laundry world as start picture for KLING; only the two small lettering places are painted over with water
import sys
S='/tmp/claude-0/s/518830892029/scratchpad';sys.path.insert(0,S+'/pylib')
import cv2,numpy as np,onnxruntime as ort
o=ort.SessionOptions();o.intra_op_num_threads=4;o.log_severity_level=3
s=ort.InferenceSession(f'{S}/dl/m_lama/model.onnx',o,providers=['CPUExecutionProvider']);names=[i.name for i in s.get_inputs()]
a=cv2.imread('/tmp/claude-0/s/518830892029/scratchpad/ref/last677.png').astype(np.float32);b=a.copy()
def fill(img,box,x0,y0,q=512):
    m=np.zeros(img.shape[:2],np.uint8);bx0,by0,bx1,by1=box;m[by0:by1,bx0:bx1]=255
    v=img[y0:y0+q,x0:x0+q];k=m[y0:y0+q,x0:x0+q]>0
    r=s.run(None,{names[0]:(v[...,::-1]/255).transpose(2,0,1)[None].astype(np.float32),names[1]:k[None,None].astype(np.float32)})[0][0].transpose(1,2,0);r=(r*255 if r.max()<2 else r)[...,::-1]
    g=cv2.GaussianBlur(cv2.dilate(k.astype(np.float32),np.ones((5,5))),(0,0),2)[...,None];out=img.copy();out[y0:y0+q,x0:x0+q]=v*(1-g)+r*g;return out
b=fill(b,(38,44,122,122),0,0)
b=fill(b,(712,1832,1046,1888),568,1408)
b=b.clip(0,255).astype(np.uint8);cv2.imwrite('/tmp/claude-0/s/518830892029/scratchpad/ref/world3start.png',b)
z=np.hstack([a[1500:1920,560:1080],b[1500:1920,560:1080],cv2.resize(a[0:300,0:372],(520,420)),cv2.resize(b[0:300,0:372],(520,420))]);cv2.imwrite('/tmp/claude-0/s/518830892029/scratchpad/ref/world3chk.jpg',z,[1,92]);print(z.shape, np.abs(b.astype(int)-a).max(2).astype(bool).mean())
