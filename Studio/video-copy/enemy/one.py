# one.py : picture 1 for the owner: the Cycle Dial ticks in the real game screen (laundry room), the pin is about to go over to SPIN
import sys;sys.argv=['x'];sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/enemy')
from post import *
def screen(n):return cv2.imread(O+n+'.png').astype(np.float32)/255
def sharp(a,s=.5,r=1.4):return np.clip(a+s*(a-cv2.GaussianBlur(a,(0,0),r)),0,1)
def save(o,n):cv2.imwrite(O+n+'.png',(np.clip(o,0,1)*255+.5).astype(np.uint8));cv2.imwrite(O+n+'s.jpg',cv2.resize((np.clip(o,0,1)*255).astype(np.uint8),(720,1602),interpolation=cv2.INTER_AREA),[1,92])
if __name__=='__main__':
    a=screen('L_236_hud');H,W=a.shape[:2];yy,xx=np.mgrid[0:H,0:W].astype(np.float32);cx,cy,D=540,372,720
    d=np.hypot(xx-cx,yy-cy);a=a*(1-.16*np.exp(-((yy)/620)**2))[...,None];a=a+np.exp(-(d/470)**2)[...,None]*np.array([.30,.22,.06])*.5
    save(over(a,'dialA',cx,cy,D,e=1.35,k=1.,dim=.60),'pic1')
