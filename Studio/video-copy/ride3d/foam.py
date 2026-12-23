# foam.py : heaps of soap foam, built from many small balls, lit like the foam in the film (white, blue in the shade). Gives foam0..5 (h x w x 4, float 0..255)
import sys; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib"); import numpy as np,cv2
def heap(w,h,seed,flat=.80,scale=2):
    r=np.random.default_rng(seed); W,H=w*scale,h*scale; y,x=np.mgrid[0:H,0:W].astype(np.float32); Z=np.full((H,W),-1e3,np.float32); N=np.zeros((H,W,3),np.float32); N[...,2]=1; occ=np.zeros((H,W),np.float32)
    # the outline: a few large bumps, lower towards both ends
    base=H*flat; bumps=[(W*(.16+.68*(i+.5)/5)+r.normal(0,W*.03),r.uniform(.45,1.)*(1-abs((i+.5)/5-.5)*1.0)) for i in range(5)]
    top=lambda px: max([a*np.sqrt(max(0.,1-((px-bx)/(W*.21))**2)) for bx,a in bumps]+[0.])
    balls=[]
    for _ in range(1500):
        px=r.uniform(.04,.96)*W; t=top(px); 
        if t<.10: continue
        v=r.uniform(0,1)**.8; py=base-v*t*H*.70; rad=(r.uniform(.012,.030) if r.random()<.80 else r.uniform(.03,.075))*H*(1.12-.35*v); balls.append((px,py,rad,r.uniform(-.2,.6)*rad+(1-v)*H*.10))
    for px,py,rad,z in balls:
        x0,x1,y0,y1=int(max(0,px-rad-1)),int(min(W,px+rad+2)),int(max(0,py-rad-1)),int(min(H,py+rad+2)); dx=(x[y0:y1,x0:x1]-px)/rad; dy=(y[y0:y1,x0:x1]-py)/rad; d2=dx*dx+dy*dy; ins=d2<1; dz=np.sqrt(np.clip(1-d2,0,1)); zz=z+dz*rad; q=ins&(zz>Z[y0:y1,x0:x1])
        Z[y0:y1,x0:x1][q]=zz[q]; n=np.dstack([dx,dy,dz]); N[y0:y1,x0:x1][q]=n[q]
    m=(Z>-500).astype(np.float32); Zf=np.where(m>0,Z,0); 
    # shade in the gaps: lower than what surrounds it
    ao=np.zeros_like(Z); 
    for s in (3,8,18): b=cv2.GaussianBlur(Zf*m,(0,0),s*scale/2)/np.maximum(cv2.GaussianBlur(m,(0,0),s*scale/2),1e-3); ao+=np.clip((b-Zf)/(s*scale*1.1),0,1)/3
    N=cv2.GaussianBlur(N,(0,0),.8*scale/2); N/=np.linalg.norm(N,axis=2,keepdims=True)+1e-6
    li=np.clip(N[...,0]*-.35+N[...,1]*-.72+N[...,2]*.60,0,1); up=np.clip(-N[...,1]*.5+.5,0,1); sp=np.clip(N[...,0]*-.30+N[...,1]*-.55+N[...,2]*.78,0,1)**42
    shade=np.array([238,186,136],np.float32); light=np.array([255,248,240],np.float32); k=cv2.GaussianBlur(np.clip(.26+.80*li**.9-.52*ao+.10*up,0,1),(0,0),1.1*scale/2)[...,None]; c=shade*(1-k)+light*k; rimlight=np.clip(1-N[...,2],0,1)**2.2; c+=rimlight[...,None]*np.array([26,16,30],np.float32); c+=sp[...,None]*70
    # the foot runs out softly into the water
    foot=np.clip((base+H*.10-y)/(H*.16),0,1); foot=foot*foot*(3-2*foot); a=cv2.GaussianBlur(m,(0,0),1.7*scale/2)*foot
    o=np.dstack([np.clip(c,0,255)*a[...,None],a*255]); o=cv2.resize(o,(w,h),interpolation=cv2.INTER_AREA); al=o[...,3:]/255; o[...,:3]=np.where(al>.01,o[...,:3]/np.maximum(al,.01),235); return o
if __name__=="__main__":
    q=[heap(220,130,s) for s in (3,11,24,37)]; o=np.hstack([np.where(1,a[...,:3]*(a[...,3:]/255)+np.array([190,110,40])*(1-a[...,3:]/255),0) for a in q]); cv2.imwrite(S+"v3/sheets/foamheaps.jpg",cv2.resize(o.clip(0,255).astype(np.uint8),None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC),[1,92])
