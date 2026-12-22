# lie.py fit | look out.jpg [pictures] : the big gold button that he hops over (laundry room, pictures 123..133) as one whole button in the world behind him.
#   In the owner's video he covers its upper half; when he steers aside there was only a torn half of it. The whole button is taken from picture 130, where it lies free, and laid exactly over the visible part in the pictures before (fit).
#   -> gold/lie.png (the button, BGRA, 3 pixels for each film pixel... of picture 130), gold/lie.json (picture -> middle x, y, width, height). gold.py puts it into the hidden world and into the mask.
import sys,os,json;D='/tmp/claude-0/s/518830892029/scratchpad/';sys.path.insert(0,D+'bw/pylib');sys.path.insert(0,D+'gold')
import cv2,numpy as np
BOX=(77,358,283,315)
if __name__=='__main__':                        # pictures 120..137 of the film, for fit, look and test (the functions for gold.py need only lie.png, lie.json, lie.npz)
    if not os.path.exists(D+'gold/lie/film.npy'):
        import subprocess;os.makedirs(D+'gold/lie',exist_ok=True);q=subprocess.run(['ffmpeg','-v','error','-i',os.environ.get('SRC',D+'gold/tube.first.mp4'),'-vf','select=between(n\\,120\\,137),scale=in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int+full_chroma_inp','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE).stdout;np.save(D+'gold/lie/film.npy',np.frombuffer(q,np.uint8).reshape(-1,1088,1920,3));np.save(D+'gold/lie/nums.npy',np.arange(120,138))
    F=np.load(D+'gold/lie/film.npy');N=list(np.load(D+'gold/lie/nums.npy'))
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
        k=(f-122)/4.;w=1/((1-k)/S[122][2]+k/S[126][2]);r={123:.86,124:.70,125:.60}[f];b={123:608.,124:612.,125:621.}[f];S[f]=[S[122][0]*(1-k)+S[126][0]*k,b-w*r/2,w,w*r]
    E={}
    for f in (130,131,132,133):
        T=tall(f);h=cv2.cvtColor(T/255,cv2.COLOR_BGR2HSV);y,x=np.mgrid[0:1524,0:864].astype(np.float32);x=(x+.5)/1.5-48;y=(y+.5)/1.5;top={130:612,131:648,132:700,133:795}[f]
        g=((h[...,0]>12)&(h[...,0]<62)&(h[...,1]>.36)&(h[...,2]>.22)&(him(f)<.1)&(y>top)&(np.abs(x-236)<{130:190,131:228,132:275,133:285}[f])).astype(np.uint8);g=cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((13,13),np.uint8));n,l,st,_=cv2.connectedComponentsWithStats(g);g=(l==1+np.argmax(st[1:,4])).astype(np.uint8);e=film(hull(g));E[f]=[[round(float(a_),1),round(float(b_),1)] for a_,b_ in e];print(f,'outline x %.1f..%.1f y %.1f..%.1f'%(e[:,0].min(),e[:,0].max(),e[:,1].min(),e[:,1].max()))
    np.savez_compressed(D+'gold/lie.npz',**{f'c{f}':F[N.index(f)][8:654,1288:1808] for f in (126,130)})
    json.dump(dict({str(k):[round(q,2) for q in S[k]] for k in sorted(S)},edge=E),open(D+'gold/lie.json','w'));print({k:[round(q,1) for q in S[k]] for k in sorted(S)})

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
def flag(f,K_,x,y,h,w,kx,ky,z,a=None):
    """round the button (red = 0): what is different there between the video and the hidden world is the button, not his wave, and must not travel with him"""
    if a is None:
        r=(np.abs(z[:,1].max()-z[:,1].min()));m=np.zeros((h,w),np.uint8);t=z[:,1].min()-(12 if f==132 else 10);cx=(z[:,0].min()+z[:,0].max())/2;rx=(z[:,0].max()-z[:,0].min())/2*1.12;m[(((x-cx)/rx)**2+((y-(t+330))/330.)**2<1)|(y>t+330)&(np.abs(x-cx)<rx)]=1;a=m.astype(np.float32)
    d=cv2.dilate((a>.5).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(33,33))).astype(np.float32)
    if f<=127:                                    # below the button his trail begins at once
        e=cv2.dilate((a>.5).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))).astype(np.float32);ys=np.nonzero(a>.5)[0];mid=(ys.min()*.45+ys.max()*.55);d=np.where(np.arange(h)[:,None]>mid,e,d)
    d=cv2.GaussianBlur(d.astype(np.float32),(0,0),4. if f>127 else 2.);d=cv2.remap(d,((kx+48)*w/576.-.5),((ky-300)*h/716.-.5),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);d=np.clip(d*1.5,0,1);K_=K_.copy();K_[...,2]*=1-d;return K_
