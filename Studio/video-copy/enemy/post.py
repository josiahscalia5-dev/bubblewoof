# post.py : light bloom and tone for the pictures out of Blender. develop(npy) -> colour (sRGB 0..1, bgr, multiplied by alpha), alpha, glow (to be added)
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import cv2,numpy as np
O='/tmp/claude-0/s/518830892029/scratchpad/bl/'
def tone(c,e=1.15):c=np.maximum(c*e,0);m=c.max(-1,keepdims=True);t=1-np.exp(-c);h=c/np.maximum(m,1e-6)*(1-np.exp(-m));o=np.clip(.5*t+.5*h,0,1)**(1/2.2);o=o+(o*o*(3-2*o)-o)*.45;g=o.mean(-1,keepdims=True);return np.clip(g+(o-g)*1.12,0,1)
def develop(p,e=1.15,k=1.,pad=0):
    a=np.load(O+p+'.npy').astype(np.float32);a=cv2.copyMakeBorder(a,pad,pad,pad,pad,cv2.BORDER_CONSTANT) if pad else a;c=a[...,:3];s=a.shape[1]/1000.;b=sum(cv2.GaussianBlur(np.minimum(np.maximum(c-.85,0),9),(0,0),q*s)*w for q,w in ((4,.42),(14,.22),(44,.13)))*k
    al=a[...,3:];col=tone(c+b*al,e);return col[...,::-1]*al,al,(tone(b,e)*(1-al))[...,::-1]
def over(bg,p,cx,cy,size,e=1.15,k=1.,dim=.55,rot=0):
    """lays the picture p (width = size pixels) onto bg (float bgr), middle at cx, cy, with a soft shade behind it"""
    pad=300;c,al,g=develop(p,e,k,pad);n=c.shape[0];z=size/(n-2*pad);M=cv2.getRotationMatrix2D((n/2,n/2),rot,z);M[:,2]+=np.array([cx-n/2,cy-n/2]);H,W=bg.shape[:2];w=lambda v:cv2.warpAffine(v,M,(W,H),flags=cv2.INTER_AREA if z<.8 else cv2.INTER_CUBIC)
    if z<.8:s=.5/z*.6;c,al,g=[cv2.GaussianBlur(v,(0,0),s) for v in (c,al[...,0],g)];al=al[...,None]
    C,A,G=w(c),w(al[...,0])[...,None],w(g);sh=cv2.GaussianBlur(np.roll(A[...,0],int(size*.03),0),(0,0),size*.045)[...,None];o=bg*(1-dim*sh);o=o+G-o*G*.6;return np.clip(o*(1-A)+C,0,1)
if __name__=='__main__':
    bg=np.zeros((620,620,3),np.float32)+np.array([.55,.35,.12]);cv2.imwrite(O+'t.jpg',(over(bg,sys.argv[1],310,310,600)*255).astype(np.uint8),[1,93])
