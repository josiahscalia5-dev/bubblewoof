import sys;sys.path.insert(0,"/tmp/claude-0/s/058206007938/scratchpad/bw/bw/r2")
from rl import *
r=[]
for k in ('bodyA','bodyB','hatA','hatB'):
    m=cv2.imread(f'tex/look_{k}.png');y,x=np.mgrid[0:64,0:64];q=((x-31.5)**2+(y-31.5)**2)**.5/32;m=m*(q<1)[...,None];r.append(cv2.resize(m.astype(np.uint8),(360,360),interpolation=cv2.INTER_NEAREST))
cv2.imwrite('look.jpg',np.hstack(r),[1,92])
a=cv2.imread('c0.jpg').astype(float);w=a.shape[1]//2
for n,(x0,y0,x1,y1) in dict(left=(150,430,200,560),mid=(330,580,480,650),right=(570,430,615,560),forehead=(330,340,470,370)).items():
    print(n,'real',a[y0:y1,x0:x1].mean((0,1)).round()[::-1],'mine',a[y0:y1,w+x0+10:w+x1+10].mean((0,1)).round()[::-1])
