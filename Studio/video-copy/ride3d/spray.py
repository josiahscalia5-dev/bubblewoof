# spray.py : the sheet of small pictures of the 3D ride: out/spray.webp + out/spray.json (glow, sparkle, soap bubble, drop, ripple, mist, foam clouds and splashes from the owner's film), out/goods.webp (coin face from the film, striped towel)
import sys,json; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib"); sys.path.insert(0,S+"v3/py"); import numpy as np,cv2
V=S+"v3/"; O=V+"out/"; cv2.setNumThreads(4); W,H=1024,1024; sheet=np.zeros((H,W,4),np.float32); tab={}
def put(n,x,y,rgba): h,w=rgba.shape[:2]; sheet[y:y+h,x:x+w]=rgba; tab[n]=[x,y,w,h]
def field(n,w=None): w=w or n; y,x=np.mgrid[0:n,0:w].astype(np.float32); return (x-(w-1)/2)/(w/2),(y-(n-1)/2)/(n/2)
def white(a,c=(255,255,255)): return np.dstack([np.full(a.shape,c[2],np.float32),np.full(a.shape,c[1],np.float32),np.full(a.shape,c[0],np.float32),(a*255).clip(0,255)])
x,y=field(128); r=np.hypot(x,y); edge=np.clip((1-r)*6,0,1)
put("glow",0,0,white((np.exp(-(r/.34)**2)*.62+np.exp(-(r/.12)**2)*.45+np.clip(1-r,0,1)**3*.18)*edge))
sp=np.exp(-(np.abs(x)/.022))*np.exp(-(y/.42)**2)+np.exp(-(np.abs(y)/.022))*np.exp(-(x/.42)**2)+np.exp(-(r/.085)**2)*1.2+.25*np.exp(-(r/.25)**2); put("spark",132,0,white(np.clip(sp,0,1)*edge))
# soap bubble: clear in the middle, rainbow skin, two lights
rr=r/.94; a=np.clip((1-rr)*40,0,1); sk=np.clip(rr,0,1)**5; ang=np.arctan2(y,x); hue=np.stack([.5+.5*np.cos(ang*2+rr*7+o) for o in (0,2.1,4.2)],-1); col=(.72+.28*hue)*255; al=(sk*.62+.05)*a+.9*np.exp(-(((x+.36)/.13)**2+((y+.46)/.085)**2))+.45*np.exp(-(((x-.42)/.10)**2+((y-.44)/.07)**2)); put("bubble",264,0,np.dstack([col[...,::-1],np.clip(al,0,1)*255]))
xs,ys=field(64); rs=np.hypot(xs,ys); al=np.clip((.88-rs)*8,0,1); hi=np.exp(-(((xs+.28)/.20)**2+((ys+.34)/.16)**2)); lo=np.clip(ys*.7+xs*.35,0,1)*np.clip(rs,0,1)**2; put("drop",396,0,np.dstack([np.full((64,64),255,np.float32),238+17*hi,205+50*np.clip(hi+lo,0,1),al*255*np.clip(.42+.42*np.clip(rs,0,1)**3+hi+.6*lo,0,1)]).astype(np.float32))
rp=np.exp(-((r-.80)/.055)**2)+.55*np.exp(-((r-.56)/.045)**2); put("ripple",464,0,white(np.clip(rp,0,1)*edge*.9,(235,250,255)))
f=cv2.imread(V+"tex/foam.png",-1).astype(np.float32)/255; nz=f[:128,:128,0]; put("mist",596,0,white(np.clip((1-r)*1.5,0,1)**1.5*np.clip(nz*1.5-.12,0,1)*.9))
st=np.zeros((512,512),np.uint8); pts=np.array([[256+(230 if i%2==0 else 104)*np.sin(i*np.pi/5),256-(230 if i%2==0 else 104)*np.cos(i*np.pi/5)] for i in range(10)]); cv2.fillPoly(st,[pts.round().astype(int)],255); st=cv2.resize(cv2.GaussianBlur(cv2.morphologyEx(st,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41))),(0,0),4),(128,128),interpolation=cv2.INTER_AREA).astype(np.float32)/255
put("star",728,0,np.dstack([120+90*np.clip(-y,0,1),215+40*np.clip(-y,0,1),np.full((128,128),255,np.float32),st*255]))
xl,yl=field(32,128); put("line",860,0,white(np.exp(-(yl/.30)**2)*np.clip(1-xl*xl,0,1)**1.5))
sq=np.exp(-((np.maximum(np.abs(x),np.abs(y))-.0)/.9)**8); put("shade",860,40,white(np.clip(np.exp(-(r/.52)**2),0,1)*edge)[:88])
# foam clouds of the film's river bank
def cloud(name,f,box,seed,at,h,flip=False):
    im=cv2.imread(V+f"up4/{f:03d}.png"); X,Y,w,hh=box; c=im[Y:Y+hh,X:X+w].astype(np.float32); R=c[...,2]; m=np.clip((cv2.GaussianBlur(R,(0,0),2.2)-112)/46,0,1); core=cv2.morphologyEx((m>.5).astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(33,33)))
    n,lab=cv2.connectedComponents(core); l=lab[seed[1],seed[0]] or 1+np.argmax(np.bincount(lab.ravel())[1:]); g=cv2.dilate((lab==l).astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(15,15))); ct,_=cv2.findContours(g,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); g=np.zeros_like(g); cv2.drawContours(g,ct,-1,1,-1)
    inner=cv2.erode(g,np.ones((21,21),np.uint8)); a=np.maximum(m*g,inner.astype(np.float32)); a=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.8); fade=np.ones_like(a); b=26
    for k in range(b): t=k/b; fade[k]*=t if Y+k>0 else 1; fade[-1-k]*=t; fade[:,k]*=t; fade[:,-1-k]*=t
    a*=fade; ys,xs=np.where(a>.05); q=np.dstack([c,a*255])[ys.min():ys.max()+1,xs.min():xs.max()+1]; q=q[:,::-1] if flip else q; k=h/q.shape[0]; p=q.copy(); p[...,:3]*=p[...,3:]/255; p=cv2.resize(p,(round(q.shape[1]*k),h),interpolation=cv2.INTER_AREA); al=p[...,3:]; p[...,:3]=np.where(al>1,p[...,:3]*255/np.maximum(al,1),225); put(name,at[0],at[1],p); print(name,p.shape)
