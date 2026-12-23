# corner.py in.png out.png : World 1: the foam at the left and right edge of the picture had a straight, box-like upper edge; steel from right above it takes that place, with a soft round edge
from base import *
p=cv2.imread(sys.argv[1]).astype(np.float32);e=np.where(x<.5,.4095-.016*np.clip(x/.12,0,1)**2*0+.004*np.sin(x*40),.4035+.003*np.sin(x*37));m=(ss(e+.0015,e-.0015,y)*ss(.386,.390,y)*np.maximum(ss(.090,.070,x),ss(.915,.935,x)))[...,None]
q=cv2.remap(p,X,np.where(y>.388,(2*.388-y)*H,Y).astype(np.float32),cv2.INTER_LINEAR);p=p*(1-m)+q*m;p=him(p);cv2.imwrite(sys.argv[2],p.clip(0,255).astype(np.uint8));cv2.imwrite(S+'look/corner.jpg',np.hstack([p[650:900,:300],p[650:900,-300:]]).clip(0,255).astype(np.uint8),[1,93])
