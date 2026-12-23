# art.py : makes the pictures of the 3D ride from the cut-outs (cut/): out/pip.webp (the toy, with his yellow button), out/laundry.webp + its table in out/laundry.json (towels, socks, stars), out/coin.webp
import sys,json,os; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib"); import numpy as np,cv2
V=S+"v3/"; O=V+"out/"; os.makedirs(O,exist_ok=True)
def rd(n): return cv2.imread(V+f"cut/{n}.png",cv2.IMREAD_UNCHANGED).astype(np.float32)
def largest(a):                                     # only the biggest piece, its holes closed
    m=(a[...,3]>90).astype(np.uint8); n,lab,st,_=cv2.connectedComponentsWithStats(m); k=1+np.argmax(st[1:,4]); g=cv2.dilate((lab==k).astype(np.uint8),np.ones((7,7),np.uint8)); a[...,3]*=g; return a
def fillholes(a,close=0):
    m=(a[...,3]>128).astype(np.uint8)
    if close: k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(close,close)); p=close; m=cv2.morphologyEx(cv2.copyMakeBorder(m,p,p,p,p,cv2.BORDER_CONSTANT),cv2.MORPH_CLOSE,k)[p:-p,p:-p]
    c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); f=np.zeros_like(m); cv2.drawContours(f,c,-1,1,-1); hole=(f>0)&(a[...,3]<250); return f,hole
def premul_resize(a,w,h):
    p=a.copy(); p[...,:3]*=p[...,3:]/255; p=cv2.resize(p,(w,h),interpolation=cv2.INTER_AREA); al=p[...,3:]; q=np.where(al>.5,p[...,:3]*255/np.maximum(al,.5),0); return np.dstack([q,al[...,0]])
def bleed(a,r=24):                                  # colour runs on under the clear parts, so that no dark line shows at the edge
    al=(a[...,3]>200).astype(np.float32); col=a[...,:3]*al[...,None]; out=a.copy(); done=a[...,3]>140
    for s in (2,5,11,r): A=cv2.GaussianBlur(col,(0,0),s); W=cv2.GaussianBlur(al,(0,0),s); ok=(~done)&(W>.004); out[ok,:3]=(A/np.maximum(W,1e-6)[...,None])[ok]; done|=ok
    return out
def toy():
    a=largest(rd("toy262")); y,x=np.mgrid[0:a.shape[0],0:a.shape[1]]; a[...,3]*=~((y<92)&(np.abs(x-532)<40)&(a[...,2]<235)&(np.hypot(x-520,y-230)>150+0*x))
    # his yellow button on the right side of the brim (as in the owner's plan and in the approved films)
    cx,cy,r=690,560,34; k=60; Y,X=np.mgrid[-k:k+1,-k:k+1].astype(np.float32); X=X/.86; d=np.hypot(X,Y)/r; al=np.clip((1-d)*r+.5,0,1); dome=np.clip(1-d*d,0,1)**.5; ring=np.exp(-((d-.80)/.13)**2); li=(-X*.45-Y*.8)/r
    c=np.dstack([28+34*li+20*dome,176+44*li+18*dome,250+20*li]).astype(np.float32); c*=(1-.20*np.exp(-((d-.64)/.07)**2))[...,None]; c+=(ring*np.clip(li,0,1)*70)[...,None]
    for hx,hy in ((-.23,-.23),(.23,-.23),(-.23,.23),(.23,.23)): h=np.clip((.115-np.hypot(X/r-hx,Y/r-hy))*r+.5,0,1)[...,None]; c=c*(1-h)+np.array([20,70,140],np.float32)*h
    for t in (np.exp(-((X/r-Y/r)/.07)**2)*(np.hypot(X,Y)/r<.33),np.exp(-((X/r+Y/r)/.07)**2)*(np.hypot(X,Y)/r<.33)): c=c*(1-.8*t[...,None])+np.array([170,60,130],np.float32)*(.8*t[...,None])
    q=a[cy-k:cy+k+1,cx-k:cx+k+1]; sh=np.clip(np.exp(-((np.hypot(X-3,Y-5)/r)/1.12)**6),0,1)[...,None]*.42; q[...,:3]=q[...,:3]*(1-sh); q[...,:3]=q[...,:3]*(1-al[...,None])+c.clip(0,255)*al[...,None]
    b=premul_resize(a,780,840); cv2.imwrite(O+"pip.webp",bleed(b).clip(0,255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,93]); print("pip",b.shape,os.path.getsize(O+"pip.webp"))
