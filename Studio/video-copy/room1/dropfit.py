# where the rings are at the drop: centre and radius in every picture, measured on what he leaves visible
import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from rl import *
X0,Y0=-48,-104                                             # ext starts here
_e={}
def E(f):
    if f not in _e: _e[f]=cv2.resize(cv2.imread(f'ext/{f:03d}.png'),(576,1120),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    return _e[f]
def hidden(f):                                             # 1 where he, his trail or the water hides the far side
    m=cv2.imread(f'cw/{f:03d}_m.png')[...,:2].astype(np.float32).max(-1)/255;o=np.zeros((1120,576),np.float32);o[404:404+716]=m;return cv2.dilate(o,np.ones((7,7)))
Y,X=np.mgrid[0:1120,0:576].astype(np.float32);X=X+.5+X0;Y=Y+.5+Y0
P=1.3714
# picture: (x, top, r) read off the sheet, in sheet pixels; first the ring, its source picture and the band of radii that belongs to it
R=dict(A=dict(src=238,band=(.86,1.13),at={226:(208.5,223,57),230:(210,193,72),234:(211,152,100),238:(212,80,150)}),
       B=dict(src=248,band=(.84,1.33),at={238:(211,218,64),242:(211,183,71),244:(212.5,160,80),246:(209,133,94),248:(211,97,115),250:(212.5,42,151)}),
       Y=dict(src=254,band=(.45,1.25),at={246:(209,201,48),248:(211,182,51),250:(212,160,56),252:(214.5,143,72),254:(213,122,80),256:(212,100,92)}))
def guess(k,f):
    a=R[k]['at'];q=sorted(a);r=1/np.interp(f,q,[1/a[i][2] for i in q]);
    if f<q[0]: s=(1/a[q[1]][2]-1/a[q[0]][2])/(q[1]-q[0]);r=1/(1/a[q[0]][2]+s*(f-q[0]))
    c=[a[i][1]+a[i][2] for i in q];cy=np.interp(f,q,c)
    if f<q[0]: cy=c[0]+(c[1]-c[0])/(q[1]-q[0])*(f-q[0])
    return np.array([np.interp(f,q,[a[i][0] for i in q])*P+X0,cy*P+100,r*P],np.float64)
def look(k,p,s,f,x=None,y=None):
    """ring k as it is in its own picture (upper half, mirrored down), put at p"""
    x=X if x is None else x;y=Y if y is None else y;u=(x-p[0])/p[2];v=-np.abs((y-p[1])/p[2]);img=E(R[k]['src'])
    return cv2.remap(img,(s[0]+u*s[2]-X0-.5).astype(np.float32),(s[1]+v*s[2]-Y0-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def cost(k,p,s,f,vis):
    a,b=R[k]['band'];g=np.hypot(X-p[0],Y-p[1])/p[2];w=((g>a)&(g<b))*vis;ys,xs=np.nonzero(w>.5)
    if len(ys)<60: return 9.
    y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;q=np.s_[y0:y1,x0:x1];L=look(k,p,s,f,X[q],Y[q]);t=E(f)[q];w=w[q]
    A=L[w>.5];B=t[w>.5];g=B.mean(0)-A.mean(0);return float(np.abs(A+g-B).mean())
def fit(k,f,s):
    p=guess(k,f);vis=1-hidden(f);st=np.array([5.,5.,5.]);c=cost(k,p,s,f,vis)
    for _ in range(60):
        moved=False
        for i in range(3):
            for d in (1,-1):
                q=p.copy();q[i]+=d*st[i];e=cost(k,q,s,f,vis)
                if e<c: p,c,moved=q,e,True;break
        if not moved:
            st/=2
            if st[0]<.2: break
    return p,c
if __name__=='__main__':
    out={}
    for k,fr in (('A',range(226,241,2)),('B',range(236,252,2)),('Y',range(246,258,2))):
        s=guess(k,R[k]['src'])
        for f in fr: p,c=fit(k,f,s);out[f'{k}{f}']=[round(float(v),2) for v in p];print(k,f,'start',guess(k,f).round(1),'found',p.round(1),'left',round(c,4),flush=True)
        out[k]=[float(v) for v in s]
    json.dump(out,open('drop.json','w'))
