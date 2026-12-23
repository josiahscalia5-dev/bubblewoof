# cc.py FROM TO [test] : the film pictures without him, calm from picture to picture: the filled water runs along with the real water around it -> cc/NNN.png (needs lm/, um/, g/wflow.npz)
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/um.py").read())
cv2.setNumThreads(1); os_=__import__("os"); C_=np.load("g/wflow.npz")["C"]; G=lambda P,s:cv2.GaussianBlur(P,(0,0),s); LK=os_.environ.get("LM","lm"); OUT=os_.environ.get("OUT","cc"); A=float(os_.environ.get("A",".22"))
X_,Y_=(xx-240)/240,(yy-620)/240; F_=[X_*0+1,X_,Y_,X_*X_,X_*Y_,Y_*Y_]
def coef(n):
    k=[(v,np.exp(-((v-n)/2.)**2/2)) for v in range(max(1,n-5),min(360,n+5)+1) if np.abs(C_[v]).sum()>0]; return sum(C_[v]*w for v,w in k)/sum(w for _,w in k)
def back(n): c=coef(n); return [(sum(f*c[i,j] for i,f in enumerate(F_))).astype(np.float32) for j in(0,1)]
def nice(u):                                                         # no holes, no crumbs
    u=cv2.morphologyEx(u,cv2.MORPH_CLOSE,EL(13)); n,l,s,_=cv2.connectedComponentsWithStats(u); k=np.array([1 if s[i,4]>=60 else 0 for i in range(n)],np.uint8); k[0]=0; return k[l]
lum=lambda t:np.abs(t).mean(2)
def run(a,b,save=True,hook=None):
    os_.makedirs(OUT,exist_ok=True); m=t=None
    for n in range(a,b):
        P=src(n); L=cv2.imread(f"{LK}/{n:03d}.png").astype(np.float32); u=nice((cv2.imread(f"um/{n:03d}.png",0)>0).astype(np.uint8)); w=np.clip(G(cv2.dilate(u,EL(5)).astype(np.float32),1.6),0,1)[...,None]; ml=G(L,13); tl=L-ml
        near=((cv2.dilate(u,EL(121))>0)&(cv2.dilate(u,EL(15))==0)&(yy>380)); lu=lambda q:q.mean(2); s_=lu(tl)
        v=s_[near]; col=(tl[near]*v[:,None]).sum(0)/(v*v).sum() if near.sum()>2000 else np.ones(3); cv_=col if t is None else cv_+(col-cv_)*.2        # what colour the light lines of this water have
        if t is None: m,T=ml,s_
        else:
            fx,fy=back(n); wt=cv2.remap(t,xx+fx,yy+fy,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT_101); m=m+(ml-m)*.25; T=(A*s_+(1-A)*wt)/np.sqrt(A*A+(1-A)**2)
        # as strong as the real water beside it, at the same height
        o=((cv2.dilate(u,EL(15))==0)&(yy>380)).astype(np.float32); k=101; no=cv2.blur(o,(481,41)); num=cv2.blur(np.abs(s_)*o,(481,41))/np.maximum(no,.02); den=cv2.blur(np.abs(T),(k,31)); g=np.where(no>.03,np.clip(num/np.maximum(den,1),.7,1.4),1.)
        T=T*G(g.astype(np.float32),12); I=np.clip(m+T[...,None]*cv_.astype(np.float32),0,255); t=lerp(s_,T,w[...,0]); Q=lerp(P,I,w)
        if save: cv2.imwrite(f"{OUT}/{n:03d}.png",Q.clip(0,255).round().astype(np.uint8))
        if hook: hook(n,P,L,Q)
if __name__=="__main__": run(int(sys.argv[1]),int(sys.argv[2]))
