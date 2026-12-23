# bits.py : the sheet of small pictures the game draws with (Game/web/art/bits.webp): the old gold button goes out, the 14 turning pictures of the star coin (coin/01..14.png) and the approved sparkle come in
import sys,os; sys.path.insert(0,"/tmp/claude-0/s/518830892029/scratchpad/pylib"); NW="/tmp/claude-0/s/518830892029/scratchpad/nw/"; os.chdir(NW)
import cv2,numpy as np
cv2.setNumThreads(1); sys.argv=["x"]; G="/home/user/bubblewoof/Game/web/art/bits.webp"
if not os.path.exists("g/bits_old.webp"): open("g/bits_old.webp","wb").write(open(G,"rb").read())
A=cv2.imread("g/bits_old.webp",-1); assert A.shape==(1024,1536,4); A[0:256,0:512]=0
CELLS=[(x,y) for y in(0,128) for x in(0,128,256,384)]+[(512,128),(640,128),(768,128),(896,128),(1280,128),(1408,0)]; SPARK=(1408,128)
for i,(x,y) in enumerate(CELLS):
    assert not A[y:y+128,x:x+128,3].any(),("not empty",i); A[y+8:y+120,x+8:x+120]=cv2.imread(f"coin/{i+1:02d}.png",-1)
R=open("ride.py").read().split("\n"); g={"np":np,"cv2":cv2}; exec("\n".join(R[91:93]),g); s=cv2.resize(g["star"](79),(112,112),interpolation=cv2.INTER_CUBIC).clip(0,1); print("sparkle",s.shape,s.max())
x,y=SPARK; assert not A[y:y+128,x:x+128,3].any(); A[y+8:y+120,x+8:x+120]=np.dstack([np.full((112,112,3),255,np.float32),s*255]).round().astype(np.uint8)
T=cv2.rotate(cv2.imread("g/mark_text.png",0),cv2.ROTATE_90_CLOCKWISE)          # KLING's marks (g/marks.py), the long one turned
for m,(x,y) in((T,(1348,264)),(cv2.imread("g/mark_ai.png",0),(1348,736))):
    h,w=m.shape; assert not A[y-6:y+h+6,x-6:x+w+6,3].any(),"not empty"; A[y:y+h,x:x+w]=np.dstack([np.full((h,w,3),255,np.uint8),m]); print("mark",w,h)
cv2.imwrite(G,A,[cv2.IMWRITE_WEBP_QUALITY,94]); print("bits.webp",os.path.getsize(G)//1024,"KB"); B=A.astype(np.float32); cv2.imwrite("g/bits.jpg",(B[:260,:,:3]*B[:260,:,3:]/255+70*(1-B[:260,:,3:]/255)).astype(np.uint8),[1,90])
