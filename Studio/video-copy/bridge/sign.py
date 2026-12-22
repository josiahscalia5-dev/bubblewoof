# sign.py : Room 1's pictures 0..11 without the small still "AI" sign (it must not travel with the camera) -> sg/PPP.png (only the piece 256x256 round it, K=1.5, place 0,80)
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/open')
from plate import *
if __name__=='__main__':
    s=sess(4);os.makedirs('sg',exist_ok=True);r=[]
    for p in range(12):
        a=cv2.imread(f'{S}/r1/ext/{p:03d}.png');q=a[80:592,0:512].copy();k=np.zeros((512,512),np.uint8);k[176-80:236-80,96:158]=1;q2=q.copy();q2[k>0]=0;o=lama(s,q2,k);w=cv2.GaussianBlur(cv2.dilate(k,np.ones((3,3))).astype(np.float32),(0,0),2)[...,None];o=(q*(1-w)+o*w+.5).clip(0,255).astype(np.uint8)[:256,:256];cv2.imwrite(f'sg/{p:03d}.png',o)
        if p in (0,6,11):r+=[q[:256,:256],o]
    cv2.imwrite('sg.jpg',np.hstack(r),[1,92])
