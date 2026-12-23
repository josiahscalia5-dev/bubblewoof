# big.py : the approved ride, drawn by the very same code (geo, door, magic, ride, ride2) on a larger sheet (x -48..528, y -104..1016), in layers for the game:
#   main  = as approved, he in the middle, without the coins one collects (the game draws them) ; clean = the same moment without him and his wave ; his cover (alpha)
# python3 g/big.py OUTDIR FROM TO [STEP] | k,k,k      -> OUTDIR/NNN.png (main), NNNc.png (clean), NNNa.png (his cover)
import sys,os; NW="/tmp/claude-0/s/518830892029/scratchpad/nw/"; sys.path.insert(0,NW); sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); os.chdir(NW)
args=sys.argv[:]; sys.argv=["x"]
def fix(t,*pairs):
    for a,b,n in pairs: assert t.count(a)==n,(t.count(a),a); t=t.replace(a,b)
    return t
rd=lambda f:open(NW+f).read(); F32=".astype(np.float32)"
exec(fix(rd("geo.py"),("W,H=480,848","W,H=576,1120; OX,OY=48,104",1),("np.mgrid[0:H,0:W]","np.mgrid[-OY:H-OY,-OX:W-OX]",1)))
rmp="cv2.remap(P,(c[0]+(xx-c[0])*s).astype(np.float32),(c[1]+(yy-c[1])*s).astype(np.float32)"
exec(fix(rd("door.py").split("\nif __name__")[0],
    ("from geo import *","",1),
    ('cv2.imread(f"c/{int(n):03d}.png")','cv2.imread(f"xc/{int(n):03d}.png")',1),
    ("return cv2.remap(img,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_CUBIC,borderMode=border)","return cv2.remap(img,(mx+OX).astype(np.float32),(my+OY).astype(np.float32),cv2.INTER_CUBIC,borderMode=border)",1),
    ("cv2.remap(I,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)","cv2.remap(I,(mx+OX).astype(np.float32),(my+OY).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)",1),
    ('MA=np.load("marka.npy")[...,None]','MA=np.zeros((H,W,1),np.float32); MA[OY:OY+848,OX:OX+480,0]=np.load("marka.npy")',1),
    ("np.interp(np.arange(H),[380,","np.interp(yy[:,0],[380,",1),
    ("(cx-X*B+dx*np.cos(a)+dy*np.sin(a)).astype(np.float32),(cy-Y*B-dx*np.sin(a)+dy*np.cos(a)).astype(np.float32)","(OX+cx-X*B+dx*np.cos(a)+dy*np.sin(a)).astype(np.float32),(OY+cy-Y*B-dx*np.sin(a)+dy*np.cos(a)).astype(np.float32)",1)))
exec(fix(rd("magic.py"),
    ("exec(open(\"door.py\").read().split('if __name__')[0])","",1),
    ("np.interp(np.arange(H),[352,","np.interp(yy[:,0],[352,",1),
    ("(mid[0]+dx*ca+dy*sa).astype(np.float32),(mid[1]-dx*sa+dy*ca).astype(np.float32)","(OX+mid[0]+dx*ca+dy*sa).astype(np.float32),(OY+mid[1]-dx*sa+dy*ca).astype(np.float32)",1)))
def no(*a,**k): raise RuntimeError("this step belongs to the small sheet only")
wipe=nohim=lowfill=rainbow=tiles=no
# ---------- the film's pictures ----------
picS=lambda n:cv2.imread(f"c/{int(n):03d}.png").astype(np.float32)
@functools.lru_cache(40)
def picc(n): return cv2.imread(f"xcc/{int(n):03d}.png").astype(np.float32)
nocoin=pic
def cutS(n):
    a=cv2.imread(f"s/{int(n):03d}.png",0).astype(np.float32)/255; P=picS(n); b,g,r=P[...,0],P[...,1],P[...,2]; ys=np.flatnonzero((a>.5).any(1)); Y=yy[OY:OY+848,OX:OX+480]
    if 78<=n<=170 and len(ys):
        gold=((r>b+45)&(g>b+18)&(Y<468)).astype(np.uint8); gold=cv2.dilate(cv2.morphologyEx(gold,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)),np.ones((5,5),np.uint8)); a=np.where(gold>0,0,a)
        c,l,st,_=cv2.connectedComponentsWithStats((a>.3).astype(np.uint8),4); k=1+int(np.argmax(st[1:,4])); a=a*cv2.dilate((l==k).astype(np.uint8),np.ones((3,3),np.uint8)); a=cv2.GaussianBlur(a,(0,0),.6)
    return a
