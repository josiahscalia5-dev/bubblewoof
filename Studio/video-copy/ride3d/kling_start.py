# kling_start.py : a start picture for KLING with only him in it and no world at all (empty light room), so that KLING invents the world by itself. Needs out/pip0.webp and out/pip.webp (stacks.py).
import sys; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib"); import cv2,numpy as np
V=S+"v3/"; W,H=1080,1920; y,x=np.mgrid[0:H,0:W].astype(np.float32)
v=y/H; hor=.60; wall=252-10*np.clip(v/hor,0,1); floor=247-9*np.clip((v-hor)/(1-hor),0,1)**1.2; k=1/(1+np.exp(-(v-hor)/.045)); g=wall*(1-k)+floor*k; bg=np.dstack([g+1.5,g,g-.5])
p=cv2.imread(V+"out/pip.webp",-1).astype(np.float32); p0=cv2.imread(V+"out/pip0.webp",-1).astype(np.float32); p[:66]=p0[:66]                # the whole round top of the pompom
Y0,X0=np.mgrid[0:p.shape[0],0:p.shape[1]].astype(np.float32); speck=np.hypot(X0-392.5,Y0-48.5)<10; petal=((X0-401.5)/14.5)**2+((Y0-69.5)/17.5)**2<1; far=(Y0<120)&(np.hypot(X0-388.5,Y0-172.5)>150); p[...,3]*=~((speck&~petal)|(Y0<51.5)|far)
p[...,3]=np.where(Y0<72,cv2.GaussianBlur(p[...,3],(0,0),.8),p[...,3]); a=p[...,3:]/255; ys,xs=np.where(p[...,3]>40)
want=.300*H; f=want/(ys.max()-ys.min()); w,h=round(p.shape[1]*f),round(p.shape[0]*f); q=cv2.resize(np.dstack([p[...,:3]*a,p[...,3]]),(w,h),interpolation=cv2.INTER_AREA)
seat=.735*H; X=round(W/2-(xs.min()+xs.max())/2*f); Y=round(seat-ys.max()*f)
d=((x-W/2)/(w*.30))**2+((y-(seat-6))/(h*.050))**2; e=((x-W/2)/(w*.46))**2+((y-(seat+4))/(h*.10))**2; sh=1-.34*np.exp(-d*1.1)-.16*np.exp(-e); bg*=sh[...,None]+(1-sh[...,None])*np.array([.55,.42,.50])
al=np.zeros((H,W,1),np.float32); c=np.zeros((H,W,3),np.float32); al[Y:Y+h,X:X+w]=q[...,3:]/255; c[Y:Y+h,X:X+w]=q[...,:3]; o=bg*(1-al)+c
o+=np.random.default_rng(3).normal(0,.6,(H,W,1)); cv2.imwrite(sys.argv[1],o.clip(0,255).round().astype(np.uint8)); z=o[int(seat-want-40):int(seat+60),W//2-330:W//2+330]; cv2.imwrite(V+"kling/near.jpg",cv2.resize(z.clip(0,255).astype(np.uint8),None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC),[1,92])
