import sys,json;sys.path.insert(0,"/tmp/claude-0/s/336304574931/scratchpad/bw/bw/r2")
from rl import *
p=json.load(open('plan.json'));W=[b for b in p['buttons'] if len(b)>3];r=[];a_,b_,s_=[int(v) for v in sys.argv[1:4]]
for f in range(a_,b_,s_):
    a=cv2.imread(f'ext/{f:03d}.png');a=cv2.resize(a,(576,1120),interpolation=cv2.INTER_AREA)
    for b in W:
        f0,o=b[3];i=(f-f0)*5
        if 0<=i<len(o):
            x,y,k,ph,q=o[i:i+5];q/=10;c=(int(x/4+48),int(y/4+104));cv2.ellipse(a,c,(max(2,int(q*.8)),max(2,int(q))),float(np.degrees(ph/1000)),0,360,(0,215,255),-1);cv2.ellipse(a,c,(max(2,int(q*.8)),max(2,int(q))),float(np.degrees(ph/1000)),0,360,(0,90,160),2)
    a=a[250:860];a=cv2.resize(a,(268,284),interpolation=cv2.INTER_AREA);cv2.putText(a,str(f),(4,22),0,.7,(255,255,255),2);r.append(a)
while len(r)%9: r.append(r[0]*0)
cv2.imwrite('way.jpg',np.vstack([np.hstack(r[i:i+9]) for i in range(0,len(r),9)]),[1,88])