@functools.lru_cache(40)
def cutmask(n): return np.pad(cutS(n),((OY,H-OY-848),(OX,W-OX-480)))
def differ(*prs):
    """where pictures with him and without him are not the same (soft, 0..1)"""
    D=0
    for A,B in prs: D=np.maximum(D,np.abs(A-B).max(2))
    m=cv2.dilate((D>7).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25))).astype(np.float32); return cv2.GaussianBlur(m,(0,0),7)[...,None]
def flows(A,B):
    """how everything moves from A to B, both ways, for the pictures without him; at his place also for those with him. So both layers stay the same outside his place"""
    d=dis(); (Am,Ac),(Bm,Bc)=A,B; q=lambda a,b:d.calc(g8(a),g8(b),None); fc,bc,fh,bh=q(Ac,Bc),q(Bc,Ac),q(Am,Bm),q(Bm,Am); m=differ((Am,Ac),(Bm,Bc)); return fc,bc,lerp(fc,fh,m),lerp(bc,bh,m)
whole=lambda n:np.dstack([pic(n),cutmask(n)*255])
@functools.lru_cache(12)
def mid(x4):
    """film picture x4/4 (also between two): with him, without him, he himself"""
    x=x4/4; a=int(np.floor(x+1e-6)); w=x-a
    if w<.01: return pic(a),picc(a),whole(a)
    fc,bc,fh,bh=flows((pic(a),picc(a)),(pic(a+1),picc(a+1))); C=between(whole(a),whole(a+1),w,fh,bh); C[...,3]=np.clip(C[...,3],0,255); return between(pic(a),pic(a+1),w,fh,bh),between(picc(a),picc(a+1),w,fc,bc),C
clean=lambda x:mid(int(round(x*4)))[1]
def film(m10000): m=mid(int(round(m10000/2500))); return m[0],m[2]
def both(q,col=None):
    """film pictures with weights (one, or two that go over into each other) -> with him, without him, he himself"""
    P=[mid(int(round(x*4))) for x,_ in q]
    if col is not None: P=[(col(a),col(b),c) for a,b,c in P]
    if len(q)==1: return P[0]
    w=q[1][1]; A,B=P; fc,bc,fh,bh=flows(A[:2],B[:2]); C=blendhim(A[2],B[2],w,w); return between(A[0],B[0],w,fh,bh),between(A[1],B[1],w,fc,bc),np.dstack([C[...,:3]*255/np.maximum(C[...,3:],1),C[...,3]])
# ---------- first half ----------
exec(fix(rd("ride.py").split('if __name__=="__main__"')[0],
    ('exec(open("magic.py").read())',"",1),
    ("P=nohim(nocoin(N0),VP1,low=rainbow()); return wide(P)","return picc(N0)",1),
    ("np.clip(sx+EXT,0,W+2*EXT-1)","np.clip(sx,-OX,W-OX-1)",1),
    ("[np.array([(196,445),(196,335),(300,296),(420,280),(420,335),(320,420)])]","[np.array([(196,445),(196,335),(300,296),(420,280),(420,335),(320,420)])+[OX,OY]]",1),
    ("P,C=film(int(round(m4*2500))); P=wipe(P,C[...,3]/255)","P=clean(m4/4)",1),
    ("grab(wide(P,max(1.,16*float(smooth(-e/4e-4)))),np.clip(VP2[0]+dx*g+EXT,0,W+2*EXT-1),VP2[1]+dy*g)","grab(P,np.clip(VP2[0]+dx*g,-OX,W-OX-1),VP2[1]+dy*g)",1),
    ("n=56; P=pic(n)","n=56; P=picS(n)",1),
    ("a=np.concatenate([pic(n)[560:840].reshape(-1,3)[(cutmask(n)[560:840]<.01).ravel()] for n in(126,130,134,138)])","a=np.concatenate([picS(n)[560:840].reshape(-1,3)[(cutS(n)[560:840]<.01).ravel()] for n in(126,130,134,138)])",1),
    ("x0,y0=int(round(X_))-n//2,int(round(Y_))-n//2","x0,y0=int(round(X_))-n//2+OX,int(round(Y_))-n//2+OY",1),
    ("if -30<x<W+30 and -30<y<H+30:","if -30<x<510 and -30<y<878:",1),
    ("(int((c[0]+ca*r0)*8),int((c[1]+sa*r0)*8)),(int((c[0]+ca*r1)*8),int((c[1]+sa*r1)*8))","(int((OX+c[0]+ca*r0)*8),int((OY+c[1]+sa*r0)*8)),(int((OX+c[0]+ca*r1)*8),int((OY+c[1]+sa*r1)*8))",1),
    ("SP.add(kc+_r.randint(0,2),238+path(kc)[0]","SPX.add(kc+_r.randint(0,2),238+path(kc)[0]",1),
    ("SP=Sparks(); _r","SP=Sparks(); SPX=Sparks(); SPB=Sparks(); _r",1),
    ("SP.add(KH+_r.randint(-2,4),238","SPB.add(KH+_r.randint(-2,4),238",1)))
