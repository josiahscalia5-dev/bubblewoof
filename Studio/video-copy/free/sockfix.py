# sockfix.py fill PART PARTS | paste | look OUT.jpg A8 B2 ... : in the new part of World 1 the yellow socks behind the first one were lumps. They are taken out (LaMa) and the owner's own sock from the approved ride flies there instead.
# fill: tA,tB -> nosock/ ; paste: nosock/ + sock -> fA,fB (raw pictures, 480x832, 1-based like tA, tB). Pictures without a lump are copied.
import sys,os; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib"); sys.path.insert(0,S+"wan")
import cv2,numpy as np; cv2.setNumThreads(2); NA=57
idx=lambda s:int(s[1:]) if s[0]=="A" else NA-1+int(s[1:]); name=lambda n:("A",n+1) if n<NA else ("B",n-NA+2)      # one row: A0..A56 = 0..56 (A56 = B0), B1.. = 57..
raw=lambda n:cv2.imread(S+"wan/t%s/%03d.png"%name(n))
# picture: [how far (phase, 0 = near sock in ride picture 0), left edge of the foot, lower edge of the foot]
WAY=[{"A4":(-43,344,166),"A8":(-36,342,161),"A12":(-28,343,155),"A16":(-19,344,147),"A20":(-9,346,137),"A22":(-4,346,130),"A24":(2,347,121),"A26":(9,350,110),"A28":(14,353,99),"A30":(20,357,85),"A32":(25,362,69),"A34":(31,371,47),"A36":(36,382,21),"A38":(41,394,-8)},
     {"A13":(-60,321,193),"A18":(-51,316,189),"A24":(-41,311,183),"A28":(-32,308,178),"A32":(-24,307,170),"A36":(-14,308,158),"A38":(-8,311,149),"A40":(-3,315,139),"A42":(2,320,127),"A44":(8,326,112),"A46":(14,334,94),"A48":(20,343,73),"A50":(26,352,49),"A52":(32,364,21),"A53":(35,371,5),"A54":(38,379,-12)},
     {"A52":(-20,317,137),"A54":(-13,318,127),"B0":(-6,322,114),"B1":(-2,325,106),"B2":(2,328,97),"B3":(6,331,88),"B4":(10,334,78),"B5":(14,339,67),"B6":(18,344,55),"B7":(22,350,41),"B8":(27,357,25),"B9":(32,366,7),"B10":(36,376,-12)}]
# inner edge of the arch in front of each sock: points on it
RIM=[{"A8":[(300,121),(342,128),(360,135),(378,146),(395,165),(405,182)],"A12":[(300,99),(344,106),(370,115),(392,128),(410,145),(425,165),(440,190)],"A16":[(300,70),(350,73),(380,84),(410,98),(430,115),(450,140)],"A20":[(300,18),(350,20),(400,31),(430,47),(455,68),(475,92)]},
     {"A24":[(300,146),(320,151),(345,163),(360,178)],"A28":[(300,131),(312,133),(330,138),(352,148),(365,160),(380,178)],"A32":[(300,111),(320,113),(345,121),(362,132),(378,148),(390,165)],"A36":[(300,81),(330,83),(360,91),(385,104),(402,120),(418,143),(428,163)],"A40":[(300,19),(340,21),(380,29),(412,46),(435,70),(452,98)]},
     {"A54":[(300,80),(325,82),(350,92),(375,108),(393,128),(405,150)],"A56":[(300,48),(330,58),(360,72),(390,92),(410,114),(425,140)],"B1":[(320,26),(345,38),(370,51),(395,71),(415,95),(433,125)],"B2":[(363,0),(395,13),(426,28),(455,42),(478,57)],"B3":[(398,0),(420,11),(440,22),(460,33),(476,44)]}]
