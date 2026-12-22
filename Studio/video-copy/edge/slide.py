# slide.py part parts [first last] : Room 1: the gold buttons beside him never belong to his wave. The wave's mask was cut with a straight line that ran through the near button's lower edge and its reflection; when he steers,
#   that bit slid along with the wave as a brown sliver. Near a button everything gold (and the button itself, unless foam covers it) leaves the mask, and the hidden world shows the owner's own picture there.
#   cw/NNN.png, cw/NNN_m.png (the state before is kept in edge/cw_before/)
import sys,os;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib");sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1");os.chdir("/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
import cv2,numpy as np
import btnfit
from world import xx,yy
from pack import hm,HX,HY
OLD='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/edge/cw_before/';os.makedirs(OLD,exist_ok=True);ss=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
B=np.load('btnfit.npy');cv2.setNumThreads(1)
def zone(f,E,shape):
    """E = the film on the clean world's pixels (0..1)"""
    a,m,ray=btnfit.sprite();Z=np.zeros(shape,np.float32);r,g,b=E[...,2],E[...,1],E[...,0];gold=ss(.05,.16,r-b)*ss(-.02,.06,r-g+.05);foam=ss(.50,.66,b)*ss(.40,.56,r)*(1-ss(.02,.12,r-b))
    X,Y=xx[:shape[0],:shape[1]],yy[:shape[0],:shape[1]]
    for k,q,x,y,s in B[B[:,1]==f][:,:5]:
        if y<330 or s<12:continue
        c,al=btnfit.lay(a,m,x,y,s,X,Y);d=max(3,int(round(s*.10)));n=cv2.dilate((al>.3).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*d+1,2*d+1))).astype(np.float32);under=1-ss(1.05,1.55,np.hypot((X-x)/(s*1.15),(Y-(y+s*.55))/(s*1.25)))
        Z=np.maximum(Z,np.maximum(n*(1-foam),under*gold*(k<2)))                  # the reflection: only of the two buttons that lie beside him (A, B); round the others fly the sparks of the one before
    h=hm(f);sx=512/320.;h=cv2.remap(h,((X-HX)*sx-.5).astype(np.float32),((Y-HY)*sx-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);h=cv2.dilate((h>8).astype(np.uint8),np.ones((13,13),np.uint8)).astype(np.float32)
    return cv2.GaussianBlur(Z*(1-h),(0,0),1.1)*(1-h)
def do(f):
    for e in ('','_m'):
        if not os.path.exists(OLD+f'{f:03d}{e}.png'):cv2.imwrite(OLD+f'{f:03d}{e}.png',cv2.imread(f'cw/{f:03d}{e}.png'),[cv2.IMWRITE_PNG_COMPRESSION,1])
    C=cv2.imread(OLD+f'{f:03d}.png').astype(np.float32)/255;M=cv2.imread(OLD+f'{f:03d}_m.png');E=cv2.resize(cv2.imread(f'ext/{f:03d}.png'),(576,1120),interpolation=cv2.INTER_AREA)[404:1120].astype(np.float32)/255
    Z=zone(f,E,C.shape[:2]);w=Z[...,None];C=C*(1-w)+E*w;M[...,0]=(M[...,0]*(1-Z)+.5).astype(np.uint8);return C,M,Z,E
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]);A,Q=(int(sys.argv[3]),int(sys.argv[4])) if len(sys.argv)>4 else (12,int(B[:,1].max()))
    for f in range(A,Q+1):
        if f%b!=a:continue
        C,M,Z,E=do(f);cv2.imwrite(f'cw/{f:03d}.png',(C.clip(0,1)*255+.5).astype(np.uint8));cv2.imwrite(f'cw/{f:03d}_m.png',M)
