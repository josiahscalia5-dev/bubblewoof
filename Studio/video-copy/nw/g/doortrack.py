# doortrack.py : where the round door is in every film picture 286..360: circle through its light bulbs (x, y, radius) -> g/doorway.json ; doortrack.jpg to look at
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/um.py").read()); import json
def bulbs(n):
    P=src(n); w=(P.min(2)>200)|((P[...,2]>250)&(P[...,1]>238)&(P[...,0]>165)); w[:,:]&=(cutmask(n)<.02); m=cv2.morphologyEx(w.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); c,l,st,ce=cv2.connectedComponentsWithStats(m,8); return np.array([ce[i] for i in range(1,c) if 12<=st[i,4]<=420 and .55<st[i,2]/st[i,3]<1.8 and ce[i][1]<560])
def circle(p): A=np.c_[2*p,np.ones(len(p))]; s=np.linalg.lstsq(A,(p**2).sum(1),rcond=None)[0]; return s[0],s[1],np.sqrt(s[2]+s[0]**2+s[1]**2)
def fit(p,g,rng):
    best=None; k=len(p)
    for _ in range(4000):
        q=p[rng.choice(k,3,replace=False)]
        try: x,y,r=circle(q)
        except Exception: continue
        if not(abs(x-g[0])<22 and abs(y-g[1])<26 and abs(r-g[2])<.16*g[2]): continue
        e=np.abs(np.hypot(p[:,0]-x,p[:,1]-y)-r); i=e<.022*r
        if best is None or (i.sum(),-e[i].mean())>best[0]: best=((i.sum(),-e[i].mean()),i)
    i=best[1]; return circle(p[i]),i
if __name__=="__main__":
    rng=np.random.default_rng(1); g=(240,262,178); D={}; show=[]
    for n in range(360,285,-1):
        p=bulbs(n); g,i=fit(p,g,rng); D[n]=[round(float(v),2) for v in g]+[int(i.sum())]
        if n%9==0:
            V=np.ascontiguousarray(src(n).clip(0,255).astype(np.uint8))
            for q in p[i]: cv2.circle(V,tuple(int(v) for v in q),9,(0,255,0),2)
            cv2.circle(V,(int(g[0]),int(g[1])),int(g[2]),(255,0,255),1); cv2.putText(V,str(n),(6,30),0,.9,(255,255,255),2); show.append(V[40:560])
    json.dump(D,open("g/doorway.json","w")); print({k:v for k,v in D.items() if k%6==0}); cv2.imwrite("g/doortrack.jpg",cv2.resize(np.hstack(show),None,fx=.55,fy=.55,interpolation=cv2.INTER_AREA))
