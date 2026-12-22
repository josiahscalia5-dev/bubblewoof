import sys
sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1")
from clean import *
seat=np.load('seat.npy')
def crop(f,s=.62):
    im=cv2.imread(f'up/{f:03d}.png') if os.path.exists(f'up/{f:03d}.png') else None
    if im is None: im=cv2.imread(f'n/{f:03d}.png')
    k=im.shape[1]/480
    x,y=seat[f][:2]
    x0,y0=int((x-190)*k),int((y-190)*k);w,h=int(380*k),int(330*k)
    im=cv2.copyMakeBorder(im,400,400,400,400,cv2.BORDER_REPLICATE)
    c=im[y0+400:y0+400+h,x0+400:x0+400+w]
    c=cv2.resize(c,(236,205),interpolation=cv2.INTER_AREA);cv2.putText(c,str(f),(4,16),0,.5,(255,255,255),1);return c
rows=[range(146,156),range(262,272),range(274,284),range(286,296)]
cv2.imwrite('v_spl.jpg',np.vstack([np.hstack([crop(f) for f in r]) for r in rows]),[cv2.IMWRITE_JPEG_QUALITY,88])
