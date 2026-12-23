# tidydoor.py painted.png layout.png layout_sharp.png out.png : the painter put lilac lumps into the lower corners and a bowl under him; there the golden water of the layout comes back (enlarged by the same tool, colours fitted to the painted water)
import sys,numpy as np,cv2
cv2.setNumThreads(2)
p=cv2.imread(sys.argv[1]).astype(np.float32);l=cv2.imread(sys.argv[3]).astype(np.float32);H,W=p.shape[:2];l=cv2.resize(l,(W,H),interpolation=cv2.INTER_AREA) if l.shape!=p.shape else l
Y,X=np.mgrid[0:H,0:W].astype(np.float32);y=Y/H;x=X/W;ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
m=np.maximum(ss(.34,.28,x)*ss(.655,.70,y),ss(.82,.88,x)*ss(.675,.725,y))                     # the two corners
q=((x-.5)/.27)**2+((y-.752)/.088)**2;m=np.maximum(m,ss(1.15,.8,q)*ss(.70,.73,y))                                # the bowl under him
# colours: straight line per channel, fitted on the water that is good in both pictures
g=(y>.56)&(y<.98)&(m<.02)&((x<.24)|(x>.74));A=[np.polyfit(l[...,c][g],p[...,c][g],1) for c in range(3)];print('fit',[np.round(v,2).tolist() for v in A],int(g.sum()))
f=np.dstack([l[...,c]*A[c][0]+A[c][1] for c in range(3)]).clip(0,255);m=cv2.GaussianBlur(m,(0,0),6)[...,None];o=p*(1-m)+f*m
# the water is blue at the sides like in the drum and golden in the middle, the golden sparkles stay
lum=(o@np.array([.114,.587,.299],np.float32))[...,None];sp=np.clip((np.maximum(o[...,1],o[...,2])-135)/60,0,1);sp=cv2.GaussianBlur(sp,(0,0),1.2);w=ss(.16,.40,np.abs(x-.5)*(1+.5*ss(.6,1,y)))*ss(.505,.53,y)*(1-sp)*.8;w=cv2.GaussianBlur(w.astype(np.float32),(0,0),2)[...,None]
o=o*(1-w)+np.clip(lum*np.array([1.9,1.02,.40],np.float32)+np.array([16,4,0],np.float32),0,255)*w
cv2.imwrite(sys.argv[4],o.clip(0,255).astype(np.uint8))
