# tidydrum.py in.png out.png : small repairs on the painted drum: the smear where the lettering was (bottom right) gets the mirrored water of the left side, reddish smudges on the wall become blue
import sys,numpy as np,cv2
cv2.setNumThreads(2);p=cv2.imread(sys.argv[1]).astype(np.float32);H,W=p.shape[:2];Y,X=np.mgrid[0:H,0:W].astype(np.float32);y=Y/H;x=X/W;ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
m=(ss(.695,.76,x)*ss(.915,.955,y))[...,None];p=p*(1-m)+p[:,::-1]*m
lum=(p@np.array([.114,.587,.299],np.float32))[...,None];blue=np.clip(lum*np.array([1.75,.92,.50],np.float32),0,255)
warm=np.clip((p[...,2]-p[...,0]+30)/40,0,1);wall=(ss(.20,.13,y)*(lum[...,0]<205));k=cv2.GaussianBlur((warm*wall).astype(np.float32),(0,0),9);k=np.clip(k*1.5,0,1)[...,None]*.85;p=p*(1-k)+blue*k
cv2.imwrite(sys.argv[2],p.clip(0,255).astype(np.uint8));print('ok')
