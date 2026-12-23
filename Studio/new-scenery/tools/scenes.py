# scenes.py w3|doors : builds the rough pictures the painter finishes. Always the same drum and the same three pieces of laundry (cut.py).
#  w3    : World 3 = the exact violet drum with shining holes (place.py), the laundry on a circle, the big rainbow ring
#  door2 : in front of the door from World 1 into World 2 ; door3 : World 2 into World 3 ; door4 : World 3 into the laundry room
from base import *
from doorway import doorway
from far import alone,zoom,far
CX,CY=.5,.372;P=S+'paint/'
def put(p,n,cx,cy,w,turn=0,flip=False,tint=None,shade=1.):       # a piece of laundry: middle, width (parts of the width), turned
    c=cv2.imread(S+f'scene/cloth/{n}.png',-1).astype(np.float32);c=c[:,::-1] if flip else c;hh,ww=c.shape[:2];s=w*W/ww;t=np.deg2rad(turn);co,si=s*np.cos(t),s*np.sin(t);M=np.array([[co,-si,cx*W-(co*ww/2-si*hh/2)],[si,co,cy*H-(si*ww/2+co*hh/2)]],np.float32);c[...,:3]*=c[...,3:]/255
    z=cv2.warpAffine(c,M,(W,H),flags=cv2.INTER_AREA if s<1 else cv2.INTER_CUBIC);al=(z[...,3:]/255).clip(0,1);v=z[...,:3]*shade
    if tint is not None:v=v*(np.array(tint,np.float32)/255)
    sh=cv2.GaussianBlur(al[...,0],(0,0),22)[...,None]*.35;p=p*(1-sh*(1-al));return (p*(1-al)+v).clip(0,255)
def spinwater(p):                                                   # the far path of World 3: painted ripples, violet blue, golden only right at the door
    r=alone(cv2.imread(P+'fin/w2.png').astype(np.float32));g=(r@np.array([.114,.587,.299],np.float32));dt=((g-cv2.GaussianBlur(g,(0,0),28))/60)[...,None];half=.115+.95*(y-.49);gold,sky,vio=(np.array(v,np.float32) for v in((120,210,255),(255,214,196),(250,150,122)));f=ss(.402,.432,y)[...,None];e=ss(.43,.50,y)[...,None];w=(gold*(1-f)+sky*f)*(1-e)+vio*e;w=w*(1+np.clip(dt,-.5,0)*.7)+(255-w)*np.clip(dt,0,1)*.85
    m=(ss(half+.004,half-.006,np.abs(x-.5))*ss(.402,.410,y)*ss(.535,.485,y))[...,None];ed=(np.exp(-((np.abs(x-.5)-half)/.007)**2)*ss(.402,.41,y)*ss(.55,.50,y)*.6)[...,None];p=p*(1-m)+w*m;return p*(1-ed)+np.array([255,245,244],np.float32)*ed
def shine(p,warm=(205,232,255)):                                   # World 3: deeper colours, every hole shines like a small lamp
    edge=np.clip(np.hypot(x-CX,(y-CY)*H/W)/.95,0,1)[...,None];q=255*(p/255)**(1.04+.22*edge);b=np.clip(p.min(2)-196,0,59)/59;b=b*(y<1)*ss(.02,.10,np.abs(x-.5)-(.115+.95*(y-.49)));bl=cv2.GaussianBlur(b,(0,0),7)*.9+cv2.GaussianBlur(b,(0,0),24)*1.5;bl=np.clip(bl,0,1)[...,None];return q+(np.array(warm,np.float32)-q)*bl*.75
def sparks(p,n=46,seed=5):
    r=np.random.default_rng(seed)
    for i in range(n):
        a_,d=r.uniform(0,2*np.pi),r.uniform(.22,.62);cx,cy=(CX+d*np.cos(a_))*W,CY*H+d*np.sin(a_)*W
        if not(0<cx<W and 0<cy<H) or abs(cx/W-.5)<.13+.95*max(cy/H-.49,0):continue
        s=r.uniform(3,7.5);R=np.hypot(X-cx,Y-cy);c=(np.exp(-(R/s)**2)+.45*np.exp(-(R/(s*3))**2)+.6*np.exp(-np.abs(X-cx)/(s*2.6)-np.abs(Y-cy)*1.1)+.6*np.exp(-np.abs(Y-cy)/(s*2.6)-np.abs(X-cx)*1.1)).clip(0,1)[...,None];p=p+(np.array((120,215,255),np.float32)-p)*c*.9
    return p
