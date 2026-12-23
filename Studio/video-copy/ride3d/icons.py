# icons.py : the coin on the glass (from the film's coin) and the three round pictures for the choice of worlds (from the owner's films)
import sys; S="/tmp/claude-0/s/518830892029/scratchpad/"; sys.path.insert(0,S+"bw/pylib"); import numpy as np,cv2,os
A="/home/user/bubblewoof/Game/web/art/"; f=cv2.imread(S+"v3/tex/coinface.png"); n=f.shape[0]; y,x=np.mgrid[0:n,0:n]; r=np.hypot(x-(n-1)/2,y-(n-1)/2); a=np.clip((n*.492-r)/2+.5,0,1)*255
q=cv2.resize(np.dstack([f,a.astype(np.uint8)]),(160,160),interpolation=cv2.INTER_AREA); cv2.imwrite(A+"coin.webp",q,[cv2.IMWRITE_WEBP_QUALITY,92])
pics=eval(sys.argv[1]) if len(sys.argv)>1 else {}
for k,(p,cx,cy,w) in pics.items():
    im=cv2.imread(p); c=im[int(cy-w/2):int(cy+w/2),int(cx-w/2):int(cx+w/2)]; cv2.imwrite(A+k+".webp",cv2.resize(c,(280,280),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,88]); print(k,c.shape,os.path.getsize(A+k+".webp"))
print("coin",os.path.getsize(A+"coin.webp"))
