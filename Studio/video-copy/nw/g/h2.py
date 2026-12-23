exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/w1c.py").read().split('if __name__=="__main__":\n    rb=')[0])
import time; o=[]; t=time.time()
def nice(u):                                                         # no holes, no crumbs
    u=cv2.morphologyEx(u,cv2.MORPH_CLOSE,EL(17)); n,l,s,_=cv2.connectedComponentsWithStats(u); 
    for i in range(1,n):
        if s[i,4]<60: u[l==i]=0
    return u
for n in(84,110,160,190,240,300,320,345):
    P=src(n); u=nice(U(n)); F=cv2.imread(f"lm/{n:03d}.png") if os.path.exists(f"lm/{n:03d}.png") else lama(P,u); h=lama_half(P,u); o.append(np.hstack([P,F,h])[336:])
print("%.1f s each"%((time.time()-t)/8)); o=[np.vstack(o[i::2]) for i in range(2)]; cv2.imwrite("g/h2.jpg",cv2.resize(np.hstack(o).clip(0,255).astype(np.uint8),None,fx=.66,fy=.66,interpolation=cv2.INTER_AREA),[1,88])
