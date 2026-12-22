# atlas.py : the owner's suds.png -> Game/web/art/suds.webp (1536 x 1024), everything the game needs of Suds, all of it cut from the owner's own picture:
#   body  0,0 1536x512       the whole wave of foam, only the face taken out (the foam goes on there), so that he can hide before he opens his eyes
#   face  8,524 280x188      his eyes and his smile as they are in the picture: laid over the body they give the owner's picture again, exactly
#   bub0..bub3  128x128      four of his soap bubbles, see-through in the middle like real ones
#   puff0..puff3 128x128     round pieces of his foam, for the burst
#   pop   128x128            a bubble at the moment it bursts (drawn here)
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import cv2,numpy as np
D='/tmp/claude-0/s/518830892029/scratchpad/suds/';OUT='/home/user/bubblewoof/Game/web/art/suds.webp'
ss=lambda a,b,v:np.clip((v-a)/(b-a),0,1)**2*(3-2*np.clip((v-a)/(b-a),0,1))
S=cv2.imread(D+'suds.png',-1).astype(np.float32)/255;H,W=S.shape[:2];yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
A=S[...,3];C=S[...,:3]
n,lab,st,_=cv2.connectedComponentsWithStats((A>.03).astype(np.uint8),connectivity=8);main=1+int(np.argmax(st[1:,4]))      # tiny specks round him do not belong to him
A=A*cv2.dilate((lab==main).astype(np.float32),np.ones((3,3),np.uint8))
# colour under the clear part = the nearest foam colour, so no dark or coloured line can ever show at his edge
w=ss(.35,.95,A);acc=C*w[...,None];ww=w.copy();F=np.zeros_like(C);FW=np.zeros_like(w)
for s in(1.2,3,8,24,80):
    a=cv2.GaussianBlur(acc,(0,0),s);b=cv2.GaussianBlur(ww,(0,0),s);k=np.clip(1-FW,0,1)*np.clip(b*6,0,1);F+=a/np.maximum(b,1e-5)[...,None]*k[...,None];FW+=k
F=F/np.maximum(FW,1e-5)[...,None];C=C*w[...,None]+F*(1-w[...,None])
# --- the face: where it differs from the foam around it
LUM=C@np.array([.114,.587,.299],np.float32)
fx0,fx1,fy0,fy1=150,440,385,560                                                                 # where the face is in the owner's picture (its middle about 14 % across, 67 % down)
dark=np.zeros((H,W),np.uint8);soft=cv2.GaussianBlur(LUM,(0,0),26);red=C[...,2]-C[...,1]
dark[fy0:fy1,fx0:fx1]=((LUM<soft-.055)|(red>.30))[fy0:fy1,fx0:fx1]
n,lab,st,_=cv2.connectedComponentsWithStats(dark,connectivity=8);keep=np.zeros_like(dark)
for i in range(1,n):
    if st[i,4]>150:keep[lab==i]=1;print('face part',st[i].tolist())
hull=np.zeros_like(keep)
for i in range(1,n):
    if st[i,4]>150:
        c,_=cv2.findContours((lab==i).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
        if st[i,3]>40:cv2.drawContours(hull,[cv2.convexHull(np.vstack(c))],-1,1,-1)            # an eye is filled, the mouth stays a line
        else:hull[lab==i]=1
E=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1))
hole=cv2.dilate(hull,E(9));FM=cv2.GaussianBlur(cv2.dilate(hull,E(6)).astype(np.float32),(0,0),2.2)
# --- the foam without the face: smooth light from around the hole, the fine foam texture from right beside it
def smoothfill(I,h):
    ok=(1-h).astype(np.float32);v=np.zeros_like(I);q=np.zeros_like(ok)
    for s in(4,9,20,45,90):
        a=cv2.GaussianBlur(I*ok[...,None],(0,0),s);b=cv2.GaussianBlur(ok,(0,0),s);k=np.clip(1-q,0,1)*np.clip(b*3-.12,0,1);v+=a/np.maximum(b,1e-5)[...,None]*k[...,None];q+=k
    return v/np.maximum(q,1e-5)[...,None]
