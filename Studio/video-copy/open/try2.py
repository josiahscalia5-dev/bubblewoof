# try2.py step pictures... : the same in small steps
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/open')
from try_lama import *
def steps(s,a,st):
    a=bare(a);o=np.zeros((H+TOP+BOT,W,3),np.uint8);o[TOP:TOP+H]=a
    def go(y0,k):
        t=cv2.copyMakeBorder(o[y0:y0+512],0,0,16,16,cv2.BORDER_REFLECT_101);h=np.zeros((512,512),np.uint8);h[k]=1;t[h>0]=0;return lama(s,t,h)[:,16:-16]
    e=TOP
    while e>0:
        q=min(st,e);y0=e-q;r=go(y0,slice(0,q));o[y0:e]=r[:q];e-=q
    e=TOP+H
    while e<TOP+H+BOT:
        q=min(st,TOP+H+BOT-e);y0=e+q-512;r=go(y0,slice(512-q,512));o[e:e+q]=r[-q:];e+=q
    return o
if __name__=='__main__':
    s=sess(2);st=int(sys.argv[1])
    for n in [int(v) for v in sys.argv[2:]]:cv2.imwrite(f'try/{n:04d}_{st}.png',steps(s,P(n),st))
