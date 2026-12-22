# ringfill.py [test] : the clean world while a ring splashes: where his trail was, the splash from its left and right side goes on (no flat stripes, no straight edges). Originals in cw_r/.
import sys,os
sys.path.insert(0,'/tmp/claude-0/s/058206007938/scratchpad/bw/bw/cam')
from cl import *
os.chdir(S+'/r1');SEAT=np.load('seat.npy');test=len(sys.argv)>1;T='/tmp/claude-0/s/058206007938/scratchpad/bw/bw/'
PH={186:1,187:1,188:1,189:1,190:1,191:1,192:1,193:1,194:1,195:1,196:.9,197:.75,198:.55,199:.35,200:.2,201:.08}                    # picture: how much
yy,xx=np.mgrid[0:716,0:576].astype(np.float32);xx+=.5-48;yy+=.5+300;r=[]
def fill(p):
    b=f'cw_r/{p}.png';n=f'cw/{p}.png'
    if not test:
        os.makedirs('cw_r',exist_ok=True)
        if not os.path.exists(b): os.link(n,b)
    C=cv2.imread(b if os.path.exists(b) else n).astype(np.float32)/255;M=cv2.imread(f'cw/{p}_m.png')[...,0].astype(np.float32)/255;s=SEAT[p];y0=s[1]+16
    xl=np.full(716,np.nan);xr=xl.copy()
    for j in range(716):
        if yy[j,0]<y0: continue
        i=np.flatnonzero(M[j]>.03)
        if len(i): xl[j],xr[j]=xx[0,i[0]],xx[0,i[-1]]
    ok=np.flatnonzero(~np.isnan(xl))
    if len(ok)<50: return C,C
    f=lambda v:cv2.GaussianBlur(np.interp(np.arange(716),ok,v[ok])[None].astype(np.float32),(0,0),sigmaX=5,sigmaY=.1)[0][:,None]
    L,R=f(xl)-9,f(xr)+9;wob=5*np.sin(xx/9.+p)+3*np.sin(yy/13.+2*p);A=cv2.remap(C,(2*L-xx+wob*ss(0,30,xx-L)+47.5).astype(np.float32),(yy-300-.5+wob*.8*ss(0,30,xx-L)).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT);B=cv2.remap(C,(2*R-xx-wob*ss(0,30,R-xx)+47.5).astype(np.float32),(yy-300-.5-wob*.8*ss(0,30,R-xx)).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    t=ss(.3,.7,(xx-L)/np.maximum(R-L,1)+.05*np.sin(yy/11.+p))[...,None];F=A*(1-t)+B*t;w=ss(-5,3,xx-L)*(1-ss(-3,5,xx-R))*ss(y0-2,y0+26,yy)*PH[p];return C,(C*(1-w[...,None])+F*w[...,None]).clip(0,1)
for p in ([186,187,188,189,190,192,194,196,198,200] if test else sorted(PH)):
    a,b=fill(p)
    if test: r.append((tag(a,p,1.2),tag(b,p,1.2)))
    else: cv2.imwrite(f'cw/{p}.t.png',(b*255+.5).astype(np.uint8));os.replace(f'cw/{p}.t.png',f'cw/{p}.png')
if test: sheet(T+'t.jpg',[q[1][100:] for q in r],5,.68)