# where lumps are cleared away: frame -> boxes
def pch(x,xs,ys):      # smooth curve through the points, no overshoot; straight on outside
    xs,ys=np.float64(xs),np.float64(ys); h=np.diff(xs); d=np.diff(ys)/h; m=np.r_[d[0],[0 if a*b<=0 else (h1+h0)*3/((2*h1+h0)/a+(h1+2*h0)/b) for a,b,h0,h1 in zip(d[:-1],d[1:],h[:-1],h[1:])],d[-1]]
    if x<=xs[0]: return ys[0]+(x-xs[0])*m[0]
    if x>=xs[-1]: return ys[-1]+(x-xs[-1])*m[-1]
    i=int(np.searchsorted(xs,x,"right"))-1; t=(x-xs[i])/h[i]; return ys[i]*(2*t**3-3*t*t+1)+h[i]*m[i]*(t**3-2*t*t+t)+ys[i+1]*(3*t*t-2*t**3)+h[i]*m[i+1]*(t**3-t*t)
def way(o,n): W=WAY[o]; x=[idx(k) for k in W]; return [pch(n,x,[W[k][j] for k in W]) for j in range(3)]
def rim(o,n):
    x,C=[],[]
    for k,P in RIM[o].items(): P=np.float64(P); A=np.c_[2*P,np.ones(len(P))]; c=np.linalg.lstsq(A,(P**2).sum(1),rcond=None)[0]; x.append(idx(k)); C.append((c[0],c[1],np.log(np.sqrt(c[2]+c[0]**2+c[1]**2))))
    C=np.array(C); return np.interp(n,x,C[:,0]),np.interp(n,x,C[:,1]),float(np.exp(pch(n,x,C[:,2])))
def socks():      # the near sock from the ride at phases -2..36, complete until 11
    from socks import wide,yellow
    Q={}
    for p in list(range(0,37)):
        a=wide(p)[0:215,570:864]; m=yellow(a); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); L=int((340+48)*1.5)-570; m[:,:max(L,0)]=0
        cut=int((pch(p,[0,3,6,9,12,15,18,21,24,27,30,33,36],[134,130,126,122,117,110,101,92,82,73,63,53,41])+2.5)*1.5); m[min(cut,214):]=0      # nothing below the foot (lamps of the arch)
        m=cv2.copyMakeBorder(m,40,40,40,40,cv2.BORDER_REPLICATE if False else cv2.BORDER_CONSTANT); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))[40:-40,40:-40]; n,l,st,_=cv2.connectedComponentsWithStats(m,8); i=1+int(np.argmax(st[1:,4])); m=(l==i).astype(np.uint8)
        c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); m=cv2.drawContours(np.zeros_like(m),c,-1,1,-1); x,y,w,h=st[i][:4]; Q[p]=(a,m,x,y,w,h)
    return Q
SIZE=([-60,-39,-27,-21,-15,-9,-3,0,4,8,12,16,20,24,36],[-1.85,-1.30,-.97,-.83,-.69,-.48,-.33,-.27,-.18,-.06,.03,.12,.20,.28,.55])      # how large the sock is in the ride (log, picture 11 = 0)
def sprite(Q,p,left,low):      # cover and picture of the sock in the raw picture's measure
    a,m,x,y,w,h=Q[11]; s=float(np.exp(np.interp(p,*SIZE)))/1.5; al=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),.8)
    M=np.float32([[s,0,left-x*s],[0,s*1.0063,low-(y+h)*s*1.0063]]); g=lambda q:cv2.GaussianBlur(q,(0,0),.45*(1/s-1)) if s<.97 else q
    pic=cv2.warpAffine(g(a.astype(np.float32)),M,(480,832),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); cov=cv2.warpAffine(g(al),M,(480,832),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); return pic,cov.clip(0,1)
