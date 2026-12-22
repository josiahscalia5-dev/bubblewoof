# calm0.py : Room 1's first picture without him, his wake and the leftovers of his splash (LaMa) -> calm0.png (K=1, 576x1120); and the wide picture's upper part -> wide.png (K=1, rows 0..1119, below row 640 only a soft stand-in)
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/open');sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/bridge')
from plate import *
sys.path.insert(0,S+'/cam')
from canvas import new
if __name__=='__main__':
    s=sess(3);b=new();h=np.zeros(b.shape[:2],np.uint8)
    h[768:,0:140]=1;h[764:,440:]=1;h[596:646,0:66]=1;h[560:640,0:12]=1
    for y0,x0 in ((608,0),(608,64),(470,0)):
        q=b[y0:y0+512,x0:x0+512].copy();k=h[y0:y0+512,x0:x0+512].copy()
        if x0==0 and y0==608:k[:,440:]=0
        if y0==470:k[200:]=0
        if x0==64:k[:,:200]=0
        q2=q.copy();q2[k>0]=0;r=lama(s,q2,k);a=cv2.GaussianBlur(cv2.dilate(k,np.ones((5,5))).astype(np.float32),(0,0),2)[...,None].clip(0,1);b[y0:y0+512,x0:x0+512]=(q*(1-a)+r*a+.5).astype(np.uint8)
    cv2.imwrite('calm0.png',b);print('ok')
