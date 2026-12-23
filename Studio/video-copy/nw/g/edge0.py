# edge0.py : the first picture of each piece of the film, drawn on beyond its edges (x -48..528, y -104..1016) by the free fill-in model -> x0/NNN.png
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/again.py").read().split('\nif __name__')[0])
OX,OY=48,104; CW,CH=576,1120
def lm(I,M):
    """I 576x576, M 1 = fill; at 512x512"""
    i=cv2.resize(I,(512,512),interpolation=cv2.INTER_AREA); m=(cv2.resize(M.astype(np.float32),(512,512),interpolation=cv2.INTER_AREA)>.01).astype(np.float32); x=np.clip(i[...,::-1],0,255).transpose(2,0,1)[None].astype(np.float32)/255
    y=LM.run(None,{"image":x*(1-m[None,None]),"mask":m[None,None]})[0][0].transpose(1,2,0)[...,::-1]; y=y*255 if y.max()<=2 else y; y=np.ascontiguousarray(y).astype(np.float32); y=cv2.resize(SR.run(None,{sn:np.clip(y[...,::-1],0,255).transpose(2,0,1)[None]/255})[0][0].transpose(1,2,0)[...,::-1]*255,(576,576),interpolation=cv2.INTER_AREA); return y
def outpaint(P):
    E=np.zeros((CH,CW,3),np.float32); E[OY:OY+848,OX:OX+480]=P; M=np.ones((CH,CW),np.uint8); M[OY+3:OY+845,OX+3:OX+477]=0; a=lm(E[:576],M[:576]); b=lm(E[CH-576:],M[CH-576:]); F=np.zeros_like(E); F[:576]=a; F[CH-576:]=b; h=np.clip((np.arange(CH)-(CH-576))/(576*2-CH),0,1)[:,None,None]; F[CH-576:576]=(a[CH-576:]*(1-h[CH-576:576])+b[:576-(CH-576)]*h[CH-576:576]); w=cv2.GaussianBlur(M.astype(np.float32),(0,0),1.2)[...,None]; return lerp(E,F,w)
if __name__=="__main__":
    os.makedirs("x0",exist_ok=True); o=[]
    for n in(20,78,184,360): P=cv2.imread(f"cc/{n:03d}.png") if os.path.exists(f"cc/{n:03d}.png") else cv2.imread(f"lm/{n:03d}.png"); Q=outpaint(P.astype(np.float32)); cv2.imwrite(f"x0/{n:03d}.png",Q.clip(0,255).round().astype(np.uint8)); o.append(Q)
    V=np.hstack(o).clip(0,255).astype(np.uint8).copy()
    for i in range(4): cv2.rectangle(V,(i*576+OX,OY),(i*576+OX+480,OY+848),(255,255,255),1)
    cv2.imwrite("g/x0.jpg",V,[1,88])
