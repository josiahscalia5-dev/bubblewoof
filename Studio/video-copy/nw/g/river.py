# river.py : numbers of the ride the game needs, all from the drawing code itself: far point, water, speed, the river's bends in the film's spinning part, the coins' ways
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/big.py").read().split('\nif __name__=="__main__" and len(args)')[0])
SEAT=(238.,640.); COINY=545.                                          # his bottom ; the middle of a coin at his place
WF=np.load("g/wflow.npz")["C"]
def flowat(n,x=238.,y=640.):
    X,Y=(x-240)/240,(y-620)/240; return np.array([1,X,Y,X*X,X*Y,Y*Y])@WF[int(np.clip(round(n),1,360))]
def eye(k):
    """the point everything comes from"""
    if k<KD: c=cen(k)
    elif k<K4: c=head(k)
    else: c=VP3
    x=film4(k)[0][0] if k>=K4 else 0; w=float(smooth((x-280)/14)); c=np.array(c)+(np.array([236.,300.])-np.array(c))*w; u=float(smooth((k-KEND+50)/45)); return c+(np.array([240.,262.])-c)*u
# ---------- the river in the spinning part, read off the film pictures (Studio: g/grid.jpg): its middle x at the heights y, and where the water ends above ----------
MID={206:[(640,238),(600,243),(560,268),(520,295),(480,305),(450,300),(420,285),(400,262),(385,215)],214:[(640,238),(600,268),(560,305),(520,332),(480,340),(450,328),(420,300),(400,262),(385,200)],222:[(640,238),(600,272),(560,310),(520,336),(480,346),(450,345),(420,325),(400,262),(390,215)],
 230:[(640,238),(600,285),(560,318),(520,342),(480,350),(450,345),(425,320),(405,250),(390,190)],238:[(640,238),(600,280),(560,318),(520,340),(480,342),(455,325),(430,285),(410,235),(395,190)],250:[(640,238),(600,282),(560,318),(520,335),(480,330),(455,300),(435,262),(415,215),(400,170)],
 262:[(640,238),(600,290),(560,312),(520,305),(480,275),(455,240),(435,205),(415,172),(400,155)],274:[(640,238),(600,275),(560,285),(520,270),(480,232),(455,205),(430,182),(400,172),(380,178)],284:[(640,238),(600,238),(560,225),(520,210),(480,200),(450,200),(420,205),(400,212)],296:[(640,238),(600,238),(560,237),(520,236),(480,235),(450,235),(420,234),(400,234)],360:[(640,238),(400,236)]}
TOP={206:[(-48,520),(60,482),(150,500),(195,455),(200,400),(130,366),(480,366),(528,400)],222:[(-48,560),(60,540),(100,548),(160,500),(215,455),(200,398),(130,372),(480,376),(528,400)],238:[(-48,590),(60,575),(100,565),(200,500),(245,470),(200,420),(150,396),(480,385),(528,400)],250:[(-48,585),(60,568),(130,540),(165,500),(180,440),(130,400),(150,392),(480,400),(528,410)],
 262:[(-48,600),(60,588),(120,558),(150,515),(170,470),(110,412),(150,404),(480,440),(528,450)],274:[(-48,610),(80,570),(130,500),(150,440),(140,380),(200,380),(480,455),(528,470)],284:[(-48,600),(60,530),(90,480),(130,440),(170,398),(260,398),(340,490),(400,500),(480,560),(528,590)],296:[(-48,630),(60,560),(90,500),(120,450),(170,405),(300,405),(380,470),(420,520),(470,570),(528,610)],
 316:[(-48,600),(50,512),(100,480),(130,452),(350,452),(370,470),(430,512),(480,550),(528,590)],344:[(-48,570),(60,512),(100,496),(400,494),(440,512),(480,540),(528,570)],360:[(-48,570),(60,515),(100,502),(400,500),(440,515),(480,540),(528,570)]}
def around(T,n):
    ks=sorted(T); i=int(np.clip(np.searchsorted(ks,n)-1,0,len(ks)-2)); a,b=ks[i],ks[i+1]; return T[a],T[b],float(np.clip((n-a)/(b-a),0,1))
def midx(n,y):
    a,b,w=around(MID,n); f=lambda t:np.interp(y,[p[0] for p in t][::-1],[p[1] for p in t][::-1]); return float(f(a)*(1-w)+f(b)*w)
def water(k):
    """1 = river (there his wave may be seen), on the whole sheet"""
    if k<KD: c=cen(k); dx,dy=xx-c[0],yy-c[1]; zw,zr=z_wall(dx,dy),z_river(dx,dy); return (smooth((zr/np.maximum(zw,1)-.94)/.14)*(dy>4)).astype(np.float32)
    if k<K4-4: c=head(k); zw,zr=zpur(xx-c[0],yy-c[1]); return (smooth((zr/zw-.86)/.16)*(yy>c[1]+4)).astype(np.float32)
    n=film4(k)[0][0]; a,b,w=around(TOP,n); f=lambda t:np.interp(xx[0],[p[0] for p in sorted(t)],[p[1] for p in sorted(t)]); e=f(a)*(1-w)+f(b)*w; e=cv2.GaussianBlur(e[None].astype(np.float32),(0,0),9)[0]; return smooth((yy-e[None]+4)/14).astype(np.float32)
# ---------- how far he has come (as 1/size, the measure the coins' ways need) ----------
def _far():
    o=[0.]
    for k in range(0,KEND+80):
        if k<KD: s=X(k+1)-X(k)
        elif k<K4: s=Dp(k+1)-Dp(k)
        else: n=film4(min(k,KEND))[0][0]; v=np.hypot(*flowat(n)); s=max(v,0)/(340*560.) if k<KEND else 0
        o.append(o[-1]+s)
    return np.array(o)
FAR=_far(); go=lambda k:float(np.interp(k,np.arange(len(FAR)),FAR))
def way(kc,x,h):
    """a coin that he can take at picture kc, x beside the middle, h over the water: for every picture its place, nearness, lean, size"""
    first=max(0,int(np.ceil(kc-(75 if kc<KD else 60)))); first=max(first,KP-8) if kc>KP else first; w=[]
    for k in range(first,int(np.ceil(kc))+26):
        f=1/max(1+(go(kc)-go(k))*560,.12); e=eye(min(k,KEND)); y=e[1]+(SEAT[1]-e[1])*f
        if K4-14<k: n=film4(min(max(k,KG[1]),KEND))[0][0]; s=float(smooth((k-K4+14)/14)); mx=midx(n,y) if f<=1 else SEAT[0]+(SEAT[0]-midx(n,600.))*(f-1)*2.2; m0=e[0]+(SEAT[0]-e[0])*f; cx=m0+(mx-m0)*s
        else: cx=e[0]+(SEAT[0]-e[0])*f
        w+= [round((cx+x*f)*4),round((y-(SEAT[1]-COINY+h)*f)*4),round(f*1000),0,round(71.7*f*10)]
        if f>3.2: break
    return [first,w]
if __name__=="__main__":
    print("speed per picture x1e6:",{k:round((go(k+1)-go(k))*1e6,1) for k in range(0,KEND,30)}); print("eye",{k:eye(k).round(0).tolist() for k in range(0,KEND+1,60)}); print("flow at his seat",{n:flowat(n).round(1).tolist() for n in (10,30,90,110,130,150,190,200,210,230,260,280,290,300,310,320,330,340,350,358)})
