# cc.py FROM TO [test] : the film pictures without him, calm from picture to picture: the filled water runs along with the real water around it -> cc/NNN.png (needs lm/, um/, g/wflow.npz)
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/um.py").read())
cv2.setNumThreads(1); os_=__import__("os"); C_=np.load("g/wflow.npz")["C"]; G=lambda P,s:cv2.GaussianBlur(P,(0,0),s); LK=os_.environ.get("LM","lm"); OUT=os_.environ.get("OUT","cc"); A=float(os_.environ.get("A",".3"))
X_,Y_=(xx-240)/240,(yy-620)/240; F_=[X_*0+1,X_,Y_,X_*X_,X_*Y_,Y_*Y_]
def coef(n):
    k=[(v,np.exp(-((v-n)/2.)**2/2)) for v in range(max(1,n-5),min(360,n+5)+1) if np.abs(C_[v]).sum()>0]; return sum(C_[v]*w for v,w in k)/sum(w for _,w in k)
def back(n): c=coef(n); return [(sum(f*c[i,j] for i,f in enumerate(F_))).astype(np.float32) for j in(0,1)]
def nice(u):                                                         # no holes, no crumbs
    u=cv2.morphologyEx(u,cv2.MORPH_CLOSE,EL(13)); n,l,s,_=cv2.connectedComponentsWithStats(u); k=np.array([1 if s[i,4]>=60 else 0 for i in range(n)],np.uint8); k[0]=0; return k[l]
def rb():
    if not hasattr(rb,"v"): q=dict(globals()); exec("\n".join(l for l in open("/tmp/claude-0/s/518830892029/scratchpad/nw/magic.py").read().split("# ---------- the giant soap bubble")[0].split("\n")[1:]),q); rb.v=q["rainbow"]()
    return rb.v
RB=float(os_.environ.get("RB","1"))
def run(a,b,save=True,hook=None):
    os_.makedirs(OUT,exist_ok=True); m=t=None
    for n in range(a,b):
        P=src(n); L=cv2.imread(f"{LK}/{n:03d}.png").astype(np.float32); u=nice((cv2.imread(f"um/{n:03d}.png",0)>0).astype(np.uint8)); w=np.clip(G(cv2.dilate(u,EL(5)).astype(np.float32),1.6),0,1)[...,None]; ml=G(L,13); tl=L-ml
        if n<=42 and RB>0: b=G((cutmask(n)>.5).astype(np.float32),15); wb=np.clip(smooth(b/.55)*RB,0,1)[...,None]; ml=lerp(ml,rb(),wb)              # the river's own row of colours goes through where he sat
        if t is None: m,T=ml,tl
        else: fx,fy=back(n); wt=cv2.remap(t,xx+fx,yy+fy,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT_101); m=m+(ml-m)*.3; T=(A*tl+(1-A)*wt)/np.sqrt(A*A+(1-A)**2)      # soft colours: calm; fine lines: run with the water, and new ones come slowly, always equally strong
        if n<=42: T=np.maximum(T,-15-.25*np.maximum(-T-15,0))              # rainbow water has light lines, no dark spots
        I=np.clip(m+T,0,255); t=lerp(tl,T,w); Q=lerp(P,I,w)
        if save: cv2.imwrite(f"{OUT}/{n:03d}.png",Q.clip(0,255).round().astype(np.uint8))
        if hook: hook(n,P,L,Q)
if __name__=="__main__": run(int(sys.argv[1]),int(sys.argv[2]))