def cleared(n):      # what has to go: yellow cloth near the ways of the socks 2, 3, 4
    import lumps
    a=raw(n); h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV); H,Q_,V=[h[...,i].astype(int) for i in range(3)]; y=((H>=14)&(H<=30)&(Q_>95)&(V>95)).astype(np.uint8); M=np.zeros_like(y)
    for x0,y0,x1,y1 in BOX.get(n,[]):
        c=cv2.morphologyEx(y[y0:y1,x0:x1],cv2.MORPH_OPEN,np.ones((2,2),np.uint8)); c=cv2.copyMakeBorder(c,0,20,20,20,cv2.BORDER_CONSTANT); c=cv2.copyMakeBorder(c,20,0,0,0,cv2.BORDER_REPLICATE); c=cv2.morphologyEx(c,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))
        k,l,st,_=cv2.connectedComponentsWithStats(c,8)
        for i in range(1,k):
            if st[i,4]<25: continue
            P,_=cv2.findContours((l==i).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); cv2.fillConvexPoly(c,cv2.convexHull(np.vstack(P)),1)
        M[y0:y1,x0:x1]|=c[20:-20,20:-20]
    M=cv2.dilate(M,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
    for x,y_,rx,ry in EXTRA.get(n,[]): cv2.ellipse(M,(x,y_),(rx,ry),0,0,360,1,-1)
    return M
def boxes():
    B={}
    def add(a,b,f):
        for n in range(idx(a),idx(b)+1): B.setdefault(n,[]).append(tuple(int(np.clip(v,0,m)) for v,m in zip(f(n),(480,300,480,300))))
    ip=lambda n,K:[np.interp(n,[idx(k) for k in K],[K[k][j] for k in K]) for j in range(4)]
    add("A4","A9",lambda n:ip(n,{"A4":(336,146,372,170),"A6":(336,134,378,168),"A8":(334,122,384,166),"A9":(334,120,388,166)})); add("A10","A28",lambda n:ip(n,{"A10":(334,112,392,166),"A12":(334,100,398,162),"A14":(334,88,408,158),"A16":(336,68,416,153),"A18":(336,48,430,150),"A20":(338,30,446,143),"A22":(338,8,470,136),"A24":(338,0,478,127),"A26":(342,0,480,116),"A28":(344,0,480,105)}))
    add("A29","A37",lambda n:ip(n,{"A29":(346,36,416,98),"A30":(348,30,420,92),"A32":(354,8,430,76),"A34":(362,0,446,55),"A36":(372,0,464,30),"A37":(380,0,470,16)}))
    add("A13","A37",lambda n:ip(n,{"A13":(322,174,362,196),"A16":(320,170,360,195),"A18":(314,164,360,194),"A20":(308,158,358,194),"A22":(306,150,354,192),"A24":(304,140,358,190),"A26":(302,134,358,190),"A28":(300,128,360,186),"A30":(300,120,360,182),"A32":(299,108,360,178),"A34":(300,96,364,172),"A36":(300,86,368,166),"A37":(302,80,370,162)}))
    add("A38","A50",lambda n:ip(n,{"A38":(308,66,378,130),"A40":(312,50,384,116),"A42":(316,32,396,102),"A44":(320,14,406,86),"A46":(326,0,420,66),"A48":(334,0,428,46),"A49":(338,0,430,40),"A50":(340,0,430,20)}))
    add("A52","B9",lambda n:ip(n,{"A52":(320,86,366,118),"A53":(316,82,372,118),"A54":(314,76,382,118),"A55":(316,64,392,112),"B0":(318,48,398,104),"B1":(320,34,406,96),"B2":(322,20,410,88),"B3":(324,12,414,82),"B4":(328,0,414,74),"B5":(332,0,420,64),"B6":(334,0,430,50),"B7":(336,0,434,40),"B8":(354,0,440,26),"B9":(360,0,440,14)})); return B
BOX=boxes(); LAST=idx("B10")
EXTRA={"A7":[(368,166,13,8)],"A8":[(371,163,14,9)],"A9":[(374,161,14,9)],"A10":[(376,160,14,9)],"A11":[(379,158,14,9)],"A12":[(381,156,14,9)],"A51":[(328,122,16,8)],"A52":[(338,112,30,15)],"A53":[(338,106,33,17)],"A54":[(344,98,38,20)],"B1":[(346,48,30,26)],"B2":[(368,40,46,38)],"B3":[(368,34,48,42)],"B4":[(371,24,50,48)],"B5":[(376,14,50,48)],"B6":[(382,4,52,46)],"B7":[(386,-6,52,44)]}
EXTRA={idx(k):v for k,v in EXTRA.items()}
def fill(q,n_):
    sys.path.insert(0,S+"bw/pl_ov"); os.environ["OPENVINO_TELEMETRY_OPT_OUT"]="1"; import openvino as ov; c_=ov.Core(); L=c_.compile_model(c_.read_model(S+"bw/dl/m_lama/model.onnx"),"CPU",{"INFERENCE_PRECISION_HINT":"f32","INFERENCE_NUM_THREADS":4//n_,"PERFORMANCE_HINT":"LATENCY"}); os.makedirs(S+"wan/nosock",exist_ok=True)
    W=os.environ.get("ONLY"); J=[idx(s) for s in W.split(",")] if W else sorted(set(BOX)|set(EXTRA))
    for n in J[q::n_]:
        a=raw(n); m=cleared(n); c=cv2.copyMakeBorder(a[0:480],32,0,16,16,cv2.BORDER_REFLECT); mm=cv2.copyMakeBorder(m[0:480],32,0,16,16,cv2.BORDER_REFLECT).astype(np.float32)
        r=np.asarray(L([(c[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None].copy(),mm[None,None]])[L.output(0)])[0].transpose(1,2,0)[...,::-1]; r=r*255 if r.max()<=2 else r; r=r[32:,16:-16]
        w=cv2.GaussianBlur(m[0:480].astype(np.float32),(0,0),1.5)[...,None]; o=a.copy(); o[0:480]=(a[0:480]*(1-w)+np.clip(r,0,255)*w).round().astype(np.uint8); cv2.imwrite(S+f"wan/nosock/{n:03d}.png",o)
def made(n,Q):
    f=S+f"wan/nosock/{n:03d}.png"; a=cv2.imread(f) if os.path.exists(f) else raw(n); o=a.astype(np.float32); Y,X=np.mgrid[0:832,0:480]
    for q in (2,1,0):
        W=WAY[q]; k=[idx(i) for i in W]
        if not k[0]<=n<=k[-1]: continue
        p,l,b=way(q,n); pic,cov=sprite(Q,p,l,b)
        r=[idx(i) for i in RIM[q]]
        if n<=r[-1]: cx,cy,R=rim(q,n); cov=cov*np.clip((R-np.hypot(X-cx,Y-cy))/1.4+.5,0,1)
        if n==k[0]: continue
        cov=cov[...,None]; o=o*(1-cov)+pic*cov
    return o.clip(0,255).round().astype(np.uint8)
if __name__=="__main__":
    c=sys.argv[1]
    if c=="fill": fill(int(sys.argv[2]),int(sys.argv[3]))
    else:
        Q=socks()
        if c=="look":
            T=[]
            for s in sys.argv[3:]:
                n=idx(s); a=np.hstack([raw(n)[0:210,250:480],made(n,Q)[0:210,250:480]]); a=cv2.resize(a,None,fx=1.35,fy=1.35,interpolation=cv2.INTER_CUBIC); cv2.putText(a,s,(6,20),0,.6,(0,0,0),4); cv2.putText(a,s,(6,20),0,.6,(255,255,255),1); a[:,-4:]=0; T.append(a)
            while len(T)%3: T.append(np.zeros_like(T[0]))
            cv2.imwrite(sys.argv[2],np.vstack([np.hstack(T[i:i+3]) for i in range(0,len(T),3)]),[1,91])
        if c=="paste":
            for d in "AB": os.makedirs(S+"wan/f"+d,exist_ok=True)
            for n in range(0,NA-1+65): p,k=name(n); cv2.imwrite(S+f"wan/f{p}/{k:03d}.png",made(n,Q))
            cv2.imwrite(S+"wan/fB/001.png",made(NA-1,Q)); print("pictures",len(os.listdir(S+"wan/fA")),len(os.listdir(S+"wan/fB")))