import foam
for j,sd in enumerate((3,11,24,37,52,68)): put("cloud%d"%j,4+228*(j%4),136+138*(j//4),foam.heap(220,130,sd))
# splashes: the crown pictures the owner knows from the game (they come from the film), four of the six
b=cv2.imread("/home/user/bubblewoof/Game/web/art/bits.webp",-1).astype(np.float32)
for j,i in enumerate((0,1,2,4)):
    c=b[258+376*(i//3):258+376*(i//3)+370,2+444*(i%3):2+444*(i%3)+440].copy(); yy,xx=np.mgrid[0:370,0:440]; core=np.clip(1-np.exp(-(((xx-220)/86.)**4+((yy-130)/118.)**4)),0,1); c[...,3]*=core      # without the soft shade in the middle, he sits there
    p=c.copy(); p[...,:3]*=p[...,3:]/255; p=cv2.resize(p,(330,278),interpolation=cv2.INTER_AREA); al=p[...,3:]; p[...,:3]=np.where(al>1,p[...,:3]*255/np.maximum(al,1),235); put("crown%d"%j,4+336*(j%3) if j<3 else 4,440 if j<3 else 724,p)
cv2.imwrite(O+"spray.webp",sheet.clip(0,255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90]); json.dump({"w":W,"h":H,"pics":tab},open(O+"spray.json","w")); print(tab)
# goods: the coin's face made round again (left half), the striped towel rolled out flat (right half)
im=cv2.imread(V+"up4/064.png"); n=512; Y,X=np.mgrid[0:n,0:n].astype(np.float32); u=(X-n/2)/(n/2)/.985; v=(Y-n/2)/(n/2)/.985; cx,cy,ax,ay,t=400+257,1600+220,157,172,np.radians(0); mx=cx+u*ax*np.cos(t)-v*ay*np.sin(t); my=cy+u*ax*np.sin(t)+v*ay*np.cos(t); face=cv2.remap(im,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_CUBIC)
cv2.imwrite(V+"tex/coinface.png",face)