Y=slice(300,640);X=slice(60,560);I=C[Y,X];h=hole[Y,X];base=smoothfill(I,h);base=cv2.GaussianBlur(base,(0,0),5)*ss(0,1,cv2.GaussianBlur(h.astype(np.float32),(0,0),5))[...,None]+base*(1-ss(0,1,cv2.GaussianBlur(h.astype(np.float32),(0,0),5)))[...,None]
low=cv2.GaussianBlur(I*(1-h)[...,None],(0,0),7)/np.maximum(cv2.GaussianBlur((1-h).astype(np.float32),(0,0),7),1e-3)[...,None];det=(I-low)*(1-h)[...,None]
gy,gx=np.mgrid[0:I.shape[0],0:I.shape[1]].astype(np.float32);T=np.zeros_like(I);TW=np.zeros(I.shape[:2],np.float32)
for dx,dy in((0,-92),(8,88),(-96,-60),(118,-20),(120,60),(-90,40),(30,-120)):                       # texture from places without the face
    m=cv2.remap((1-cv2.dilate(h,E(4))).astype(np.float32),gx+dx,gy+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT);t=cv2.remap(det,gx+dx,gy+dy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    k=m*(TW<.5);T+=t*k[...,None];TW+=k
body=base+T*.9;g=cv2.GaussianBlur(cv2.dilate(h,E(2)).astype(np.float32),(0,0),2.)[...,None];B=C.copy();B[Y,X]=I*(1-g)+body*g
# --- the sheet
K=1536/W;sheet=np.zeros((1024,1536,4),np.float32)
def small(c,a,w_,h_):                                                                              # smaller, with the colours weighted by how solid they are
    p=cv2.resize(np.dstack([c*a[...,None],a]),(w_,h_),interpolation=cv2.INTER_AREA);q=cv2.resize(c,(w_,h_),interpolation=cv2.INTER_AREA);al=p[...,3:];k=np.clip(al*8,0,1);return np.dstack([p[...,:3]/np.maximum(al,1e-4)*k+q*(1-k),al])
sheet[0:512]=small(B,A,1536,512)
f0=(int(np.floor(110)),int(np.floor(330)));fw,fh=396,266                                          # the face's piece of the picture
sheet[524:524+188,8:8+280]=small(C[f0[1]:f0[1]+fh,f0[0]:f0[0]+fw],FM[f0[1]:f0[1]+fh,f0[0]:f0[0]+fw],280,188);print('face piece in the picture',f0,fw,fh,'-> scale',280/fw,'body',K)
def bubble(x,y,r,at):
    q=np.mgrid[0:128,0:128].astype(np.float32);v,u=(q[0]-63.5)/60,(q[1]-63.5)/60;c=cv2.remap(C,x+u*r,y+v*r,cv2.INTER_AREA if 0 else cv2.INTER_CUBIC);d=np.hypot(u,v);l=c@np.array([.114,.587,.299],np.float32)
    rim=ss(.62,.97,d);gl=ss(.74,.97,l);a=np.maximum(np.maximum(.30+.62*rim,gl),.0)*(1-ss(.965,1.03,d));sheet[at[1]:at[1]+128,at[0]:at[0]+128]=np.dstack([np.clip(c*1.03,0,1),a])
bubble(857,222,78.5,(304,524));bubble(457,206.5,38.5,(440,524));bubble(1577,96,34.5,(576,524));bubble(1245,528,61.,(712,524))
def puff(x,y,r,at):
    q=np.mgrid[0:128,0:128].astype(np.float32);v,u=(q[0]-63.5)/60,(q[1]-63.5)/60;c=cv2.remap(B,x+u*r,y+v*r,cv2.INTER_CUBIC);an=np.arctan2(v,u);d=np.hypot(u,v)*(1+.018*np.sin(an*5+x)+.012*np.sin(an*9+y));sheet[at[1]:at[1]+128,at[0]:at[0]+128]=np.dstack([c,(1-ss(.72,.98,d))])
puff(300,300,92,(848,524));puff(680,470,84,(984,524));puff(1200,330,92,(1120,524));puff(1660,300,96,(1256,524))
q=np.mgrid[0:128,0:128].astype(np.float32);v,u=(q[0]-63.5)/60,(q[1]-63.5)/60;d=np.hypot(u,v);an=np.arctan2(v,u);P=np.zeros((128,128));rs=np.random.RandomState(4)
for i in range(22):
    t=2*np.pi*(i+rs.uniform(-.3,.3))/22;r0=rs.uniform(.70,.90);L=rs.uniform(.05,.13);wd=rs.uniform(.022,.045);du=u*np.cos(t)+v*np.sin(t)-r0;dv=-u*np.sin(t)+v*np.cos(t);P=np.maximum(P,1-ss(.55,1.,np.hypot(du/L,dv/wd)))
hue=np.dstack([.92+.08*np.cos(an*2+1),.90+.08*np.cos(an*3),.95+.05*np.cos(an*2+3)]);sheet[524:652,1392:1520]=np.dstack([hue,P*.95])
o=np.clip(sheet*255+.5,0,255).astype(np.uint8);cv2.imwrite(D+'sheet.png',o);cv2.imwrite(OUT,o,[cv2.IMWRITE_WEBP_QUALITY,93])
import os;print('suds.webp',os.path.getsize(OUT))
# --- is the owner's picture still the owner's picture? body + face against suds.png
b=o[0:512,:,:].astype(np.float32)/255;orig=small(C,A,1536,512);t=b.copy();fx,fy=f0[0]*K,f0[1]*K
yy2,xx2=np.mgrid[0:512,0:1536].astype(np.float32);r=280/fw;fa=cv2.remap(o[524:712,8:288].astype(np.float32)/255,((xx2+.5)/K-f0[0])*r-.5,((yy2+.5)/K-f0[1])*r-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
t[...,:3]=t[...,:3]*(1-fa[...,3:])+fa[...,:3]*fa[...,3:];d=np.abs((t[...,:3]-orig[...,:3])*orig[...,3:]).max(-1);print('difference to the owner\'s picture: mean %.4f, worst %.3f'%(d.mean(),d.max()))
bg=np.array([.62,.55,.16]);v1=orig[...,:3]*orig[...,3:]+bg*(1-orig[...,3:]);v2=b[...,:3]*b[...,3:]+bg*(1-b[...,3:]);v3=t[...,:3]*b[...,3:]+bg*(1-b[...,3:])
rest=o[512:720].astype(np.float32)/255;v4=rest[...,:3]*rest[...,3:]+bg*(1-rest[...,3:]);cv2.imwrite(D+'z_sheet.jpg',np.clip(np.vstack([v1[:,:768],v2[:,:768],v3[:,:768]])*255,0,255).astype(np.uint8),[1,92]);cv2.imwrite(D+'z_bits.jpg',np.clip(v4*255,0,255).astype(np.uint8),[1,92])
