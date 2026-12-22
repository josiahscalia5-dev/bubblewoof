# plate.py part parts : the pictures 109-115 of the old film without him (free tool LaMa), so that he and the wall can be moved separately -> plate/NNNN.png
import sys,os
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/open')
from join import *
import onnxruntime as ort
def sess(th):
    o=ort.SessionOptions();o.intra_op_num_threads=th;o.inter_op_num_threads=1;o.log_severity_level=3;o.enable_cpu_mem_arena=False;o.enable_mem_pattern=False
    return ort.InferenceSession(f'{S}/dl/m_lama/model.onnx',o,providers=['CPUExecutionProvider'])
def lama(s,im,h):
    n=[i.name for i in s.get_inputs()];r=s.run(None,{n[0]:(im[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None],n[1]:(h>0)[None,None].astype(np.float32)})[0][0].transpose(1,2,0)
    if r.max()<=2:r=r*255
    return r[...,::-1].clip(0,255)
if __name__=='__main__':
    p,q=int(sys.argv[1]),int(sys.argv[2]);s=sess(2);os.makedirs('plate',exist_ok=True)
    for n in range(109+p,116,q):
        a=bare(cv2.imread(f'{OLD}/{n:04d}.png'));m=cv2.imread(f'{S}/whirl/mat/{n:04d}.png',0);h=cv2.dilate((m>12).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15)));o=a.astype(np.float32)
        y0=80;t=cv2.copyMakeBorder(a[y0:y0+512],0,0,16,16,cv2.BORDER_REFLECT_101);k=cv2.copyMakeBorder(h[y0:y0+512],0,0,16,16,cv2.BORDER_CONSTANT);r=lama(s,t,k)[:,16:-16]
        w=np.maximum(cv2.GaussianBlur(h.astype(np.float32),(0,0),1.5),h)[...,None];o[y0:y0+512]=o[y0:y0+512]*(1-w[y0:y0+512])+r*w[y0:y0+512];cv2.imwrite(f'plate/{n:04d}.png',np.clip(o+.5,0,255).astype(np.uint8));print(n,flush=True)