nogold1=nogold; _pathA=path; path=lambda k:(0.,_pathA(k)[1],0.)                     # he stays in the middle: the player steers him
def nearB(which,k):
    q=play(k*RATE,SEG1) if which==1 else play(max(0,k-K2)*RATE,SEG2); return both([(rnd(x),w) for x,w in q],None if which==1 else blue)
def near(which,k): m,_,h=nearB(which,k); return m,h
@functools.lru_cache(2)
def far1(k):
    global near; keep=near; near=lambda *a:(np.zeros((H,W,3),np.float32),None); box=globals()["NEAR"]; globals()["NEAR"]=0
    try: return world1side(k)[0]
    finally: near=keep; globals()["NEAR"]=box
def frameB(k):
    """picture k (before the boost): with him, without him, his cover"""
    c=cen(k); rw=RW(k)
    if k<TS: F=far1(k); Nm,Nc,hm=nearB(1,k); P=[lerp(F,Nm,NEAR),lerp(F,Nc,NEAR)]; C=pre(crisp(hm))
    elif rw>1500: F=blueworld(X2(k),c); Nm,Nc,hm=nearB(2,k); P=[lerp(F,Nm,NEAR),lerp(F,Nc,NEAR)]; C=pre(crisp(hm))
    else:
        F1,F2=far1(k),blueworld(X2(k),c); am,ac,ha=nearB(1,k); bm,bc,hb=nearB(2,k); A=lerp(F1,ac,NEAR); q1=max(Q20-(X(k)-2*OB),1.02e-3); z,_,_,_=depth1(q1,c); L=(cv2.GaussianBlur(A.mean(2),(0,0),2)-cv2.GaussianBlur(A.mean(2),(0,0),20))/255; l=np.log(z/rw)+.10*L; lit=.62*np.exp(-np.clip(l,0,9)/.42)
        go=1-smooth((l+.03)/.06)[...,None]; P=[]
        for a,b in((am,bm),(ac,bc)): A=lerp(F1,a,NEAR); B=lerp(F2,b,NEAR); g=A.mean(2,keepdims=True); A=lerp(A,np.clip(g*np.array([1.45,1.06,.45],np.float32)+np.array([26,14,0],np.float32),0,255),lit[...,None]); P.append(lightline(lerp(A,B,go),z*np.exp(.10*L),rw,(255,250,225),(255,190,60),s=float(smooth((k-TS+4)/8)*(1-.25*smooth((rw-500)/700)))))
        hh=np.maximum(z_river(0,yy[:,0]-c[1]),60)[:,None]; w=1-smooth((np.log(hh/rw)+.10)/.28); w=np.clip(w,0,1).astype(np.float32); C=blendhim(crisp(ha),crisp(hb),w,float(smooth((np.log(rw)-np.log(330))/(np.log(760)-np.log(330)))))
    if TS-14<=k<=TS+12:
        s=float(smooth((k-TS+14)/12)*(1-smooth((k-TS)/12))); r=15+10*s; x,y=c[0]+AX*r,c[1]+AY*r-4; d=np.hypot(xx-x,yy-y); P=[screen(p,(s*(np.exp(-((d-r)/3.2)**2)+.75*np.exp(-d/(20+16*s))))[...,None]*np.array([255,235,150],np.float32)) for p in P]
    a=C[...,3:]/255; s=float(np.exp(-((np.log(rw/560))/.22)**2)) if 200<rw<=1500 else 0
    if s>.01:
        e=np.clip(cv2.GaussianBlur(a[...,0],(0,0),7),0,1); edge=(a[...,0]*(1-e)*2.2)[...,None]; C=np.dstack([screen(C[...,:3],s*edge*np.array([255,225,130],np.float32)*a),C[...,3:]]); P[0]=screen(P[0],s*(e*(1-a[...,0])*1.2)[...,None]*np.array([255,225,130],np.float32))
    C=np.clip(steer(C,k),0,255); P=[streaks(steer(p,k),k,c,.20+.30*float(smooth((k-TC)/20))) for p in P]; P[0]=over(P[0],C); P=[stamp(SP.draw(p,k)) for p in P]; return P[0],P[1],C[...,3]
