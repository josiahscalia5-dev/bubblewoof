# stripfix.py : the strip below the video, where the gold ring passing under the water came out blocky.
# It takes the strip of a near picture without the ring, laid along the rainbow, and lets the video's last rows run out into it.
import sys;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r1")
from rl import *
import geo;G=geo.G
FROM={184:183,185:182,186:189,187:190,188:191,207:206,208:211,209:212,210:213,243:241,244:246,245:247,255:253}
def trail(f,y): ax,ay=G.axis[f];ex,ey=G.apex[f];return ex+(y-ey)*ax/ay
def fix(d,out,f,s,k,y00):
    E=cv2.imread(f'{d}/{f:03d}.png').astype(np.float32)/255;Q=cv2.imread(f'{d}/{s:03d}.png').astype(np.float32)/255;h,w=E.shape[:2]
    y,x=np.mgrid[0:h,0:w].astype(np.float32);x=(x+.5)/k-48;y=(y+.5)/k+y00;a=round((848-y00)*k)
    at=lambda I,X,Y:cv2.remap(I,((X+48)*k-.5).astype(np.float32),((Y-y00)*k-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    X=x-(trail(f,y)-trail(s,y));v=(ss(-46,-22,X)*ss(526,502,X))[...,None];N=at(Q,X,y)
    ex,ey=G.apex[f];y2=848-(y-848)*.8;M=at(E,ex+(x-ex)*(y2-ey)/(y-ey),y2)       # the video's own last rows, running on
    e=cv2.GaussianBlur(E[a-round(9*k):a-round(1*k)].mean(0,keepdims=True),(0,0),sigmaX=9*k,sigmaY=.1);n=cv2.GaussianBlur(N[a:a+round(9*k)].mean(0,keepdims=True),(0,0),sigmaX=9*k,sigmaY=.1)
    N=(N+(e-n)*ss(918,850,y)[...,None]).clip(0,1);t=ss(849,874,y)[...,None];N=M*(1-t)+N*t;N=E*(1-v)+N*v
    o=E.copy();o[a:]=N[a:];os.makedirs(out,exist_ok=True);save(f'{out}/{f:03d}.png',o)
if __name__=='__main__':
    for f,s in FROM.items(): fix('ext','ext_n',f,s,1.5,-104);fix('cw','cw_n',f,s,1.,300)
