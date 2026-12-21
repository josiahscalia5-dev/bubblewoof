import sys
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib import *
import onnxruntime as ort
_s=None
def lama(img,mask,th=2):
    """img HxWx3 float bgr, mask HxW 1=fill -> filled img (512 working size)"""
    global _s
    if _s is None:
        o=ort.SessionOptions();o.intra_op_num_threads=th;o.inter_op_num_threads=1;o.log_severity_level=3
        _s=ort.InferenceSession(f'{S}/dl/m_lama/model.onnx',o,providers=['CPUExecutionProvider'])
    h,w=mask.shape
    a=cv2.resize(img[...,::-1].astype(np.float32),(512,512),interpolation=cv2.INTER_AREA).clip(0,1)
    m=(cv2.resize(mask.astype(np.float32),(512,512),interpolation=cv2.INTER_AREA)>.02).astype(np.float32)
    n=[i.name for i in _s.get_inputs()]
    r=_s.run(None,{n[0]:a.transpose(2,0,1)[None],n[1]:m[None,None]})[0][0].transpose(1,2,0)
    if r.max()>2: r=r/255.
    r=cv2.resize(r,(w,h),interpolation=cv2.INTER_CUBIC)[...,::-1]
    s=cv2.GaussianBlur(cv2.dilate(mask.astype(np.float32),np.ones((5,5))),(0,0),3)[...,None].clip(0,1)
    return img*(1-s)+r*s
def matte(f):
    """his cut-out on the big canvas, 0..1"""
    m=cv2.imread(f'{S}/room2/matte/{f:03d}.png',0).astype(np.float32)/255
    x,y=grid();q=1024/300.
    a=cv2.remap(m,((x-90)*q-.5+q/2/K*0).astype(np.float32),((y-370)*q-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    return a
def grow(a,px):
    k=int(px*K)*2+1
    return cv2.dilate(a.astype(np.float32),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k)))
def poly(pts):
    p=np.array([[(a+MX)*K,(b+MT)*K] for a,b in pts],np.int32);m=np.zeros((CH,CW),np.uint8);cv2.fillPoly(m,[p],1);return m.astype(np.float32)
def box(x0,y0,x1,y1): return slice(round((y0+MT)*K),round((y1+MT)*K)),slice(round((x0+MX)*K),round((x1+MX)*K))
