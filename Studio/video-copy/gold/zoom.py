# zoom.py out.jpg z x y w h pictures... : after only, a part enlarged (film pixels), N per row
import sys,os;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/gold')
from gold import *
z=float(sys.argv[2]);x0,y0,w,h=[float(v) for v in sys.argv[3:7]];want=[int(v) for v in sys.argv[7:]];R=[]
def cut(o):
    M=cv2.transpose(o[0:864,0:1272]);T=cv2.resize(o[880:984,600:1176],(864,156),interpolation=cv2.INTER_CUBIC);L=cv2.resize(o[880+8:1056,8:584],(864,252),interpolation=cv2.INTER_CUBIC);a=np.vstack([T,M,L])
    X0=int((x0+48)*1.5);Y0=int((y0+104)*1.5);return cv2.resize(a[Y0:Y0+int(h*1.5),X0:X0+int(w*1.5)],None,fx=z/1.5,fy=z/1.5,interpolation=cv2.INTER_AREA if z<1.5 else cv2.INTER_CUBIC)
raw=os.environ.get('RAW')
for f,o in frames(0,max(want)+1):
    if f in want:
        b=cut(o if raw else fix(f,o));cv2.putText(b,str(f),(6,24),0,.8,(255,255,255),2);R.append(b)
n=int(os.environ.get('N','6'))
while len(R)%n:R.append(R[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(R[k:k+n]) for k in range(0,len(R),n)]),[1,88])
