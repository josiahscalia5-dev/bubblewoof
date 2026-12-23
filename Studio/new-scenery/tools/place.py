# place.py wash|rinse|spin out.png : the place for the painter: the same drum (hall.py), the owner's own water slide of World 2 in exactly the same spot and only in another colour, the round door far ahead that already glows in the colour of the next world, his exact pixels and rainbow
import sys;exec(open('/tmp/claude-0/s/518830892029/scratchpad/scene/hall.py').read().split("if __name__=='__main__':")[0])
NEXT=dict(wash=(255,214,120),rinse=(215,95,130),spin=(120,205,255))            # the light behind the far door: blue, then violet, then warm gold
def slide(kind):
    g=(a@np.array([.114,.587,.299],np.float32));white=np.clip((a[...,2]-55)/150,0,1)                       # how white a point of the water is (blue water has no red)
    c={'wash':((168,176,20),(255,252,246)),'rinse':((196,132,14),(255,250,240)),'spin':((205,96,70),(255,240,240))}[kind];lo,hi=(np.array(v,np.float32) for v in c);lum=np.clip(g/118,.62,1.35)[...,None];q=lo*lum*(1-white[...,None])+hi*white[...,None]
    half=.115+.95*(y-.49);m=ss(half+.010,half-.010,np.abs(x-.5))*ss(.500,.520,y)
    top=q[int(.525*H):int(.60*H)].reshape(-1,3).mean(0);z=np.array(NEXT[kind],np.float32);f=ss(.40,.52,y)[...,None];far=(z*(1-f)+top*f)*(1+.06*np.sin(y*H/5.+3*np.sin(x*40)))[...,None];mf=ss(half+.008,half-.008,np.abs(x-.5))*ss(.388,.394,y)
    return q,m[...,None],far,mf[...,None]
def door(p,cx,cy,ri,light,glow=.30):                    # the machine's own round door ring, inner radius ri (part of the width)
    R=np.hypot(x-cx,(y-cy)*H/W);inn=ss(ri+.003,ri-.003,R)[...,None];p=p*(1-inn)+light*inn;b=(np.exp(-(np.clip(R-ri*1.32,0,9)/(ri*.9))**2)*(1-inn[...,0])*glow)[...,None];p=p+(np.array(light if np.ndim(light)==1 else (255,240,220),np.float32)-p)*b
    rg=cv2.imread(S+'paint/refs/ring.png',-1).astype(np.float32);m=ri*W/528;rg[...,:3]*=rg[...,3:]/255;z=cv2.warpAffine(rg,np.array([[m,0,cx*W-750*m],[0,m,cy*H-750*m]],np.float32),(W,H),flags=cv2.INTER_AREA);al=z[...,3:]/255;st=z[...,:3];g=(st@np.array([.114,.587,.299],np.float32))[...,None];return p*(1-al)+st*.5+g*np.array([1.12,1.05,1.0],np.float32)*.58
def place(kind,ring=.062):
    p=cv2.resize(hall(kind)[0],(W,H),interpolation=cv2.INTER_CUBIC);p=door(p,VX,VY,ring,np.array(NEXT[kind],np.float32));q,m,far,mf=slide(kind);p=p*(1-mf)+far*mf;p=p*(1-m)+q*m;return him(p)
if __name__=='__main__':
    o=[]
    for kind in sys.argv[1].split(','):p=place(kind).clip(0,255).astype(np.uint8);cv2.imwrite(S+f'paint/refs/place_{kind}.png',p);o.append(cv2.resize(p,(540,960),interpolation=cv2.INTER_AREA))
    cv2.imwrite(S+'look/place.jpg',np.hstack(o),[1,92]);print('places ready')
