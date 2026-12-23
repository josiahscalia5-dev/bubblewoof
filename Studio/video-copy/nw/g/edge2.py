# edge2.py [look OUT.jpg n,n,..] : World 1 (film pictures 0..42): the river beyond the film's lower edge and its two sides once more, without a straight line across the water: the film's own picture ends along a way through the ripples where it
#   and its larger copy are most alike (cheapest way, near the way of the picture before), not along a straight edge. The colours still change over a wide way. Upper part (above row 380) as edge1.py made it. -> xc/NNN.png, xcc/NNN.png (before: xc0_/, xcc0_/)
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/edge1.py").read().split('\nif __name__')[0])
YA=786; YB=845; XB=46
def copy(n):
    C=cv2.imread(f"cc/{n:03d}.png").astype(np.float32); return cv2.remap(C,(VP1[0]+(GX-VP1[0])*S1).astype(np.float32),(VP1[1]+(GY-VP1[1])*S1).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
def cheapest(c):
    """c[row,column] = how much the two pictures differ: the way from the first to the last column"""
    h,w=c.shape; A=c[:,0].copy(); B=np.zeros((h,w),np.int16); k=np.arange(-2,3); pay=np.abs(k)*5.
    for x in range(1,w):
        q=np.stack([np.pad(A,2,constant_values=1e9)[2+j:2+j+h]+pay[i] for i,j in enumerate(k)]); b=q.argmin(0); A=q[b,np.arange(h)]+c[:,x]; B[:,x]=k[b]
    y=int(A.argmin()); o=np.zeros(w,np.float32)
    for x in range(w-1,-1,-1): o[x]=y; y=y+(B[y,x] if x else 0)
    return cv2.GaussianBlur(o[None],(0,0),2.)[0]
def way(n,prev):
    """rows where the film's picture ends below, columns where it ends left and right (for the rows 0..H-1)"""
    E=base(n).astype(np.float32); L=copy(n)[OY:OY+H,OX:OX+W]; d=cv2.GaussianBlur(np.abs(E-L).sum(2)+.6*np.abs(cv2.Laplacian(E,cv2.CV_32F,ksize=3)-cv2.Laplacian(L,cv2.CV_32F,ksize=3)).sum(2),(0,0),2.2); o=[]
    for i,(q,first,mid) in enumerate(((d[YA:YB+1],YA,(YA+YB)/2+6),(d[330:,2:XB].T,2,12),(d[330:,W-XB:W-2].T,W-XB,W-13))):
        r=first+np.arange(q.shape[0],dtype=np.float32); c=q+.10*np.abs(r-mid)[:,None]
        if prev is not None: c=c+2.2*np.abs(r[:,None]-prev[i][None,:])
        o.append(first+cheapest(c))
    return o
def soft(E,L,yw,n=6):
    """the way for the fine lines, wider and wider for the soft colours"""
    p=lambda a:cv2.copyMakeBorder(a,BD,BD,BD,BD,cv2.BORDER_REFLECT_101); col=lambda v:np.pad(v,(OY+330,CH-OY-H),mode="edge")[:,None]
    Y=np.pad(yw[0],(OX,CW-OX-W),mode="edge")[None]; m=(1-smooth((GY-Y+4)/8.))*smooth((GX-col(yw[1])+3)/6.)*(1-smooth((GX-col(yw[2])+3)/6.)); E,L,m=p(E),p(L),p(m.astype(np.float32)); ge,gl,gm=[E],[L],[m]
    for i in range(n): ge.append(cv2.pyrDown(ge[-1])); gl.append(cv2.pyrDown(gl[-1])); gm.append(cv2.pyrDown(gm[-1]))
    o=gl[-1]*(1-gm[-1][...,None])+ge[-1]*gm[-1][...,None]
    for i in range(n-1,-1,-1):
        z=(ge[i].shape[1],ge[i].shape[0]); a=ge[i]-cv2.pyrUp(ge[i+1],dstsize=z); b=gl[i]-cv2.pyrUp(gl[i+1],dstsize=z); w=gm[i][...,None]; o=cv2.pyrUp(o,dstsize=z)+b*(1-w)+a*w
    return o[BD:-BD,BD:-BD]
def one2(a,save=True):
    n,yw=a; cv2.setNumThreads(1); L=copy(n); r=[]; part=smooth((GY-380)/40.)[...,None]
    for d,P in(("xcc",cv2.imread(f"cc/{n:03d}.png").astype(np.float32)),("xc",base(n).astype(np.float32))):
        E0=cv2.imread(f"{d}0_/{n:03d}.png").astype(np.float32); E=np.pad(P,((OY,CH-OY-H),(OX,CW-OX-W),(0,0)),mode="edge"); F=lerp(E0,soft(E,L,yw),part); r.append(F)
        if save: cv2.imwrite(f"{d}/{n:03d}.png",F.clip(0,255).round().astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
    return r[0],cv2.imread(f"xcc0_/{n:03d}.png").astype(np.float32)
def ways():
    o=[]; p=None
    for n in range(43): p=way(n,p); o.append(p)
    return o
if __name__=="__main__":
    import shutil
    for d in("xc","xcc"):
        if not os.path.isdir(d+"0_"):
            os.makedirs(d+"0_")
            for n in range(43): shutil.copy(f"{d}/{n:03d}.png",f"{d}0_/{n:03d}.png")
    Wy=ways(); print("below, left, right:",[[(int(Wy[n][i].min()),int(Wy[n][i].max())) for n in range(0,43,14)] for i in range(3)],"change from picture to picture",[round(float(np.mean([np.abs(Wy[j+1][i]-Wy[j][i]).mean() for j in range(42)])),2) for i in range(3)])
    if len(sys.argv)>1 and sys.argv[1]=="look":
        o=[]
        for n in [int(v) for v in sys.argv[3].split(",")]: a,b=one2((n,Wy[n]),False); o.append(np.vstack([q[OY+380:OY+912] for q in(b,a)]))
        cv2.imwrite(sys.argv[2],np.hstack(o).clip(0,255).astype(np.uint8),[1,93]); sys.exit()
    from multiprocessing import Pool
    with Pool(4) as p: p.map(one2,list(enumerate(Wy)))