def bowring(p,r0=.150,r1=.205,cy=.372):                              # the rainbow ring around the path; the water covers its lowest part
    R=np.hypot(x-CX,(y-cy)*H/W);t=(R-r0)/(r1-r0);C=np.array([(255,90,190),(255,120,70),(230,220,60),(90,230,110),(70,230,255),(60,140,255),(90,70,255)],np.float32);i=np.clip(t,0,1)*6;f=np.floor(i).astype(int).clip(0,5);v=C[f]*(1-(i-f))[...,None]+C[f+1]*(i-f)[...,None]
    m=(ss(-.04,.04,t)*ss(1.04,.96,t))[...,None];tube=(1-.0*t)[...,None]*(1.0-.35*np.abs(2*t-1)[...,None]**3);gl=(np.exp(-((np.clip(np.abs(R-(r0+r1)/2)-(r1-r0)/2,0,9))/.030)**2)*.55)[...,None];half=.115+.95*(y-.49);w=(ss(half+.004,half-.004,np.abs(x-.5))*ss(cy+.05,cy+.055,y))[...,None]
    q=p+(255-p)*gl*(np.array([1,.75,.95],np.float32));q=q*(1-m)+(v*tube+40*(1-np.abs(2*t-1)[...,None])).clip(0,255)*m;return q*(1-w)+p*w
def fill(p,clean,boxes):                                           # laundry away: there the exactly drawn drum of the same world, in the colours of the painting around it
    m=np.zeros((H,W),np.float32)
    for x0,x1,y0,y1 in boxes:m=np.maximum(m,ss(x0-.03,x0,x)*ss(x1+.03,x1,x)*ss(y0-.015,y0,y)*ss(y1+.015,y1,y))
    half=.115+.95*(y-.49);m=m*ss(half,half+.02,np.abs(x-.5));o=1-m;sm=lambda q:cv2.resize(q,(135,240),interpolation=cv2.INTER_AREA);b=lambda q:cv2.GaussianBlur(sm(q*o[...,None]),(0,0),16)/np.maximum(cv2.GaussianBlur(sm(o),(0,0),16),1e-4)[...,None];g=cv2.resize(np.clip(b(p)/np.maximum(b(clean),4),.4,2.6),(W,H),interpolation=cv2.INTER_CUBIC);return p*o[...,None]+(clean*g).clip(0,255)*m[...,None]
def world1():return cv2.imread(P+'fin/w1b.png').astype(np.float32)
def world2():return cv2.imread(P+'fin/w2.png').astype(np.float32)
def world3():return cv2.imread(P+('fin/w3.png')).astype(np.float32)
def bare2():return fill(world2(),cv2.imread(P+'refs/place_rinse.png').astype(np.float32),[(-.1,.33,-.1,.315),(-.1,.31,.33,.545),(.69,1.1,.33,.525)])
def foam1():                                                       # World 1 a little further on: the laundry has passed, only foam hills are left (hills of the same painting stand in its place)
    p=world1();src=p.copy()
    def hill(p,sx,sy,sw,sh,dx,dy,s,flip=False):                    # piece of foam (left, top, width, height) comes to left dx, top dy, s times as large
        X0=(x-dx)/s;Y0=(y-dy)/s;U=(sw-X0) if flip else X0;q=cv2.remap(src,((sx+U)*W).astype(np.float32),((sy+Y0)*H).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT_101);inb=ss(-.004,.004,X0)*ss(sw+.004,sw-.03,X0)*ss(0,.004,Y0)*ss(sh,sh-.03,Y0)
        f=cv2.GaussianBlur(q,(0,0),3);foamy=np.clip((f.min(2)-118)/40,0,1);m=(inb*foamy)[...,None];return p*(1-m)+q*m
    for dx,dy,s in((-.03,.402,1.),(.10,.418,.95),(.05,.448,1.),(-.05,.468,1.),(.13,.478,.88)):p=hill(p,.0,.548,.30,.120,dx,dy,s)
    for dx,dy,s in((.745,.400,1.),(.72,.436,.95),(.80,.446,1.),(.73,.472,.95)):p=hill(p,.0,.548,.30,.120,dx,dy,s,True)
    q=p.clip(0,255).astype(np.uint8);b,g,r=cv2.split(cv2.GaussianBlur(p,(0,0),2));m=((np.minimum(b,r)-g>6)&(x<.45)&(y>.40)&(y<.60)&(cv2.dilate(k[...,0],np.ones((9,9)))<.02)).astype(np.uint8)          # the last bit of the blanket
    return cv2.inpaint(q,cv2.dilate(m,np.ones((17,17))),7,cv2.INPAINT_TELEA).astype(np.float32)
