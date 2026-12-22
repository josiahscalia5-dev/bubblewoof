# follows the pink edge and the purple edge of the rainbow trail in every picture -> lines x = a + b*(y-700)
from importlib.machinery import SourceFileLoader
rl=SourceFileLoader('rl','rl.py').load_module();cv2,np=rl.cv2,rl.np
y,x=np.mgrid[0:424,0:240].astype(np.float32);x=x*2+1;y=y*2+1
P0=np.array([240-.215*248,-.215]);U0=np.array([240+.195*248,.195])
def masks(t):
    im=cv2.resize(cv2.imread(f'n/{t:03d}.png'),(240,424),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    h=cv2.cvtColor(im,cv2.COLOR_BGR2HSV);H,S,V=h[...,0],h[...,1],h[...,2]
    p=((H>322)&(H<353)&(S>.26)&(V>.5)).astype(np.float32);u=((H>262)&(H<312)&(S>.26)&(V>.55)).astype(np.float32)
    ok=(y>622)&(y<842);return p*ok,u*ok
def fit(w,line,win):
    for i in range(4):
        d=x-(line[0]+line[1]*(y-700));k=w*np.exp(-.5*(d/win)**2);s=k.sum()
        if s<40: return line,0.
        A=np.array([[k.sum(),(k*(y-700)).sum()],[(k*(y-700)).sum(),(k*(y-700)**2).sum()]])
        A+=np.diag([1.,s*300]);b=np.array([(k*x).sum()+1.*line[0],(k*x*(y-700)).sum()+s*300*line[1]])
        line=np.linalg.solve(A,b);win=max(win*.75,14)
    return line,float(s)
L=np.zeros((361,6))
for direction in (range(150,241),):
    pl,ul=P0.copy(),U0.copy()
    for t in direction:
        p,u=masks(t);a,sa=fit(p,pl,34);b,sb=fit(u,ul,34)
        if sa>60: pl=a
        if sb>60: ul=b
        L[t]=[*pl,*ul,sa,sb]
for t in range(361):
    if t<150 or t>240:
        p,u=masks(t);a,sa=fit(p,P0,26);b,sb=fit(u,U0,26);L[t]=[*a,*b,sa,sb]
np.save('trail_raw.npy',L);np.set_printoptions(precision=2,suppress=True,linewidth=150)
yy=700+(L[:,0]-L[:,2])/(L[:,3]-L[:,1]+1e-6)
print(np.c_[np.arange(361),L,yy][[10,50,100,132,145,155,165,172,176,181,184,187,190,194,197,200,203,206,209,212,215,219,224,230,240,250,257,265,275,290,310,340]])
r=[]
for t in (172,176,181,187,191,194,200,206,212,219):
    im=cv2.imread(f'n/{t:03d}.png')
    for a,b,c in((L[t,0],L[t,1],(0,0,0)),(L[t,2],L[t,3],(255,255,255))):
        cv2.line(im,(round(a+b*(560-700)),560),(round(a+b*(847-700)),847),c,2)
    r.append(cv2.resize(im[380:],None,fx=.62,fy=.62,interpolation=cv2.INTER_AREA))
cv2.imwrite('trail.jpg',np.vstack([np.hstack(r[:5]),np.hstack(r[5:])]),[1,88])
