# laundry.py in.png out.png : the knitted blanket and the red and white sock of the opening film tumble along the drum wall (cut out of the owner's own film, pictures 193 and 184)
import sys,numpy as np,cv2
cv2.setNumThreads(2)
S='/tmp/claude-0/s/248242175845/scratchpad/'
def cut(n,poly,key,grow=9,soft=1.0):
    a=cv2.imread(S+f'w3/b{n}.png').astype(np.float32);m=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(m,[np.array(poly,np.int32)],1);big=cv2.dilate(m,np.ones((grow,grow),np.uint8));k=key(cv2.GaussianBlur(a,(0,0),.8))*big
    b=(k>.5).astype(np.uint8);b=cv2.morphologyEx(b,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)));b=cv2.morphologyEx(b,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)));c,l,st,_=cv2.connectedComponentsWithStats(b);b=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
    c=cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0];b=np.zeros_like(b);cv2.drawContours(b,c,-1,1,-1);al=cv2.GaussianBlur(cv2.erode(b,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),soft);ys,xs=np.where(al>.02);return np.dstack([a*al[...,None],al])[ys.min():ys.max()+1,xs.min():xs.max()+1]
pink=lambda a:np.clip((np.minimum(a[...,0],a[...,2])-a[...,1]-14)/18,0,1)*np.clip((a[...,2]-a[...,0]+38)/20,0,1)
sock=lambda a:np.clip((a[...,2]-a[...,0]-6)/16,0,1)*np.clip((a[...,2]-110)/40,0,1)
B=cut(193,[(12,283),(32,210),(85,158),(175,150),(195,112),(240,110),(275,140),(318,178),(382,190),(390,225),(345,250),(280,244),(228,224),(165,212),(100,237),(55,282),(22,292)],pink)
K=cut(184,[(55,350),(60,310),(120,255),(180,222),(222,220),(228,255),(190,290),(135,325),(90,368),(62,368)],sock)
def put(p,q,x,y,w,turn,tint,flip=False,blur=0):
    if flip:q=q[:,::-1]
    s=w/q.shape[1];h,v=q.shape[:2];R=int(np.hypot(h,v)*s)+8;M=cv2.getRotationMatrix2D((v/2,h/2),turn,s);M[:,2]+=[R/2-v/2,R/2-h/2];r=cv2.warpAffine(q,M,(R,R),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC)
    if blur:                                          # a little movement along the wall
        k=np.zeros((blur,blur),np.float32);t=np.deg2rad(turn);c=blur//2;cv2.line(k,(int(c-c*np.cos(t)),int(c+c*np.sin(t))),(int(c+c*np.cos(t)),int(c-c*np.sin(t))),1,1);r=cv2.filter2D(r,-1,k/k.sum())
    x0,y0=int(x-R/2),int(y-R/2);H,W=p.shape[:2];X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(W,x0+R),min(H,y0+R);r=r[Y0-y0:Y1-y0,X0-x0:X1-x0];al=r[...,3:].clip(0,1);sh=cv2.GaussianBlur(al,(0,0),14)[...,None]*.35;z=p[Y0:Y1,X0:X1]*(1-sh);p[Y0:Y1,X0:X1]=z*(1-al)+r[...,:3]*np.array(tint,np.float32)
if __name__=='__main__':
    p=cv2.imread(sys.argv[1]).astype(np.float32);J=[v.split(',') for v in sys.argv[3:]]
    for v in J:                                       # b|s , x , y , width , turn , flip , blur
        put(p,B if v[0]=='b' else K,float(v[1]),float(v[2]),float(v[3]),float(v[4]),(1.05,.90,.88) if v[0]=='b' else (1.0,.90,.90),v[5]=='1',int(v[6]))
    cv2.imwrite(sys.argv[2],p.clip(0,255).astype(np.uint8));print(B.shape,K.shape)
