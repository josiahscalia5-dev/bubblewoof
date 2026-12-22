# lie.py fit | look out.jpg [pictures] : the big gold button that he hops over (laundry room, pictures 123..133) as one whole button in the world behind him.
#   In the owner's video he covers its upper half; when he steers aside there was only a torn half of it. The whole button is taken from picture 130, where it lies free, and laid exactly over the visible part in the pictures before (fit).
#   -> gold/lie.png (the button, BGRA, 3 pixels for each film pixel... of picture 130), gold/lie.json (picture -> middle x, y, width, height). gold.py puts it into the hidden world and into the mask.
import sys,os,json;D='/tmp/claude-0/s/518830892029/scratchpad/';sys.path.insert(0,D+'bw/pylib');sys.path.insert(0,D+'gold')
import cv2,numpy as np
F=np.load(D+'gold/lie/film.npy');N=list(np.load(D+'gold/lie/nums.npy'));BOX=(77,358,283,315)
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
def tall(f):                                     # the video and the strip below it as one picture, 1.5 pixels for a film pixel, x from -48, y from 0 to 1016
    o=F[N.index(f)];M=cv2.transpose(o[0:864,0:1272]);L=cv2.resize(o[880:1056,8:584],(864,264),interpolation=cv2.INTER_CUBIC);T=np.vstack([M[:1264],L[4:]]).astype(np.float32)      # y 840 + 4/1.5 ..
    a=np.linspace(0,1,8)[:,None,None];T[1264:1272]=M[1264:]*(1-a)+L[4:12]*a;return T
def him(f):
    o=F[N.index(f)];y,x=np.mgrid[0:1524,0:864].astype(np.float32);x=(x+.5)/1.5-48;y=(y+.5)/1.5;return cv2.remap(o[662:1080,1288:1693,1],((x-BOX[0])/BOX[2]*405-.5),((y-BOX[1])/BOX[3]*418-.5),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT).astype(np.float32)/255
def goldmask(f,y0=520):
    T=tall(f);h=cv2.cvtColor(T/255,cv2.COLOR_BGR2HSV);y,x=np.mgrid[0:1524,0:864].astype(np.float32);x=(x+.5)/1.5-48;y=(y+.5)/1.5
    g=((h[...,0]>12)&(h[...,0]<60)&(h[...,1]>.40)&(h[...,2]>.22)&(him(f)<.1)&(y>y0)&(np.abs(x-240)<230)).astype(np.uint8);g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((7,7),np.uint8));n,l,st,_=cv2.connectedComponentsWithStats(g);return (l==1+np.argmax(st[1:,4])).astype(np.uint8),T
def hull(g):
    c=max(cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len);return cv2.convexHull(c)[:,0].astype(np.float32)
