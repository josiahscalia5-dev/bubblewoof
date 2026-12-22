# try_lama.py : how well does LaMa carry a picture on above and below? -> try/
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/open')
from plate import *
from cam import P
TOP,BOT=104,168
def tall(s,a):
    a=bare(a);o=np.zeros((H+TOP+BOT,W,3),np.uint8);o[TOP:TOP+H]=a
    def go(y0,k):                      # 512 rows of the tall picture, k: rows to make
        t=cv2.copyMakeBorder(o[y0:y0+512],0,0,16,16,cv2.BORDER_REFLECT_101);h=np.zeros((512,512),np.uint8);h[k]=1;t[h>0]=0;r=lama(s,t,h)[:,16:-16];return r
    r=go(0,slice(0,TOP));o[:TOP]=r[:TOP];r=go(H+TOP+BOT-512,slice(512-BOT,512));o[TOP+H:]=r[-BOT:];return o
if __name__=='__main__':
    s=sess(2);os.makedirs('try',exist_ok=True)
    for n in [int(v) for v in sys.argv[1:]]:cv2.imwrite(f'try/{n:04d}.png',tall(s,P(n)));print(n,flush=True)
