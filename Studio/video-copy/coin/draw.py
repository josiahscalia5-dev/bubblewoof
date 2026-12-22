# draw.py : the small gold button from the front, round and sharp, with the shape, colours and light of the owner's big gold button (up.png / front.png beside it for comparison)
# -> new.png (1024x1024, see-through outside), check.jpg = new | the real one turned to the front | the old soft one, large and as small as in the game
import sys;S='/tmp/claude-0/s/336304574931/scratchpad/bw/bw/';sys.path.insert(0,S+'pylib')
import cv2,numpy as np
N=1024;g=(np.arange(N)+.5)/N*2.04-1.02;x,y=np.meshgrid(g,g);r=np.hypot(x,y)+1e-6
ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1));mix=lambda a,b,t:a+(b-a)*t
h=.030*(r/.7)**2+.135*ss(.685,.80,r)+.022*np.sin(np.clip((r-.78)/.17,0,1)*np.pi)-.17*np.clip((r-.90)/.10,0,1)**2.2      # plate, inner slope, rounded rim, outer edge
H=[(-.205,-.205),(.205,-.205),(-.205,.205),(.205,.205)];rh=.112;d=np.min([np.hypot(x-a,y-b) for a,b in H],0)
h-=.10*(1-ss(rh-.012,rh+.040,d))
k=N/2.04;hs=cv2.GaussianBlur(h.astype(np.float32),(0,0),3.2);gx=cv2.Sobel(hs,cv2.CV_32F,1,0,ksize=3)/8*k;gy=cv2.Sobel(hs,cv2.CV_32F,0,1,ksize=3)/8*k;nz=1/np.sqrt(1+gx**2+gy**2);nx,ny=-gx*nz,-gy*nz
C=lambda s:np.array([int(s[i:i+2],16) for i in (4,2,0)],np.float32)
up=-(ny*.93+nx*.37)                                              # how far a spot faces the light (above, a little left)
ramp=[(-1,C('a03c00')),(-.62,C('c85c00')),(-.34,C('ec8800')),(-.12,C('ffb000')),(.0,C('ffcc08')),(.22,C('ffe014')),(.50,C('fff02c')),(.74,C('fffa8c')),(1,C('fffcd0'))]
c=np.zeros((N,N,3),np.float32)
for (a,p),(b,q) in zip(ramp,ramp[1:]):
    t=np.clip((up-a)/(b-a),0,1);s=(up>=a)&(up<=b);c[s]=(p+(q-p)*t[...,None])[s]
pl=1-ss(.66,.72,r);v=np.clip((y+.18*x*-1+.7)/1.4,0,1)                # the plate: orange under the upper rim, bright yellow at the bottom
pc=mix(C('ffa404')[None,None],C('ffe60e')[None,None],ss(.0,.42,v)[...,None]);pc=mix(pc,C('fffb1c')[None,None],ss(.42,.90,v)[...,None]);c=mix(c,pc,(pl*.92*(1-ss(.02,.16,np.hypot(gx,gy))))[...,None])
sh=np.exp(-((r-.700)/.034)**2)*np.clip(-(y*.93+x*.37)/np.maximum(r,.1)*1.5+.15,0,1);c=mix(c,C('c65600')[None,None],(sh*.78)[...,None])      # dark line where the upper rim meets the plate
lo=np.exp(-((r-.715)/.030)**2)*np.clip((y*.93+x*.37)/np.maximum(r,.1)*1.7-.35,0,1);c=mix(c,C('fffde0')[None,None],(lo*.85)[...,None])         # shine on the lower inner slope
hl=np.exp(-((r-.885)/.030)**2)*np.clip(-(y*.80+x*.60)/np.maximum(r,.1)*2.2-.70,0,1);c=mix(c,C('fffbd8')[None,None],(hl*.95)[...,None])       # shine on the rim, upper left
ho=1-ss(rh-.010,rh+.006,d);hy=np.min([np.where(np.hypot(x-a,y-b)<.2,y-b,9) for a,b in H],0);hc=mix(C('8e2c00')[None,None],C('cf5806')[None,None],ss(-.10,.10,hy)[...,None]);c=mix(c,hc,ho[...,None])
li=np.exp(-((d-rh-.018)/.016)**2)*ss(.02,.10,hy);c=mix(c,C('fff9a8')[None,None],(li*.75)[...,None])
e=ss(.955,1.0,r);c=mix(c,C('d06800')[None,None],(e*(.25+.45*np.clip(y,0,1)))[...,None])
al=np.clip((1-r)*k/1.3+.5,0,1);new=np.dstack([c.clip(0,255),al*255]).astype(np.uint8);cv2.imwrite('new.png',new)
def on(c,s,bg):
    c=cv2.resize(c.astype(np.float32),(s,s),interpolation=cv2.INTER_AREA);z=c[...,3:]/255;return c[...,:3]*z+np.array(bg,np.float32)*(1-z)
f=cv2.imread('front.png',-1);old=cv2.imread('/home/user/bubblewoof/Game/web/art/bits.webp',-1)[0:256,0:256];bg=(150,110,40);rows=[np.hstack([on(q,460,bg) for q in (new,f,old)])]
for s in (92,46,23):
    a=np.hstack([on(q,s,bg) for q in (new,f,old)]);a=cv2.resize(a,None,fx=184/s,fy=184/s,interpolation=cv2.INTER_NEAREST);rows.append(cv2.copyMakeBorder(a,2,2,0,1380-a.shape[1],cv2.BORDER_CONSTANT,value=bg))
cv2.imwrite('check.jpg',np.vstack(rows),[1,93])
