# plain.py : the two gold rings without lamps in the bends (pictures 168..184 and 184..206): their circles, measured -> plain.npy (picture, ring, x, y, outer radius, inner radius), plain.jpg
import sys;sys.path.insert(0,'/tmp/claude-0/s/336304574931/scratchpad/bw/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/'
A={168:(195,338,78),170:(187,335,87),172:(180,334,101),174:(171,336,118),176:(168,336,137),178:(163,337,167),180:(164,330,205),181:(158,330,240),182:(149,330,290),183:(145,328,352),184:(142,326,430)}
B={180:(141,329,45),184:(198,341,62),186:(227,346,70),188:(251,342,76),190:(271,338,84),192:(292,335,97),194:(313,337,114),196:(319,335,131),198:(320,335,155),200:(322,335,183),202:(335,330,232),204:(335,335,313),205:(336,336,372),206:(337,337,440)}
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
th=np.deg2rad(np.arange(0,360,3.));o=[]
def him(f):
    a=cv2.imread(D+f'bw/r2/stage/sn/{f:03d}.jpg')[662:1080,1288:1693,1];y,x=np.mgrid[0:848,0:480].astype(np.float32)
    return cv2.remap(a,((x+.5-77)/283*405-.5).astype(np.float32),((y+.5-358)/315*418-.5).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
for name,T in (('A',A),('B',B)):
    k=sorted(T)
    for f in range(k[0],k[-1]+1):
        a=cv2.imread(D+f'bw/r2/n/{f:03d}.png').astype(np.float32)/255;q=a[...,2]-a[...,0];V=a.max(-1);br=ss(-.22,-.02,q)*(1-ss(.62,.76,V));h=him(f);y0,x0=np.mgrid[0:848,0:480];ok0=((h<10)&~((y0>470)&(x0>120))).astype(np.float32)
        p=np.array([np.interp(f,k,[T[j][i] for j in k]) for i in range(3)]+[0.]);p[3]=p[2]*.86;best=(-9,p)
        for st in (4.,2.,1.):
            for rep in range(2):
                c=best[1]
                for dx in (-1,0,1):
                    for dy in (-1,0,1):
                        for dr in (-2,-1,0,1,2):
                            for di in (-1,0,1):
                                s=st*max(1,p[2]/160);z=c+np.array([dx*s,dy*s,dr*s*.7,(dr*.7+di)*s]);t=(z[2]-z[3])/z[2]
                                if not .05<t<.24:continue
                                def m(r):
                                    X=z[0]+r*np.cos(th);Y=z[1]+r*np.sin(th);i=(X>1)&(X<478)&(Y>1)&(Y<846);b=cv2.remap(br,X.astype(np.float32)[None],Y.astype(np.float32)[None],cv2.INTER_LINEAR)[0];w=cv2.remap(ok0,X.astype(np.float32)[None],Y.astype(np.float32)[None],cv2.INTER_LINEAR)[0]*i;return b,w
                                g=max(2.5,.022*z[2]);R=[m(z[3]+(z[2]-z[3])*u) for u in (.15,.4,.65,.9)];E=[m(z[2]+g),m(z[3]-g)]
                                num=sum((b*w).sum() for b,w in R)/4-.8*sum((b*w).sum() for b,w in E)/2;den=sum(w.sum() for b,w in R)/4+8;v=num/den+.02*t
                                if v>best[0]:best=(v,z)
        o.append((f,0 if name=='A' else 1,*best[1]));print(name,f,best[1].round(1),'%.3f'%best[0])
np.save('plain.npy',np.array(o));R=[]
for f,n,x,y,r,i in o:
    if f%2==0 and r>60:
        a=cv2.imread(D+f'bw/r2/n/{int(f):03d}.png');cv2.circle(a,(round(x),round(y)),round(r),(0,255,0),1,cv2.LINE_AA);cv2.circle(a,(round(x),round(y)),round(i),(0,255,255),1,cv2.LINE_AA);cv2.putText(a,str(int(f)),(6,30),0,1,(255,255,255),2);R.append(a[:620])
while len(R)%9:R.append(R[0]*0)
cv2.imwrite('plain.jpg',np.vstack([np.hstack(R[k:k+9]) for k in range(0,len(R),9)]),[1,85])