# ---------- second half ----------
def gate(zw,zr,q):
    """what is seen through a ring: sharp along the ring, but on the river the water of both sides runs into each other (in the approved ride there was a straight edge for a moment)"""
    l=-np.log(np.maximum(zw,zr)*q); return lerp(smooth(l/.03),smooth((l+.17)/.40),smooth((zr/zw-1)/.05))
def wallbig():
    q=np.load("g/wall.npz"); m=cv2.GaussianBlur(cv2.imread("um/164.png",0).astype(np.float32)/255,(0,0),2)[...,None]; o=picc(164).copy(); i=o[OY:OY+848,OX:OX+480]; i[:]=i+(q["wall"].astype(np.float32)-picS(164))*(1-m); return np.clip(o,0,255),q["swirl"]
exec(fix(rd("ride2.py"),
    ("""exec(open("ride.py").read().split('if __name__=="__main__"')[0])""","",1),
    (rmp,rmp.replace("(c[0]+","(OX+c[0]+").replace("(c[1]+","(OY+c[1]+"),2),
    ("P,C=film(int(round(m*1e4))); P=wipe(P,C[...,3]/255)","P=clean(m)",1),
    ("WALL,SWIRL=[a.astype(np.float32) for a in _clean()]","WALL,SWIRL=wallbig()",1),
    ("water0(pic(N3),VP3,col=True)","picc(N3)",1),
    ("cv2.remap(srcbank(),sx.astype(np.float32),sy.astype(np.float32)","cv2.remap(srcbank(),(sx+OX).astype(np.float32),(sy+OY).astype(np.float32)",1),
    ("water0(between_n(pic,rnd(x)),VP3,col=True)","clean(rnd(x))",1),
    ("WALLW=water0(WALL,VPg)","WALLW=WALL",1),
    ("np.float32([[1.02,0,x-W*.01],[0,1.02,y-H*.01]])","np.float32([[1.02,0,x-4.8-.02*OX],[0,1.02,y-8.48-.02*OY]])",1),
    ("N,_=near(2,k); w=float(smooth((k-KD)/6)); u=","N=nearB(2,k)[1]; w=float(smooth((k-KD)/6)); u=",1),
    ("q=[(rnd(x),v) for x,v in q]; Ps=[between_n(pic,x) for x,_ in q]; F=Ps[0] if len(q)==1 else between(Ps[0],Ps[1],q[1][1])","F=both([(rnd(x),v) for x,v in q])[1]",1),
    ("m=smooth((-np.log(z*q2))/.03)","m=gate(zw,zr,q2)",2),("m=smooth((-np.log(z*q))/.03)","m=gate(zw,zr,q)",1),
    ("return water0(N,VPg)","return N",1),
    ("return water0(near3(k)[0],VP3,col=True)","return near3B(k)[1]",1),
    ("lerp(P,water0(P,VPg,np.maximum(sil(C),0) if w<1 else np.maximum(sil(C),BIG)),w0) if k>KD+4 else water0(P,VPg,sil(C))","lerp(P,clean(rnd(m)),w0) if k>KD+4 else clean(rnd(m))",1),
    ("x0,y0=int(round(x))-n//2,int(round(y))-n//2","x0,y0=int(round(x))-n//2+OX,int(round(y))-n//2+OY",1),
    ("x0,y0=int(x-n/2),int(y-n/2)","x0,y0=int(x-n/2)+OX,int(y-n/2)+OY",2),
    ("SP.add(kc+_r.randint(0,2),238+x","SPX.add(kc+_r.randint(0,2),238+x",1),
    ('if __name__=="__main__": print',"if 0: print",4)))
