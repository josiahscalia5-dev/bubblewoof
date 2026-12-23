# scoop.py : the film's steel scoop, cut out of its picture 56, into the free corner of out/laundry.webp. Runs after art.py.
import sys,json; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib"); import numpy as np,cv2
V=S+"v3/"; O=V+"out/"; X0,Y0=440,840; im=cv2.imread(V+"up4/056.png")[Y0:Y0+320,X0:X0+420]
top=[(0,39),(20,44),(40,51),(60,59),(80,68),(100,78),(120,88),(140,98),(160,109),(180,121),(200,134),(220,147),(240,163),(256,179),(270,196),(282,212),(293,228),(303,238)]
low=[(306,246),(303,256),(294,266),(284,276),(270,281),(250,284),(230,287),(210,289),(190,288),(170,285),(150,280),(130,275),(110,269),(90,263),(70,257),(50,250),(30,243),(12,237),(0,233)]
K=8; m=np.zeros((320*K,420*K),np.uint8); cv2.fillPoly(m,[np.array([(x*K,y*K) for x,y in top+low])],255); m=cv2.GaussianBlur(cv2.resize(m,(420,320),interpolation=cv2.INTER_AREA),(0,0),1.1).astype(np.float32); m[:,:3]=m[:,3:4]
c=im.copy(); s=np.zeros((320,420),np.uint8)
for x,y,r in ((154,133,5),(124,162,4),(196,196,8),(8,118,8),(8,138,6)): cv2.circle(s,(x,y),r,255,-1)
c=cv2.inpaint(c,s,4,cv2.INPAINT_TELEA)
q=np.dstack([c,m]).astype(np.float32)[30:296,0:312]; W=290; H=round(266*W/312)
p=q.copy(); p[...,:3]*=p[...,3:]/255; p=cv2.resize(p,(W,H),interpolation=cv2.INTER_AREA); a=p[...,3:]; p[...,:3]=np.where(a>2,p[...,:3]*255/np.maximum(a,1),0)
f=(p[...,3]>60).astype(np.uint8); c=p[...,:3].copy(); k=np.ones((3,3),np.float32)
for _ in range(14):
    n=cv2.filter2D(f.astype(np.float32),-1,k,borderType=cv2.BORDER_CONSTANT); t=cv2.filter2D(c*f[...,None],-1,k,borderType=cv2.BORDER_CONSTANT); new=(f==0)&(n>0); c[new]=t[new]/n[new][:,None]; f[new]=1
p=np.dstack([c,p[...,3]]); s=cv2.imread(O+"laundry.webp",-1).astype(np.float32); s=np.vstack([s,np.zeros((1024-s.shape[0],1024,4),np.float32)]); print(s.shape,H,"free there:",s[772:1022,540:850,3].max()); s[772:1022,540:850]=0; s[774:774+H,545:545+W]=p
cv2.imwrite(O+"laundry.webp",s.clip(0,255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90]); t=json.load(open(O+"laundry.json")); t["h"]=1024; t["pics"]["scoop"]=[545,774,W,H]; json.dump(t,open(O+"laundry.json","w")); print(t["pics"]["scoop"])
bg=np.full((H+40,W*2+90,3),(90,110,60),np.float32); al=p[...,3:]/255
for x in (20,W+60): bg[20:20+H,x:x+W]=bg[20:20+H,x:x+W]*(1-al)+(p[...,:3] if x==20 else p[...,:3])*al
cv2.imwrite(V+"sheets/scoop2.jpg",cv2.resize(bg,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC).clip(0,255).astype(np.uint8),[1,92])
