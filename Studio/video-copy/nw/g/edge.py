# edge.py A B : film pictures A..B-1 (one unbroken piece) with what lies beyond their edges (x -48..528, y -104..1016). It comes from the pictures before and after: what is outside now
# was or will be inside. Movement is measured near the edge and goes on outwards. -> xc/NNN.png (with him), xcc/NNN.png (without him); needs x0/A.png, cc/
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/um.py").read())
import os
cv2.setNumThreads(1); OX,OY,CW,CH=48,104,576,1120; GY,GX=np.mgrid[-OY:CH-OY,-OX:CW-OX].astype(np.float32); NS=32; ny,nx=np.mgrid[-OY:CH-OY+NS:NS,-OX:CW-OX+NS:NS].astype(np.float32)
A,B=int(sys.argv[1]),int(sys.argv[2]); g8_=lambda P:cv2.cvtColor(np.clip(P,0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY)
base=lambda n:(nocoin(n) if n<=42 else pic(n))
bx,by=np.clip(nx,34,W-34),np.clip(ny,34,H-34); out=(nx<8)|(nx>W-8)|(ny<8)|(ny>H-8); P0=np.stack([nx[out],ny[out]],1); B0=np.stack([bx[out],by[out]],1)
sy,sx=np.mgrid[6:H:12,6:W:12]; Q0=np.stack([sx.ravel(),sy.ravel()],1).astype(np.float32); band=(Q0[:,0]<150)|(Q0[:,0]>W-150)|(Q0[:,1]<150)|(Q0[:,1]>H-150); Q0=Q0[band]
D2=((B0[:,None]-Q0[None])**2).sum(2); WG=np.exp(-D2/(2*62.**2)); WG[WG<.004]=0
def flow(a,b):
    """for the points outside picture b: where they were in picture a (measured inside near the edge, goes on outwards in a straight line)"""
    ga,gb=g8_(base(a)),g8_(base(b)); d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f=d.calc(gb,ga,None); r=d.calc(ga,gb,None); back=cv2.remap(r,xx+f[...,0],yy+f[...,1],cv2.INTER_LINEAR); err=np.abs(back+f).max(2); bad=cv2.dilate(np.maximum(his(a),his(b)),EL(9))>0
    q=gb.astype(np.float32); tex=cv2.blur((q-cv2.GaussianBlur(q,(0,0),5))**2,(13,13)); w=(np.exp(-(err/1.2)**2)*np.clip(tex/12,0,1)*(~bad))[Q0[:,1].astype(int),Q0[:,0].astype(int)]; v=f[Q0[:,1].astype(int),Q0[:,0].astype(int)]
    W_=(WG*w[None]).astype(np.float32); r_=np.ones_like(W_)
    for it in range(4):
        k=W_*r_+1e-9; s=k.sum(1); mq=(k@Q0)/s[:,None]; mv=(k@v)/s[:,None]; X=Q0[None]-mq[:,None]; V=v[None]-mv[:,None]; C=np.einsum("ij,ija,ijb->iab",k,X,X)/s[:,None,None]+np.eye(2)*160.; M=np.einsum("ij,ija,ijb->iab",k,X,V)/s[:,None,None]; J=np.linalg.solve(C,M); e=np.linalg.norm(V-np.einsum("ija,iab->ijb",X,J),axis=2); md=np.sqrt((k*e*e).sum(1)/s)[:,None]*.9+.25; r_=1/(1+(e/(1.6*md))**2)**2
    o=mv+np.einsum("ia,iab->ib",P0-mq,J); F=np.zeros(nx.shape+(2,),np.float32); F[out]=o; return F
def up(F): return cv2.resize(F,(F.shape[1]*NS,F.shape[0]*NS),interpolation=cv2.INTER_LINEAR)
def full(F):
    M=np.float32([[1/NS,0,OX/NS],[0,1/NS,OY/NS]]); return cv2.remap(F,(GX+OX)/NS,(GY+OY)/NS,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
_fs=5+27*smooth((GY-540)/70); inside=np.minimum(np.minimum(smooth((GX-1)/_fs),smooth((W-2-GX)/_fs)),np.minimum(smooth((GY-1)/5),smooth((H-2-GY)/46)))[...,None].astype(np.float32)      # running water changes over softly, walls quickly
def put(P,E):
    """film picture P into the wide picture E, with a soft edge"""
    I=cv2.copyMakeBorder(P,OY,OY,OX,OX,cv2.BORDER_REPLICATE)[:CH] if False else np.pad(P,((OY,CH-OY-H),(OX,CW-OX-W),(0,0)),mode="edge"); return E+(I-E)*inside
def carry(E,F): return cv2.remap(E,GX+OX+F[...,0],GY+OY+F[...,1],cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
def low1(E,P):
    """World 1 below and beside the picture: its slow water does not get there by itself, so the lowest strip comes once more, larger: all stripes run on along their own lines"""
    s=.80; S=cv2.remap(P,(VP1[0]+(GX-VP1[0])*s).astype(np.float32),(VP1[1]+(GY-VP1[1])*s).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101); side=np.maximum(smooth((GX-W+2)/18),smooth((-GX+2)/18))*smooth((GY-560)/60); return lerp(E,S,np.maximum(smooth((GY-838)/30),side)[...,None])
if __name__=="__main__":
    from concurrent.futures import ThreadPoolExecutor
    for d in("xc","xcc"): os.makedirs(d,exist_ok=True)
    if os.path.exists(f"g/edge_{A}.npz") and os.environ.get("AGAIN"): q=np.load(f"g/edge_{A}.npz"); Fb,Ff=list(q["b"]),list(q["f"])
    else:
        with ThreadPoolExecutor(int(os.environ.get("P","2"))) as ex: Fb=list(ex.map(lambda n:flow(n-1,n),range(A+1,B))); Ff=list(ex.map(lambda n:flow(n+1,n),range(A,B-1))) if A>=184 else list(Fb)
        sm=lambda L:[sum(L[min(max(i+j,0),len(L)-1)]*w for j,w in((-2,.12),(-1,.23),(0,.30),(1,.23),(2,.12))) for i in range(len(L))]; Fb,Ff=sm(Fb),sm(Ff); np.savez(f"g/edge_{A}.npz",b=np.stack(Fb).astype(np.float32),f=np.stack(Ff).astype(np.float32))
    E0=cv2.imread(f"x0/{A:03d}.png").astype(np.float32); N=B-A; C=lambda n:cv2.imread(f"cc/{n:03d}.png").astype(np.float32); fw=[]; e=(put(C(A),E0),put(base(A),E0))
    fw.append(e)
    for n in range(A+1,B): F=full(Fb[n-A-1]); e=(put(C(n),carry(e[0],F)),put(base(n),carry(e[1],F))); fw.append(tuple(np.clip(v,0,255).astype(np.uint8) for v in e))
    if A>=184:                                                       # the turning drum: on some sides things come in from outside; there the pictures after it know better
        e=fw[-1]; e=tuple(v.astype(np.float32) for v in e); bw=[e]
        for n in range(B-2,A-1,-1): F=full(Ff[n-A]); e=(put(C(n),carry(e[0],F)),put(base(n),carry(e[1],F))); bw.append(tuple(np.clip(v,0,255).astype(np.uint8) for v in e))
        bw=bw[::-1]
    qx,qy=GX-np.clip(GX,0,W-1),GY-np.clip(GY,0,H-1); ql=np.hypot(qx,qy)+1e-3
    for n in range(A,B):
        o=[v.astype(np.float32) for v in fw[n-A]]
        if A>=184 and 0<n-A<N-1:
            F=full(Fb[n-A-1]); go=-(F[...,0]*qx+F[...,1]*qy)/ql; go=cv2.GaussianBlur(np.where(inside[...,0]>0,0,go),(0,0),14)/np.maximum(cv2.GaussianBlur((inside[...,0]<=0).astype(np.float32),(0,0),14),.05); w=smooth((go+1.0)/3.0)[...,None].astype(np.float32); o=[lerp(b.astype(np.float32),a,w) for a,b in zip(o,bw[n-A])]
        if n<=42: o=[low1(o[0],C(n)),low1(o[1],base(n))]
        for d,v in zip(("xcc","xc"),o): cv2.imwrite(f"{d}/{n:03d}.png",v.clip(0,255).round().astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1])
