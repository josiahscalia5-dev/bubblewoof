# giants.py : where the three big gold buttons of the laundry room are (picture, middle x y, radius, width/height), measured in the owner's video -> giants.npy, giants.jpg
import sys,json;D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/';sys.path.insert(0,D+'bw/pylib')
import cv2,numpy as np
S=2.;pic=lambda f:cv2.resize(cv2.imread(D+f'bw/r2/n/{f:03d}.png'),None,fx=S,fy=S,interpolation=cv2.INTER_CUBIC)
def him(f):
    a=cv2.imread(D+f'bw/r2/stage/sn/{f:03d}.jpg')[662:662+418,1288:1288+405,1];b=(77,358,283,315);y,x=np.mgrid[0:round(848*S),0:round(480*S)].astype(np.float32)
    return cv2.remap(a,(((x+.5)/S-b[0])/b[2]*405-.5).astype(np.float32),(((y+.5)/S-b[1])/b[3]*418-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
B=[{107:(240.5,379,30),110:(240.8,388.5,35.6),112:(241.3,396.5,40.3),114:(241.3,407,46),116:(241.4,421,53),118:(241,442,63),119:(240.5,457,70),120:(240,469,78),121:(240,491,88),122:(240,511,100)},
   {302:(240.3,376,36),304:(239.5,391.5,43),306:(240.2,407.5,51),308:(239.3,430,63),309:(239,448,71),310:(238.8,466,80)},
   {326:(240.7,380,33.5),328:(241.7,387,37.6),330:(240.5,397.8,43.5),331:(240,404,47.7),332:(241.3,409.5,51),333:(240.3,416,56.8),334:(239,430,63),335:(240,444,71)}]
th=np.linspace(0,2*np.pi,120,endpoint=False);RI=np.array([.80,.86,.92,.96]);RO=np.array([1.05,1.10,1.16])
def score(G,H,P,asp=1.):                     # P: n x 3
    def ring(rr):
        x=(P[:,0,None,None]+P[:,2,None,None]*asp*rr[None,:,None]*np.cos(th)[None,None])*S-.5;y=(P[:,1,None,None]+P[:,2,None,None]*rr[None,:,None]*np.sin(th)[None,None])*S-.5;sh=x.shape
        g=cv2.remap(G,x.reshape(len(P),-1).astype(np.float32),y.reshape(len(P),-1).astype(np.float32),cv2.INTER_LINEAR);h=cv2.remap(H,x.reshape(len(P),-1).astype(np.float32),y.reshape(len(P),-1).astype(np.float32),cv2.INTER_LINEAR);w=(h<12).astype(np.float32)
        return g.reshape(sh),w.reshape(sh)
    gi,wi=ring(RI);go,wo=ring(RO);w=wi.min(1)*wo.min(1);a=np.minimum(gi,.5).mean(1);b=np.clip(go,0,.5).mean(1);return ((a-b)*w).sum(1)/(w.sum(1)+6)
out=[]
for i,t in enumerate(B):
    ks=sorted(t);fs=list(range(ks[-1],{0:84,1:290,2:316}[i]-1,-1));prev=None;res={}
    for f in fs:
        a=pic(f).astype(np.float32)/255;G=cv2.GaussianBlur(a[...,2]-a[...,0],(0,0),.8);H=him(f)
        if ks[0]<=f<=ks[-1]:p=np.array([np.interp(f,ks,[t[k][j] for k in ks]) for j in range(3)])
        else:
            q0,q1=res[f+1],res[f+3] if f+3 in res else res[f+2];n=2 if f+3 in res else 1;s=(1/q0[2]-1/q1[2])/n;r=1/(1/q0[2]+s);k=(q0[1]-q1[1])/(q0[2]-q1[2]+1e-6);p=np.array([q0[0],q0[1]+np.clip(k,.6,2.2)*(r-q0[2]),r])
        best=None
        for step,span in ((1.2,3),(.5,3),(.2,3)):
            g=np.arange(-span,span+1)*step;c=p if best is None else best;P=np.array([(c[0]+x*.6,c[1]+y,c[2]+z) for x in g for y in g for z in g if c[2]+z>4]);v=score(G,H,P);j=int(v.argmax());best=P[j];bv=v[j]
        res[f]=best
        if f in (ks[0],ks[-1]) or f%4==0:print(i,f,best.round(1),'score %.3f'%bv)
    for f in sorted(res):out.append((i,f,*res[f]))
np.save('giants.npy',np.array(out));R=[]
for i,f,x,y,r in out:
    if int(f)%2==0:
        a=pic(int(f));cv2.circle(a,(round(x*S),round(y*S)),round(r*S),(80,255,80),1,cv2.LINE_AA);c=a[640:1100,300:660];cv2.putText(c,str(int(f)),(6,24),0,.8,(255,255,255),2);R.append(cv2.resize(c,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA))
R+= [R[0]*0]*((-len(R))%14);cv2.imwrite('giants.jpg',np.vstack([np.hstack(R[k:k+14]) for k in range(0,len(R),14)]),[1,90])
