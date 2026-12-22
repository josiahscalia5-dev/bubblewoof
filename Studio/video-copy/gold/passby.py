# passby.py : the big gold button on its last pictures, when he has just swum over it (130..139). Below y 744 the pictures 130, 131, 132 go over into the film painter's (low.py, job lowA): there the button is whole.
#   The whole button of 132 then flies on: 133 exactly where the video has it, 134 as much further as it grew from 132 to 133, 135 only its rim; then clean water. -> passby.npz: m<f> = rows y 736..848 of `main`
#   (K 1.5), l<f> = rows y 840..1016 of the low strip (K 1). gold.py puts them in. Run it again when something in fix() below y 736 changes.
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/gold')
from low import *
F0,F1=130,139;R=film.take('lowA').astype(np.float32);K=1.5;W15,H15=864,1680;P1=712
N={f:tall(fix(f,o,False)).astype(np.float32) for f,o in frames(F0,F1+1)}                   # K 1.5, y -104..1016
yy,xx=np.mgrid[0:H15,0:W15].astype(np.float32);yy=(yy+.5)/K-104;xx=(xx+.5)/K-48
def pic(f,flip=False,dy=0):                       # the painter's picture at K 1.5 on the tall picture (rows above y 712: nothing), dy = moved down by so many film px
    q=R[f-A];q=q+.55*(q-cv2.GaussianBlur(q,(0,0),1.2));q=q[:,::-1].copy() if flip else q
    my=(yy-dy-P1-.5).astype(np.float32);mx=(xx+48-.5).astype(np.float32);return cv2.remap(q,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,255)
def fitted(q,m,y0=744,y1=790):                    # the painter's picture q joined to the video m between the rows y0..y1; its slow colours follow the video there
    b=lambda v:cv2.GaussianBlur(v,(0,0),14);s=(yy[:,0]>y0-20)&(yy[:,0]<y1);d=(b(m)-b(q))[s].mean(0);d=cv2.GaussianBlur(d[None],(0,0),40)[0];q=q+d[None]*np.exp(-np.clip(yy-y1,0,None)/60.)[...,None]
    w=ss(y0,y1,yy)[...,None];return m*(1-w)+q*w
O={}
for f in (130,131,132):O[f]=fitted(pic(f),N[f])
S=O[132]
# outline of the button in 132 (everything gold below y 695, convex)
hs=(S[...,2]-S[...,0])/255.;g=(cv2.GaussianBlur(hs,(0,0),1.2)>.12).astype(np.uint8);g[yy[:,0]<694]=0;n,l,st,_=cv2.connectedComponentsWithStats(g);k=1+np.argmax(st[1:,4]);g=cv2.morphologyEx((l==k).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))
h,_=cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);h=cv2.convexHull(max(h,key=len));g=np.zeros_like(g);cv2.fillPoly(g,[h],1);AL=cv2.GaussianBlur(cv2.erode(g,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),1.3)
q=np.nonzero(g);top=(q[0].min()+.5)/K-104;row=q[1][q[0]==q[0].min()+30];cx=(row.min()+row.max()+1)/2/K-48;print('button of 132: top y',round(top,1),'middle x',round(cx,1),'x',q[1].min()/K-48,q[1].max()/K-48)
def fly(sx,sy,tx,ty):
    mx=(((xx-tx)/sx+cx+48)*K-.5).astype(np.float32);my=(((yy-ty)/sy+top+104)*K-.5).astype(np.float32);return cv2.remap(S,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),cv2.remap(AL,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
# where is it in 133? (only rows of the video above the place where the sign was)
r=(slice(int((764+104)*K),int((806+104)*K),2),slice(0,W15,3));T=cv2.GaussianBlur(N[133],(0,0),1.5)[r];w=(np.abs(xx-240)<235)[r].astype(np.float32);G=((T[...,2]-T[...,0])/255.>.22);b=(1e9,)
S0,AL0=S,AL
for sx in np.arange(1.06,1.34,.02):
    for sy in np.arange(1.04,1.32,.04):
        for ty in np.arange(774,790,1.5):
            for tx in cx+np.arange(-6,7,3):
                mx=(((xx[r]-tx)/sx+cx+48)*K-.5).astype(np.float32);my=(((yy[r]-ty)/sy+top+104)*K-.5).astype(np.float32);p=cv2.remap(S,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);a=cv2.remap(AL,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);e=(np.abs(p-T).mean(-1)*w*a).sum()/max((w*a).sum(),1)+30*(np.abs(a-G)*w).mean();b=min(b,(e,sx,sy,tx,ty))
print('133',[round(float(v),2) for v in b]);_,sx,sy,tx,ty=b
def over(m,s):
    p,a=fly(*s);return m*(1-a[...,None])+p*a[...,None]
O[133]=over(fitted(pic(133),N[133],800,846),(sx,sy,tx,ty))
W136=pic(136);W137=pic(137);plain=W136*(1-ss(930,956,yy)[...,None])+W137*ss(930,956,yy)[...,None]           # water without any button
O[134]=over(fitted(plain[:,::-1],N[134],786,846),(sx*sx*1.04,sy*sy*1.04,tx,ty+(ty-top)*1.30))
q135=pic(136,dy=22);w=ss(852,884,yy)[...,None];O[135]=fitted(pic(135)*(1-w)+q135*w,N[135],786,846)
O[136]=fitted(plain,N[136],786,846)
for f in (137,138,139):O[f]=fitted(pic(f),N[f],786,846)
Z={}
for f,a in O.items():
    a=a.clip(0,255);Z[f'm{f}']=a[int((736+104)*K):int((848+104)*K)].astype(np.uint8);Z[f'l{f}']=cv2.resize(a,(576,1120),interpolation=cv2.INTER_AREA)[840+104:1016+104].round().astype(np.uint8)
np.savez_compressed('passby.npz',**Z);cv2.imwrite('pass.jpg',np.vstack([np.hstack([cv2.resize(O[f],(576,1120),interpolation=cv2.INTER_AREA)[664:1090,48:528] for f in g2]) for g2 in ((130,131,132,133,134),(135,136,137,138,139))]).clip(0,255).astype(np.uint8),[1,92])
