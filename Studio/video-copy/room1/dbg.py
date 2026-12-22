import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from clean import *
f=60;p=clean(f)
O=cv2.imread(f'ext/{f:03d}.png').astype(np.float32)/255;O=samp(cv2.GaussianBlur(O,(0,0),.5),X2,Y2,K,-MX,-MT,cv2.INTER_LINEAR)
o,W=compose(f,0.,0.,p);print('at rest, average difference from the video',np.abs(o-O).mean()*255,'biggest',np.abs(o-O).max()*255)
o8,_=compose(f,80.,0.,p)
for y in(700,800):
    for x in(205,245,285):
        s=80*(y-320)/303;c=.34*80*min((y-320)/303,1.75);X=int(x+s-c+48);Y=y+104
        print((x,y),'video',O[Y,x+48].round(2),'clean there',W[Y,x+48].round(2),'| steered',o8[Y,X].round(2),'clean at new place',W[Y,int(x+s+48)].round(2))
# real speed of the water: match glints of picture t with picture t+1 along the flow
d=rr+OFF
def warp(D,k):
    q=1/np.maximum(1/d-k,1/3000.)-OFF;ri=((np.log(np.maximum(q,R0*.6))-np.log(R0))/np.log(R1/R0)*(NR-1)).astype(np.float32)
    return cv2.remap(D,np.arange(NA,dtype=np.float32)[None].repeat(NR,0),ri[:,None].repeat(NA,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
rows=slice(int(np.searchsorted(rr,275)),int(np.searchsorted(rr,400)));cols=slice(110,310)
KS=np.arange(5,7.6,.25)*1e-4
for g in ((61,63,65,67),(70,72,74,76),(20,22,24,26),(48,50,52,54)):
    C=[]
    for t in g:
        A0=det(t)[0][rows,cols]
        C.append([np.corrcoef(A0.ravel(),warp(det(t+1)[0],k)[rows,cols].ravel())[0,1] for k in KS])
    C=np.array(C);print('likeness for speeds 0..15 (x1e-4):');print(C.mean(0).round(2))
