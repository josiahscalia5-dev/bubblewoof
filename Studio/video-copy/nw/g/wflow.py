# wflow.py : how the water runs from film picture to film picture (measured beside him, a smooth rule for the place where he sits) -> wflow.npz: for picture n, where each point was in picture n-1
exec(open("/tmp/claude-0/s/518830892029/scratchpad/nw/g/um.py").read())
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1)
ST=4; YY,XX=np.mgrid[352:848:ST,0:480:ST].astype(np.float32); X,Y=(XX.ravel()-240)/240,(YY.ravel()-620)/240; F=np.stack([X*0+1,X,Y,X*X,X*Y,Y*Y],1)
def one(n):
    a,b=[cv2.cvtColor(np.clip(src(v),0,255).astype(np.uint8),cv2.COLOR_BGR2GRAY) for v in(n-1,n)]; d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); d.setFinestScale(1); f=d.calc(b,a,None); k=d.calc(a,b,None)
    back=cv2.remap(k,(xx+f[...,0]).astype(np.float32),(yy+f[...,1]).astype(np.float32),cv2.INTER_LINEAR); ok=(np.abs(back+f).max(2)<1.2)&(cv2.dilate(np.maximum(U(n),U(n-1)),EL(9))==0)
    g=cv2.GaussianBlur(b.astype(np.float32),(0,0),1.5); tex=cv2.GaussianBlur((g-cv2.GaussianBlur(g,(0,0),6))**2,(0,0),6); ok&=tex>4
    u=U(n)>0; dist=cv2.distanceTransform((~u).astype(np.uint8),cv2.DIST_L2,5); w=ok*np.exp(-(dist/110.)**2)*(yy>372); w=w[352:848:ST,0:480:ST].ravel(); v=f[352:848:ST,0:480:ST].reshape(-1,2)
    r=w.copy()
    for i in range(14):
        A=F*r[:,None]; c=np.linalg.solve(F.T@A+np.eye(6)*1e-2,A.T@v); e=np.hypot(*(F@c-v).T); s=np.median(e[w>.05])+.15; r=w/(1+(e/(1.5*s))**2)**2
    return n,c,float(np.median(e[w>.05])),float((w>.05).mean()),(F@c).reshape(YY.shape+(2,))
if __name__=="__main__":
    N=[n for n in range(1,43)]+[n for n in range(79,170)]+[n for n in range(185,361)]
    with ThreadPoolExecutor(3) as ex: R=list(ex.map(one,N))
    C=np.zeros((361,6,2)); 
    for n,c,e,q,_ in R: C[n]=c
    np.savez("g/wflow.npz",C=C)
    for n,c,e,q,g in R[::9]: print(n,"rest %.2f px"%e,"points %.2f"%q,"at his seat (240,640): %.1f %.1f"%tuple(g[(640-352)//ST,240//ST]),"above him (240,420): %.1f %.1f"%tuple(g[(420-352)//ST,240//ST]),"below (240,800): %.1f %.1f"%tuple(g[(800-352)//ST,240//ST]))
