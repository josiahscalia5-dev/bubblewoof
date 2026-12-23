# wake.py in1080.png out_layout.png keep.png [spots x,y,r ...] : new water behind him: clear turquoise with the white foam streaks of his own wake from the World 3 start picture, no hard edge; stray specks are taken out. White in keep = stays as it is
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/bw/pylib')
import numpy as np,cv2
S='/tmp/claude-0/s/518830892029/scratchpad/';H,W=1920,1080;Y,X=np.mgrid[0:H,0:W].astype(np.float32);y=Y/H;x=X/W;ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1));ax=np.abs(x-.5)
im=cv2.imread(sys.argv[1]);m=np.zeros((H,W),np.uint8)
for v in sys.argv[4:]:c=[int(q) for q in v.split(',')];cv2.circle(m,(c[0],c[1]),c[2],255,-1)
if m.any():im=cv2.inpaint(im,m,7,cv2.INPAINT_TELEA)
p=im.astype(np.float32);a=cv2.imread(S+'ref/world-3-start-picture.png').astype(np.float32);hi=cv2.imread(S+'paint/refs/him.png',-1).astype(np.float32);k=hi[...,3:]/255
rng=np.random.default_rng(4);n1=cv2.resize(rng.random((H//22,W//70)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);n2=cv2.resize(rng.random((H//60,W//160)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);n3=cv2.resize(rng.random((40,24)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)
v=.235+.80*np.clip(y-.665,0,1)+.05*(n3-.5);water=np.stack([192+0*y,200+0*y,46+0*y],2)*(.74+.30*n1+.28*n2)[...,None];w=(ss(v+.055,v-.055,ax)*ss(.675,.735,y))[...,None];p=p*(1-w)+water*w
r=a[...,2];g=cv2.GaussianBlur(r,(0,0),1.2);loc=cv2.GaussianBlur(r,(0,0),70);fo=np.clip((g-loc*.62-30)/105,0,1);fo=fo*ss(v+.02,v-.10,ax)*ss(.672,.735,y);edge=np.exp(-((ax-v+.012)/.045)**2)*ss(.69,.78,y)*np.clip(.25+1.1*n1,0,1)*.85;fo=np.clip(np.maximum(fo,edge),0,1)[...,None]
p=p*(1-fo)+np.array([255,251,246],np.float32)*fo;q=(y-.727)/(1-.727);l,rr=.402+(.325-.402)*q,.603+(.680-.603)*q;bow=(ss(l-.02,l+.02,x)*ss(rr+.02,rr-.02,x)*ss(.715,.735,y))[...,None];p=p*(1-bow)+a*bow;p=p*(1-k)+hi[...,:3]*k
cv2.imwrite(sys.argv[2],p.clip(0,255).astype(np.uint8));kp=np.maximum(1-(ss(v+.13,v+.02,ax)*ss(.660,.715,y)),cv2.erode(k[...,0],np.ones((25,25),np.uint8)));cv2.imwrite(sys.argv[3],(kp*255).astype(np.uint8));cv2.imwrite(S+'look/wake.jpg',cv2.resize(np.hstack([p,cv2.merge([kp*255]*3)]).clip(0,255).astype(np.uint8),(1000,889),interpolation=cv2.INTER_AREA),[1,90]);print('ok')