film=lambda p:np.stack([(p[:,0]+.5)/1.5-48,(p[:,1]+.5)/1.5],1)
if __name__=='__main__' and sys.argv[1]=='fit':
    g,T=goldmask(130,600);H=hull(g);h=film(H);x0,y0,x1,y1=h[:,0].min(),h[:,1].min(),h[:,0].max(),h[:,1].max();print('picture 130: x %.1f..%.1f y %.1f..%.1f'%(x0,x1,y0,y1))
    Z=3.;w,q=int(round((x1-x0+16)*Z)),int(round((y1-y0+16)*Z));yy,xx=np.mgrid[0:q,0:w].astype(np.float32);u=((xx+.5)/Z+x0-8+48)*1.5-.5;v=((yy+.5)/Z+y0-8)*1.5-.5
    P=cv2.remap(T,u,v,cv2.INTER_CUBIC);m=np.zeros(T.shape[:2],np.uint8);cv2.fillConvexPoly(m,H.astype(np.int32),255);m=cv2.erode(m,np.ones((3,3),np.uint8));a=cv2.remap(cv2.GaussianBlur(m,(0,0),1.6),u,v,cv2.INTER_LINEAR);a=np.clip((a.astype(np.float32)-40)/175,0,1)
    # just inside the edge the gold goes on outwards, so no water of picture 130 comes along
    core=(cv2.remap(cv2.erode(m,np.ones((9,9),np.uint8)),u,v,cv2.INTER_NEAREST)>0).astype(np.uint8);_,lab=cv2.distanceTransformWithLabels(1-core,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);idx=np.zeros(lab.max()+1,np.int64);ys,xs=np.nonzero(core);idx[lab[ys,xs]]=ys*w+xs;P=np.where(core[...,None]>0,P,cv2.GaussianBlur(P.reshape(-1,3)[idx[lab]].reshape(q,w,3),(0,0),2.5))
    cv2.imwrite(D+'gold/lie.png',np.dstack([P.clip(0,255),a*255]).astype(np.uint8));S={130:[(x0+x1)/2,(y0+y1)/2,x1-x0,y1-y0]};c0=np.array(S[130][:2]);poly=((h-c0)/np.array(S[130][2:])).astype(np.float32)
    for f in (129,128,127,126):
        g,T=goldmask(f,560);e=film(hull(g));c=max(cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0].astype(np.float32);near=cv2.dilate((him(f)>.05).astype(np.uint8),np.ones((15,15),np.uint8));k=near[c[:,1].astype(int),c[:,0].astype(int)]==0;c=film(c[k]);k=~((np.abs(c[:,0]-238)<34)&(c[:,1]>np.percentile(c[:,1],55)))&(c[:,1]>560*0+ (e[:,1].min()+3));c=c[k]
        p=np.array([(c[:,0].min()+c[:,0].max())/2,0,c[:,0].max()-c[:,0].min(),0.]);p[3]=p[2]*.64;p[1]=np.percentile(c[:,1],97)-p[3]/2
        def dist(p):
            Q=(poly*p[2:]+p[:2]).astype(np.float32).reshape(-1,1,2);return np.array([cv2.pointPolygonTest(Q,(float(a),float(b)),True) for a,b in c[::3]])
        for _ in range(25):
            d=dist(p);J=np.stack([(dist(p+np.eye(4)[i]*.5)-d)/.5 for i in range(4)],1);w_=1/(1+(d/2.)**2);A=(J*w_[:,None]).T@J+np.diag([.5,.5,.5,.5]);s=-np.linalg.solve(A,(J*w_[:,None]).T@d);p=p+s.clip(-15,15)
            if np.abs(s).max()<.02:break
        S[f]=[float(v) for v in p];d=dist(p);print(f,'middle %.1f %.1f  width %.1f height %.1f ratio %.3f  off %.2f'%(*p,p[3]/p[2],np.median(np.abs(d))))
    S={int(k):[float(q) for q in v] for k,v in S.items()}
    # 124, 125: hidden in the flash, the button tips over: from upright (picture 122: middle 240.6, 512.6, radius 95) to lying
    S[122]=[240.6,512.6,190.2,190.2]
    for f in (123,124,125):
        k=(f-122)/4.;w=1/((1-k)/S[122][2]+k/S[126][2]);r={123:.86,124:.70,125:.60}[f];b=(S[122][1]+95.1)*(1-k)+(S[126][1]+S[126][3]/2)*k;b={123:b-3,124:b-6,125:b-5}[f];S[f]=[S[122][0]*(1-k)+S[126][0]*k,b-w*r/2,w,w*r]
    json.dump({str(k):[round(q,2) for q in S[k]] for k in sorted(S)},open(D+'gold/lie.json','w'),indent=0);print({k:[round(q,1) for q in S[k]] for k in sorted(S)})

# ---- used by gold.py ----
_A=None
def button(f,x,y):
    """the whole button of picture f for the film places x, y -> colour (0..1, BGR) and how solid"""
    global _A
    if _A is None:_A=cv2.imread(D+'gold/lie.png',-1).astype(np.float32)/255,json.load(open(D+'gold/lie.json')),cv2.imread(D+'coin/new.png',-1).astype(np.float32)/255
    P,S,C=_A
    if str(f) not in S:return None
    cx,cy,w,h=S[str(f)];up=f==123
    if up:P=C;m=10/1024.;W_,H_=w/(1-2*m),h/(1-2*m)
    else:W_,H_=w*P.shape[1]/(P.shape[1]-48.),h*P.shape[0]/(P.shape[0]-48.)      # 8 film pixels of margin, 3 pixels each
    sc=W_/P.shape[1]*3;Q=np.dstack([P[...,:3]*P[...,3:],P[...,3]]);k=max(.01,.33/((x[0,1]-x[0,0])/(W_/P.shape[1]))**-1) if False else (x[0,1]-x[0,0])/(W_/P.shape[1])
    if k>1.2:Q=cv2.GaussianBlur(Q,(0,0),.42*k)
    u=((x-cx)/W_+.5)*P.shape[1]-.5;v=((y-cy)/H_+.5)*P.shape[0]-.5;q=cv2.remap(Q,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);return q[...,:3],q[...,3]
GLOW={123:.62,124:.50,125:.26,126:.08}            # the flash of the big button lies over it
if __name__=='__main__' and sys.argv[1]=='look':
    R=[];y,x=np.mgrid[0:1524,0:864].astype(np.float32);x=(x+.5)/1.5-48;y=(y+.5)/1.5
    for f in [int(v) for v in sys.argv[3:]] or range(123,131):
        T=tall(f)/255;r=button(f,x,y);A=T.copy()
        if r:c,a=r;A=T*(1-a[...,None])+c
        z=lambda q:cv2.resize(q[600:1330,90:780],(345,365),interpolation=cv2.INTER_AREA);t=(np.vstack([z(T),z(A)])*255).clip(0,255).astype(np.uint8);cv2.putText(t,str(f),(6,26),0,.9,(255,255,255),2);R.append(t)
    cv2.imwrite(sys.argv[2],np.hstack(R),[1,92])