_W=None
def slope(f,M,C,x,y):
    """pictures 126..129: the slide behind him above the button had a grey patch. White from the flash (126) turns into the blue water of picture 130, in the colours the owner's video shows left and right of him"""
    global _W
    if _W is None:z=np.load(D+'gold/lie.npz');_W=z['c126'].astype(np.float32)/255,z['c130'].astype(np.float32)/255
    A,B=_W;h,w=C.shape[:2];half=.50*(y-320);inn=np.abs(x-240)<half-5;row=lambda V,m:(V*m[...,None]).sum(1)/np.maximum(m.sum(1),1)[:,None]
    ra=row(A,inn.astype(np.float32));lim=int((494-300)*h/716);ra[lim:]=ra[lim-6:lim].mean(0);ra=cv2.GaussianBlur(ra.astype(np.float32)[:,None],(1,0),.01,sigmaY=6)[:,0] if False else ra
    k=(f-125.4)/4.6;N=ra[:,None]*(1-k)+B*k;tex=B-cv2.GaussianBlur(B,(0,0),7);N=N+tex*(.55*(1-k))
    m=cv2.remap(cv2.GaussianBlur(M,(0,0),1.2),((x+48)*1.5-.5).astype(np.float32),(y*1.5-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);side=((np.abs(x-240)>half-20)&(np.abs(x-240)<half-7)&(m[...,2]-m[...,0]<.10)&(m[...,2]-m[...,1]<.05)).astype(np.float32)      # his video beside him: water only, no pink, no gold
    n=side.sum(1);d=((m-N)*side[...,None]).sum(1);q=lambda v:cv2.GaussianBlur(v.astype(np.float32).reshape(h,1,-1),(1,1),0) if False else cv2.blur(v.astype(np.float32).reshape(h,1,-1),(1,61)).reshape(h,-1);d=q(d)/np.maximum(q(n),.05);d=np.where(q(n)>.6,d,0);d=q(d);N=N+d[:,None]*.85
    r=(1-ss(half-12,half-3,np.abs(x-240)))*ss(424,452,y);cy,hh=json.load(open(D+'gold/lie.json'))[str(f)][1::2];r=r*(1-ss(cy-.30*hh,cy+.02*hh,y));return C*(1-r[...,None])+N.clip(0,1)*r[...,None]
def lie(f,M,L,C,K_):
    """M: video (1.5), L: strip below (1), C: hidden world (520x646), K_: where it is shown (179x144, 0..1) -> C, K_ with the whole button"""
    K_=np.dstack([K_]*3) if K_.ndim==2 else K_
    if not 123<=f<=133:return C,K_
    h,w=C.shape[:2];y,x=np.mgrid[0:h,0:w].astype(np.float32);x=(x+.5)*576/w-48;y=(y+.5)*716/h+300;ky,kx=np.mgrid[0:179,0:144].astype(np.float32);kx=(kx+.5)*4-48;ky=(ky+.5)*4+300
    if f>=132:return C,flag(f,K_,x,y,h,w,kx,ky,np.array(json.load(open(D+'gold/lie.json'))['edge'][str(min(f,133))]))
    if 126<=f<=129:C=slope(f,M,C,x,y)
    if f<=129:
        q,a=button(f,x,y);g=GLOW.get(f,0.);q=q*(1-g)+np.array([.86,.97,1.],np.float32)*g*a[...,None]
    else:                                         # here it lies free: the very same picture
        T=np.vstack([M[:1264],cv2.resize(L,(864,264),interpolation=cv2.INTER_CUBIC)[4:]]).astype(np.float32);t=np.linspace(0,1,8)[:,None,None];T[1264:1272]=M[1264:]*(1-t)+T[1264:1272]*t
        z=json.load(open(D+'gold/lie.json'))['edge'][str(min(f,133))];m=np.zeros((h*2,w*2),np.uint8);cv2.fillPoly(m,[np.round((np.array(z)-[-48,300])*[2*w/576.,2*h/716.]).astype(np.int32)],255);a=cv2.resize(cv2.GaussianBlur(m,(0,0),2.2),(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
        q=cv2.remap(cv2.GaussianBlur(T,(0,0),.55),((x+48)*1.5-.5).astype(np.float32),(y*1.5-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)*a[...,None]
    ys,xs=np.nonzero(a>.5);top,bot,lef,rig=y[ys.min(),0],y[ys.max(),0],x[0,xs.min()],x[0,xs.max()]
    # the torn old button under it: the water round it instead
    r=cv2.GaussianBlur(C,(0,0),1.);old=((r[...,2]-r[...,0]>.06)&(r.min(-1)<.74)&(np.abs(x-240)<.50*(y-320)+3)&(y>top-34)&(y<bot+22)&(x>lef-16)&(x<rig+16)).astype(np.uint8);old=cv2.dilate(cv2.morphologyEx(old,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)),np.ones((9,9),np.uint8));old|=(cv2.dilate((a>.3).astype(np.uint8),np.ones((5,5),np.uint8)))
    n=cv2.inpaint((C.clip(0,1)*255).astype(np.uint8),old,7,cv2.INPAINT_TELEA).astype(np.float32)/255;b=cv2.GaussianBlur(old.astype(np.float32),(0,0),1.6)[...,None];C=C*(1-b)+n*b
    sh=cv2.GaussianBlur(a,(0,0),5);C=C*(1-(.20*np.clip(sh-a,0,1)*(y>(top+bot)/2))[...,None]);C=C*(1-a[...,None])+q
    d=cv2.dilate((a>.5).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17))).astype(np.float32);d=cv2.GaussianBlur(d,(0,0),3.);d=cv2.remap(d,((kx+48)*w/576.-.5),((ky-300)*h/716.-.5),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE);K2=np.maximum(K_,np.clip(d*1.12,0,1)[...,None]);return C,flag(f,K2,x,y,h,w,kx,ky,None,a)
if __name__=='__main__' and sys.argv[1]=='look':
    R=[];y,x=np.mgrid[0:1524,0:864].astype(np.float32);x=(x+.5)/1.5-48;y=(y+.5)/1.5
    for f in [int(v) for v in sys.argv[3:]] or range(123,131):
        T=tall(f)/255;r=button(f,x,y);A=T.copy()
        if r:c,a=r;A=T*(1-a[...,None])+c
        z=lambda q:cv2.resize(q[600:1330,90:780],(345,365),interpolation=cv2.INTER_AREA);t=(np.vstack([z(T),z(A)])*255).clip(0,255).astype(np.uint8);cv2.putText(t,str(f),(6,26),0,.9,(255,255,255),2);R.append(t)
    cv2.imwrite(sys.argv[2],np.hstack(R),[1,92])

if __name__=='__main__' and sys.argv[1]=='test':      # only this step, on the pictures of the film as it is: packed pictures for the picture player -> folder
    out=sys.argv[2];os.makedirs(out,exist_ok=True);R=[]
    import sidefix
    for f in range(121,138):
        o=F[N.index(f)].copy();M=cv2.transpose(o[0:864,0:1272]).astype(np.float32)/255;L=o[880:1056,8:584].astype(np.float32)/255;C=o[8:654,1288:1808].astype(np.float32)/255;K_=o[662:841,1704:1848,1].astype(np.float32)/255
        C2,K2=lie(f,M,L,C,K_);M2=sidefix.soften(M);o[0:864,0:1272]=cv2.transpose((M2.clip(0,1)*255+.5).astype(np.uint8));P=lambda n,v:cv2.copyMakeBorder((v.clip(0,1)*255+.5).astype(np.uint8),*n,cv2.BORDER_REPLICATE);o[0:662,1280:1816]=P((8,8,8,8),C2);o[654:849,1696:1856]=P((8,8,8,8),np.dstack([K2]*3)) if False else o[654:849,1696:1856];o[662:841,1704:1848]=(K2.clip(0,1)*255+.5).astype(np.uint8)
        cv2.imwrite(f'{out}/{f:03d}.jpg',o,[1,96,cv2.IMWRITE_JPEG_SAMPLING_FACTOR,0x111111]);R.append(np.vstack([cv2.resize(C2,(230,286),interpolation=cv2.INTER_AREA),cv2.resize(K2,(230,286))]))
    cv2.imwrite(out+'/sheet.jpg',(np.hstack(R[2:14])*255).clip(0,255).astype(np.uint8),[1,92])
