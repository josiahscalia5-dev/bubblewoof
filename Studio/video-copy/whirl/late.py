# late.py : pictures 94-97. He is right again there but for the last piece of the rope (a purple ball) in front of his belly. The film's own picture stays; only the ball
# is replaced by his real belly and feet from picture 98, and by the light behind him where the rope hung below his feet. -> late/NNNN.png (480x848)
from rest import *
REG={94:('poly',[(208,374),(224,371),(256,371),(272,374),(290,425),(294,548),(184,548),(190,425)]),95:('oval',(239,419,41,47)),96:('oval',(241,405,27,31)),97:('oval',(243,405,20,27))}
def align(n):
    # where, and how large, is the figure of picture 98 in picture n (hat and face)
    a=load(98).astype(np.float32);f=load(n).astype(np.float32);m=(cv2.imread('mat/0098.png',0)>200).astype(np.uint8);m[366:]=0;m=cv2.erode(m,np.ones((5,5),np.uint8))
    x0,y0,x1,y1=150,240,330,368;t=a[y0:y1,x0:x1];tm=m[y0:y1,x0:x1].astype(np.float32);best=(-9,);big=cv2.resize(f[180:440,90:390],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
    for s in np.arange(.82,1.01,.005):
        q=cv2.resize(t,None,fx=3*s,fy=3*s,interpolation=cv2.INTER_AREA);w=(cv2.resize(tm,(q.shape[1],q.shape[0]))>.5).astype(np.float32)
        r=cv2.matchTemplate(big,q,cv2.TM_CCOEFF_NORMED,mask=np.repeat(w[...,None],3,2));r[~np.isfinite(r)]=-1;_,v,_,p=cv2.minMaxLoc(r)
        if v>best[0]:best=(v,s,90+p[0]/3-x0*s,180+p[1]/3-y0*s)
    return best
def late(n,s):
    f=load(n).astype(np.float32);v,k,dx,dy=align(n);M=np.float32([[k,0,dx],[0,k,dy]])
    im98,a98=load(98).astype(np.float32),cv2.imread('mat/0098.png',0).astype(np.float32)/255
    # his edge colours without the picture behind him
    inn=cv2.erode((a98>.97).astype(np.uint8),np.ones((3,3),np.uint8)).astype(np.float32);num=cv2.GaussianBlur(im98*inn[...,None],(0,0),2.);den=cv2.GaussianBlur(inn,(0,0),2.)[...,None]
    im98=np.where((a98>.985)[...,None],im98,np.where(den>.02,num/np.maximum(den,1e-4),im98))
    P=cv2.warpAffine(im98,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);a=cv2.warpAffine(np.clip((a98-.08)/.84,0,1),M,(W,H),flags=cv2.INTER_LINEAR)
    R=np.zeros((H,W),np.uint8);t,g=REG[n]
    if t=='poly':cv2.fillPoly(R,[np.array(g,np.int32)],1)
    else:cv2.ellipse(R,(g[0],g[1]),(g[2],g[3]),0,0,360,1,-1)
    fig=((cv2.imread(f'mat/{n:04d}.png',0)>40)|(a>.1)).astype(np.uint8)
    hole=cv2.dilate(fig|R,np.ones((9,9),np.uint8))
    L=f.copy();y0=max(0,min(H-512,140));t=cv2.copyMakeBorder(f[y0:y0+512].astype(np.uint8),0,0,16,16,cv2.BORDER_REFLECT_101);h=cv2.copyMakeBorder(hole[y0:y0+512],0,0,16,16,cv2.BORDER_REFLECT_101)
    L[y0:y0+512]=lama(s,t,h)[:,16:-16]
    # even light between his belly from 98 and the rest of him in this picture
    ring=(cv2.dilate(R,np.ones((25,25),np.uint8))>0)&(R==0)&(a>.98)&(cv2.imread(f'mat/{n:04d}.png',0)>250)
    D=np.clip(spread(np.where(ring[...,None],f-P,0),ring),-45,45);P2=P+D
    w=cv2.GaussianBlur(cv2.dilate(R,np.ones((5,5),np.uint8)).astype(np.float32),(0,0),2.2);w=np.clip(w*1.15,0,1)[...,None]
    C_=L*(1-a[...,None])+P2*a[...,None];o=f*(1-w)+C_*w
    return np.clip(o+.5,0,255).astype(np.uint8),(round(v,4),round(k,3),round(237*k+dx,1),round(337*k+dy,1),int(ring.sum()))
if __name__=='__main__':
    os.makedirs('late',exist_ok=True);s=sess(4)
    for n in REG:
        o,i=late(n,s);cv2.imwrite(f'late/{n:04d}.png',o);print(n,i,flush=True)
