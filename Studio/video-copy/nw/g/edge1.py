# edge1.py : World 1 (film pictures 0..42, the camera hardly moves there): the river beyond the edges = the picture without him once more, larger (all lines run to the far point, so they go on by themselves).
# Blended in bands (Burt & Adelson): the colours over a wide way, the fine lines of the water over a narrow one, so neither an edge nor a blurred line shows. Walls are only needed for picture 20 (x0/020.png). -> xc/NNN.png (with him), xcc/NNN.png (clean)
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/edge0.py").read().split('\nif __name__')[0])
GY,GX=np.mgrid[-OY:CH-OY,-OX:CW-OX].astype(np.float32); base=lambda n:nocoin(n); S1=.745; BD=192
def bands(E,L,m,n=6):
    """E where m is 1, L elsewhere"""
    p=lambda a:cv2.copyMakeBorder(a,BD,BD,BD,BD,cv2.BORDER_REFLECT_101); E,L,m=p(E),p(L),p(m); ge,gl,gm=[E],[L],[m]
    for i in range(n): ge.append(cv2.pyrDown(ge[-1])); gl.append(cv2.pyrDown(gl[-1])); gm.append(cv2.pyrDown(gm[-1]))
    o=gl[-1]*(1-gm[-1][...,None])+ge[-1]*gm[-1][...,None]
    for i in range(n-1,-1,-1):
        z=(ge[i].shape[1],ge[i].shape[0]); a=ge[i]-cv2.pyrUp(ge[i+1],dstsize=z); b=gl[i]-cv2.pyrUp(gl[i+1],dstsize=z); w=gm[i][...,None]; o=cv2.pyrUp(o,dstsize=z)+b*(1-w)+a*w
    return o[BD:-BD,BD:-BD]
def one1(n):
    cv2.setNumThreads(1); C=cv2.imread(f"cc/{n:03d}.png").astype(np.float32); H_=base(n).astype(np.float32); L=cv2.remap(C,(VP1[0]+(GX-VP1[0])*S1).astype(np.float32),(VP1[1]+(GY-VP1[1])*S1).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
    m=((GX>=3)&(GX<W-3)&(GY<H-5)).astype(np.float32); side=np.maximum(smooth((2-GX)/3),smooth((GX-W+3)/3)); up=1-smooth((GY-380)/40)
    for d,P in(("xcc",C),("xc",H_)):
        E=np.pad(P,((OY,CH-OY-H),(OX,CW-OX-W),(0,0)),mode="edge"); F=bands(E,L,m); F=lerp(E,F,smooth((GY-340)/60)[...,None]); T=lerp(E,Z,side[...,None]); F=lerp(F,T,up[...,None]); F=np.where((GY<1)[...,None],Z,F); cv2.imwrite(f"{d}/{n:03d}.png",F.clip(0,255).round().astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
Z=cv2.imread("x0/020.png").astype(np.float32)
if __name__=="__main__":
    from multiprocessing import Pool
    with Pool(int(os.environ.get("P","4"))) as p: p.map(one1,range(43))