def hue(a,shift,sat=1,val=1):
    h=cv2.cvtColor(a[...,:3].clip(0,255).astype(np.uint8),cv2.COLOR_BGR2HSV).astype(np.float32); h[...,0]=(h[...,0]+shift)%180; h[...,1]=(h[...,1]*sat).clip(0,255); h[...,2]=(h[...,2]*val).clip(0,255); return np.dstack([cv2.cvtColor(h.astype(np.uint8),cv2.COLOR_HSV2BGR).astype(np.float32),a[...,3]])
def sock_repair(name,f,box):                        # the white and blue stripes that the model took for background come back from the picture
    a=rd(name); src=cv2.imread(V+f"up4/{f:03d}.png")[box[1]*4:(box[1]+box[3])*4,box[0]*4:(box[0]+box[2])*4].astype(np.float32); f0,h=fillholes(a,71); soft=cv2.GaussianBlur(f0.astype(np.float32),(0,0),1.6)*255; h2=(f0>0)&(a[...,3]<200); a[h2,:3]=src[h2]; a[...,3]=np.maximum(a[...,3],np.where(f0>0,soft,0)); return largest(a)
def laundry():
    pics={}
    for n in ("yellow168","yellow184","pink232","sockp","socko","sockr","stary","starp"): pics[n]=largest(rd(n))
    pics["sockb"]=sock_repair("sockb2",232,(350,100,110,150)); pics["sockd"]=sock_repair("sockd",0,(335,65,95,80))
    pics["blue"]=hue(pics["yellow168"],82,1.02,.98); pics["mint"]=hue(pics["yellow184"],58,.72,.98); pics["rose"]=hue(pics["yellow184"],142,.80,1.02); pics["lilac"]=hue(pics["yellow168"],112,.72,1)
    size={"yellow168":300,"yellow184":300,"pink232":300,"blue":300,"mint":290,"rose":290,"lilac":300,"sockp":230,"socko":210,"sockr":200,"sockb":230,"sockd":190,"stary":170,"starp":160}
    W=1024; x=y=row=4; sheet=np.zeros((1400,W,4),np.float32); table={}; row=0
    for n,a in sorted(pics.items(),key=lambda q:-size[q[0]]):
        ys,xs=np.where(a[...,3]>12); a=a[ys.min():ys.max()+1,xs.min():xs.max()+1]; k=size[n]/max(a.shape[:2]); b=bleed(premul_resize(a,round(a.shape[1]*k),round(a.shape[0]*k)),16); h,w=b.shape[:2]
        if x+w+6>W: x=4; y+=row+6; row=0
        sheet[y:y+h,x:x+w]=b; table[n]=[x,y,w,h]; x+=w+6; row=max(row,h)
    H=int(np.ceil((y+row+4)/4)*4); sheet=sheet[:H]; cv2.imwrite(O+"laundry.webp",sheet.clip(0,255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90]); json.dump({"w":W,"h":H,"pics":table},open(O+"laundry.json","w")); print("laundry",W,H,os.path.getsize(O+"laundry.webp"),table)
def coin():
    # the coin's face, straight from the film (picture 64, the big one before him)
    im=cv2.imread(V+"up4/064.png"); return im
if __name__=="__main__": toy(); laundry()
