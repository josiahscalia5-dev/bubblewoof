# stacks.py : the film's own plush towel stacks (its first picture shows them half, the other half is behind the edge of the picture: in the game that side stands in the wall), into the free places of out/spray.webp; and a clean edge for him in out/pip.webp. Runs after art.py and spray.py.
import sys,json,os; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib"); import numpy as np,cv2
V=S+"v3/"; O=V+"out/"; im=cv2.imread(V+"up4/000.png")
def small(q,w):                                          # smaller, without dark edges
    h=round(q.shape[0]*w/q.shape[1]); p=q.astype(np.float32); p[...,:3]*=p[...,3:]/255; p=cv2.resize(p,(w,h),interpolation=cv2.INTER_AREA); a=p[...,3:]; p[...,:3]=np.where(a>2,p[...,:3]*255/np.maximum(a,1),0); return p
def bleed(p):                                            # colour runs on under the clear part
    a=(p[...,3]>40).astype(np.uint8); c=p[...,:3].copy(); k=np.ones((3,3),np.float32)
    for _ in range(14):
        n=cv2.filter2D(a.astype(np.float32),-1,k,borderType=cv2.BORDER_CONSTANT); s=cv2.filter2D(c*a[...,None],-1,k,borderType=cv2.BORDER_CONSTANT); new=(a==0)&(n>0); c[new]=s[new]/n[new][:,None]; a[new]=1
    return np.dstack([c,p[...,3]])
def stack(x0,y0,w,h,poly,left,spots=()):
    c=im[y0:y0+h,x0:x0+w].copy()
    for (sx,sy,r) in spots:
        m=np.zeros((h,w),np.uint8); cv2.circle(m,(sx,sy),r,255,-1); c=cv2.inpaint(c,m,5,cv2.INPAINT_TELEA)
    m=np.zeros((h,w),np.uint8); cv2.fillPoly(m,[np.array(poly)],255)
    g=np.where(cv2.erode(m,np.ones((13,13),np.uint8))>0,1,np.where(cv2.dilate(m,np.ones((13,13),np.uint8))>0,3,0)).astype(np.uint8); g[(g==3)&(m>0)]=3
    cv2.grabCut(c,g,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); a=((g==1)|(g==3)).astype(np.uint8)*255; a=cv2.morphologyEx(a,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)))
    n,l,st,_=cv2.connectedComponentsWithStats(a); a=(l==1+np.argmax(st[1:,4])).astype(np.uint8)*255; a=cv2.GaussianBlur(cv2.erode(a,np.ones((3,3),np.uint8)),(0,0),1.6); q=np.dstack([c,a])
    ys,xs=np.where(q[...,3]>30); return q[ys.min():ys.max()+1,xs.min():xs.max()+1]                      # the cut side goes into the wall
A=stack(0,880,560,760,[(0,88),(60,92),(150,108),(240,140),(290,172),(318,212),(323,255),(318,280),(370,276),(420,292),(455,325),(472,370),(469,420),(455,448),(420,458),(300,492),(200,528),(120,562),(60,588),(0,608)],True,[(97,472,30)])
B=stack(1280,900,640,900,[(640,200),(560,232),(490,262),(450,288),(424,320),(414,360),(420,392),(380,408),(330,424),(293,456),(274,500),(274,546),(290,572),(330,592),(420,622),(520,652),(600,668),(640,674)],False)
s=cv2.imread(O+"spray.webp",-1).astype(np.float32); t=json.load(open(O+"spray.json"))
for n,q,x in (("stackA",A,340),("stackB",B,676)):
    w=min(330,round(q.shape[1]*286/q.shape[0])); p=bleed(small(q,w)); h=p.shape[0]; assert h<=290,h; s[724:724+290,x:x+332]=0; s[724:724+h,x:x+w]=p; t["pics"][n]=[x,724,w,h]; print(n,q.shape,"->",p.shape)
cv2.imwrite(O+"spray.webp",s.clip(0,255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90]); json.dump(t,open(O+"spray.json","w"))
# him: no speck above the pompom; his outermost hairs lose the white seam of the cut-out
if not os.path.exists(O+"pip0.webp"): os.rename(O+"pip.webp",O+"pip0.webp")
p=cv2.imread(O+"pip0.webp",-1).astype(np.float32); y,x=np.mgrid[0:p.shape[0],0:p.shape[1]]; p[...,3]*=~((y<120)&(np.hypot(x-388.5,y-172.5)>150))&(y>=57)
a=(p[...,3]>235).astype(np.uint8); d=cv2.distanceTransform(a,cv2.DIST_L2,5); inside=(d>7).astype(np.float32); c=p[...,:3]*inside[...,None]; w=inside.copy(); f=c.copy(); n=w.copy()
for sg in (3,6,12): g=cv2.GaussianBlur(c,(0,0),sg); m=cv2.GaussianBlur(w,(0,0),sg); f=np.where(n[...,None]>.05,f,g/np.maximum(m,1e-4)[...,None]); n=np.maximum(n,(m>.02).astype(np.float32))
k=np.clip((8-d)/6,0,1)[...,None]; light=p[...,:3].mean(-1,keepdims=True)>f.mean(-1,keepdims=True); q=p.copy(); q[...,:3]=np.where(light,p[...,:3]*(1-.72*k)+f*.72*k,p[...,:3]); cv2.imwrite(O+"pip.webp",q.clip(0,255).round().astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,93]); print("pip",q.shape)
bg=np.full((760,1700,3),(120,70,60),np.float32)
def lay(p,X,Y): h,w=p.shape[:2]; al=p[...,3:]/255; bg[Y:Y+h,X:X+w]=bg[Y:Y+h,X:X+w]*(1-al)+p[...,:3]*al
lay(small(A,300),10,20); lay(small(B,270),10,380); lay(small(p,520),560,60); lay(small(q,520),1120,60); cv2.imwrite(V+"sheets/stacks.jpg",bg.clip(0,255).astype(np.uint8))