_pathB=path; path=lambda k:(0.,_pathB(k)[1],0.)
OFF=np.array([OX,OY],np.float64)
_glass=glass; _cracksf=cracks; _raysf=rays
def glass(tq,c,qh,k,flare=None,ex=.30):
    fl=None if flare is None else []; L=_glass(tq,np.asarray(c)+OFF,qh,k,fl,ex)
    if fl: flare.extend([((x-OX,y-OY),s,z) for (x,y),s,z in fl])
    return L
cracks=lambda P,r,c,rho,s,m,vis=1.:_cracksf(P,r,np.asarray(c)+OFF,rho,s,m,vis)
rays=lambda L,c,ln=.90,n=26:_raysf(L,np.asarray(c)+OFF,ln,n)
water0=no
def near3B(k): q=play(max(0.,(k-K3))*RATE,SEG3); return both([(rnd(x),w) for x,w in q])
def near3(k): m,_,h=near3B(k); return m,h
def spinB(k):
    q=[(rnd(x),w) for x,w in film4(k)]; return both(q)
def frame3B(k):
    """picture k from KP on: with him, without him, his cover"""
    c=head(k); w4=float(smooth((k-K4+9)/9))
    if k>=K4: m,cl,h=spinB(k); C=np.clip(steer(pre(crisp(h)),k),0,255); P=[SP.draw(streaks(steer(p,k),k,VP3,.55*(1-float(smooth((k-KEND+70)/30)))),k) for p in(m,cl)]; return stamp(P[0]),stamp(P[1]),C[...,3]
    F=purplewalls(k,c); m,cl,hm=near3B(k); wn=float(smooth((k-KP)/9)); m=lerp(cl,m,wn) if wn<1 else m
    if w4>0: m4,c4,h4=spinB(k); C=blendhim(crisp(hm),crisp(h4),w4,w4); fc,bc,fh,bh=flows((m,cl),(m4,c4)); m,cl=between(m,m4,w4,fh,bh),between(cl,c4,w4,fc,bc)
    else: C=pre(crisp(hm))
    far=float(1-smooth((k-KT-10)/14)); P=[streaks(steer(rblur(lerp(F,p,NEAR),c,.045*far+.018),k),k,c,.62) for p in(m,cl)]; C=np.clip(steer(C,k),0,255); P[0]=over(P[0],C); P=[stamp(SP.draw(shake(p,k),k)) for p in P]; return P[0],P[1],shake(C[...,3],k)
nogold2=nogold; NOW=[0]; nogold=lambda m4:(nogold1 if NOW[0]<206 else nogold2)(m4)          # as in the approved ride: up to picture 205 no coin of the film at all
def layers(k):
    NOW[0]=k
    if k<KD: return frameB(k)
    if k<KP: P=stamp(_frame2(k)); return P,P,np.zeros((H,W),np.float32)
    return frame3B(k)
def ready(): src1(); src3(); srcbank(); blue(np.zeros((8,8,3),np.float32))
if __name__=="__main__" and len(args)>2:
    out=args[1]; os.makedirs(out,exist_ok=True); cv2.setNumThreads(1); ks=[int(v) for v in args[2].split(",") if v] if "," in args[2] else list(range(int(args[2]),int(args[3]),int(args[4]) if len(args)>4 else 1)); ready()
    from multiprocessing import Pool
    u8=lambda v:np.clip(v,0,255).round().astype(np.uint8); png=[cv2.IMWRITE_PNG_COMPRESSION,1]
    def one(k):
        m,c,a=layers(k); cv2.imwrite(f"{out}/{k:03d}.png",u8(m),png)
        if c is not m: cv2.imwrite(f"{out}/{k:03d}c.png",u8(c),png); cv2.imwrite(f"{out}/{k:03d}a.png",u8(a),png)
        return k
    with Pool(int(os.environ.get("P","4"))) as p: list(p.imap_unordered(one,ks,chunksize=max(1,min(4,len(ks)//12))))
