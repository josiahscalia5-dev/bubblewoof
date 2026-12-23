# doorfix.py FROM TO | look OUT.jpg n,n,.. : film pictures 288..360 without him, the round door behind his hat put right (the step that lets filled water run along had pulled at the door: blue and white stripes):
#   the plain fills (lm/) of the neighbouring pictures laid over each other in the door's own place and size (g/doorway.json) = a calm metal ring; the sixteenth light bulb, hidden behind him, comes from its neighbours -> cc2/NNN.png and xcc/ (the middle)
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/cc.py").read().split('\nif __name__')[0]); import json,os; cv2.setNumThreads(1)
D={int(k):v[:3] for k,v in json.load(open("g/doorway.json")).items()}; ks=sorted(D); fitp=lambda j:np.poly1d(np.polyfit(ks,[D[k][j] for k in ks],7)); FX,FY,FR=[fitp(j) for j in(0,1,2)]; door=lambda n:(float(FX(n)),float(FY(n)),float(FR(n)))
ss=lambda a,b,x:smooth((np.asarray(x,np.float32)-a)/(b-a)); LM_=lambda n:cv2.imread(f"lm/{n:03d}.png").astype(np.float32)
def warp(P,v,n,turn=0.,border=cv2.BORDER_REFLECT_101):
    """picture v as it lies when the door is where picture n has it (turned round the door's middle)"""
    a,b=door(v),door(n); q=a[2]/b[2]; dx,dy=(xx-b[0])*q,(yy-b[1])*q; c,s=np.cos(turn),np.sin(turn); return cv2.remap(P,(a[0]+dx*c-dy*s).astype(np.float32),(a[1]+dx*s+dy*c).astype(np.float32),cv2.INTER_CUBIC,borderMode=border)
def one(n,save=True):
    x0,y0,R=door(n); r=np.hypot(xx-x0,yy-y0)/R; th=np.degrees(np.arctan2(yy-y0,xx-x0)); C=cv2.imread(f"cc/{n:03d}.png").astype(np.float32); L=LM_(n); u=nice((cv2.imread(f"um/{n:03d}.png",0)>0).astype(np.uint8)); w=np.clip(G(cv2.dilate(u,EL(5)).astype(np.float32),1.6),0,1); near=cv2.dilate(u,EL(41))*(1-cv2.dilate(u,EL(7)))*(r<1.17)
    O=[]
    for sig in (1.1,4.):                                             # through the doorway things move by themselves: only the nearest pictures; the ring: many
        A=0.; W_=0.
        for v in range(max(288,n-int(3*sig)),min(360,n+int(3*sig))+1):
            g=np.exp(-(v-n)**2/(2*sig*sig)); Q=warp(LM_(v),v,n); e=[float((L[...,j]-Q[...,j])[near>0].mean()) for j in range(3)]; A=A+g*(Q+np.array(e,np.float32)); W_+=g
        O.append(A/W_)
    F=lerp(O[0],O[1],ss(.80,.84,r)[...,None])
    # the hidden bulb: the two at 45 degrees left and right turned to the bottom, as much of them as is light
    B=[warp(src(n),n,n,s*np.pi/4) for s in(1,-1)]; dist=np.hypot(xx-x0,yy-y0-R)/R; rim=(dist>.15)&(dist<.185)&(r>.93)&(r<1.07); B=[b+np.array([float((F[...,j]-b[...,j])[rim].mean()) for j in range(3)],np.float32)*ss(.05,.13,dist)[...,None] for b in B]; b=np.minimum(B[0],B[1]) if n<312 else (B[0]+B[1])/2; F=lerp(F,b,(1-ss(.085,.155,dist))[...,None])
    m=w*(1-ss(1.185,1.225,r+.012*np.sin(xx*.23+n*.1)))*(yy>y0)*float(ss(293,299,n)); Q=lerp(C,np.clip(F,0,255),m[...,None]).clip(0,255)
    if save:
        os.makedirs("cc2",exist_ok=True); cv2.imwrite(f"cc2/{n:03d}.png",Q.round().astype(np.uint8)); X=cv2.imread(f"xcc0/{n:03d}.png"); X=X.astype(np.float32); s=X[104:952,48:528]; X[104:952,48:528]=s+(Q-C)*(m>0)[...,None]; cv2.imwrite(f"xcc/{n:03d}.png",X.clip(0,255).round().astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
    return C,Q
if __name__=="__main__":
    if sys.argv[1]=="look":
        o=[]
        for n in [int(v) for v in sys.argv[3].split(",")]: o.append(np.vstack([cv2.resize(p[340:560,120:360],None,fx=1.7,fy=1.7,interpolation=cv2.INTER_CUBIC) for p in one(n,False)]))
        cv2.imwrite(sys.argv[2],cv2.resize(np.hstack(o).clip(0,255).astype(np.uint8),None,fx=.8,fy=.8,interpolation=cv2.INTER_AREA),[1,92]); sys.exit()
    if not os.path.isdir("xcc0"): __import__("shutil").copytree("xcc","xcc0")
    from multiprocessing import Pool
    with Pool(4) as p: p.map(one,range(int(sys.argv[1]),int(sys.argv[2])))
