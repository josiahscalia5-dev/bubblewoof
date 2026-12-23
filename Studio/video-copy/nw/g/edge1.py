# edge1.py : World 1 (film pictures 0..42, the camera hardly moves there): the river beyond the edges. Below: the picture once more, larger. Left and right: the fill-in model, calmed in time.
# Walls are only needed for picture 20 (x0/020.png). -> xc/NNN.png, xcc/NNN.png
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/edge0.py").read().split('\nif __name__')[0])
GY,GX=np.mgrid[-OY:CH-OY,-OX:CW-OX].astype(np.float32); base=lambda n:nocoin(n); S1=.745
def step1(n):
    o=[]
    for P in(cv2.imread(f"cc/{n:03d}.png").astype(np.float32),base(n)):
        L=cv2.remap(P,(VP1[0]+(GX-VP1[0])*S1).astype(np.float32),(VP1[1]+(GY-VP1[1])*S1).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101); E=np.pad(P,((OY,CH-OY-H),(OX,CW-OX-W),(0,0)),mode="edge"); w=smooth((GY-822)/25)[...,None]; o.append(lerp(E,L,w))
    E=o[0]; w=CH-576; M=((GX[w:]<1)|(GX[w:]>W-2)).astype(np.uint8)*(GY[w:]<846).astype(np.uint8); M=cv2.dilate(M,np.ones((3,3),np.uint8)); F=E.copy(); F[w:]=lerp(E[w:],lm(E[w:],M),M[...,None].astype(np.float32)); cv2.imwrite(f"x1/{n:03d}.png",F.clip(0,255).round().astype(np.uint8)); cv2.imwrite(f"x1/h{n:03d}.png",o[1].clip(0,255).round().astype(np.uint8)); return n
if __name__=="__main__":
    from concurrent.futures import ThreadPoolExecutor
    os.makedirs("x1",exist_ok=True); cv2.setNumThreads(1)
    with ThreadPoolExecutor(int(os.environ.get("P","2"))) as ex: list(ex.map(step1,range(43)))
    X=[cv2.imread(f"x1/{n:03d}.png").astype(np.float32) for n in range(43)]; Z=cv2.imread("x0/020.png").astype(np.float32); side=np.maximum(smooth((2-GX)/3),smooth((GX-W+3)/3))*(1-smooth((GY-822)/25)); up=1-smooth((GY-380)/40)
    for n in range(43):
        g=[(X[min(max(n+j,0),42)],w) for j,w in((-3,.08),(-2,.14),(-1,.18),(0,.20),(1,.18),(2,.14),(3,.08))]; A=sum(a*w for a,w in g); A=lerp(A,Z,up[...,None])
        for d,f in(("xcc",f"x1/{n:03d}.png"),("xc",f"x1/h{n:03d}.png")):
            P=cv2.imread(f).astype(np.float32); P=lerp(P,A,side[...,None]); t=(GY<1)[...,None]; P=np.where(t,Z,P); cv2.imwrite(f"{d}/{n:03d}.png",P.clip(0,255).round().astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