def room():                                                        # the warm laundry room (home_1) behind the last door; the star lamp hangs on the free wall, so that it is seen through the ring
    q=cv2.imread(P+'out/home_1.png').astype(np.float32);st=q[8:104,312:412].copy();hh,ww=st.shape[:2];yy,xx=np.mgrid[0:hh,0:ww].astype(np.float32);m=((st[...,2]>205)&(st[...,1]>150)&(st[...,1]-st[...,0]>25)|(st.min(2)>150)).astype(np.uint8)*255;m[78:]=0;m[:,:4]=0;c,_=cv2.findContours(cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5),np.uint8)),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);z=np.zeros_like(m);cv2.drawContours(z,[max(c,key=cv2.contourArea)],-1,255,-1);z=cv2.erode(z,np.ones((3,3)));m=cv2.GaussianBlur(z.astype(np.float32)/255,(0,0),1.)
    far_=cv2.warpAffine(q[96:120,250:326],np.float32([[2.2,0,0],[0,5,0]]),(136,110),borderMode=cv2.BORDER_REFLECT_101)                                # the old star away (wall instead), the board below it stays
    h_=np.zeros(q.shape[:2],np.uint8);h_[8:104,312:412]=cv2.dilate(z,np.ones((15,15)));q=cv2.inpaint(q.clip(0,255).astype(np.uint8),h_,9,cv2.INPAINT_TELEA).astype(np.float32)
    cx,cy=290,196;b=q[cy-hh//2:cy+hh-hh//2,cx-ww//2:cx+ww-ww//2];g=np.exp(-(((xx-ww/2)/30)**2+((yy-hh/2)/30)**2))*.55;b+=(np.array((70,170,255),np.float32)-b)*g[...,None];b[:]=b*(1-m[...,None])+st*m[...,None]
    s=650/448;return cv2.warpAffine(q,np.array([[s,0,520-215*s],[0,s,838-330*s]],np.float32),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT_101)
def bare3():
    p=cv2.imread(P+'refs/place_spin.png').astype(np.float32);return sparks(spinwater(shine(p)),30,9)
def door(n):
    if n==4:return doorway(cv2.imread(P+'fin/bare3.png').astype(np.float32) if __import__('os').path.exists(P+'fin/bare3.png') else bare3(),room(),.30)
    if n==2:return doorway(foam1(),zoom(alone(world2(),.42),.74),.30)
    if n==3:return doorway(bare2(),zoom(alone(world3(),.42),.74),.30)
if __name__=='__main__':
    for n in sys.argv[1:]:
        if n=='w3':
            p=cv2.imread(P+'refs/place_spin.png').astype(np.float32);p=shine(p);p=spinwater(p);p=sparks(p);p=bowring(p);p=put(p,'shirt',.155,.335,.30,-24,tint=(255,246,240),shade=1.28);p=put(p,'sock',.845,.300,.235,38,shade=.97);p=put(p,'blanket',.67,.085,.36,-62,shade=.95);p=him(p)
        elif n=='foam1':p=him(foam1())
        elif n=='bare2':p=him(bare2())
        else:p=him(door(int(n[-1])))
        p=p.clip(0,255).astype(np.uint8);cv2.imwrite(P+f'refs/lay_{n}.png',p);cv2.imwrite(S+f'look/lay_{n}.jpg',cv2.resize(p,(540,960),interpolation=cv2.INTER_AREA),[1,92]);print(n,'ready')
